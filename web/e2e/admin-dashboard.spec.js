import { test, expect } from '@playwright/test';
import { apiBase, authenticatePage, deleteReport, login, submitReport } from './helpers';

test('admin reviews persisted report details and finds its activity entry', async ({
  page,
  request,
}) => {
  const resident = await login(request, 'rahul.resident@gmail.com');
  const admin = await login(request, 'admin@ecotrace.org');
  const title = `Phase 5 dashboard ${crypto.randomUUID()}`;
  let reportId;

  try {
    const report = await submitReport(
      request,
      resident.headers,
      title,
      'Unique report created for the Phase 5 administrator browser test.',
    );
    reportId = report.id;

    const persisted = await request.get(`${apiBase}/admin/reports/${reportId}`, {
      headers: admin.headers,
    });
    expect(persisted.status()).toBe(200);
    expect((await persisted.json()).data.title).toBe(title);

    await authenticatePage(page, admin);
    await page.goto('/');
    await page.getByRole('button', { name: 'Dashboard' }).click();
    await page.getByRole('heading', { name: 'Good day, Administrator' }).waitFor();
    await expect(page.getByText('Total waste reports')).toBeVisible();

    await page.getByRole('button', { name: 'Bins & Reports' }).click();
    await page.getByPlaceholder('Search report code, title or description').fill(title);
    await page.getByText(report.report_code, { exact: true }).click();
    await page.getByRole('heading', { name: title }).waitFor();
    await expect(page.getByRole('button', { name: 'Approve report' })).toBeVisible();

    await page.getByRole('button', { name: 'Reports & Logs' }).click();
    await page.getByPlaceholder('Search event, actor, report or reason').fill(report.report_code);
    const activityEntry = page.getByRole('article').filter({ hasText: report.report_code });
    await expect(activityEntry.getByText('New report submitted', { exact: true })).toBeVisible();
  } finally {
    await deleteReport(request, resident.headers, reportId);
  }
});
