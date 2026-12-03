# AgentOPSYN

AgentOPSYN is an Agentic Developer Experience Platform that helps developers understand, debug, and automate workflows across tools like GitHub, logs, Slack, Jira, and more.

Instead of manually digging through dashboards and logs, you can:

- Ask: “Why did this fail?”
- Get contextual answers across systems
- Automate repetitive developer workflows

![Dashboard](assets/Dashboard.jpeg)

---

## Project docs

| Read | For |
|---|---|
| [Progress](PROGRESS.md) | What is done; continue here |
| [Plan](PLAN.md) | Work order and progress |
| [Decisions](docs/DECISIONS.md) | Answers and open questions |
| [Architecture](docs/ARCHITECTURE.md) | Current and target design |
| [MCP](docs/MCP.md) | Tool gateway design |
| [Security](docs/SECURITY.md) | Safety rules |
| [Known issues](docs/KNOWN_ISSUES.md) | Bugs and gaps |
| [API](docs/API.md) | Web endpoints |
| [Development](docs/DEVELOPMENT.md) | Setup and commands |
| [AI agent rules](AGENTS.md) | Rules for coding agents |

## Today

- **Backend:** Django, Celery, Postgres with pgvector, Redis
- **Website:** Next.js and TypeScript
- **AI:** Groq
- **Tools:** MCP connectors on the website; old API-key integrations will be removed later

## Start

Follow [Development](docs/DEVELOPMENT.md). Then open:

- Website: http://localhost:3000
- Backend admin: http://localhost:8000/admin/

---

## Connect tools (MCP)

1. Log in as an admin and open **Connectors**.
2. Choose a tool under **Browse**, or add a custom address.
3. Press **Sign in**. Tools marked "Needs setup" first need app details from the provider.
4. Press **Load tools**, read each tool, and allow the safe ones.

---

## Old Integration Tokens Setup

These steps are for the old API-key integrations.

### GitHub Token

1. Go to https://github.com/settings/tokens  
2. Generate a new token  
3. Select scopes:
   - repo
   - workflow
   - read:org  

---

### Notion API Key

1. Go to https://www.notion.so/my-integrations  
2. Create integration  
3. Copy internal token  
4. Share pages with integration  

---

### Slack Webhook

The current form needs a webhook address, not a bot token.

1. Go to https://api.slack.com/apps
2. Create an app
3. Turn on **Incoming Webhooks**
4. Add a webhook to a channel and copy its address

---

### Jira API Token

1. Go to https://id.atlassian.com/manage-profile/security/api-tokens  
2. Create token  
3. Use email and token for authentication

---

## Notes

- Do not commit `.env`
- Check logs if issues occur:
  ```bash
  docker compose logs -f
  ```
- Restart containers if database issues occur

---

## Contribution

- Follow project structure
- Write clean, modular code
- Keep things scalable
