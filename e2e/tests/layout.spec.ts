import { expect, test } from '@playwright/test';
import { API, PASSWORD } from './helpers';

// 5.7: every main page at phone, tablet and desktop widths, in each engine:
// nothing wider than the screen, every field has a name, and the keyboard
// reaches the question box and sends it.
const WIDTHS = [390, 768, 1440];
const PAGES = ['/dashboard', '/ask', '/approvals', '/connectors', '/runbooks', '/alerts', '/settings/account', '/settings/documents', '/settings/members', '/settings/team', '/settings/webhooks'];

test('pages fit, fields are named, keyboard works', async ({ page, request, browserName }) => {
  const email = `layout-${browserName}-${Date.now().toString(36)}@e2e.test`;
  const reply = await request.post(`${API}/auth/register/`, {
    headers: { 'X-Requested-With': 'XMLHttpRequest' },
    data: { email, password: PASSWORD, org_name: `Layout ${email}` },
  });
  expect(reply.status(), await reply.text()).toBe(201);

  await page.goto('/login');
  await page.getByLabel('Email').fill(email);
  await page.getByLabel('Password', { exact: true }).fill(PASSWORD);
  await page.keyboard.press('Enter');
  await page.waitForURL('**/dashboard');

  const problems: string[] = [];
  for (const path of PAGES) {
    for (const width of WIDTHS) {
      await page.setViewportSize({ width, height: 900 });
      await page.goto(path);
      await page.locator('main').first().waitFor();
      await page.waitForLoadState('networkidle');
      const found = await page.evaluate(() => {
        const out: string[] = [];
        const extra = document.documentElement.scrollWidth - window.innerWidth;
        if (extra > 1) out.push(`${extra}px wider than the screen`);
        for (const el of Array.from(document.querySelectorAll('input, select, textarea, button'))) {
          const e = el as HTMLInputElement;
          if (e.type === 'hidden' || e.offsetParent === null) continue;
          const named = (e.labels && e.labels.length > 0) || e.getAttribute('aria-label') || e.getAttribute('aria-labelledby') || e.title || (el.tagName === 'BUTTON' && el.textContent?.trim());
          if (!named) out.push(`unnamed ${el.tagName.toLowerCase()} ${e.id || e.name || e.placeholder || ''}`.trim());
        }
        return out;
      });
      problems.push(...found.map((f) => `${path} @${width}: ${f}`));
    }
  }

  // Keyboard only: the question box takes focus and Enter sends.
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto('/ask');
  await page.locator('#ask-input').focus();
  await page.keyboard.type('Keyboard check');
  await page.keyboard.press('Enter');
  await expect(page.getByRole('list', { name: 'Conversation' })).toContainText('Keyboard check');

  expect(problems, problems.join('\n')).toEqual([]);
});
