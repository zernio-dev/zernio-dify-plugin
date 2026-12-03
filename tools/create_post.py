from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from zernio_client import ZernioAPIError, clean, client_from_credentials, split_list


class CreatePostTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        client = client_from_credentials(self.runtime.credentials)
        mode = clean(tool_parameters.get("mode")) or "draft"
        content = clean(tool_parameters.get("content"))
        account_ids = split_list(tool_parameters.get("account_ids"))
        media_urls = split_list(tool_parameters.get("media_urls"))
        scheduled_for = clean(tool_parameters.get("scheduled_for"))
        profile_id = clean(tool_parameters.get("profile_id"))

        if not content and not media_urls:
            raise ValueError("Add content, media_urls, or both.")
        if mode != "draft" and not account_ids:
            raise ValueError("account_ids is required unless mode is draft. Use List Accounts to find them.")
        if mode == "schedule" and not scheduled_for:
            raise ValueError("scheduled_for is required when mode is schedule.")

        platforms = []
        first_profile = None
        if account_ids:
            accounts = {a.get("_id"): a for a in client.get("/v1/accounts").get("accounts", [])}
            for account_id in account_ids:
                account = accounts.get(account_id)
                if not account:
                    raise ZernioAPIError(f"Account {account_id} was not found. Use List Accounts to get valid IDs.", 404)
                platforms.append({"platform": account.get("platform"), "accountId": account_id})
                if first_profile is None:
                    profile = account.get("profileId")
                    first_profile = profile.get("_id") if isinstance(profile, dict) else profile

        body: dict[str, Any] = {
            "content": content,
            "title": clean(tool_parameters.get("title")),
            "timezone": clean(tool_parameters.get("timezone")),
        }
        if platforms:
            body["platforms"] = platforms
        if media_urls:
            body["mediaItems"] = [{"url": url} for url in media_urls]

        if mode == "now":
            body["publishNow"] = True
        elif mode == "schedule":
            body["scheduledFor"] = scheduled_for
        elif mode == "queue":
            body["queuedFromProfile"] = profile_id or first_profile
        else:
            body["isDraft"] = True
            if profile_id and not platforms:
                body["profileId"] = profile_id

        body = {k: v for k, v in body.items() if v is not None}
        result = client.post("/v1/posts", body)
        yield self.create_json_message(result)
