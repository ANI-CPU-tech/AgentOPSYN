import { expect, test } from '@playwright/test';

// 6.5: the production build behind HTTPS (scripts/prod-check.sh). DEBUG is
// off, so only public https tool servers are allowed; this covers the parts
// that need no tool server.
test.describe.configure({ mode: 'serial' });

const id = Date.now().toString(36);
const EMAIL = `owner-${id}@prod.test`;
const PASSWORD = 'prod-Long-pass-918';

test('sign up, stay signed in, add a document, ask, sign out over https', async ({ page, context }) => {
  await page.goto('/register');
  await page.getByLabel('Company or team name').fill(`Prod ${id}`);
  await page.getByLabel('Email').fill(EMAIL);
  await page.getByLabel('Password', { exact: true }).fill(PASSWORD);
  await page.getByRole('button', { name: 'Create workspace' }).click();
  await page.waitForURL('**/dashboard');

  // The sign-in cookie is https-only and hidden from page scripts.
  const refresh = (await context.cookies()).find((c) => c.name === 'opsyn_refresh');
  expect(refresh, 'refresh cookie').toBeTruthy();
  expect(refresh!.secure).toBe(true);
  expect(refresh!.httpOnly).toBe(true);
  expect(refresh!.path).toBe('/api/auth/');

  // A reload keeps the person signed in (the access token lives in memory).
  await page.reload();
  await expect(page).toHaveURL(/\/dashboard/);
  await expect(page.getByRole('heading').first()).toBeVisible();

  await page.goto('/settings/documents');
  await page.getByLabel('Name').fill('Database failover runbook');
  await page.getByLabel('Text').fill('When the primary database fails, promote the replica named db-replica-2.');
  await page.getByRole('button', { name: 'Save document' }).click();
  await expect(page.getByText('Searchable')).toBeVisible({ timeout: 90_000 });

  await page.goto('/ask');
  const box = page.locator('#ask-input');
  await box.fill('What does the database failover runbook say about the replica?');
  await box.press('Enter');
  const entry = page.getByRole('list', { name: 'Conversation' }).locator(':scope > li').last();
  await expect(entry).toContainText('db-replica-2', { timeout: 90_000 });
  await expect(entry.getByRole('link', { name: 'Source S1' }).first()).toBeVisible();

  await page.locator('button[aria-haspopup="true"]').first().click();
  await page.getByRole('button', { name: 'Sign out' }).click();
  await page.waitForURL('**/login');
  await page.goto('/dashboard');
  await page.waitForURL('**/login');
});
