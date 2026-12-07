from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from zernio_client import ZernioAPIError, ZernioClient


class ZernioProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        """Check the API key against GET /auth/verify."""
        try:
            ZernioClient(credentials.get("api_key", ""), timeout=20).get("/auth/verify")
        except ZernioAPIError as exc:
            if exc.status_code in (401, 403):
                raise ToolProviderCredentialValidationError("Invalid Zernio API key.") from None
            raise ToolProviderCredentialValidationError(str(exc)) from None
