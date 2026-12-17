import fs from "node:fs";
import path from "node:path";
import type { APIRequestContext, Page } from "@playwright/test";
import {
  adminAuth,
  desktop,
  expect,
  memberAuth,
  plannerAuth,
  planningPath,
  planningTarget,
  test
} from "./fixtures";

const memberViewport = { width: 375, height: 812 };
const sharedViewport = { width: 1280, height: 800 };
const assetsDir = path.resolve(__dirname, "../../docs/user-guide/assets");

function assetPath(slug: string): string {
  fs.mkdirSync(assetsDir, { recursive: true });
  return path.join(assetsDir, `${slug}.png`);
}

async function ensureEnglishLocale(page: Page): Promise<void> {
  const enMenuButton = page.getByRole("button", { name: "Account and settings" });
  if (await enMenuButton.isVisible()) {
    return;
  }
  const deMenuButton = page.getByRole("button", { name: "Konto und Einstellungen" });
  await expect(deMenuButton).toBeVisible();
  await deMenuButton.click();
  await page.getByRole("menuitem", { name: /Sprache:\s*DE/ }).click();
  await expect(enMenuButton).toBeVisible();
}

test.describe("shared entry screenshots", () => {
  test.use({ storageState: { cookies: [], origins: [] }, viewport: sharedViewport });

  test("captures login and register pages", async ({ page }) => {
    await page.goto("/settings");
    await page.getByRole("button", { name: "DE", exact: true }).click();
    await expect(page.getByRole("heading", { name: "Language" })).toBeVisible();

    await page.getByRole("link", { name: "Log in" }).click();
    await expect(page.getByRole("heading", { name: "Admin login" })).toBeVisible();
    await page.screenshot({ path: assetPath("login") });

    await page.getByRole("link", { name: "Create account" }).click();
    await expect(page.getByRole("heading", { name: "Create account" })).toBeVisible();
    await page.screenshot({ path: assetPath("register-onboarding") });
  });
});

test.describe("admin account screenshots", () => {
  test.use({ storageState: adminAuth, viewport: desktop });

  test("captures organization switcher menu", async ({ page }) => {
    await page.goto("/");
    await ensureEnglishLocale(page);
    const switcher = page.getByRole("button", { name: "Switch organization" });
    await expect(switcher).toBeVisible();
    await switcher.click();
    await expect(page.getByText("Zentrale Notaufnahme")).toBeVisible();
    await page.screenshot({ path: assetPath("org-switcher-menu") });
  });
});

test.describe("settings screenshots", () => {
  test.use({ storageState: adminAuth, viewport: sharedViewport });

  test("captures settings page", async ({ page }) => {
    await page.goto("/settings");
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: "Language" })).toBeVisible();
    await expect(page.getByRole("heading", { name: "Organizations" })).toBeVisible();
    await page.screenshot({ path: assetPath("settings") });
  });
});

test.describe("workbench screenshots", () => {
  test.use({ storageState: plannerAuth, viewport: desktop });

  test("captures workbench planning wishes", async ({ page, request }) => {
    const target = await planningTarget(request);
    await page.goto(planningPath(target));
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: "Requests" })).toBeVisible();
    await expect(page.getByRole("grid", { name: "Wishes" })).toBeVisible();
    await page.screenshot({ path: assetPath("workbench-planning-wishes") });
  });
});

async function publishedHistoryPeriodId(request: APIRequestContext): Promise<number> {
  const response = await request.get("/api/v1/planning-periods");
  if (!response.ok()) {
    throw new Error(`Planning periods failed: ${response.status()}`);
  }
  const periods = (await response.json()) as { id: number; year: number; month: number }[];
  const period = periods.find((row) => row.year === 2026 && row.month === 9);
  if (!period) {
    throw new Error("Published history period 2026-09 was not found");
  }
  return period.id;
}

test.describe("member companion screenshots", () => {
  test.use({ storageState: memberAuth, viewport: memberViewport });

  test("captures member home", async ({ page, request }) => {
    const target = await planningTarget(request);
    await page.goto(`/my?shiftGroup=${target.shiftGroupId}`);
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: "My home" })).toBeVisible();
    await expect(page.getByRole("heading", { name: "Upcoming shifts" })).toBeVisible();
    await page.screenshot({ path: assetPath("member-home") });
  });

  test("captures member wishes and day editor", async ({ page, request }) => {
    const target = await planningTarget(request);
    await page.goto(`/my-planning?period=${target.periodId}&shiftGroup=${target.shiftGroupId}`);
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: "My planning" })).toBeVisible();
    await expect(page.getByRole("heading", { name: "Requests" })).toBeVisible();
    await page.screenshot({ path: assetPath("member-wishes") });

    const firstDayButton = page.locator("section button").filter({ hasText: /2026-10-01|Thu|01\.10/i }).first();
    if (await firstDayButton.isVisible()) {
      await firstDayButton.click();
    } else {
      await page.locator("section").getByRole("button").first().click();
    }
    await page.waitForTimeout(300);
    await page.screenshot({ path: assetPath("member-wishes-day-sheet") });
  });

  test("captures member roster, shifts, swaps, and duty activity", async ({ page, request }) => {
    const target = await planningTarget(request);
    const historyId = await publishedHistoryPeriodId(request);

    await page.goto(`/my-planning?tab=roster&period=${historyId}&shiftGroup=${target.shiftGroupId}`);
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: "Final roster" })).toBeVisible();
    await page.screenshot({ path: assetPath("member-roster") });

    await page.goto(`/my-planning?tab=shifts&period=${historyId}&shiftGroup=${target.shiftGroupId}`);
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: "My shifts" })).toBeVisible();
    await page.getByRole("button", { name: "Export" }).click();
    await expect(page.getByRole("link", { name: "All my shifts (.ics)" })).toBeVisible();
    await page.screenshot({ path: assetPath("member-my-shifts-ics") });
    await page.getByRole("button", { name: "Close" }).click();

    const dutyButton = page.getByRole("button", { name: "Save activity" }).first();
    await dutyButton.scrollIntoViewIfNeeded();
    await page.screenshot({ path: assetPath("member-duty-activity") });

    const swapHeading = page.getByRole("heading", { name: "Swap marketplace" }).first();
    await swapHeading.scrollIntoViewIfNeeded();
    await page.screenshot({ path: assetPath("member-swaps") });
  });

  test("captures member hours ledger", async ({ page, request }) => {
    const target = await planningTarget(request);
    const historyId = await publishedHistoryPeriodId(request);
    await page.goto(`/my-hours?period=${historyId}&shiftGroup=${target.shiftGroupId}`);
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: "My hours" })).toBeVisible();
    await page.screenshot({ path: assetPath("member-hours") });
  });

  test("captures member profile", async ({ page }) => {
    await page.goto("/profile");
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: "My profile" })).toBeVisible();
    await page.screenshot({ path: assetPath("member-profile") });
  });
});
