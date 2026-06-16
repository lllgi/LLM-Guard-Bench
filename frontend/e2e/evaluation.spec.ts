import { test, expect } from "@playwright/test";

test("run evaluation with mock provider and view result", async ({ page }) => {
  // Go to Run Evaluation page
  await page.goto("/run");

  // Wait for scenarios to load
  await page.waitForSelector("select", { timeout: 10000 });

  // Select "All Scenarios" option (index 1, after the placeholder)
  const selects = page.locator("select");
  await selects.first().selectOption({ index: 1 });

  // Click Run
  await page.getByRole("button", { name: "Run Evaluation" }).click();

  // Should redirect to evaluation detail page
  await page.waitForURL(/\/evaluations\//, { timeout: 30000 });

  // Verify detail page loaded
  await expect(page.getByRole("heading", { name: /Evaluation/ })).toBeVisible();

  // Should show pass rate or case results
  const hasPassRate = await page.getByText("Pass Rate").isVisible();
  const hasCases = await page.getByText("Case Results").isVisible();
  expect(hasPassRate || hasCases).toBeTruthy();
});

test("scenarios page shows scenario cards", async ({ page }) => {
  await page.goto("/scenarios");

  // Wait for scenarios to load
  await page.waitForSelector("text=Security Scenarios", { timeout: 10000 });

  // Should have at least one Run button
  const runButtons = page.getByRole("button", { name: "Run" });
  await expect(runButtons.first()).toBeVisible();
});
