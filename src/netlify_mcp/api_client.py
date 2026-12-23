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
"""Async client for the Netlify REST API (v1)."""

import asyncio
import json
import logging
import time
from dataclasses import dataclass
from http.cookiejar import CookieJar, DefaultCookiePolicy
from typing import Any

import httpx

from ._json import error_envelope
from .config import API_BASE

logger = logging.getLogger("netlify_mcp.api")

_TIMEOUT = httpx.Timeout(connect=5.0, read=30.0, write=10.0, pool=5.0)
_MAX_RETRIES = 2
_MAX_BACKOFF_SECONDS = 20.0
# Whole-call budget including retries; the gateway times a tool call out at 120s.
_CALL_BUDGET_SECONDS = 100.0

# One connection pool for the process. It never holds credentials: the
# Authorization header is built per request from the caller's own token, so
# sharing the pool across tenants is safe.
_shared_http_client: httpx.AsyncClient | None = None


class _RejectAllCookies(DefaultCookiePolicy):
    """Never store or send a cookie: the HTTP client is shared by every tenant."""

    def set_ok(self, cookie, request) -> bool:  # noqa: ANN001 - stdlib signature
        return False

    def return_ok(self, cookie, request) -> bool:  # noqa: ANN001 - stdlib signature
        return False


def _no_cookies() -> CookieJar:
    # A plain CookieJar: httpx uses it as is (an httpx.Cookies would be copied into a default jar).
    return CookieJar(policy=_RejectAllCookies())


def _get_shared_http_client() -> httpx.AsyncClient:
    global _shared_http_client
    if _shared_http_client is None:
        _shared_http_client = httpx.AsyncClient(cookies=_no_cookies(), timeout=_TIMEOUT)
    return _shared_http_client


# status_code -> (error code, retryable). 0 means no HTTP response at all
# (connection error or timeout). Netlify's own error body carries no taxonomy of
# its own ({"code": <int>, "message": <string>} is an HTTP-status echo), so this
# mapping is purely status-driven.
_STATUS_TO_CODE: dict[int, tuple[str, bool]] = {
    0: ("upstream_error", True),
    400: ("invalid_argument", False),
    401: ("unauthorized", False),
    403: ("unauthorized", False),
    404: ("not_found", False),
    409: ("invalid_argument", False),
    422: ("invalid_argument", False),
    429: ("rate_limited", True),
}


def classify_status(status_code: int) -> tuple[str, bool]:
    if status_code in _STATUS_TO_CODE:
        return _STATUS_TO_CODE[status_code]
    if status_code >= 500:
        return "upstream_error", True
    if status_code >= 400:
        return "invalid_argument", False
    return "upstream_error", True


class NetlifyError(Exception):
    def __init__(self, status_code: int, message: str, outcome: str | None = None):
        self.status_code = status_code
        self.message = message
        # Writes of generated tools only: "unknown" = the change may have run, "refused" = it did not run (429).
        self.outcome = outcome
        super().__init__(f"Netlify API error {status_code}: {message}")

    @property
    def refused(self) -> bool | None:
        """Read by tools/generated.py: True when Netlify did not run the write, False when it may have."""
        return None if self.outcome is None else self.outcome == "refused"

    @property
    def retryable(self) -> bool | None:
        return None if self.outcome is None else self.outcome == "refused"

    def to_envelope(self) -> str:
        code, retryable = classify_status(self.status_code)
        return error_envelope(code, self.message, retryable)


@dataclass(frozen=True)
class NetlifyCredentials:
    token: str

    def __repr__(self) -> str:  # never leak the token into logs or tracebacks
        return "NetlifyCredentials(token=<redacted>)"


