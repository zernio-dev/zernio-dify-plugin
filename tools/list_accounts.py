from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from zernio_client import clean, client_from_credentials, split_list

ACCOUNT_FIELDS = (
    "id",
    "platform",
    "username",
    "displayName",
    "profileId",
    "profileUrl",
    "status",
)


def summarize_account(account: dict[str, Any]) -> dict[str, Any]:
    return {key: account.get(key) for key in ACCOUNT_FIELDS if account.get(key) is not None}


class ListAccountsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        client = client_from_credentials(self.runtime.credentials)
        params: dict[str, Any] = {
            "profileId": clean(tool_parameters.get("profile_id")),
            "status": clean(tool_parameters.get("status")),
        }
        platforms = split_list(tool_parameters.get("platform")) or [None]
        accounts = []
        for platform in platforms:
            accounts.extend(client.list_all("/accounts", platform=platform, **params))
        summaries = [summarize_account(a) for a in accounts]
        yield self.create_json_message({"accounts": summaries, "count": len(summaries)})
