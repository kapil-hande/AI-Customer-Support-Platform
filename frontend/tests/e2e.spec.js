import { test, expect } from "@playwright/test";

test("login invalid credentials shows an error", async ({ page }) => {
  await page.goto("/login");
  await page.locator("#email").fill("missing@example.com");
  await page.locator("#password").fill("WrongPassword");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("alert")).toContainText(/credentials|incorrect|active account/i);
});

test("protected dashboard redirects to login", async ({ page }) => {
  await page.goto("/dashboard");
  await expect(page).toHaveURL(/\/login$/);
});
