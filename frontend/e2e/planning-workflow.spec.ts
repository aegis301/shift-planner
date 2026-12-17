import type { Locator, Page } from "@playwright/test";
import { desktop, expect, plannerAuth, planningTarget, test } from "./fixtures";

type PlanningPeriodRow = {
  id: number;
  year: number;
  month: number;
};

type AssignedCellResult = {
  cell: Locator;
  memberName: string;
};

test.describe("planning workflow", () => {
  test.use({ storageState: plannerAuth, viewport: desktop });

  test("completes a planner workflow across period, shift group, wishes, roster, validation, and analysis", async ({
    page,
    request
  }) => {
    const target = await planningTarget(request);
    const periodsResponse = await request.get("/api/v1/planning-periods");
    expect(periodsResponse.ok()).toBeTruthy();
    const periods = (await periodsResponse.json()) as PlanningPeriodRow[];
    const previousPeriod = periods.find((row) => row.id !== target.periodId);
    expect(previousPeriod).toBeTruthy();

    await page.goto(`/planning?shiftGroup=${target.shiftGroupId}`);

    const contextBar = page.locator("[data-slot='workbench-context-bar']");
    await expect(contextBar).toBeVisible();
    const shiftGroupSelect = contextBar.locator("label", { hasText: "Dienstgruppe" }).locator("select");
    await expect(shiftGroupSelect).toHaveValue(String(target.shiftGroupId));

    const periodSelect = contextBar.locator("label", { hasText: "Planungsmonat" }).locator("select");
    await expect(periodSelect).toBeVisible();
    if (previousPeriod) {
      await periodSelect.selectOption(String(previousPeriod.id));
      await expect(page).toHaveURL(
        new RegExp(`period=${previousPeriod.id}.*shiftGroup=${target.shiftGroupId}|shiftGroup=${target.shiftGroupId}.*period=${previousPeriod.id}`)
      );
    }
    await periodSelect.selectOption(String(target.periodId));
    await expect(page).toHaveURL(
      new RegExp(`period=${target.periodId}.*shiftGroup=${target.shiftGroupId}|shiftGroup=${target.shiftGroupId}.*period=${target.periodId}`)
    );

    await expect(page.getByRole("heading", { name: "Wünsche" })).toBeVisible();
    const wishesGrid = page.getByRole("grid", { name: "Wünsche" });
    await expect(wishesGrid).toBeVisible();
    const firstWishesCell = wishesGrid.locator("[data-wishes-member][data-wishes-date]").first();
    const selectedDate = await firstWishesCell.getAttribute("data-wishes-date");
    const selectedMember = await firstWishesCell.getAttribute("data-wishes-member");
    expect(selectedDate).toBeTruthy();
    expect(selectedMember).toBeTruthy();
    await firstWishesCell.click();
    await expect(page).toHaveURL(new RegExp(`day=${selectedDate}`));
    await expect(page).toHaveURL(new RegExp(`member=${selectedMember}`));
    const wishesInspector = page.locator('[data-split-pane="inspector"]');
    await expect(wishesInspector.getByRole("heading", { name: "Tagesstatus", exact: true })).toBeVisible();
    await expect(wishesInspector).toContainText(selectedDate ?? "");

    await page.getByRole("button", { name: "Finaler Dienstplan" }).click();
    await expect(page).toHaveURL(/tab=roster/);
    await expect(page.getByRole("heading", { name: "Finaler Dienstplan" })).toBeVisible();
    const rosterGrid = page.getByRole("grid", { name: "Dienstplan" });
    await expect(rosterGrid).toBeVisible();
    await expect(page.locator('[data-split-pane="workload"]').getByRole("heading", { name: /Arbeitslast/ })).toBeVisible();

    const validationSummary = page.getByTestId("planning-validation-summary");
    await expect(validationSummary).toBeVisible();
    await expect(validationSummary.getByRole("heading", { name: "Konfliktübersicht" })).toBeVisible();
    const validationCount = page.getByTestId("planning-validation-count");
    await expect(validationCount).toBeVisible();

    const assigned = await inspectAndAssignOpenSlot(page, target.periodId);
    try {
      await expect(assigned.cell).toContainText(assigned.memberName);
      await expect(page).toHaveURL(/slot=\d+/);
      const rosterInspector = page.locator('[data-split-pane="inspector"]');
      await expect(rosterInspector.getByRole("heading", { name: "Kann den Dienst übernehmen" })).toBeVisible();
      await expect(rosterInspector.getByRole("heading", { name: "Blockiert" })).toBeVisible();
      await expect(validationSummary).toBeVisible();
    } finally {
      await clearAssignedCell(page, assigned.cell);
    }

    await page.getByRole("button", { name: "Analyse", exact: true }).click();
    await expect(page).toHaveURL(/tab=analysis/);
    await expect(page).toHaveURL(new RegExp(`period=${target.periodId}`));
    await expect(page).toHaveURL(new RegExp(`shiftGroup=${target.shiftGroupId}`));
    await expect(page.getByRole("heading", { name: "Analyse" })).toBeVisible();
    await expect(validationSummary.getByRole("heading", { name: "Konfliktübersicht" })).toBeVisible();
    await expect(page.getByRole("heading", { name: "Fairness" })).toBeVisible();
    await expect(page.getByRole("columnheader", { name: "Teammitglieder" }).first()).toBeVisible();
    await expect(page.getByRole("heading", { name: "Tauschbörse" })).toBeVisible();
    await expect(page.getByRole("heading", { name: "Offen und unbeantwortet" })).toBeVisible();
    await expect(page.getByRole("heading", { name: "Tausch-Freigaben" })).toBeVisible();
    await expect(page.getByRole("heading", { name: "Solver", exact: true })).toBeVisible();
    await expect(page.getByRole("heading", { name: "Arbeitszeit-Bericht" })).toBeVisible();
    await expect(page.getByText(/Regelwerk .+ Version \d+/)).toBeVisible();
    await expect(page.getByRole("link", { name: "XLSX herunterladen" })).toBeVisible();
    await expect(page.getByRole("link", { name: "PDF herunterladen" })).toBeVisible();
  });

  test("displays validation findings and opens a selected finding in the inspector", async ({ page, request }) => {
    const target = await planningTarget(request);
    const matrixResponse = await request.get(`/api/v1/matrix/${target.periodId}?shift_group_id=${target.shiftGroupId}`);
    expect(matrixResponse.ok()).toBeTruthy();
    const matrix = (await matrixResponse.json()) as { team_members: { id: number }[] };
    const memberId = matrix.team_members[0]?.id;
    expect(memberId).toBeTruthy();

    await page.route(`**/api/v1/validation/${target.periodId}**`, async (route) => {
      if (route.request().method() !== "GET") {
        await route.continue();
        return;
      }
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify([
          {
            code: "ROSTER_CONSECUTIVE_WEEKENDS",
            severity: "warning",
            message: "Consecutive weekend duties",
            team_member_id: memberId,
            date: "2026-10-10",
            details: {
              pairs: [
                {
                  first_weekend_saturday: "2026-10-03",
                  second_weekend_saturday: "2026-10-10"
                }
              ]
            }
          }
        ])
      });
    });

    await page.goto(`/planning?period=${target.periodId}&shiftGroup=${target.shiftGroupId}&tab=roster`);
    const validationSummary = page.getByTestId("planning-validation-summary");
    await expect(validationSummary).toBeVisible();
    await expect(page.getByTestId("planning-validation-count")).toHaveText("1");
    const findingButton = validationSummary.getByRole("button").first();
    await expect(findingButton).toContainText("2026-10-10");
    await findingButton.click();

    await expect(page).toHaveURL(/finding=ROSTER_CONSECUTIVE_WEEKENDS/);
    const inspector = page.locator('[data-split-pane="inspector"]');
    await expect(inspector.getByRole("heading", { name: "Hinweis" })).toBeVisible();
    await expect(inspector).toContainText("ROSTER_CONSECUTIVE_WEEKENDS");
    await expect(inspector).toContainText("Consecutive weekend duties");
  });
});

