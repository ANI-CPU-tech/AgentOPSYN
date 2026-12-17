import { expect, test, type Page } from '@playwright/test';
import { API, apiLogin, ask, compose, latestRun, PASSWORD, signIn, STANDINS, toolCalls, type Api } from './helpers';

// Phase 7: the 12 scenarios, in order, against the real stack.
test.describe.configure({ mode: 'serial' });

const id = Date.now().toString(36);
const ADMIN = `admin-${id}@e2e.test`;
const ENGINEER = `eng-${id}@e2e.test`;
const VIEWER = `viewer-${id}@e2e.test`;
let admin: Api;
let engineer: Api;
let page: Page;
let serverId = '';

async function invite(role: 'engineer' | 'viewer') {
  return (await admin.post('/auth/invites/', { role })).code as string;
}

async function join(p: Page, email: string, code: string) {
  await p.goto('/register');
  await p.getByRole('tab', { name: 'Join with an invite code' }).click();
  await p.getByRole('textbox', { name: 'Invite code' }).fill(code);
  await p.getByLabel('Email').fill(email);
  await p.getByLabel('Password', { exact: true }).fill(PASSWORD);
  await p.getByRole('button', { name: 'Join workspace' }).click();
  await p.waitForURL('**/dashboard');
}

async function decide(p: Page, entry: ReturnType<Page['locator']>) {
  await entry.getByRole('button', { name: 'Approve and run' }).click();
}

const scaleCalls = (service: string) => toolCalls().filter((c) => c.tool === 'scale_deployment' && c.arguments.service === service);

test.beforeAll(async ({ browser }) => {
  // A clean call log, and fresh sign-up limits (20 per hour) so the suite can run again.
  compose('restart standins');
  // Only the e2e project's cache (its own Redis); never the development one.
  compose(`exec -T web python manage.py shell -c "from django.core.cache import cache; cache.clear()"`);
  await expect.poll(() => { try { return toolCalls().length; } catch { return -1; } }, { timeout: 30_000 }).toBe(0);
  page = await browser.newPage();
});

test('1. register, invite an engineer, sign in', async ({ browser }) => {
  await page.goto('/register');
  await page.getByLabel('Company or team name').fill(`E2E ${id}`);
  await page.getByLabel('Email').fill(ADMIN);
  await page.getByLabel('Password', { exact: true }).fill(PASSWORD);
  await page.getByRole('button', { name: 'Create workspace' }).click();
  await page.waitForURL('**/dashboard');
  admin = await apiLogin(ADMIN);

  // The invite is made on the website, as an admin would.
  await page.goto('/settings/team');
  await page.getByLabel('Role').selectOption('engineer');
  await page.getByRole('button', { name: 'Create code' }).click();
  const code = (await page.getByLabel('Invite code').textContent())!.trim();
  const other = await browser.newPage();
  await join(other, ENGINEER, code);
  await other.close();

  await page.context().clearCookies();
  await signIn(page, ENGINEER);
  engineer = await apiLogin(ENGINEER);
  expect((await engineer.get('/auth/me/')).role).toBe('engineer');
});

test('2. add a connector and load its tools', async ({ browser }) => {
  const adminPage = await browser.newPage();
  await signIn(adminPage, ADMIN);
  await adminPage.goto('/connectors');
  await adminPage.getByRole('tab', { name: 'Browse' }).click();
  const form = adminPage.locator('form', { has: adminPage.getByLabel('Address') });
  await form.getByLabel('Name').fill('Standin');
  await form.getByLabel('Address').fill(STANDINS);
  await form.getByRole('button', { name: 'Add' }).click();
  await adminPage.getByRole('tab', { name: /Yours|Added|Mine|Connected/ }).first().click().catch(() => {});
  await adminPage.getByRole('button', { name: 'Load tools' }).first().click();
  await expect(adminPage.getByText(/get_deployment_status/).first()).toBeVisible();
  await adminPage.close();

  serverId = (await admin.get<any[]>('/mcp/servers/')).find((s) => s.name === 'Standin').id;
  const tools = await admin.get<any[]>(`/mcp/servers/${serverId}/tools/`);
  expect(tools.map((t) => t.name).sort()).toEqual(['create_ticket', 'get_deployment_status', 'get_me', 'scale_deployment']);
  const pick = (names: string[]) => tools.filter((t) => names.includes(t.name)).map((t) => ({ id: t.id, fingerprint: t.fingerprint }));
  // get_me stays unallowed, so the person must allow it in the chat (scenario 3).
  await admin.post(`/mcp/servers/${serverId}/tools/review/`, { tools: pick(['get_deployment_status']), allowed: true, risk_tier: 0 });
  await admin.post(`/mcp/servers/${serverId}/tools/review/`, { tools: pick(['scale_deployment', 'create_ticket']), allowed: true, risk_tier: 1 });
});

