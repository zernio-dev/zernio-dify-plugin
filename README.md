# Zernio

**Author:** [Zernio](https://zernio.com)
**Version:** 0.2.0
**Type:** Tool plugin
**Source:** https://github.com/zernio-dev/zernio-dify-plugin
**Contact:** support@zernio.com

Zernio is a unified API for AI agents covering social posting on 15+ platforms, inbox (DMs and comments), WhatsApp, ads on 10+ ad platforms and a Conversions API.

This plugin lets Dify agents, chatflows and workflows publish and schedule posts, read and answer DMs and comments, and pull post analytics on Instagram, TikTok, X, LinkedIn, Facebook, YouTube, Threads, Bluesky, Pinterest, Reddit, Google Business, WhatsApp, Telegram and more, through one Zernio API key.

## Tools

| Tool | What it does |
|---|---|
| List Accounts | Lists connected accounts with the account IDs the other tools need |
| Create Post | Publishes now, schedules, adds to the queue or saves a draft, for one or more accounts, with optional media URLs |
| List Posts | Lists Zernio posts by status, account or date |
| Get Post Analytics | Impressions, reach, likes, comments, shares, views and engagement per post |
| List Inbox Conversations | DM conversations across Instagram, Facebook, X, WhatsApp, Telegram, Bluesky, Reddit and more |
| List Messages | Latest messages of one conversation |
| Send Message | Replies in a conversation, with an optional attachment |
| List Commented Posts | Recent posts with comment counts |
| List Comments | Comments on a post, or replies to a comment |
| Reply to Comment | Replies to a comment, or comments on a post |

## Setup

1. Create a Zernio account at [zernio.com](https://zernio.com) and connect your social accounts in the dashboard.
2. Create an API key at [zernio.com/dashboard/api-keys](https://zernio.com/dashboard/api-keys).
3. In Dify, install the Zernio plugin from the Marketplace, open **Tools > Zernio > Authorize**, and paste the API key.

The plugin only needs outbound HTTPS access to the Zernio API v2 at `https://api.zernio.com/v2`. It works on Dify Cloud and on self-hosted Dify (1.0.0 or later).

## Usage

- **Agent:** add the Zernio tools to an Agent app and ask, for example, "Schedule this announcement on LinkedIn and X for tomorrow 9:00 Europe/Madrid" or "Summarize my unread Instagram DMs and draft replies".
- **Workflow:** call **List Accounts** once to get account IDs, then **Create Post** with `account_ids`, `mode` (`draft`, `now`, `schedule` or `queue`) and `scheduled_for` for scheduled posts.
- **Inbox:** **List Inbox Conversations** returns each conversation's `id` and `accountId`; pass both to **List Messages** and **Send Message**. For comments, use **List Commented Posts**, then **List Comments** and **Reply to Comment** with the post `id` and `accountId`.

Send Message and Reply to Comment send real messages and public replies as your connected accounts. Create Post defaults to `draft`, so nothing is published unless the mode says so.

Media must be publicly reachable HTTPS URLs. Each Zernio plan has its own posting and API limits; see [zernio.com/pricing](https://zernio.com/pricing).

## Links

- API reference: https://docs.zernio.com
- Hosted MCP server (for MCP clients): https://mcp.zernio.com/v2/mcp
- Privacy policy: https://zernio.com/privacy-policy
- Support: support@zernio.com
