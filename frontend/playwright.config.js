import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests', // Where Playwright should look for tests
  fullyParallel: true, // Run tests in parallel to save time
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: 'html', // Generate an HTML report of the test results

  use: {
    // URL of our local React development server (Vite uses 5173 by default)
    baseURL: 'http://localhost:5173',
    trace: 'on-first-retry', // Collect screenshot/video on failure
    screenshot: 'only-on-failure',
  },

  // Test across multiple desktop and mobile viewports
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
    {
      name: 'firefox',
      use: { ...devices['Desktop Firefox'] },
    },
    {
      name: 'webkit',
      use: { ...devices['Desktop Safari'] },
    },
  ],
});