test('3. ask who I am, allow the tool, get a sourced answer', async () => {
  const entry = await ask(page, 'What GitHub account am I logged in as?');
  await entry.getByRole('button', { name: 'Allow once' }).click();
  await expect(entry).toContainText('e2e-octocat', { timeout: 60_000 });
  await entry.getByRole('link', { name: 'Source S1' }).first().click();
  await expect(entry.locator('details[open]')).toContainText('get_me');
});

test('4. add a document, wait until searchable, ask again, find runbooks', async () => {
  await page.goto('/settings/documents');
  await page.getByLabel('Name').fill('Database failover runbook');
  await page.getByLabel('Text').fill('When the primary database fails, promote the replica named db-replica-2.');
  await page.getByRole('button', { name: 'Save document' }).click();
  await expect(page.getByText('Searchable')).toBeVisible({ timeout: 90_000 });

  let entry = await ask(page, 'What does the database failover runbook say about the replica?');
  await expect(entry).toContainText('db-replica-2', { timeout: 60_000 });

  const draft = await admin.post('/runbooks/', { title: 'Database connection storms', content: 'Lower the pool size, then restart the API.' });
  await admin.post(`/runbooks/${draft.id}/publish/`);
  entry = await ask(page, 'Show me runbooks for database issues');
  await expect(entry).toContainText('Database connection storms', { timeout: 60_000 });
});

test('5. ask a follow-up in the same chat', async () => {
  await ask(page, 'What GitHub account am I logged in as?');
  const list = page.getByRole('list', { name: 'Conversation' });
  await expect(list.locator(':scope > li').last()).toContainText(/Allow once|e2e-octocat/, { timeout: 60_000 });
  const follow = await ask(page, 'And which name does that account use?', false);
  await expect(follow).toBeVisible();
  await expect(list.locator(':scope > li')).toHaveCount(2);
});

test('6. suggest a change, edit, approve, it runs once, check, undo', async () => {
  const entry = await ask(page, 'Scale checkout to 3 replicas');
  await entry.getByRole('button', { name: 'Edit inputs' }).click({ timeout: 60_000 });
  const inputs = entry.locator('textarea');
  await inputs.fill(JSON.stringify({ service: 'checkout', replicas: 4 }));
  await entry.getByRole('button', { name: 'Save inputs' }).click();
  await decide(page, entry);
  await expect(entry.getByRole('button', { name: 'Undo this change' })).toBeVisible({ timeout: 60_000 });
  expect(scaleCalls('checkout').map((c) => c.arguments.replicas)).toEqual([4]);
  const action = (await latestRun(engineer)).actions[0];
  expect(action.verification.status).toBe('passed');
  await entry.getByRole('button', { name: 'Undo this change' }).click();
  await expect.poll(() => scaleCalls('checkout').map((c) => c.arguments.replicas), { timeout: 60_000 }).toEqual([4, 2]);
});

test('7. a failed check still offers Undo', async () => {
  const entry = await ask(page, 'Scale broken-api to 3 replicas');
  await decide(page, entry);
  await expect(entry).toContainText('The change ran, but the check failed.', { timeout: 60_000 });
  await expect(entry.getByRole('button', { name: 'Undo this change' })).toBeVisible();
});

