"""Offline tests for spec-generated tools: one parametrized case per operation (in-process mock transport, no respx dependency).

Checks method, URL path, query params, request body, grant/confirm gating, _meta/annotations by class,
response trimming and the error envelope. No network, no credentials.
"""
import json
from urllib.parse import quote

import httpx
import pytest
try:
    from mcp.server.fastmcp import FastMCP
    _V1 = True
except ImportError:  # standalone fastmcp>=2 (async registry accessors)
    from fastmcp import FastMCP
    _V1 = False

from netlify_mcp.tools import generated as G
from netlify_mcp.tools.generated_ops import OPS
from netlify_mcp.api_client import GeneratedClient, NetlifyClient, NetlifyCredentials

class _Calls(list):
    @property
    def last(self):
        return self[-1]


class _Route:
    def __init__(self, method, path):
        self.method, self.path, self.response, self.calls = method, path, None, _Calls()

    def mock(self, return_value):
        self.response = return_value
        return self

    @property
    def call_count(self):
        return len(self.calls)

    def matches(self, req):
        return (self.method is None or req.method == self.method) and (self.path is None or req.url.path == self.path)


class _MockTransport:
    """Patches httpx.AsyncClient.send so every client (including shared module-level ones) hits the routes."""

    def __init__(self, assert_all_called=True):
        self.routes, self.assert_all_called = [], assert_all_called

    def route(self, method=None, path=None):
        r = _Route(method, path)
        self.routes.append(r)
        return r

    def __enter__(self):
        mock = self

        async def send(client, request, **kw):
            await request.aread()
            for m_, p_, j_ in EXTRA:
                if request.method == m_ and request.url.path == p_:
                    return httpx.Response(200, json=j_, request=request)
            for r in mock.routes:
                if r.matches(request):
                    r.calls.append(type("Call", (), {"request": request}))
                    resp = r.response
                    return httpx.Response(resp.status_code, content=resp.content, headers=resp.headers, request=request)
            raise AssertionError(f"unmocked request {request.method} {request.url}")

        self._orig = httpx.AsyncClient.send
        httpx.AsyncClient.send = send
        return self

    def __exit__(self, *a):
        httpx.AsyncClient.send = self._orig
        if a[0] is None and self.assert_all_called:
            assert all(r.calls for r in self.routes), "a mocked route was not called"


class respx:  # minimal stand-in used below
    mock = staticmethod(lambda assert_all_called=True: _MockTransport(assert_all_called))


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch):
    """Vendor clients may back off and retry on 429/5xx; keep the offline tests instant."""
    import asyncio

    async def _fast(*a, **k):
        return None

    monkeypatch.setattr(asyncio, "sleep", _fast)


FACTORY = (lambda: GeneratedClient(NetlifyClient(NetlifyCredentials('t'))))
EXTRA = []  # auth/token calls a vendor client makes before each request
EXPECT = (lambda p: p if p.startswith('/api/v1/') else '/api/v1' + p)
BY = {o["name"]: o for o in OPS}
CHANGING = ("write", "high_risk")


def _val(p):
    t = p["type"]
    if t == "array":
        if p.get("enum"):
            return [p["enum"][0]]
        return {"string": ["a", "b"], "integer": [1, 2], "number": [1.5], "boolean": [True]}.get(p["item"], [{"k": "v"}])
    if p.get("enum"):
        return p["enum"][0]
    return {"string": "v1", "integer": 7, "number": 1.5, "boolean": True, "object": {"k": "v"}}[t]


def _body(op):
    k = op["body"]["kind"]
    return "<x/>" if k == "text" else {"k": "v"}


def _args(op):
    a = {p["py"]: _val(p) for p in op["params"]}
    if op["body"]:
        a["body"] = _body(op)
    return a


_GRANT = {"fn": lambda n: True}
_APP = FastMCP("t")
G.register(_APP, FACTORY, check_grant=lambda n: _GRANT["fn"](n), served=("read", "restricted_read", "write", "high_risk"))


def _app(grant=lambda n: True):
    """One shared app (registering hundreds of tools is slow); the grant policy is swapped per test."""
    _GRANT["fn"] = grant if grant is not None else (lambda n: False)
    return _APP


