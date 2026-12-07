from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from zernio_client import clean, client_from_credentials, to_limit

DATE_ONLY_LENGTH = len("2026-12-31")


def day_bound(value: Any, time_of_day: str) -> str | None:
    value = clean(value)
    if value and len(value) == DATE_ONLY_LENGTH:
        return f"{value}T{time_of_day}Z"
    return value


class ListPostsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        client = client_from_credentials(self.runtime.credentials)
        result = client.get(
            "/posts",
            status=clean(tool_parameters.get("status")),
            accountId=clean(tool_parameters.get("account_id")),
            fromDate=day_bound(tool_parameters.get("from_date"), "00:00:00.000"),
            toDate=day_bound(tool_parameters.get("to_date"), "23:59:59.999"),
            limit=to_limit(tool_parameters.get("limit"), 20, 100),
        )
        yield self.create_json_message(result)
