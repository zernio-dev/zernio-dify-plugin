"""Small HTTP client for the Zernio REST API (https://docs.zernio.com)."""

from __future__ import annotations

import uuid
from typing import Any

import requests

BASE_URL = "https://zernio.com/api"
USER_AGENT = "zernio-dify-plugin/0.1.0"
DEFAULT_TIMEOUT = 60


class ZernioAPIError(Exception):
    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


def clean(value: Any) -> Any:
    """Turn empty strings into None so they are left out of requests."""
    if isinstance(value, str):
        value = value.strip()
        return value or None
    return value


def split_list(value: Any) -> list[str]:
    """Split a comma or newline separated string into a list of non-empty items."""
    if not value:
        return []
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    return [item.strip() for item in str(value).replace("\n", ",").split(",") if item.strip()]


def drop_none(params: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in params.items() if v is not None and v != ""}


class ZernioClient:
    def __init__(self, api_key: str, timeout: int = DEFAULT_TIMEOUT):
        api_key = (api_key or "").strip()
        if not api_key:
            raise ZernioAPIError("A Zernio API key is required.", 401)
        self._session = requests.Session()
        self._session.headers.update(
            {
                "Authorization": f"Bearer {api_key}",
                "Accept": "application/json",
                "User-Agent": USER_AGENT,
            }
        )
        self._timeout = timeout

    def request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
        idempotent: bool = False,
    ) -> Any:
        headers = {}
        if idempotent:
            headers["Idempotency-Key"] = str(uuid.uuid4())
        try:
            response = self._session.request(
                method,
                f"{BASE_URL}{path}",
                params=drop_none(params or {}),
                json=json,
                headers=headers,
                timeout=self._timeout,
            )
        except requests.RequestException as exc:
            raise ZernioAPIError(f"Could not reach the Zernio API: {exc.__class__.__name__}") from None

        if response.status_code >= 400:
            message = response.reason
            try:
                body = response.json()
                message = body.get("error") or body.get("message") or message
                if isinstance(message, dict):
                    message = message.get("message") or str(message)
            except ValueError:
                pass
            raise ZernioAPIError(f"Zernio API error {response.status_code}: {message}", response.status_code)

        if not response.content:
            return {}
        try:
            return response.json()
        except ValueError:
            return {"raw": response.text}

    def get(self, path: str, **params: Any) -> Any:
        return self.request("GET", path, params=params)

    def post(self, path: str, body: dict[str, Any], **params: Any) -> Any:
        return self.request("POST", path, params=params, json=body, idempotent=True)


def client_from_credentials(credentials: dict[str, Any]) -> ZernioClient:
    return ZernioClient(credentials.get("api_key", ""))


def to_limit(value: Any, default: int, maximum: int) -> int:
    try:
        number = int(float(value))
    except (TypeError, ValueError):
        return default
    return max(1, min(number, maximum))
