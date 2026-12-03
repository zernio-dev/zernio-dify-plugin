from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from zernio_client import clean, client_from_credentials, to_limit


class ListCommentedPostsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        client = client_from_credentials(self.runtime.credentials)
        min_comments = tool_parameters.get("min_comments")
        result = client.get(
            "/v1/inbox/comments",
            platform=clean(tool_parameters.get("platform")),
            accountId=clean(tool_parameters.get("account_id")),
            minComments=int(min_comments) if min_comments not in (None, "") else None,
            limit=to_limit(tool_parameters.get("limit"), 20, 100),
            view="summary",
        )
        yield self.create_json_message(result)
