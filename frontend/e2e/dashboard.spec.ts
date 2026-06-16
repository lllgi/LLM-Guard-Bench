import { test, expect } from "@playwright/test";

test("dashboard page loads", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Dashboard" })).toBeVisible();
});

test("dashboard shows stats or empty state", async ({ page }) => {
  await page.goto("/");
  await page.waitForTimeout(2000);
  const hasStats = await page.getByText("Total Evaluations").isVisible();
  const hasEmpty = await page.getByText("No evaluations yet").isVisible();
  expect(hasStats || hasEmpty).toBeTruthy();
});

test("sidebar navigation works", async ({ page }) => {
  await page.goto("/");

  // Click Scenarios link
  await page.getByRole("link", { name: "Scenarios" }).click();
  await expect(page.getByRole("heading", { name: "Security Scenarios" })).toBeVisible();

  // Click Run Evaluation link
  await page.getByRole("link", { name: "Run Evaluation" }).click();
  await expect(page.getByRole("heading", { name: "Run Evaluation" })).toBeVisible();

  // Click History link
  await page.getByRole("link", { name: "History" }).click();
  await expect(page.getByRole("heading", { name: "Evaluation History" })).toBeVisible();
});
