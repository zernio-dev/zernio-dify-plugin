"""Small HTTP client for the Zernio REST API (https://docs.zernio.com)."""

from __future__ import annotations

import uuid
from typing import Any

import requests

BASE_URL = "https://api.zernio.com/v2"
USER_AGENT = "zernio-dify-plugin/0.2.0"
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


def error_message(response: requests.Response) -> str:
    try:
        error = response.json().get("error")
    except (ValueError, AttributeError):
        return response.reason
    if not isinstance(error, dict):
        return str(error or response.reason)
    message = error.get("message") or response.reason
    return f"{error['code']}: {message}" if error.get("code") else message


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
            raise ZernioAPIError(f"Zernio API error {response.status_code}: {error_message(response)}", response.status_code)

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

    def list_all(self, path: str, max_pages: int = 10, **params: Any) -> list[Any]:
        rows: list[Any] = []
        cursor = None
        for _ in range(max_pages):
            page = self.get(path, limit=100, cursor=cursor, **params)
            rows.extend(page.get("data", []))
            cursor = (page.get("pagination") or {}).get("nextCursor")
            if not cursor:
                break
        return rows


def client_from_credentials(credentials: dict[str, Any]) -> ZernioClient:
    return ZernioClient(credentials.get("api_key", ""))


def to_limit(value: Any, default: int, maximum: int) -> int:
    try:
        number = int(float(value))
    except (TypeError, ValueError):
        return default
    return max(1, min(number, maximum))


def only_profile_id(client: ZernioClient, several_profiles_message: str) -> str:
    profiles = client.get("/profiles", limit=2).get("data", [])
    if len(profiles) != 1:
        raise ValueError(several_profiles_message)
    return profiles[0]["id"]
