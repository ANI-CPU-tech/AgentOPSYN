# Slack app

People can ask AgentOPSYN with `/opsyn <question>` or by mentioning the bot in a
channel. Slack requests are checked with the app's signing secret, and each
Slack member is linked to one AgentOPSYN person. The person's own role and tool
sign-ins are used, so a viewer cannot approve a change just because they asked
in Slack.

## 1. Create the app

Use a Slack app manifest (replace the two addresses):

```json
{
  "display_information": {
    "name": "AgentOPSYN",
    "description": "Ask why something broke without leaving Slack."
  },
  "features": {
    "bot_user": {
      "display_name": "AgentOPSYN",
      "always_online": true
    },
    "slash_commands": [
      {
        "command": "/opsyn",
        "url": "https://api.example.com/api/webhooks/in/ENDPOINT_ID/",
        "description": "Ask AgentOPSYN about an incident",
        "usage_hint": "why is checkout slow?",
        "should_escape": false
      }
    ]
  },
  "oauth_config": {
    "scopes": {
      "bot": ["app_mentions:read", "chat:write", "commands"]
    }
  },
  "settings": {
    "event_subscriptions": {
      "request_url": "https://api.example.com/api/webhooks/in/ENDPOINT_ID/",
      "bot_events": ["app_mention"]
    },
    "interactivity": {
      "is_enabled": false
    }
  }
}
```

`ENDPOINT_ID` is the id from the AgentOPSYN webhook endpoint, not the Slack app
id. Create it first: **Alert addresses and Slack** → source **Slack** → paste
the app's **Signing Secret**. The page shows the exact URL to use.

Set `SLACK_BOT_TOKEN` (the `xoxb-...` bot token) in `backend/.env` so replies
can be posted in a channel. Slash commands use Slack's `response_url` and do
not need the bot token.

## 2. Link people

1. Open **Alert addresses and Slack** as an admin.
2. Find the member's Slack ID (profile → more → copy member ID, starts with `U`).
3. Enter that ID and the person's AgentOPSYN email; click **Link**.

Only linked, active people can ask. Unlinked people get a private message that
tells them to ask an admin. Removing a link takes effect on the next request.

## 3. What Slack sends

| Request | What happens |
|---|---|
| `/opsyn why is checkout slow?` | Starts a question for the linked person; the answer is posted through `response_url` |
| `@AgentOPSYN why is checkout slow?` | Starts the same question and posts the answer in the thread |
| Retry header `X-Slack-Retry-Num` | Ignored; the first request already started the work |
| `url_verification` | Answered only after the signature check passes |

The answer includes links to sources. If the question proposes a change, Slack
says it is waiting for approval and links to the website. Approve, edit, or
reject there so the exact inputs, risk recheck, audit record, and undo stay in
one place.

## Security notes

- The signing secret is stored encrypted (`FERNET_KEY`) per webhook address.
- Signature timestamps older than five minutes are refused (replay protection).
- Unknown commands, unlinked people, and unsigned requests start no work.
- Slack text is untrusted; the same hostile-text guard applies as on the web.
- The bot token is never returned by the API or written to logs.

## Not tested

No real Slack workspace or bot token was available. Signature, retry, linking,
and reply paths are covered by tests with fake Slack requests; the live Slack
app still needs an owner test.
