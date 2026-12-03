from collections.abc import Generator
from typing import Any
from urllib.parse import quote

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from zernio_client import clean, client_from_credentials, to_limit


class ListCommentsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        post_id = clean(tool_parameters.get("post_id"))
        account_id = clean(tool_parameters.get("account_id"))
        if not post_id or not account_id:
            raise ValueError("post_id and account_id are required.")
        client = client_from_credentials(self.runtime.credentials)
        result = client.get(
            f"/v1/inbox/comments/{quote(post_id, safe='')}",
            accountId=account_id,
            commentId=clean(tool_parameters.get("comment_id")),
            limit=to_limit(tool_parameters.get("limit"), 25, 100),
            view="summary",
        )
        yield self.create_json_message(result)
