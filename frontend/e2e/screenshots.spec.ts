import { test } from "@playwright/test";
import { fileURLToPath } from "url";
import path from "path";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const outputDir = path.resolve(__dirname, "../../docs/assets");

test("capture dashboard screenshot", async ({ page }) => {
  await page.goto("/");
  await page.waitForTimeout(2000);
  await page.screenshot({ path: path.join(outputDir, "dashboard.png"), fullPage: false });
});

test("capture run evaluation screenshot", async ({ page }) => {
  await page.goto("/run");
  await page.waitForTimeout(1000);
  await page.screenshot({ path: path.join(outputDir, "run-evaluation.png"), fullPage: false });
});

test("capture evaluation detail screenshot", async ({ page }) => {
  await page.goto("/run");
  await page.waitForSelector("select", { timeout: 10000 });
  const selects = page.locator("select");
  await selects.first().selectOption({ index: 1 });
  await page.getByRole("button", { name: "Run Evaluation" }).click();
  await page.waitForURL(/\/evaluations\//, { timeout: 30000 });
  await page.waitForTimeout(2000);
  await page.screenshot({ path: path.join(outputDir, "evaluation-detail.png"), fullPage: false });
});
