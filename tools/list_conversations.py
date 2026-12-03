from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from zernio_client import clean, client_from_credentials, to_limit


class ListConversationsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        client = client_from_credentials(self.runtime.credentials)
        result = client.get(
            "/v1/inbox/conversations",
            platform=clean(tool_parameters.get("platform")),
            accountId=clean(tool_parameters.get("account_id")),
            unread="true" if tool_parameters.get("unread_only") else None,
            limit=to_limit(tool_parameters.get("limit"), 20, 100),
        )
        yield self.create_json_message(result)
