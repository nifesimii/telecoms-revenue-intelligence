// The Payment workspace against the real sample-mode API, as a presenter opens it:
// the account list, one account's evidence, and back. Saved audit trails need the
// audit database, so this journey does not load them.
import { expect, test } from '@playwright/test';

const API_BASE = 'http://localhost:8199';
const PASSWORD = process.env.ACCEPTANCE_PASSWORD;

const workspace = (page) => page.getByRole('main', { name: 'Payment intelligence' });
const accounts = (page) => workspace(page).getByRole('region', { name: 'Scrollable payment accounts' });

test('opening an account\'s evidence and returning marks its row, with the console free of errors', async ({ page }) => {
  const errors = [];
  page.on('console', (message) => { if (message.type() === 'error') errors.push(message.text()); });
  page.on('pageerror', (error) => errors.push(error.message));
  expect((await page.request.post(`${API_BASE}/auth/login`, { data: { username: 'finance', password: PASSWORD } })).ok()).toBe(true);

  await page.goto('/?view=payment&period=202602');
  await workspace(page).getByRole('group', { name: 'Payment views' }).getByRole('button', { name: 'All Payments' }).click();
  const row = accounts(page).getByRole('row').nth(1);
  await expect(row).toContainText('Activation evidence: Not checked');
  const opener = row.getByRole('button', { name: /^View evidence for/ });
  const label = await opener.getAttribute('aria-label');

  await opener.click();
  await expect(workspace(page).getByText('Recorded activation evidence')).toBeVisible();
  await expect(workspace(page).getByText('Activation records', { exact: true })).toBeVisible();
  await workspace(page).getByRole('button', { name: '← Back to accounts' }).click();

  await expect(accounts(page).getByRole('button', { name: label })).toBeFocused();
  await expect(accounts(page).getByRole('row').nth(1)).toContainText('Activation evidence: Records available');
  expect(errors).toEqual([]);
});
