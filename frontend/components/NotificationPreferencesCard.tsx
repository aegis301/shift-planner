"use client";

import { useEffect, useState } from "react";
import { Bell } from "lucide-react";
import type { NotificationPreferenceItemUpdate } from "@shift-planner/api-client";

import { Card } from "@/components/Card";
import { useLocale } from "@/components/LocaleProvider";
import { t, type TranslationKey } from "@/lib/i18n";
import {
  useNotificationPreferences,
  useUpdateNotificationPreferences,
} from "@/lib/queries/notifications";

const CATEGORY_LABELS: Record<string, TranslationKey> = {
  marketplace: "notificationsCatMarketplace",
  direct_proposal: "notificationsCatDirectProposal",
  participant_update: "notificationsCatParticipantUpdate",
  approval_request: "notificationsCatApprovalRequest",
  expiry_warning: "notificationsCatExpiryWarning",
};

export function NotificationPreferencesCard({ organizationId }: { organizationId: number }) {
  const { locale } = useLocale();
  const prefsQuery = useNotificationPreferences(organizationId, true);
  const updatePrefs = useUpdateNotificationPreferences(organizationId);
  const [draft, setDraft] = useState<NotificationPreferenceItemUpdate[]>([]);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (prefsQuery.data) {
      setDraft(
        prefsQuery.data.map((p) => ({
          category: p.category,
          in_app_enabled: p.in_app_enabled,
          email_enabled: p.email_enabled,
          delivery_mode: p.delivery_mode,
        }))
      );
    }
  }, [prefsQuery.data]);

  const byCategory = new Map((prefsQuery.data ?? []).map((p) => [p.category, p]));

  async function onSave() {
    setSaved(false);
    setError(null);
    try {
      await updatePrefs.mutateAsync(draft);
      setSaved(true);
    } catch {
      setError(t(locale, "notificationsPrefsError"));
    }
  }

  return (
    <Card>
      <div className="flex items-start gap-4">
        <Bell className="shrink-0 text-teal-700" aria-hidden />
        <div className="min-w-0 flex-1">
          <h2 className="text-xl font-semibold text-ink">{t(locale, "notificationsPrefsTitle")}</h2>
          <p className="mt-1 text-sm text-slate-600">{t(locale, "notificationsPrefsDescription")}</p>
          <div className="mt-4 overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                  <th className="py-2 pr-3">{t(locale, "notificationsPrefsCategory")}</th>
                  <th className="py-2 px-3">{t(locale, "notificationsPrefsInApp")}</th>
                  <th className="py-2 px-3">{t(locale, "notificationsPrefsEmail")}</th>
                  <th className="py-2 pl-3">{t(locale, "notificationsPrefsMode")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {draft.map((row, idx) => {
                  const meta = byCategory.get(row.category);
                  const canDisableInApp = meta?.can_disable_in_app ?? false;
                  const labelKey = CATEGORY_LABELS[row.category];
                  return (
                    <tr key={row.category}>
                      <td className="py-2.5 pr-3 font-medium text-ink">
                        {labelKey ? t(locale, labelKey) : row.category}
                      </td>
                      <td className="py-2.5 px-3">
                        <input
                          type="checkbox"
                          checked={row.in_app_enabled}
                          disabled={!canDisableInApp}
                          title={!canDisableInApp ? t(locale, "notificationsPrefsRequiredHint") : undefined}
                          onChange={(e) => {
                            const checked = e.target.checked;
                            setDraft((prev) =>
                              prev.map((item, i) => (i === idx ? { ...item, in_app_enabled: checked } : item))
                            );
                          }}
                        />
                      </td>
                      <td className="py-2.5 px-3">
                        <input
                          type="checkbox"
                          checked={row.email_enabled}
                          onChange={(e) => {
                            const checked = e.target.checked;
                            setDraft((prev) =>
                              prev.map((item, i) => (i === idx ? { ...item, email_enabled: checked } : item))
                            );
                          }}
                        />
                      </td>
                      <td className="py-2.5 pl-3">
                        <select
                          value={row.delivery_mode}
                          disabled={!row.email_enabled}
                          onChange={(e) => {
                            const mode = e.target.value;
                            setDraft((prev) =>
                              prev.map((item, i) => (i === idx ? { ...item, delivery_mode: mode } : item))
                            );
                          }}
                          className="rounded-md border border-slate-300 bg-white px-2 py-1 text-sm disabled:opacity-50"
                        >
                          <option value="immediate">{t(locale, "notificationsPrefsModeImmediate")}</option>
                          <option value="digest">{t(locale, "notificationsPrefsModeDigest")}</option>
                        </select>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          <p className="mt-2 text-xs text-slate-500">{t(locale, "notificationsPrefsRequiredHint")}</p>
          <div className="mt-4 flex items-center gap-3">
            <button
              type="button"
              onClick={() => void onSave()}
              disabled={updatePrefs.isPending || draft.length === 0}
              className="h-10 rounded-lg bg-ink px-4 text-sm font-semibold text-white disabled:opacity-50"
            >
              {t(locale, "notificationsPrefsSave")}
            </button>
            {saved ? <p className="text-sm text-emerald-800">{t(locale, "notificationsPrefsSaved")}</p> : null}
            {error ? <p className="text-sm text-red-600">{error}</p> : null}
          </div>
        </div>
      </div>
    </Card>
  );
}
