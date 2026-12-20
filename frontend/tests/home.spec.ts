import { test, expect } from "@playwright/test";

test("home page has the FairBuddy title", async ({ page }) => {
  await page.goto("/");
  await expect(page).toHaveTitle(/FairBuddy/);
});

test("home page shows the FairBuddy heading", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "FairBuddy" })).toBeVisible();
});
