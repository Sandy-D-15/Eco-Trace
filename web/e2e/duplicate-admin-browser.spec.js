import { test, expect } from '@playwright/test';
import { apiBase, authenticatePage, deleteReport, login, submitReport } from './helpers';

test('resident receives duplicate notice and admin confirms it in the browser', async ({
  page,
  request,
}) => {
  const resident = await login(request, 'rahul.resident@gmail.com');
  const marker = `Browser duplicate ${crypto.randomUUID()}`;
  const description = 'Overflowing plastic bottles beside a public roadside waste container.';
  let firstId;
  let secondId;

  try {
    const first = await submitReport(request, resident.headers, marker, description);
    firstId = first.id;

    await authenticatePage(page, resident);
    await page.goto('/');
    await page.getByRole('button', { name: 'Report Waste' }).waitFor();
    await page.waitForFunction(() => Boolean(localStorage.getItem('ecotrace_token')));
    await page.getByPlaceholder(
      'e.g. Garbage pile overflowing on roadside near metro pillar',
    ).fill(`${marker} nearby`);
    await page.getByPlaceholder(
      'Provide any specific details: landmark, smell, approximate volume, etc.',
    ).fill(description);
    await page.getByRole('button', { name: 'Submit Waste Report' }).click();
    await page.getByRole('heading', { name: 'Waste Report Submitted!' }).waitFor();
    await expect(page.getByText('match was flagged for review')).toBeVisible();
    await expect(page.getByText('not a probability')).toBeVisible();

    const reports = await request.get(`${apiBase}/reports/my`, {
      headers: resident.headers,
    });
    const created = (await reports.json()).data.reports.find(
      (report) => report.title === `${marker} nearby`,
    );
    expect(created).toBeTruthy();
    secondId = created.id;

    await authenticatePage(page, await login(request, 'admin@ecotrace.org'));
    await page.reload();
    await page.getByRole('button', { name: 'Complaints' }).click();
    await page.getByRole('heading', { name: 'Duplicate report review' }).waitFor();
    await page.getByPlaceholder('Search title, category or report code').fill(marker);
    const matchCard = page.getByRole('button', {
      name: new RegExp(created.report_code),
    }).first();
    await matchCard.waitFor({ state: 'visible' });
    await matchCard.click();

    await page.getByRole('heading', { name: 'Compare reported waste' }).waitFor();
    await expect(page.getByText('Similarity breakdown')).toBeVisible();
    page.once('dialog', (dialog) => dialog.accept());
    await page.getByRole('button', { name: /Confirm duplicate/ }).click();
    await expect(page.getByText('Confirmed Duplicate', { exact: true })).toBeVisible();

    const reportAfterReview = await request.get(`${apiBase}/reports/${secondId}`, {
      headers: resident.headers,
    });
    expect(reportAfterReview.status()).toBe(200);
    expect((await reportAfterReview.json()).data.duplicate_status).toBe(
      'confirmed_duplicate',
    );
  } finally {
    await deleteReport(request, resident.headers, secondId);
    await deleteReport(request, resident.headers, firstId);
  }
});
