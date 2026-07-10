import { test, expect } from '@playwright/test';

const FRONTEND = process.env.FRONTEND_URL ?? 'http://localhost:5173';
const API_URL = process.env.API_URL ?? 'http://localhost:8000';

test('preview flow shows feedback', async ({ page }) => {
  await page.goto(FRONTEND);

  // paste a sample resume into textarea
  const sample = `Education\nB.S. Computer Science\n\nSkills\nPython, SQL, React\n\nProjects\nBuilt a resume analyzer and improved load times by 30%.`;
  await page.fill('textarea', sample);

  // click Preview button
  await page.click('button:has-text("Preview")');

  // wait for the feedback panel to render a score
  await expect(page.locator('.feedback .score span')).toHaveText(/\d+/);

  // suggestions list should appear
  await expect(page.locator('.feedback h3:has-text("Next improvements")')).toBeVisible();
});
