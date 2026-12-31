import { test, expect } from '@playwright/test';
import { authenticatePage, login } from './helpers';

test('administrator can open Phase 6 worker, vehicle, and collection workspaces', async ({ page, request }) => {
  await authenticatePage(page, await login(request, 'admin@ecotrace.org'));
  await page.goto('/');
  await page.getByRole('button', { name: 'Dashboard' }).click();
  await page.getByRole('heading', { name: 'Good day, Administrator' }).waitFor();

  await page.getByRole('button', { name: 'Workforce' }).click();
  await expect(page.getByRole('heading', { name: 'Worker management' })).toBeVisible();
  await expect(page.getByText('Sunil Worker')).toBeVisible();

  await page.getByRole('button', { name: 'Vehicles' }).click();
  await expect(page.getByRole('heading', { name: 'Vehicle management' })).toBeVisible();

  await page.getByRole('button', { name: 'Collections' }).click();
  await expect(page.getByRole('main').getByRole('heading', { name: 'Collection management' })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Assignment history' })).toBeVisible();
});
