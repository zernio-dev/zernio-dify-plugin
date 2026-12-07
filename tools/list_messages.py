from collections.abc import Generator
from typing import Any
from urllib.parse import quote

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from zernio_client import clean, client_from_credentials, to_limit


class ListMessagesTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        conversation_id = clean(tool_parameters.get("conversation_id"))
        if not conversation_id:
            raise ValueError("conversation_id is required.")
        client = client_from_credentials(self.runtime.credentials)
        result = client.get(
            f"/conversations/{quote(conversation_id, safe='')}/messages",
            limit=to_limit(tool_parameters.get("limit"), 20, 100),
            sort="sent-desc",
        )
        yield self.create_json_message(result)
