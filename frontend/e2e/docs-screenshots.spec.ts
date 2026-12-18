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

  test("captures workbench dashboard", async ({ page }) => {
    await page.goto("/?tab=planner");
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: "Dashboard" })).toBeVisible();
    await expect(page.getByRole("button", { name: "Administration" })).toBeVisible();
    await expect(page.getByRole("button", { name: "Planning" })).toBeVisible();
    await expect(page.getByRole("link", { name: "Open planning" })).toBeVisible();
    await page.screenshot({ path: assetPath("workbench-dashboard") });
  });

  test("captures admin team, contract groups, and working-time rules", async ({ page }) => {
    await page.goto("/organization/team");
    await ensureEnglishLocale(page);
    await expect(page.getByRole("table")).toBeVisible();
    await page.screenshot({ path: assetPath("admin-staff-directory") });

    await page.goto("/organization/team/contract-groups");
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: /Contract/i }).first()).toBeVisible();
    await page.screenshot({ path: assetPath("admin-contract-groups") });

    await page.goto("/organization/team/work-time-rules");
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: /Working-time rules/i }).first()).toBeVisible();
    await page.screenshot({ path: assetPath("admin-work-time-rules") });
  });

  test("captures admin shift groups, shift types, and holidays", async ({ page }) => {
    await page.goto("/organization/shifts/groups");
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: /Shift groups/i }).first()).toBeVisible();
    await page.screenshot({ path: assetPath("admin-shift-groups") });

    await page.goto("/organization/shifts/types");
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: /Shift templates|Shift types/i }).first()).toBeVisible();
    await page.screenshot({ path: assetPath("admin-shift-types") });

    await page.goto("/organization/shifts/holidays");
    await ensureEnglishLocale(page);
    await expect(page.getByText("Klinik-Brückentag")).toBeVisible();
    await page.screenshot({ path: assetPath("admin-holidays") });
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

  test("captures workbench planning wishes, command palette, and period roster refresh", async ({ page, request }) => {
    const target = await planningTarget(request);
    await page.goto(planningPath(target));
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: "Requests" })).toBeVisible();
    const wishesGrid = page.getByRole("grid", { name: "Wishes" });
    await expect(wishesGrid).toBeVisible();
    await page.screenshot({ path: assetPath("workbench-planning-wishes") });

    await wishesGrid.locator("[data-wishes-member][data-wishes-date]").first().click();
    const inspector = page.locator('[data-split-pane="inspector"]');
    await expect(inspector.getByRole("heading", { name: "Day status", exact: true })).toBeVisible();
    await page.screenshot({ path: assetPath("planning-wishes-grid") });

    await page.getByRole("heading", { name: "Requests" }).click();
    await page.keyboard.press("Control+k");
    await expect(page.getByPlaceholder("Search pages, people, or actions")).toBeVisible();
    await page.screenshot({ path: assetPath("workbench-command-palette") });
    await page.keyboard.press("Escape");

    await page.getByRole("button", { name: "Refresh month roster" }).click();
    await expect(page.getByRole("heading", { name: "Update people in this month" })).toBeVisible();
    await page.screenshot({ path: assetPath("planning-wishes-roster-refresh") });
    await page.keyboard.press("Escape");
  });

  test("captures workbench roster grid, picker, solver dialog, and plan versions", async ({ page, request }) => {
    const target = await planningTarget(request);
    const historyId = await publishedHistoryPeriodId(request);

    await page.goto(`/planning?period=${historyId}&shiftGroup=${target.shiftGroupId}&tab=roster`);
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: "Final roster" })).toBeVisible();
    const historySlot = page.locator("[data-roster-slot]").first();
    await expect(historySlot).toBeVisible();
    await historySlot.click();
    const inspector = page.locator('[data-split-pane="inspector"]');
    await expect(inspector.getByRole("heading", { name: "Assignment history" })).toBeVisible();
    await page.screenshot({ path: assetPath("planning-roster-grid") });

    await page.getByRole("button", { name: "Versions" }).click();
    await expect(page.getByRole("heading", { name: "Versions" })).toBeVisible();
    await page.screenshot({ path: assetPath("planning-status-versions") });
    await page.keyboard.press("Escape");

    await page.goto(`/planning?period=${target.periodId}&shiftGroup=${target.shiftGroupId}&tab=roster`);
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: "Final roster" })).toBeVisible();
    const openCell = page.locator('button[aria-haspopup="listbox"]').filter({ has: page.locator("[data-roster-slot]") }).first();
    await expect(openCell).toBeVisible();
    await openCell.click();
    await expect(page.getByRole("listbox")).toBeVisible();
    await page.screenshot({ path: assetPath("planning-roster-picker") });
    await page.keyboard.press("Escape");

    await page.getByRole("button", { name: "Generate roster" }).click();
    await expect(page.getByRole("heading", { name: "Generate roster" })).toBeVisible();
    await expect(page.getByText("Time budget (seconds)")).toBeVisible();
    await expect(page.getByText("Unfilled slots")).toBeVisible();
    await page.screenshot({ path: assetPath("planning-solver-dialog") });
    await page.keyboard.press("Escape");
  });

  test("captures workbench analysis panels and hours ledger", async ({ page, request }) => {
    const target = await planningTarget(request);
    const historyId = await publishedHistoryPeriodId(request);

    await page.goto(`/planning?period=${target.periodId}&shiftGroup=${target.shiftGroupId}&tab=analysis`);
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: "Analysis" })).toBeVisible();
    const fairnessHeading = page.getByRole("heading", { name: "Fairness" });
    await expect(fairnessHeading).toBeVisible();
    await expect(page.getByText(/12 months ·/)).toBeVisible();
    await fairnessHeading.evaluate((el) => {
      el.scrollIntoView({ block: "start" });
      window.scrollBy(0, -80);
    });
    await page.screenshot({ path: assetPath("planning-analysis-fairness") });

    await page.goto(`/planning?period=${historyId}&shiftGroup=${target.shiftGroupId}&tab=analysis`);
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: "Analysis" })).toBeVisible();
    const swapHeading = page.getByRole("heading", { name: "Shift exchange" });
    await expect(swapHeading).toBeVisible();
    await expect(page.getByRole("heading", { name: "Open and unanswered" })).toBeVisible();
    await expect(page.getByRole("heading", { name: "Swap approvals" })).toBeVisible();
    await expect(page.getByRole("button", { name: "Approve and apply" }).first()).toBeVisible();
    await swapHeading.evaluate((el) => {
      el.scrollIntoView({ block: "start" });
      window.scrollBy(0, -72);
    });
    await page.screenshot({ path: assetPath("planning-analysis-swaps") });

    const complianceHeading = page.getByRole("heading", { name: "Compliance report" });
    await expect(complianceHeading).toBeVisible();
    await expect(page.getByText(/Rule set .+ version \d+/)).toBeVisible();
    await expect(page.getByRole("link", { name: "Download XLSX" })).toBeVisible();
    await complianceHeading.evaluate((el) => {
      el.scrollIntoView({ block: "start" });
      window.scrollBy(0, -72);
    });
    await page.screenshot({ path: assetPath("planning-analysis-compliance") });

    await page.goto(`/hours?period=${historyId}&shiftGroup=${target.shiftGroupId}`);
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: "Hours ledger", level: 1 })).toBeVisible();
    await expect(page.getByText("Contract target", { exact: true })).toBeVisible();
    await expect(page.getByRole("button", { name: "Correct" }).first()).toBeVisible();
    await page.screenshot({ path: assetPath("workbench-hours-ledger") });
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

    await page.getByRole("button", { name: "Edit day" }).first().click();
    await expect(page.getByRole("heading", { name: "Edit day" })).toBeVisible();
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
