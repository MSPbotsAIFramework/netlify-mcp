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
"""Connection check and team/account discovery."""

from typing import Annotated

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from ..api_client import NetlifyClient, NetlifyError
from ._common import READ_ONLY, ClientFactory, run_tool


Identifier = Annotated[str, Field(pattern=r"^[a-zA-Z0-9_-]{1,128}$")]
DETAIL = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True)


def metadata(category: str) -> dict:
    return {"category": category, "tags": ["netlify", category], "requiresExplicitGrant": False}


def register(mcp: FastMCP, client_factory: ClientFactory) -> None:
    @mcp.tool(annotations=READ_ONLY)
    async def netlify_test_connection() -> str:
        """Check the Netlify token is valid and list the team(s) it can act on."""

        async def action(client: NetlifyClient) -> dict:
            accounts = await client.get("accounts")
            teams = [
                {"id": a.get("id"), "name": a.get("name"), "slug": a.get("slug")}
                for a in (accounts if isinstance(accounts, list) else [])
            ]
            return {"ok": True, "teams": teams}

        return await run_tool("netlify_test_connection", client_factory, action)

    @mcp.tool(annotations=READ_ONLY)
    async def netlify_list_accounts() -> str:
        """List the teams (accounts) this Netlify token can act on, with their ids and slugs."""

        async def action(client: NetlifyClient) -> dict:
            accounts = await client.get("accounts")
            items = accounts if isinstance(accounts, list) else []
            return {
                "accounts": [
                    {
                        "id": a.get("id"),
                        "name": a.get("name"),
                        "slug": a.get("slug"),
                        "type": a.get("type"),
                        "created_at": a.get("created_at"),
                    }
                    for a in items
                ]
            }

        return await run_tool("netlify_list_accounts", client_factory, action)

    async def lookup(name: str, path: str, identifier: str, fields: str) -> str:
        async def action(client: NetlifyClient) -> dict:
            try:
                row = await client.get(f"{path}/{identifier}")
            except NetlifyError as exc:
                raise NetlifyError(exc.status_code, "Detail lookup failed") from None
            if not isinstance(row, dict):
                raise NetlifyError(502, "Unexpected detail response")
            return {
                key: row[key] for key in ["id", "created_at", *fields.split()]
                if isinstance(row.get(key), str)
            }

        return await run_tool(f"netlify_get_{name}", client_factory, action)

    @mcp.tool(annotations=DETAIL, meta=metadata("accounts"))
    async def netlify_get_account(account_id: Identifier) -> str:
        """Read a team summary by account ID."""
        return await lookup("account", "accounts", account_id, "name slug type")

    @mcp.tool(annotations=DETAIL, meta=metadata("deploys"))
    async def netlify_get_deploy_by_id(deploy_id: Identifier) -> str:
        """Read deployment status using a deploy ID."""
        return await lookup("deploy_by_id", "deploys", deploy_id, "state branch commit_ref")

    @mcp.tool(annotations=DETAIL, meta=metadata("submissions"))
    async def netlify_get_submission(submission_id: Identifier) -> str:
        """Read submission identifiers and timestamp without form contents."""
        return await lookup("submission", "submissions", submission_id, "form_id")
