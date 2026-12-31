import { test, expect } from '@playwright/test';
import { apiBase, deleteReport, login, submitReport } from './helpers';

test('resident submits a report and reads it back', async ({ request }) => {
  const resident = await login(request, 'rahul.resident@gmail.com');
  const marker = `Playwright submission ${crypto.randomUUID()}`;
  let reportId;

  try {
    const unauthenticated = await request.get(`${apiBase}/reports/my`);
    expect(unauthenticated.status()).toBe(401);

    const created = await submitReport(
      request,
      resident.headers,
      marker,
      'A distinct temporary report used to verify saved report retrieval.',
    );
    reportId = created.id;
    expect(created.duplicate_detection.status).toBe('completed');

    const readBack = await request.get(`${apiBase}/reports/${reportId}`, {
      headers: resident.headers,
    });
    expect(readBack.status()).toBe(200);
    const persisted = (await readBack.json()).data;
    expect(persisted.title).toBe(marker);
    expect(persisted.waste_category).toBe('Plastic');
  } finally {
    await deleteReport(request, resident.headers, reportId);
  }
});
