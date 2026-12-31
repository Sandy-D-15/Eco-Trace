import { expect } from '@playwright/test';

export const apiBase = 'http://127.0.0.1:5000/api/v1';

export async function login(request, email, password = process.env.E2E_USER_PASSWORD) {
  if (!password) throw new Error('E2E_USER_PASSWORD must be set');
  const response = await request.post(`${apiBase}/auth/login`, {
    data: { email, password },
  });
  expect(response.status()).toBe(200);
  const body = await response.json();
  return {
    token: body.access_token,
    user: body.user,
    headers: { Authorization: `Bearer ${body.access_token}` },
  };
}

export async function authenticatePage(page, auth) {
  await page.addInitScript(
    ({ token, user }) => {
      localStorage.setItem('ecotrace_token', token);
      localStorage.setItem('ecotrace_user', JSON.stringify(user));
    },
    { token: auth.token, user: auth.user },
  );
}

export async function submitReport(request, headers, title, description) {
  const response = await request.post(`${apiBase}/reports`, {
    headers,
    data: {
      title,
      description,
      waste_category: 'Plastic',
      latitude: 19.1136,
      longitude: 72.8697,
      address: 'Playwright temporary test location',
    },
  });
  expect(response.status()).toBe(201);
  return (await response.json()).data;
}

export async function deleteReport(request, headers, reportId) {
  if (!reportId) return;
  const response = await request.delete(`${apiBase}/reports/${reportId}`, { headers });
  expect(response.status()).toBe(200);
}
