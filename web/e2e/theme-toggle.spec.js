import { test, expect } from '@playwright/test';
import { authenticatePage, login } from './helpers';

test('public landing theme toggle applies dark styling and persists after reload', async ({ page }) => {
  await page.goto('/');

  await page.getByRole('button', { name: 'Use dark mode' }).click();
  await expect(page.locator('html')).toHaveClass(/dark/);
  await expect.poll(() => page.locator('.public-landing section').nth(1).evaluate(
    (section) => getComputedStyle(section).backgroundColor,
  )).toBe('rgb(2, 6, 23)');

  await page.reload();
  await expect(page.getByRole('button', { name: 'Use light mode' })).toBeVisible();
  await expect(page.locator('html')).toHaveClass(/dark/);
});

for (const { role, email } of [
  { role: 'resident', email: 'rahul.resident@gmail.com' },
  { role: 'admin', email: 'admin@ecotrace.org' },
  { role: 'worker', email: 'sunil.worker@ecotrace.org' },
  { role: 'recycler', email: 'greenearth.recycle@ecotrace.org' },
]) {
  test(`${role} can toggle the shared app theme`, async ({ page, request }) => {
    const account = await login(request, email);
    await authenticatePage(page, account);
    await page.goto('/');

    await page.getByRole('button', { name: 'Use dark mode' }).click();
    await expect(page.locator('html')).toHaveClass(/dark/);
    await expect.poll(() => page.evaluate(() => localStorage.getItem('ecotrace_theme'))).toBe('dark');
    if (role === 'resident') {
      await expect.poll(() => page.locator('.resident-workspace .bg-white').first().evaluate(
        (element) => getComputedStyle(element).backgroundColor,
      )).toBe('rgb(17, 24, 39)');
    }

    await page.reload();
    await expect(page.getByRole('button', { name: 'Use light mode' })).toBeVisible();
    await expect(page.locator('html')).toHaveClass(/dark/);

    await page.getByRole('button', { name: 'Use light mode' }).click();
    await expect(page.locator('html')).not.toHaveClass(/dark/);
    if (role === 'worker' || role === 'recycler') {
      await expect.poll(() => page.locator(`.${role}-portal`).evaluate(
        (element) => getComputedStyle(element).backgroundColor,
      )).toBe('rgb(241, 245, 249)');
    }
  });
}