async def _get_tool(app, name):
    return app._tool_manager.get_tool(name) if _V1 else await app.get_tool(name)


async def _names(app):
    return [t.name for t in (app._tool_manager.list_tools() if _V1 else await app.list_tools())]


def _ann_get(tool, camel):
    a = tool.annotations
    snake = "".join("_" + c.lower() if c.isupper() else c for c in camel)
    return getattr(a, snake) if hasattr(a, snake) else getattr(a, camel, None)


def _text(res):
    content = getattr(res, "content", None) or (res[0] if isinstance(res, tuple) else res)
    return "\n".join(getattr(c, "text", str(c)) for c in content)


def _expected_path(op):
    path = op["path"]
    for p in op["params"]:
        if p["loc"] == "path":
            path = path.replace("{" + p["wire"] + "}", quote(str(_val(p)), safe="/" if p.get("slash") else ""))
    return EXPECT(path)


@pytest.mark.asyncio
@pytest.mark.parametrize("name", sorted(BY))
async def test_tool(name):
    op = BY[name]
    app = _app()
    with respx.mock(assert_all_called=True) as mock:
        route = mock.route(method=op["method"], path=_expected_path(op)).mock(
            return_value=httpx.Response(200, json={"a": [1], "b": None, "c": "", "d": {}}))
        out = _text(await app.call_tool(name, _args(op)))
        req = route.calls.last.request
    assert req.method == op["method"]
    assert req.url.path == _expected_path(op)
    for p in op["params"]:
        if p["loc"] == "header":
            assert req.headers[p["wire"]] == str(_val(p)), p["wire"]
            continue
        if p["loc"] != "query" or p.get("local"):
            assert not (p.get("local") and p["wire"] in req.url.params), p["wire"]
            continue
        v = _val(p)
        if isinstance(v, dict):  # deepObject: {"k": "v"} -> wire[k]=v, never a Python repr
            assert req.url.params.get_list(f'{p["wire"]}[k]') == ["v"], (p["wire"], str(req.url))
            assert p["wire"] not in req.url.params, p["wire"]
            continue
        got = req.url.params.get_list(p["wire"])
        if isinstance(v, list):
            sv = ["true" if x is True else "false" if x is False else str(x) for x in v]
            want = [",".join(sv)] if p.get("csv") else sv
        elif isinstance(v, bool):
            want = ["true" if v else "false"]
        else:
            want = [str(v)]
        assert got == want, (p["wire"], got, want)
    if op["body"]:
        b = _body(op)
        if op["body"]["kind"] == "json":
            assert json.loads(req.content) == b
        elif op["body"]["kind"] == "multipart":
            assert b"multipart/form-data" in req.headers["content-type"].encode() and b'name="k"' in req.content
        elif op["body"]["kind"] == "form":
            assert dict(httpx.QueryParams(req.content.decode())) == {"k": "v"}
        else:
            assert req.content == b.encode()
    else:
        assert not req.content
    assert json.loads(out) == {"a": [1]}  # nulls / empty values trimmed


@pytest.mark.asyncio
@pytest.mark.parametrize("name", sorted(BY))
async def test_gating_and_meta(name):
    op = BY[name]
    app = _app(grant=None)
    tool = await _get_tool(app, name)
    gated = True
    assert tool.meta["requiresExplicitGrant"] is gated
    assert _ann_get(tool, "readOnlyHint") is (op["cls"] in ("read", "restricted_read"))
    if op["method"] == "DELETE":
        assert _ann_get(tool, "destructiveHint") is True
    if not gated:
        return
    with respx.mock(assert_all_called=False) as mock:
        route = mock.route().mock(return_value=httpx.Response(200, json={}))
        assert "unauthorized" in _text(await app.call_tool(name, _args(op)))
        app2 = _app(grant=lambda n: n == name)
        # grant for a different tool must not unlock this one
        app3 = _app(grant=lambda n: n != name)
        assert "unauthorized" in _text(await app3.call_tool(name, _args(op)))
        assert route.call_count == 0


