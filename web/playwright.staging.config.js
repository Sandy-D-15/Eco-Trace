import { defineConfig } from '@playwright/test';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const webDirectory = path.dirname(fileURLToPath(import.meta.url));

export default defineConfig({
  testDir: './e2e',
  testMatch: [
    'report-submission.spec.js',
    'admin-dashboard.spec.js',
    'duplicate-review.spec.js',
    'duplicate-admin-browser.spec.js',
  ],
  fullyParallel: false,
  workers: 1,
  timeout: 60_000,
  reporter: 'list',
  use: {
    baseURL: 'http://127.0.0.1:5173',
    trace: 'retain-on-failure',
  },
  webServer: [
    {
      command: '.\\venv\\Scripts\\python.exe run.py',
      cwd: path.resolve(webDirectory, '..', 'backend'),
      url: 'http://127.0.0.1:5000/api/v1/health',
      reuseExistingServer: false,
      timeout: 120_000,
      env: {
        ...process.env,
        DB_NAME: 'ecotrace_staging_20261105',
        SQLITE_FALLBACK: 'false',
        FORCE_SQLITE: 'false',
        FLASK_DEBUG: '0',
        BACKEND_HOST: '127.0.0.1',
      },
    },
    {
      command: 'npm run dev -- --host 127.0.0.1',
      cwd: webDirectory,
      url: 'http://127.0.0.1:5173',
      reuseExistingServer: false,
      timeout: 120_000,
    },
  ],
});