test('8. a timed-out change is sent only once', async () => {
  const entry = await ask(page, 'Open a ticket: slow disk on db-1');
  await decide(page, entry);
  // The tool takes 12 s; the gateway gives up after 5 s. Wait past both.
  await page.waitForTimeout(30_000);
  expect(toolCalls().filter((c) => c.tool === 'create_ticket')).toHaveLength(1);
  await expect(entry).not.toContainText('Approve and run');
});

test('9. stop a running question, one waiting for permission, and one waiting for a change', async () => {
  let entry = await ask(page, 'Take your time: what changed today?');
  await entry.getByRole('button', { name: 'Stop' }).click();
  await expect(entry).toContainText('Stopped', { timeout: 60_000 });

  entry = await ask(page, 'What GitHub account am I logged in as?');
  await expect(entry.getByRole('button', { name: 'Allow once' })).toBeVisible({ timeout: 60_000 });
  await entry.getByRole('button', { name: 'Stop' }).click();
  await expect(entry).toContainText('Stopped', { timeout: 60_000 });

  entry = await ask(page, 'Scale checkout to 5 replicas');
  await expect(entry.getByRole('button', { name: 'Approve and run' })).toBeVisible({ timeout: 60_000 });
  await entry.getByRole('button', { name: 'Stop' }).click();
  await expect(entry).toContainText('Stopped', { timeout: 60_000 });
  await expect(entry).toContainText('Rejected');
  expect(scaleCalls('checkout').map((c) => c.arguments.replicas)).not.toContain(5);
});

test('10. stop the AI worker, see a clear message, restart, recover', async () => {
  compose('stop agent');
  try {
    const entry = await ask(page, 'What GitHub account am I logged in as?');
    await expect(entry).toContainText('The AI worker is not running', { timeout: 90_000 });
  } finally {
    compose('start agent');
  }
  const entry = page.getByRole('list', { name: 'Conversation' }).locator(':scope > li').last();
  await expect(entry).toContainText(/Allow once|e2e-octocat/, { timeout: 120_000 });
});

test('11. log out; the old token fails', async () => {
  let token = '';
  page.on('request', (r) => {
    const h = r.headers()['authorization'];
    if (h?.startsWith('Bearer ')) token = h.slice(7);
  });
  await page.goto('/dashboard');
  await expect.poll(() => token).not.toBe('');
  expect(await engineer.status('GET', '/auth/me/', undefined, token)).toBe(200);
  await page.locator('button[aria-haspopup="true"]').first().click();
  await page.getByRole('button', { name: 'Sign out' }).click();
  await page.waitForURL('**/login');
  expect(await engineer.status('GET', '/auth/me/', undefined, token)).toBe(401);
});

test('12. a viewer sees no private answers, drafts, or controls they cannot use', async ({ browser }) => {
  const draft = await admin.post('/runbooks/', { title: 'Secret draft runbook', content: 'Not reviewed yet.' });
  const viewerPage = await browser.newPage();
  await join(viewerPage, VIEWER, await invite('viewer'));
  const viewer = await apiLogin(VIEWER);
  expect(await viewer.get<any[]>('/query/history/')).toHaveLength(0);
  const books = await viewer.get<any>('/runbooks/');
  const titles = JSON.stringify(books);
  expect(titles).not.toContain('Secret draft runbook');
  expect(await viewer.status('GET', `/runbooks/${draft.id}/`)).toBe(404);
  await viewerPage.goto('/approvals');
  await expect(viewerPage.getByText('Only admins and engineers can approve changes.')).toBeVisible();
  await viewerPage.goto('/settings/documents');
  await expect(viewerPage.getByRole('button', { name: 'Save document' })).toHaveCount(0);
  await viewerPage.goto('/ask');
  await expect(viewerPage.getByRole('button', { name: 'Approve and run' })).toHaveCount(0);
  await viewerPage.close();
});

test.afterAll(async () => {
  await admin?.ctx.dispose();
  await engineer?.ctx.dispose();
  void API;
});