@pytest.mark.asyncio
@pytest.mark.parametrize("name", sorted(BY))
async def test_error_envelope(name):
    op = BY[name]
    app = _app()
    for status, code in ((404, "not_found"), (429, "rate_limited"), (500, "upstream_error")):
        with respx.mock() as mock:
            mock.route(method=op["method"], path=_expected_path(op)).mock(
                return_value=httpx.Response(status, json={"message": "boom"}))
            data = json.loads(_text(await app.call_tool(name, _args(op))))
        assert data["error"]["code"] == code and data["error"]["http_status"] == status
        if op["cls"] in CHANGING:  # a change is sent once; only a 429 is retryable
            assert data["error"]["retryable"] is (status == 429)
            if status == 500:
                assert "may already" in data["error"]["message"]
                assert data["error"]["code"] == "upstream_error"
        elif op["method"] == "GET":
            assert data["error"]["retryable"] is (status != 404)
        else:  # a read sent as POST: rate limiting is retryable, a missing record is not
            assert data["error"]["retryable"] is (status == 429) or status == 500


@pytest.mark.asyncio
@pytest.mark.parametrize("exc_cls", [httpx.ConnectError, httpx.ReadTimeout])
async def test_network_error_returns_envelope(monkeypatch, exc_cls):
    """Network errors / timeouts never surface as a bare ToolError: upstream_error envelope, writes never retryable."""
    app = _app()

    async def boom(client, request, **kw):
        raise exc_cls("boom", request=request)

    monkeypatch.setattr(httpx.AsyncClient, "send", boom)
    seen = set()
    for op in OPS:
        write = op["cls"] in ("write", "high_risk")
        if write in seen or (write is False and op["method"] != "GET" and not False):
            continue
        seen.add(write)
        data = json.loads(_text(await app.call_tool(op["name"], _args(op))))
        assert data["error"]["code"] == "upstream_error"
        assert data["error"]["retryable"] is (not write)
    assert seen == {True, False}


@pytest.mark.asyncio
async def test_registry_complete_and_unique():
    app = _app()
    names = await _names(app)
    assert len(OPS) == len(BY)
    assert set(BY) <= set(names)


def test_slim_caps():
    big = {"items": [{"id": i, "v": None} for i in range(200)], "s": "x" * 5000}
    out = json.loads(G.render(big))
    assert len(out["items"]) == G.MAX_ITEMS + 1 and "_truncated" in out["items"][-1]
    assert len(out["s"]) <= G.MAX_STR + 1
    huge = {"k%d" % i: "y" * 500 for i in range(200)}
    assert json.loads(G.render(huge))["truncated"] is True


@pytest.mark.asyncio
async def test_path_param_injection_rejected():
    cand = [(o, p) for o in OPS if o["cls"] == "read" for p in o["params"]
            if p["loc"] == "path" and p["type"] == "string" and not p.get("enum")]
    if not cand:
        pytest.skip("no string path parameters")
    op, pp = cand[0]
    app = _app()
    a = _args(op)
    a[pp["py"]] = "../x"
    with respx.mock(assert_all_called=False) as mock:
        route = mock.route().mock(return_value=httpx.Response(200, json={}))
        assert "invalid_argument" in _text(await app.call_tool(op["name"], a))
        assert route.call_count == 0


@pytest.mark.asyncio
async def test_default_registration_hides_gated_tools():
    app = FastMCP("t")
    G.register(app, FACTORY)  # no grant gate -> nothing generated is visible (reads included)
    names = set(await _names(app))
    assert names == set()


# ---- served=all checks -------------------------------------------------------------------------------------------

from netlify_mcp.tools import generated_notes as N  # noqa: E402

SECRET_OPS = [BY[n] for n in sorted(N.SECRET_TOOLS)]


async def _listed_tools(app):
    return {t.name: t for t in (app._tool_manager.list_tools() if _V1 else await app.list_tools())}


def _desc(tool):
    return tool.description or ""


@pytest.mark.asyncio
async def test_every_op_is_registered_with_the_grant_mark():
    tools = await _listed_tools(_app())
    assert set(tools) == set(BY)
    assert len(tools) == len(OPS) == 190
    assert all(t.meta["requiresExplicitGrant"] is True for t in tools.values())