class NetlifyClient:
    """Thin wrapper over the Netlify API for one caller's personal access token."""

    def __init__(self, credentials: NetlifyCredentials, http_client: httpx.AsyncClient | None = None):
        self._credentials = credentials
        self._http = http_client
        self.base_url = API_BASE

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._credentials.token}", "Accept": "application/json"}

    async def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        return (await self.request("GET", path, params=params))[0]

    async def post(self, path: str, body: Any = None, params: dict[str, Any] | None = None) -> Any:
        return (await self.request("POST", path, params=params, body=body))[0]

    async def patch(self, path: str, body: Any = None, params: dict[str, Any] | None = None) -> Any:
        return (await self.request("PATCH", path, params=params, body=body))[0]

    async def put(self, path: str, body: Any = None, params: dict[str, Any] | None = None) -> Any:
        return (await self.request("PUT", path, params=params, body=body))[0]

    async def delete(self, path: str, params: dict[str, Any] | None = None) -> Any:
        return (await self.request("DELETE", path, params=params))[0]

    async def request(
        self, method: str, path: str, params: dict[str, Any] | None = None, body: Any = None,
        extra_headers: dict[str, str] | None = None, strict_write: bool = False,
        form_body: Any = None, multipart_body: Any = None, content: bytes | None = None,
        content_type: str | None = None,
    ) -> tuple[Any, httpx.Response]:
        """Returns ``(body, response)``; the response is kept so list tools can read ``Link``.

        strict_write: the call changes data. It is sent once (no retry, not even on 429), redirects
        and empty answers are not taken as success, and the error says whether the change may have run.
        """
        http = self._http or _get_shared_http_client()
        url = f"{self.base_url}/{path.lstrip('/')}"
        query = {k: _param_value(v) for k, v in (params or {}).items() if v is not None}
        headers = {**(extra_headers or {}), **self._headers()}
        send: dict[str, Any] = {}
        if content is not None:
            send["content"] = content
            if content_type:
                headers["Content-Type"] = content_type
        elif form_body is not None:
            send["data"] = form_body
        elif multipart_body is not None:
            files, data = _split_multipart(multipart_body)
            send["files"] = files or None
            send["data"] = data or None
            if not files:  # httpx only builds multipart when there is a file part
                send["files"] = {k: (None, v) for k, v in data.items()}
                send.pop("data")
        else:
            send["json"] = body
        started = time.monotonic()
        attempt = 0
        while True:
            t0 = time.monotonic()
            resp: httpx.Response | None = None
            error: NetlifyError | None = None
            try:
                resp = await http.request(method, url, params=query, headers=headers, follow_redirects=False, **send)
                status = resp.status_code
            except httpx.TimeoutException:
                status, error = 0, NetlifyError(0, f"Timed out calling Netlify ({method} {path})")
            except httpx.RequestError as e:
                status, error = 0, NetlifyError(0, f"Network error calling Netlify ({method} {path}): {type(e).__name__}")

            logger.info(
                "netlify_api method=%s path=%s status=%s ms=%d attempt=%d",
                method, path, status, (time.monotonic() - t0) * 1000, attempt,
            )

            # 429 is refused before processing, so any method may retry it; other
            # failures are retried only for reads, so a write never runs twice.
            # Netlify's own deploy-related rate limit (3/min, 100/day) is the most
            # common source of 429s here, surfaced as rate_limited/retryable=true.
            retryable = not strict_write and (status == 429 or (method == "GET" and (status == 0 or status >= 500)))
            if retryable and attempt < _MAX_RETRIES:
                delay = _retry_delay(resp, attempt)
                if time.monotonic() - started + delay < _CALL_BUDGET_SECONDS:
                    attempt += 1
                    await asyncio.sleep(delay)
                    continue
            if error is not None:
                if strict_write:
                    error.outcome = "unknown"
                raise error
            assert resp is not None
            if resp.status_code >= 400:
                outcome = None
                if strict_write:
                    if resp.status_code == 429:
                        outcome = "refused"
                    elif resp.status_code >= 500 or resp.status_code in (408, 425):
                        outcome = "unknown"
                raise NetlifyError(resp.status_code, _error_message(resp, path), outcome)
            if strict_write:
                if 300 <= resp.status_code < 400:
                    raise NetlifyError(resp.status_code, f"Netlify answered {method} {path} with a redirect (HTTP {resp.status_code}).", "unknown")
                if resp.status_code != 204 and not resp.content.strip():
                    raise NetlifyError(resp.status_code, f"Netlify answered {method} {path} with an empty response (HTTP {resp.status_code}).", "unknown")
            if not resp.content or not resp.content.strip():
                return None, resp
            try:
                return resp.json(), resp
            except ValueError:
                if strict_write:
                    raise NetlifyError(resp.status_code, f"Netlify answered {method} {path} with something that is not JSON (HTTP {resp.status_code}).", "unknown")
                return {"raw_response": resp.text[:2000]}, resp


def _split_multipart(body: Any) -> tuple[dict[str, Any], dict[str, Any]]:
    """dict -> (files, fields). bytes/tuple values are file parts; everything else is a text field."""
    files: dict[str, Any] = {}
    data: dict[str, Any] = {}
    for k, v in (body or {}).items():
        if isinstance(v, (bytes, tuple)):
            files[k] = v
        elif v is not None:
            data[k] = json.dumps(v) if isinstance(v, (dict, list)) else str(_param_value(v))
    return files, data


def _param_value(value: Any) -> Any:
    if isinstance(value, bool):
        return "true" if value else "false"
    return value


def _retry_delay(resp: httpx.Response | None, attempt: int) -> float:
    if resp is not None:
        retry_after = resp.headers.get("Retry-After")
        if retry_after:
            try:
                return max(0.0, min(float(retry_after), _MAX_BACKOFF_SECONDS))
            except ValueError:
                pass
    return min(float(2**attempt), _MAX_BACKOFF_SECONDS)


def _error_message(resp: httpx.Response, path: str) -> str:
    fallback = f"Netlify returned HTTP {resp.status_code} for {path}"
    try:
        payload = resp.json()
    except ValueError:
        text = resp.text.strip()
        if text.lower().startswith("<"):
            return fallback  # an HTML error page, not useful to the agent
        return f"{fallback}: {text[:300]}" if text else fallback
    if isinstance(payload, dict):
        # Netlify's own error shape is {"code": <int>, "message": "<string>"} -- an
        # HTTP-status echo, not a taxonomy -- so only "message" ever carries detail.
        message = payload.get("message") or payload.get("error")
        if message:
            return f"{fallback}: {str(message)[:500]}"
    return fallback



class GeneratedClient:
    """Adapter for spec-generated tools: returns only the body and maps spec paths onto the client's base URL."""

    def __init__(self, client: "NetlifyClient") -> None:
        self._client = client

    async def request(
        self, method: str, path: str, *, params=None, json_body=None, headers=None, form_body=None,
        multipart_body=None, content=None, content_type=None, side_effect: bool = False,
        strict_write: bool | None = None, **_unused: Any,
    ) -> Any:
        if not path.startswith("/"):
            raise NetlifyError(400, "Invalid path")
        strip = '/api/v1'
        if strip and path.startswith(strip + "/"):
            path = path[len(strip):]
        if strict_write is None:
            strict_write = method.upper() != "GET" or bool(side_effect)
        if isinstance(content, str):
            content = content.encode("utf-8")
        data, _ = await self._client.request(
            method, path, params=params, body=json_body, extra_headers=headers, strict_write=strict_write,
            form_body=form_body, multipart_body=multipart_body, content=content, content_type=content_type,
        )
        return data
