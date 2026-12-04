# Known issues

Checked on 2026-12-04. Line numbers may move.

- **Tested:** we ran code that showed the problem or its direct cause.
- **Code:** seen by reading; not run.

## Open

| ID | Problem | Where | Proof | Next |
|---|---|---|---|---|
| S15 | After logout, an already issued login token works for up to 15 minutes | `backend/settings.py` | Code | Accepted for now; short expiry limits it |
| B18 | "Join Workspace" works only for admins | `accounts/views.py` | Code | Ask owner (B-12); current behavior is intentional until answered |
| B21 | Groq's free plan makes longer questions wait; several people at once wait longer | `agent/llm.py` | Tested | Owner: paid plan or another model |
| B22 | The AI sees only the first 5,000 characters of a tool result | `agent/graph.py` | Code | Accepted; keeps prompts inside B21 |
| P1 | GitHub checks are written but have not run on GitHub | `.github/workflows/` | Written | Push with a token that has the `workflow` scope |
| P11 | Tools are reviewed one at a time; slow for servers with many tools | `gateway` | Code | Ask owner |
| P12 | No real Kubernetes, Jira, Slack workspace, or VS Code marketplace test | `ops_mcp/`, `docs/SLACK.md`, `vscode-extension/` | Not tested | Owner test before relying on it |
| P13 | The real bge-m3 benchmark has not run because the model is not available here; tests use a fake model | `knowledge/benchmarks.py` | Not tested | Run `benchmark_search` on a machine with the model |
| P14 | The production Compose file and deploy workflow have not run on a real server or GitHub | `docker-compose.prod.yml`, `.github/workflows/` | Not tested | First production deploy |

## Accepted limits

| ID | Limit | Why it is accepted |
|---|---|---|
| S13 | People see only their own chat history | Open decision; answers can contain one person's private tool data (B-1) |
| Q12 | Grafana is not in the catalogue | D14; a new owner decision would change it |
| F2 | Paging needs a configured webhook | Owner has not chosen a paging product (B-5) |
| S19 | Old `Integration` rows and their encrypted API-key tokens are kept for data history (D18), but no route or scheduled task reads them | D12 removed the paths; revoke those provider tokens and delete the rows when the owner no longer needs the history |

## Fixed on 2026-12-04

S5, S7, S16, S17, S18, B1, B2, B8, B9, B10, B14, B16, B17, B23, P5, P10.
Git history and the Stage 3–6 tests have the details.

- **S5:** the old unsigned API-key webhook address is gone; only signed
  `webhooks/in/<id>/` remains.
- **S7:** approval uses a row lock and a one-use status transition.
- **S16:** each audit entry is also written to a keyed file outside the
  database; `verify_audit` checks both.
- **S17:** Compose refuses to start without `DB_PASSWORD`; no sample password
  is in the repository.
- **S18:** inputs copied from tool results must be plain identifiers; free text
  and instructions are refused before an action is saved.
- **B1/B2:** the executor uses the MCP gateway for every action; no flush or
  direct crash paths remain.
- **B8/B9/B14/B16:** hybrid search, permanent versions, the serializer field,
  and repeat-safe manual ingest are fixed and tested.
- **B10/P10:** the runbook detail page and the signed-webhook/Slack admin page
  exist.
- **B23:** the dashboard stacks on a phone instead of clipping the menu.
- **P5:** the production website image uses Next.js standalone as a non-root
  user.

## Fixed earlier

S1, S2, S3, S4, S6, S8, S10, S11, S12, S14, B3, B4, B5, B6, B7, B11, B12, B13,
B15, B19, B20, P2, P3, P4, P6, P7, P8, P9. Git history has the old
descriptions.