@pytest.mark.asyncio
async def test_no_change_tool_has_a_confirm_parameter():
    for t in (await _listed_tools(_app())).values():
        assert "confirm" not in t.parameters.get("properties", {}), t.name


@pytest.mark.asyncio
async def test_annotations_by_class():
    for name, t in (await _listed_tools(_app())).items():
        op = BY[name]
        assert _ann_get(t, "readOnlyHint") is (op["cls"] in ("read", "restricted_read")), name
        if op["method"] == "DELETE" or op["cls"] == "high_risk":
            assert _ann_get(t, "destructiveHint") is True, name


@pytest.mark.asyncio
async def test_secret_tools_say_so_and_are_restricted():
    assert N.SECRET_TOOLS and N.SECRET_TOOLS <= set(BY)
    tools = await _listed_tools(_app())
    for op in SECRET_OPS:
        assert op["cls"] in ("restricted_read", "high_risk"), op["name"]
        assert _desc(tools[op["name"]]).startswith("Returns a password / secret in plain text"), op["name"]
    others = [t for n, t in tools.items() if n not in N.SECRET_TOOLS]
    assert not [t.name for t in others if "Returns a password / secret in plain text" in _desc(t)]


@pytest.mark.asyncio
async def test_untested_note_on_restricted_read_write_and_high_risk():
    for name, t in (await _listed_tools(_app())).items():
        if BY[name]["cls"] in ("restricted_read", "write", "high_risk"):
            assert "[not yet tested with a live account]" in _desc(t), name


@pytest.mark.asyncio
async def test_secret_value_only_in_the_secret_tool_answer():
    secret = "S3CR3T-VALUE-123"
    upstream = {"id": "s1", "name": "site", "connection_string": secret, "token": secret,
                "skew_protection_token": secret, "build_settings": {"env": {"API_KEY": secret}, "cmd": "make"}}
    app = _app()
    ordinary = BY["netlify_get_site_ca3ced"]
    assert ordinary["name"] not in N.SECRET_TOOLS
    for op, must_show in ((BY["netlify_get_site_database"], True), (ordinary, False)):
        with respx.mock(assert_all_called=True) as mock:
            mock.route(method=op["method"], path=_expected_path(op)).mock(return_value=httpx.Response(200, json=upstream))
            out = _text(await app.call_tool(op["name"], _args(op)))
        assert (secret in out) is must_show, op["name"]
        if not must_show:
            assert "make" in out and "s1" in out  # the rest of the answer is still there


@pytest.mark.asyncio
async def test_secret_tool_keeps_long_string_whole_but_ordinary_tool_is_cut():
    long = "T" * 2500  # fake token / presigned url
    upstream = {"id": "s1", "token": long, "url": long}
    app = _app()
    ordinary = BY["netlify_get_site_ca3ced"]
    for op, whole in ((BY["netlify_get_site_database"], True), (ordinary, False)):
        with respx.mock(assert_all_called=True) as mock:
            mock.route(method=op["method"], path=_expected_path(op)).mock(return_value=httpx.Response(200, json=upstream))
            out = _text(await app.call_tool(op["name"], _args(op)))
        assert (long in out) is whole, op["name"]
        if not whole:
            assert "T" * G.MAX_STR in out and "T" * (G.MAX_STR + 1) not in out


@pytest.mark.asyncio
async def test_change_tool_path_sends_once_on_500_and_429():
    app = _app()
    ops = [o for o in OPS if o["cls"] == "write"][:1] + [o for o in OPS if o["cls"] == "high_risk" and o["method"] == "DELETE"][:1]
    for op in ops:
        for status, retry, phrase in ((500, False, "may already"), (429, True, "Nothing was changed")):
            with respx.mock() as mock:
                route = mock.route(method=op["method"], path=_expected_path(op)).mock(
                    return_value=httpx.Response(status, json={"message": "x"}))
                data = json.loads(_text(await app.call_tool(op["name"], _args(op))))
            assert route.call_count == 1, (op["name"], status)
            assert data["error"]["retryable"] is retry
            assert phrase in data["error"]["message"]
