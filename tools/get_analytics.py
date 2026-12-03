from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from zernio_client import clean, client_from_credentials, to_limit


class GetAnalyticsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        client = client_from_credentials(self.runtime.credentials)
        result = client.get(
            "/v1/analytics",
            postId=clean(tool_parameters.get("post_id")),
            platform=clean(tool_parameters.get("platform")),
            accountId=clean(tool_parameters.get("account_id")),
            fromDate=clean(tool_parameters.get("from_date")),
            toDate=clean(tool_parameters.get("to_date")),
            sortBy=clean(tool_parameters.get("sort_by")),
            limit=to_limit(tool_parameters.get("limit"), 20, 100),
            view="summary",
        )
        yield self.create_json_message(result)
