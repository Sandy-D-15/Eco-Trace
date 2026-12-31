import { test, expect } from '@playwright/test';
import { apiBase, deleteReport, login, submitReport } from './helpers';

test('admin reviews a match while preserving both reports', async ({ request }) => {
  const resident = await login(request, 'rahul.resident@gmail.com');
  const admin = await login(request, 'admin@ecotrace.org');
  const marker = `Playwright duplicate ${crypto.randomUUID()}`;
  const description = 'Overflowing plastic bottles and trash beside the public road container.';
  let firstId;
  let secondId;

  try {
    const first = await submitReport(request, resident.headers, marker, description);
    firstId = first.id;
    const second = await submitReport(
      request,
      resident.headers,
      `${marker} nearby`,
      description,
    );
    secondId = second.id;
    expect(second.duplicate_summary.matches_count).toBeGreaterThan(0);

    const queued = await request.get(
      `${apiBase}/duplicates/pending?search=${encodeURIComponent(marker)}`,
      { headers: admin.headers },
    );
    expect(queued.status()).toBe(200);
    const matches = (await queued.json()).data.matches;
    const match = matches.find(
      (item) =>
        item.source_report_id === secondId &&
        item.matched_report_id === firstId,
    );
    expect(match).toBeTruthy();

    const reviewed = await request.patch(
      `${apiBase}/duplicates/${match.id}/review`,
      {
        headers: admin.headers,
        data: { review_status: 'Confirmed Duplicate' },
      },
    );
    expect(reviewed.status()).toBe(200);
    expect((await reviewed.json()).data.review_status).toBe('Confirmed Duplicate');

    const firstRead = await request.get(`${apiBase}/reports/${firstId}`, {
      headers: resident.headers,
    });
    const secondRead = await request.get(`${apiBase}/reports/${secondId}`, {
      headers: resident.headers,
    });
    expect(firstRead.status()).toBe(200);
    expect(secondRead.status()).toBe(200);
    expect((await secondRead.json()).data.duplicate_status).toBe('confirmed_duplicate');

    const residentQueue = await request.get(`${apiBase}/duplicates/pending`, {
      headers: resident.headers,
    });
    expect(residentQueue.status()).toBe(403);
  } finally {
    await deleteReport(request, resident.headers, secondId);
    await deleteReport(request, resident.headers, firstId);
  }
});
