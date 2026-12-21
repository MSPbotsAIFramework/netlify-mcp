"""Read-only details intersected with the existing Netlify listing pages."""

from typing import Annotated

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from ..api_client import NetlifyError
from ._common import ClientFactory, run_tool

Key = Annotated[str, Field(strict=True, pattern=r"^[A-Za-z0-9_-]{1,128}$")]
Number = Annotated[int, Field(strict=True, ge=1, le=2**31 - 1)]
READ = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True)


def require(ok):
    if not ok:
        raise NetlifyError(404, "No matching visible record")


async def fetch(client, path, page=None):
    params = {} if page is None else {"page": page, "per_page": 100}
    try:
        data, response = await client.request("GET", path, params=params)
    except NetlifyError as exc:
        raise NetlifyError(exc.status_code, "Detail lookup failed") from None
    except Exception:
        raise NetlifyError(502, "Detail lookup failed") from None
    require(response.status_code == 200)
    return data


def match(rows, key, single=False):
    require(isinstance(rows, list) and 1 <= len(rows) <= (1 if single else 100))
    require(all(isinstance(row, dict) for row in rows))
    hits = [r for r in rows if r.get("id") == key]
    require(len(hits) == 1)
    return hits[0]


def intersect(left, right, site, form, fields):
    require(isinstance(right, dict) and left["id"] == right.get("id"))
    for row in (left, right):
        require(row.get("site_id", site if form else None) == site)
        if form:
            require(row.get("form_id", form) == form)
    result = {"id": left["id"]}
    for key in fields:
        value = left.get(key)
        if type(value) is not type(right.get(key)) or value != right.get(key):
            continue
        if key == "number":
            if type(value) is int and 0 <= value < 2**31:
                result[key] = value
        elif type(value) is str and 0 < len(value) <= 256:
            result[key] = value
    require(len(result) > 1)
    return result


def register(mcp: FastMCP, client_factory: ClientFactory):
    @mcp.tool(annotations=READ, meta={"operationId": "getDeploy", "category": "deploys", "tags": ["deploys"]})
    async def netlify_get_deploy_by_id(site_id: Key, deploy_id: Key, page: Number = 1) -> str:
        """Get build state and commit details for a deploy on a visible site page of 100."""
        async def action(client):
            row = match(await fetch(client, f"sites/{site_id}/deploys", page), deploy_id)
            require(row.get("site_id") == site_id)
            detail = await fetch(client, f"deploys/{deploy_id}")
            return intersect(row, detail, site_id, None, ("state", "branch", "commit_ref", "created_at"))

        return await run_tool("netlify_get_deploy_by_id", client_factory, action)

    @mcp.tool(annotations=READ, meta={"operationId": "listFormSubmission", "category": "forms", "tags": ["forms"]})
    async def netlify_get_submission(
        site_id: Key, form_id: Key, submission_id: Key, form_page: Number = 1, page: Number = 1,
    ) -> str:
        """Get a visible form submission number and date. Both listing pages use 100 entries."""
        async def action(client):
            form = match(await fetch(client, f"sites/{site_id}/forms", form_page), form_id)
            require(form.get("site_id") == site_id)
            row = match(await fetch(client, f"forms/{form_id}/submissions", page), submission_id)
            require(row.get("form_id", form_id) == form_id and row.get("site_id", site_id) == site_id)
            detail = match(await fetch(client, f"submissions/{submission_id}"), submission_id, single=True)
            return intersect(row, detail, site_id, form_id, ("number", "created_at"))

        return await run_tool("netlify_get_submission", client_factory, action)
