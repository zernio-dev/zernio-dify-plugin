from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from zernio_client import ZernioClient, clean, client_from_credentials, to_limit

SORTS = {
    "date": "published-desc",
    "engagement": "engagement-desc",
    "impressions": "impressions-desc",
    "reach": "reach-desc",
    "likes": "likes-desc",
    "comments": "comments-desc",
    "shares": "shares-desc",
    "views": "views-desc",
}


def only_profile_id(client: ZernioClient) -> str:
    profiles = client.get("/profiles", limit=2).get("data", [])
    if len(profiles) != 1:
        raise ValueError("Pass post_id, account_id or profile_id: this API key reaches several profiles.")
    return profiles[0]["id"]


def metrics_scope(client: ZernioClient, tool_parameters: dict[str, Any]) -> dict[str, Any]:
    post_id = clean(tool_parameters.get("post_id"))
    if post_id:
        return {"postId": post_id}
    account_id = clean(tool_parameters.get("account_id"))
    if account_id:
        return {"accountId": account_id}
    profile_id = clean(tool_parameters.get("profile_id")) or only_profile_id(client)
    return {"profileId": profile_id, "platform": clean(tool_parameters.get("platform"))}


class GetAnalyticsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        client = client_from_credentials(self.runtime.credentials)
        sort_by = clean(tool_parameters.get("sort_by"))
        result = client.get(
            "/metrics/posts",
            **metrics_scope(client, tool_parameters),
            fromDate=clean(tool_parameters.get("from_date")),
            toDate=clean(tool_parameters.get("to_date")),
            sort=SORTS.get(sort_by) if sort_by else None,
            limit=to_limit(tool_parameters.get("limit"), 20, 100),
        )
        yield self.create_json_message(result)
