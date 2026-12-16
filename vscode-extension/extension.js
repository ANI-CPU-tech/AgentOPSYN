const vscode = require('vscode');

const KEY = 'agentopsyn.apiKey';

function baseUrl() {
  return vscode.workspace
    .getConfiguration('agentopsyn')
    .get('apiUrl', 'http://localhost:8000/api')
    .replace(/\/+$/, '');
}

async function apiKey(context, askIfMissing) {
  let key = await context.secrets.get(KEY);
  if (!key && askIfMissing) {
    key = await vscode.window.showInputBox({
      title: 'RunWISE API key',
      prompt: 'Create a personal key on the RunWISE website. It keeps your own role.',
      password: true,
      ignoreFocusOut: true,
    });
    if (key) await context.secrets.store(KEY, key);
  }
  return key;
}

async function request(path, options, key) {
  const reply = await fetch(`${baseUrl()}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      'X-API-Key': key,
      ...(options.headers || {}),
    },
  });
  const data = await reply.json().catch(() => ({}));
  if (!reply.ok) {
    throw new Error(data.detail || `RunWISE returned HTTP ${reply.status}.`);
  }
  return data;
}

function showAnswer(query) {
  const panel = vscode.window.createWebviewPanel(
    'agentopsynAnswer',
    'RunWISE answer',
    vscode.ViewColumn.Beside,
    { enableScripts: false },
  );
  const sources = (query.sources || [])
    .map((source) => {
      const link = source.url
        ? `<a href="${escapeHtml(source.url)}">${escapeHtml(source.label || 'Source')}</a>`
        : escapeHtml(source.label || 'Source');
      return `<li>${link}</li>`;
    })
    .join('');
  panel.webview.html = `<!doctype html>
<html><head><meta charset="utf-8"><style>
body { font-family: var(--vscode-font-family); padding: 1rem; line-height: 1.5; }
pre { white-space: pre-wrap; word-break: break-word; font-family: inherit; }
.notice { border-left: 3px solid var(--vscode-editorWarning-foreground); padding-left: .75rem; }
</style></head><body>
<h2>${escapeHtml(query.query_text || 'Question')}</h2>
${query.run?.status === 'failed' ? `<p class="notice">${escapeHtml(query.run.error || 'The question failed.')}</p>` : ''}
<pre>${escapeHtml(query.response_text || 'Still working...')}</pre>
${sources ? `<h3>Sources</h3><ul>${sources}</ul>` : ''}
</body></html>`;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

async function waitForAnswer(key, id) {
  // A question may run for 4 minutes (AI_RUN_MAX_SECONDS) after waiting in the queue.
  for (let attempt = 0; attempt < 240; attempt += 1) {
    const query = await request(`/query/${id}/`, { method: 'GET' }, key);
    const status = query.run?.status;
    if (status === 'done' || status === 'failed' || status === 'waiting_approval') {
      return query;
    }
    await new Promise((resolve) => setTimeout(resolve, 1500));
  }
  throw new Error('This is taking longer than usual. Open the website to see the answer.');
}

async function ask(context) {
  const key = await apiKey(context, true);
  if (!key) return;
  const text = await vscode.window.showInputBox({
    title: 'Ask RunWISE',
    prompt: 'What broke, and what do you want to know?',
    ignoreFocusOut: true,
  });
  if (!text) return;
  await vscode.window.withProgress(
    { location: vscode.ProgressLocation.Notification, title: 'RunWISE is investigating...' },
    async () => {
      try {
        const started = await request(
          '/query/',
          { method: 'POST', body: JSON.stringify({ query: text, source: 'vscode' }) },
          key,
        );
        const answer = await waitForAnswer(key, started.id);
        showAnswer(answer);
      } catch (error) {
        vscode.window.showErrorMessage(error.message || 'RunWISE could not answer.');
      }
    },
  );
}

function activate(context) {
  context.subscriptions.push(
    vscode.commands.registerCommand('agentopsyn.ask', () => ask(context)),
    vscode.commands.registerCommand('agentopsyn.setApiKey', async () => {
      const key = await vscode.window.showInputBox({
        title: 'RunWISE API key',
        password: true,
        ignoreFocusOut: true,
      });
      if (key) {
        await context.secrets.store(KEY, key);
        vscode.window.showInformationMessage('RunWISE key saved in VS Code secrets.');
      }
    }),
  );
}

function deactivate() {}

module.exports = { activate, deactivate };
