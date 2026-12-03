from collections.abc import Generator
from typing import Any
from urllib.parse import quote

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from zernio_client import clean, client_from_credentials


class ReplyToCommentTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        post_id = clean(tool_parameters.get("post_id"))
        account_id = clean(tool_parameters.get("account_id"))
        message = clean(tool_parameters.get("message"))
        if not post_id or not account_id or not message:
            raise ValueError("post_id, account_id and message are required.")
        body: dict[str, Any] = {"accountId": account_id, "message": message}
        comment_id = clean(tool_parameters.get("comment_id"))
        if comment_id:
            body["commentId"] = comment_id
        client = client_from_credentials(self.runtime.credentials)
        result = client.post(f"/v1/inbox/comments/{quote(post_id, safe='')}", body)
        yield self.create_json_message(result)
