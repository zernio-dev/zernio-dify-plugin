from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from zernio_client import clean, client_from_credentials, split_list

ACCOUNT_FIELDS = (
    "_id",
    "platform",
    "username",
    "displayName",
    "profileId",
    "profileUrl",
    "isActive",
    "needsReconnection",
    "followersCount",
)


def summarize_account(account: dict[str, Any]) -> dict[str, Any]:
    summary = {key: account.get(key) for key in ACCOUNT_FIELDS if account.get(key) is not None}
    profile = account.get("profileId")
    if isinstance(profile, dict):
        summary["profileId"] = profile.get("_id")
        summary["profileName"] = profile.get("name")
    return summary


class ListAccountsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        client = client_from_credentials(self.runtime.credentials)
        platforms = split_list(tool_parameters.get("platform"))
        params: dict[str, Any] = {
            "profileId": clean(tool_parameters.get("profile_id")),
            "status": clean(tool_parameters.get("status")),
        }
        if len(platforms) == 1:
            params["platform"] = platforms[0]
        elif platforms:
            params["platforms"] = ",".join(platforms)
        result = client.get("/v1/accounts", **params)
        accounts = [summarize_account(a) for a in result.get("accounts", [])]
        yield self.create_json_message({"accounts": accounts, "count": len(accounts)})
