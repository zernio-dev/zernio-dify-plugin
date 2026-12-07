import re
from collections.abc import Generator
from typing import Any
from urllib.parse import quote

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from zernio_client import clean, client_from_credentials


LISTING_COMMENT_ID = re.compile(r"^[0-9a-f]{24}:[^:]+:[^:]+$")


def listing_comment_id(account_id: str, post_id: str, comment_id: str) -> str:
    if LISTING_COMMENT_ID.match(comment_id):
        return comment_id
    return ":".join(quote(part, safe="") for part in (account_id, post_id, comment_id))


class ReplyToCommentTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        post_id = clean(tool_parameters.get("post_id"))
        account_id = clean(tool_parameters.get("account_id"))
        message = clean(tool_parameters.get("message"))
        if not post_id or not account_id or not message:
            raise ValueError("post_id, account_id and message are required.")
        client = client_from_credentials(self.runtime.credentials)
        comment_id = clean(tool_parameters.get("comment_id"))
        if comment_id:
            comment_path = quote(listing_comment_id(account_id, post_id, comment_id), safe="")
            result = client.post(f"/comments/{comment_path}/replies", {"text": message})
        else:
            result = client.post("/comments", {"accountId": account_id, "postId": post_id, "text": message})
        yield self.create_json_message(result)
