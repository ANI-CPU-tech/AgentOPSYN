import { execSync } from 'node:child_process';
import path from 'node:path';
import { expect, request, type APIRequestContext, type Page } from '@playwright/test';

export const API = process.env.E2E_API ?? 'http://localhost:18000/api';
export const STANDINS = 'http://standins:9100/mcp';
export const PASSWORD = 'e2e-Long-pass-918';
const ROOT = path.resolve(__dirname, '..', '..');

/** Any docker compose command for the e2e project. */
export function compose(args: string) {
  execSync(`scripts/e2e.sh dc ${args}`, { cwd: ROOT, stdio: 'pipe' });
}

/** What the stand-in tool server was asked to do (read from inside the network). */
export function toolCalls(): { tool: string; arguments: Record<string, unknown> }[] {
  const out = execSync(
    `scripts/e2e.sh dc exec -T standins python -c "import urllib.request; print(urllib.request.urlopen('http://localhost:9100/calls').read().decode())"`,
    { cwd: ROOT },
  );
  return JSON.parse(out.toString());
}

export interface Api {
  ctx: APIRequestContext;
  token: string;
  get<T = any>(p: string): Promise<T>;
  post<T = any>(p: string, body?: unknown): Promise<T>;
  status(method: 'GET' | 'POST', p: string, body?: unknown, token?: string): Promise<number>;
}

const HEADERS = { 'X-Requested-With': 'XMLHttpRequest' };

/** A separate API session for checks and admin setup the website also does. */
export async function apiLogin(email: string): Promise<Api> {
  const ctx = await request.newContext({ extraHTTPHeaders: HEADERS });
  const reply = await ctx.post(`${API}/auth/login/`, { data: { email, password: PASSWORD } });
  expect(reply.status(), await reply.text()).toBe(200);
  const token = (await reply.json()).access as string;
  const auth = (t = token) => ({ ...HEADERS, Authorization: `Bearer ${t}` });
  return {
    ctx,
    token,
    async get(p) {
      const r = await ctx.get(`${API}${p}`, { headers: auth() });
      expect(r.status(), `${p}: ${await r.text()}`).toBeLessThan(300);
      return r.json();
    },
    async post(p, body) {
      const r = await ctx.post(`${API}${p}`, { headers: auth(), data: body ?? {} });
      expect(r.status(), `${p}: ${await r.text()}`).toBeLessThan(300);
      return r.status() === 204 ? null : r.json();
    },
    async status(method, p, body, t) {
      const r = await ctx.fetch(`${API}${p}`, { method, headers: auth(t), data: body });
      return r.status();
    },
  };
}

export async function signIn(page: Page, email: string) {
  await page.goto('/login');
  await page.getByLabel('Email').fill(email);
  await page.getByLabel('Password', { exact: true }).fill(PASSWORD);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await page.waitForURL('**/dashboard');
}

/** Ask in the chat and return the newest conversation entry. */
export async function ask(page: Page, text: string, newChat = true) {
  if (!page.url().includes('/ask')) await page.goto('/ask');
  const fresh = page.getByRole('button', { name: 'New chat' });
  // The button shows only once there is an earlier chat.
  await page.locator('#ask-input').waitFor();
  if (newChat && (await fresh.isVisible())) await fresh.click();
  const box = page.locator('#ask-input');
  await box.fill(text);
  await box.press('Enter');
  const entry = page.getByRole('list', { name: 'Conversation' }).locator(':scope > li').last();
  await expect(entry).toContainText(text);
  return entry;
}

/** The newest question of this person, with its run, from the API. */
export async function latestRun(api: Api) {
  const list = await api.get<any[]>('/query/history/');
  const q = await api.get(`/query/${list[0].id}/`);
  return q.run;
}
