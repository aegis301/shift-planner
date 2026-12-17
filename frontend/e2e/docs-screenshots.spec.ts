import fs from "node:fs";
import path from "node:path";
import type { Page } from "@playwright/test";
import {
  desktop,
  expect,
  memberAuth,
  plannerAuth,
  planningPath,
  planningTarget,
  test
} from "./fixtures";

const memberViewport = { width: 375, height: 812 };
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

test.describe("workbench screenshots", () => {
  test.use({ storageState: plannerAuth, viewport: desktop });

  test("captures workbench planning wishes", async ({ page, request }) => {
    const target = await planningTarget(request);
    await page.goto(planningPath(target));
    await ensureEnglishLocale(page);
    await expect(page.getByRole("heading", { name: "Requests" })).toBeVisible();
    await expect(page.getByRole("grid", { name: "Requests" })).toBeVisible();
    await page.screenshot({ path: assetPath("workbench-planning-wishes") });
  });
});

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
});
