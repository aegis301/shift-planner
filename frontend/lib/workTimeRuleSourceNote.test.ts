import { describe, expect, it } from "vitest";
import { t } from "@shift-planner/i18n";
import {
  formatWorkTimeRuleSourceNote,
  stripLegacyUnconfirmedSuffix,
} from "./workTimeRuleSourceNote";

describe("workTimeRuleSourceNote", () => {
  it("strips the legacy German unconfirmed suffix from stored source notes", () => {
    expect(
      stripLegacyUnconfirmedSuffix("§ 7 TV-Ärzte (VKA) — Werte vor Verwendung bestätigen")
    ).toBe("§ 7 TV-Ärzte (VKA)");
    expect(stripLegacyUnconfirmedSuffix("§ 7 TV-Ärzte (TdL)")).toBe("§ 7 TV-Ärzte (TdL)");
  });

  it("renders the translated unconfirmed notice for unconfirmed presets in English and German", () => {
    expect(
      formatWorkTimeRuleSourceNote("§ 7 TV-Ärzte (VKA)", {
        unconfirmed: true,
        unconfirmedLabel: t("en", "workTimePresetUnconfirmedRuleNote"),
      })
    ).toBe("§ 7 TV-Ärzte (VKA) — Confirm values before use");

    expect(
      formatWorkTimeRuleSourceNote("§ 7 TV-Ärzte (VKA)", {
        unconfirmed: true,
        unconfirmedLabel: t("de", "workTimePresetUnconfirmedRuleNote"),
      })
    ).toBe("§ 7 TV-Ärzte (VKA) — Werte vor Verwendung bestätigen");
  });

  it("does not duplicate the notice when a legacy suffix is still present", () => {
    expect(
      formatWorkTimeRuleSourceNote("§ 7 TV-Ärzte (VKA) — Werte vor Verwendung bestätigen", {
        unconfirmed: true,
        unconfirmedLabel: t("en", "workTimePresetUnconfirmedRuleNote"),
      })
    ).toBe("§ 7 TV-Ärzte (VKA) — Confirm values before use");
  });

  it("omits the legacy suffix for already-adopted rule sets", () => {
    expect(
      formatWorkTimeRuleSourceNote("§ 7 TV-Ärzte (VKA) — Werte vor Verwendung bestätigen")
    ).toBe("§ 7 TV-Ärzte (VKA)");
    expect(formatWorkTimeRuleSourceNote("")).toBe("");
  });
});
