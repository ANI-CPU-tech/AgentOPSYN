# RunWISE for VS Code

Ask RunWISE about an incident without leaving the editor. The extension uses
a **personal API key**, so the server applies exactly the same company and role
checks as the website. A viewer cannot approve an action from VS Code, and an
engineer still needs their own MCP sign-in.

## Use it

1. On the RunWISE website, open **Settings → API keys** and create a personal key. Any active person may
   create one; it keeps that person's own role.
2. In VS Code, run **RunWISE: Set API key**.
3. Set `agentopsyn.apiUrl` if the server is not at `http://localhost:8000/api`.
4. Run **RunWISE: Ask a question**.

The answer opens beside the editor with links to its sources. If the question
proposes a change, approve or reject it on the website so the decision and audit
trail stay in one place.

## Develop

```bash
cd vscode-extension
npm run lint
```

The extension has no build step. Package it with `vsce package` when publishing.
The key is stored in VS Code's secret storage, never in `settings.json`.
