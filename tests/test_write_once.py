# Copyright 2026 MSPbots.ai
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""GeneratedClient writes are sent exactly once; reads keep their retry. Fake upstream only."""

import asyncio
import json

import httpx
import pytest

from netlify_mcp import api_client
from netlify_mcp.api_client import GeneratedClient, NetlifyClient, NetlifyCredentials, NetlifyError


def make(handler):
    calls: list[httpx.Request] = []

    def wrapped(req: httpx.Request) -> httpx.Response:
        calls.append(req)
        return handler(req)

    http = httpx.AsyncClient(transport=httpx.MockTransport(wrapped))
    return GeneratedClient(NetlifyClient(NetlifyCredentials("tok-secret"), http_client=http)), calls


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    async def _sleep(_):
        return None

    monkeypatch.setattr(api_client.asyncio, "sleep", _sleep)


def run(coro):
    return asyncio.run(coro)


def write(client, **kw):
    return client.request("POST", "/api/v1/sites", **kw)


def test_429_not_run_retryable_once():
    c, calls = make(lambda r: httpx.Response(429, headers={"Retry-After": "1"}, json={"message": "slow"}))
    with pytest.raises(NetlifyError) as ei:
        run(write(c, json_body={"a": 1}))
    assert len(calls) == 1
    assert ei.value.status_code == 429 and ei.value.refused is True and ei.value.retryable is True
    assert json.loads(ei.value.to_envelope())["error"]["retryable"] is True


@pytest.mark.parametrize("status", [400, 422])
def test_4xx_real_reason_not_retryable(status):
    c, calls = make(lambda r: httpx.Response(status, json={"code": status, "message": "name taken"}))
    with pytest.raises(NetlifyError) as ei:
        run(write(c, json_body={}))
    assert len(calls) == 1
    assert "name taken" in ei.value.message and ei.value.outcome is None
    assert "tok-secret" not in str(ei.value)
    assert json.loads(ei.value.to_envelope())["error"]["retryable"] is False


def test_500_unknown_once():
    c, calls = make(lambda r: httpx.Response(500, text="boom"))
    with pytest.raises(NetlifyError) as ei:
        run(write(c))
    assert len(calls) == 1 and ei.value.refused is False and ei.value.retryable is False


def test_redirect_unknown_and_not_followed():
    c, calls = make(lambda r: httpx.Response(302, headers={"Location": "https://evil.example/x"}))
    with pytest.raises(NetlifyError) as ei:
        run(write(c))
    assert len(calls) == 1 and ei.value.outcome == "unknown"


def test_empty_200_unknown():
    c, calls = make(lambda r: httpx.Response(200, content=b""))
    with pytest.raises(NetlifyError) as ei:
        run(write(c))
    assert len(calls) == 1 and ei.value.outcome == "unknown"


def test_204_is_success():
    c, calls = make(lambda r: httpx.Response(204))
    assert run(c.request("DELETE", "/api/v1/sites/1")) is None
    assert len(calls) == 1


@pytest.mark.parametrize("exc", [httpx.ReadTimeout("t"), httpx.ConnectError("c"), httpx.RemoteProtocolError("d")])
def test_network_errors_unknown_once(exc):
    def h(r):
        raise exc

    c, calls = make(h)
    with pytest.raises(NetlifyError) as ei:
        run(write(c))
    assert len(calls) == 1 and ei.value.outcome == "unknown" and ei.value.refused is False
    assert "tok-secret" not in str(ei.value)


def test_side_effect_get_is_strict():
    c, calls = make(lambda r: httpx.Response(500))
    with pytest.raises(NetlifyError) as ei:
        run(c.request("GET", "/api/v1/x", side_effect=True))
    assert len(calls) == 1 and ei.value.outcome == "unknown"


def test_reads_still_retry():
    n = {"i": 0}

    def h(r):
        n["i"] += 1
        return httpx.Response(500) if n["i"] < 3 else httpx.Response(200, json={"ok": 1})

    c, calls = make(h)
    assert run(c.request("GET", "/api/v1/sites")) == {"ok": 1}
    assert len(calls) == 3


def test_bodies():
    c, calls = make(lambda r: httpx.Response(200, json={"ok": True}))
    run(write(c, content="biné", content_type="application/octet-stream"))
    r = calls[-1]
    assert r.content == "biné".encode() and r.headers["content-type"] == "application/octet-stream"
    assert r.headers["authorization"] == "Bearer tok-secret"

    run(write(c, form_body={"a": "1", "b": "x y"}))
    r = calls[-1]
    assert r.headers["content-type"] == "application/x-www-form-urlencoded"
    assert r.content in (b"a=1&b=x+y", b"a=1&b=x%20y")

    run(write(c, multipart_body={"name": "n", "file": ("f.txt", b"DATA")}))
    r = calls[-1]
    assert r.headers["content-type"].startswith("multipart/form-data")
    assert b'name="name"' in r.content and b"DATA" in r.content and b'filename="f.txt"' in r.content

    run(write(c, multipart_body={"name": "n"}))
    assert calls[-1].headers["content-type"].startswith("multipart/form-data")

    run(write(c, json_body={"k": 1}, headers={"Content-Type": "application/json-patch+json"}))
    assert json.loads(calls[-1].content) == {"k": 1}
    assert calls[-1].url.path == "/api/v1/sites"


def test_shared_client_does_not_follow_redirects():
    assert api_client._get_shared_http_client().follow_redirects is False


def test_non_json_200_on_write_unknown_read_unchanged():
    c, calls = make(lambda r: httpx.Response(200, headers={"content-type": "text/html"}, text="<html>gateway</html>"))
    with pytest.raises(NetlifyError) as ei:
        run(write(c, json_body={"a": 1}))
    assert len(calls) == 1
    assert ei.value.outcome == "unknown" and ei.value.retryable is False
    assert run(c.request("GET", "/api/v1/sites")) == {"raw_response": "<html>gateway</html>"}
