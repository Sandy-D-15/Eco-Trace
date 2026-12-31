import { defineConfig } from '@playwright/test';
import { randomBytes } from 'node:crypto';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const webDirectory = path.dirname(fileURLToPath(import.meta.url));
const e2eUserPassword = process.env.E2E_USER_PASSWORD || randomBytes(24).toString('base64url');
process.env.E2E_USER_PASSWORD = e2eUserPassword;

export default defineConfig({
  testDir: './e2e',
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
      command: '.\\venv\\Scripts\\python.exe tests\\e2e_server.py',
      cwd: path.resolve(webDirectory, '..', 'backend'),
      url: 'http://127.0.0.1:5000/api/v1/health',
      reuseExistingServer: false,
      timeout: 120_000,
      env: {
        ...process.env,
        FLASK_DEBUG: '0',
        BACKEND_HOST: '127.0.0.1',
        E2E_USER_PASSWORD: e2eUserPassword,
      },
    },
    {
      command: 'npm run dev -- --host 127.0.0.1',
      cwd: webDirectory,
      url: 'http://127.0.0.1:5173',
      reuseExistingServer: !process.env.CI,
      timeout: 120_000,
    },
  ],
});