async function inspectAndAssignOpenSlot(page: Page, periodId: number): Promise<AssignedCellResult> {
  const cells = page.locator('button[aria-haspopup="listbox"]').filter({ has: page.locator("[data-roster-slot]") });
  await expect(cells.first()).toBeVisible();
  const count = await cells.count();
  let attempts = 0;
  for (let index = 0; index < count && attempts < 5; index += 1) {
    const cell = cells.nth(index);
    const current = (await cell.innerText()).replace(/\s+/g, " ").trim();
    if (current !== "—") {
      continue;
    }
    attempts += 1;
    await cell.scrollIntoViewIfNeeded();
    await cell.click();
    const listbox = page.getByRole("listbox");
    await expect(listbox).toBeVisible();
    const options = listbox.getByRole("option");
    const optionCount = Math.min(await options.count(), 6);
    for (let optionIndex = 0; optionIndex < optionCount; optionIndex += 1) {
      const option = options.nth(optionIndex);
      const label = (await option.innerText()).replace(/\s+/g, " ");
      if (label.includes("Konflikt")) {
        continue;
      }
      const memberName = (await option.locator("span.font-medium").innerText()).trim();
      if (!memberName) {
        continue;
      }
      const validationRefreshed = page.waitForResponse(
        (response) =>
          response.url().includes(`/api/v1/validation/${periodId}`) && response.request().method() === "GET",
        { timeout: 10_000 }
      );
      const saved = page.waitForResponse(
        (response) =>
          response.url().includes("/api/v1/roster-matrix/assignments") && response.request().method() === "PUT",
        { timeout: 8_000 }
      );
      await option.click();
      const response = await saved.catch(() => null);
      if (response?.ok()) {
        await validationRefreshed.catch(() => null);
        return { cell, memberName };
      }
      if (await listbox.isHidden()) {
        await cell.click();
        await expect(listbox).toBeVisible();
      }
    }
    await page.keyboard.press("Escape");
  }
  throw new Error("No open roster slot could be assigned");
}

async function clearAssignedCell(page: Page, cell: Locator): Promise<void> {
  await cell.scrollIntoViewIfNeeded();
  await cell.click();
  const listbox = page.getByRole("listbox");
  await expect(listbox).toBeVisible();
  const cleared = page.waitForResponse(
    (response) =>
      response.url().includes("/api/v1/roster-matrix/assignments/clear") && response.request().method() === "POST",
    { timeout: 8_000 }
  );
  await listbox.getByRole("button", { name: "—", exact: true }).click();
  expect((await cleared).ok()).toBeTruthy();
  await expect(cell).toHaveText("—");
}
