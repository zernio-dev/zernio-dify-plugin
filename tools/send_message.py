from collections.abc import Generator
from typing import Any
from urllib.parse import quote

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from zernio_client import clean, client_from_credentials

EXTENSION_TYPES = {
    "image": (".jpg", ".jpeg", ".png", ".gif", ".webp"),
    "video": (".mp4", ".mov", ".webm"),
    "audio": (".mp3", ".ogg", ".m4a", ".wav", ".aac"),
}


def attachment_type(url: str) -> str:
    path = url.split("?", 1)[0].lower()
    for kind, extensions in EXTENSION_TYPES.items():
        if path.endswith(extensions):
            return kind
    return "file"


class SendMessageTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        conversation_id = clean(tool_parameters.get("conversation_id"))
        account_id = clean(tool_parameters.get("account_id"))
        message = clean(tool_parameters.get("message"))
        attachment_url = clean(tool_parameters.get("attachment_url"))
        if not conversation_id or not account_id:
            raise ValueError("conversation_id and account_id are required.")
        if not message and not attachment_url:
            raise ValueError("Add a message, an attachment_url, or both.")

        body: dict[str, Any] = {"accountId": account_id}
        if message:
            body["message"] = message
        if attachment_url:
            body["attachmentUrl"] = attachment_url
            body["attachmentType"] = attachment_type(attachment_url)

        client = client_from_credentials(self.runtime.credentials)
        result = client.post(f"/v1/inbox/conversations/{quote(conversation_id, safe='')}/messages", body)
        yield self.create_json_message(result)
