# RunWISE

RunWISE is an Agentic Developer Experience Platform that helps developers understand, debug, and automate workflows across tools like GitHub, logs, Slack, Jira, and more.

Instead of manually digging through dashboards and logs, you can:

- Ask: “Why did this fail?”
- Get contextual answers across systems
- Automate repetitive developer workflows

## Status

All six stages are built and tested locally. Owner review and real accounts are
still needed before production use. See [Progress](PROGRESS.md) and
[Plan](PLAN.md).

![Dashboard](assets/Dashboard.jpeg)

---

## Project docs

| Read | For |
|---|---|
| [Progress](PROGRESS.md) | What is done; continue here |
| [Plan](PLAN.md) | Work order and progress |
| [Decisions](docs/DECISIONS.md) | Answers and open questions |
| [Architecture](docs/ARCHITECTURE.md) | Current and target design |
| [Architecture diagram](assets/architecture.png) | Target design |
| [MCP](docs/MCP.md) | Tool gateway design |
| [Security](docs/SECURITY.md) | Safety rules |
| [Known issues](docs/KNOWN_ISSUES.md) | Bugs and gaps |
| [API](docs/API.md) | Web endpoints |
| [Development](docs/DEVELOPMENT.md) | Setup and commands |
| [Operations](docs/OPERATIONS.md) | Production deploy, backup, restore, and checks |
| [Slack](docs/SLACK.md) | Slack app setup |
| [AI agent rules](AGENTS.md) | Rules for coding agents |

## Today

- **Backend:** Django, Celery, Postgres with pgvector, Redis
- **Website:** Next.js and TypeScript
- **AI:** Groq through LiteLLM
- **Tools:** MCP connectors with per-person sign-in; every call goes through policy and audit
- **More ways to ask:** Slack and a VS Code extension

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

## Slack and VS Code

- **Slack:** admins create a signed Slack webhook address under **Settings →
  Alerts and Slack**, then link each Slack member to a person. People ask
  with `/opsyn why is checkout slow?`. Setup: [docs/SLACK.md](docs/SLACK.md).
- **VS Code:** create a personal API key under **Settings → API keys** and install the
  extension from `vscode-extension/`. It uses the same company and role checks
  as the website.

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
