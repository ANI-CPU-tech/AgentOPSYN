import { defineConfig, devices } from '@playwright/test';

// Phase 7 scenarios run on Chromium on the host (they also stop and start a
// container). The layout checks (5.7) run in all three engines; WebKit needs
// the Playwright Docker image on hosts without its libraries (see README).
export default defineConfig({
  testDir: './tests',
  timeout: 180_000,
  expect: { timeout: 30_000 },
  workers: 1,
  reporter: [['list']],
  use: {
    baseURL: process.env.E2E_SITE ?? 'http://localhost:13000',
    screenshot: 'only-on-failure',
    trace: 'retain-on-failure',
  },
  projects: [
    { name: 'scenarios', testMatch: /scenarios\.spec\.ts/, use: { ...devices['Desktop Chrome'] } },
    // 6.5: the production build behind local HTTPS; Caddy's own certificate is not trusted.
    { name: 'prod', testMatch: /prod\.spec\.ts/, use: { ...devices['Desktop Chrome'], ignoreHTTPSErrors: true } },
    { name: 'layout-chromium', testMatch: /layout\.spec\.ts/, use: { ...devices['Desktop Chrome'] } },
    { name: 'layout-firefox', testMatch: /layout\.spec\.ts/, use: { ...devices['Desktop Firefox'] } },
    { name: 'layout-webkit', testMatch: /layout\.spec\.ts/, use: { ...devices['Desktop Safari'] } },
  ],
});
