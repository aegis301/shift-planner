"use client";

import { useState } from "react";
import { Bell, Check, CheckCheck, X } from "lucide-react";
import type { NotificationRead } from "@shift-planner/api-client";

import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { useLocale } from "@/components/LocaleProvider";
import { t, type Locale, type TranslationKey } from "@/lib/i18n";
import {
  useDismissNotification,
  useMarkAllNotificationsRead,
  useMarkNotificationRead,
  useNotifications,
  useUnreadNotificationCount,
} from "@/lib/queries/notifications";
import { useSessionQuery } from "@/lib/queries/session";

const EVENT_KEYS: Record<string, TranslationKey> = {
  "swap.giveaway_opened": "notificationsEventGiveawayOpened",
  "swap.targeted": "notificationsEventTargeted",
  "swap.claimed": "notificationsEventClaimed",
  "swap.accepted": "notificationsEventAccepted",
  "swap.approval_requested": "notificationsEventApprovalRequested",
  "swap.withdrawn": "notificationsEventWithdrawn",
  "swap.rejected": "notificationsEventRejected",
  "swap.approved": "notificationsEventApproved",
  "swap.applied": "notificationsEventApplied",
  "swap.expiry_warning": "notificationsEventExpiryWarning",
  "swap.expired": "notificationsEventExpired",
};

function formatNotificationText(locale: Locale, item: NotificationRead): string {
  const key = EVENT_KEYS[item.event_type];
  const payload = (item.payload ?? {}) as Record<string, unknown>;
  const shift = typeof payload.shift_label === "string" ? payload.shift_label : "";
  const date = typeof payload.duty_date === "string" ? payload.duty_date : "";
  if (!key) {
    return `${item.event_type} ${shift} ${date}`.trim();
  }
  return t(locale, key).replace("{{shift}}", shift).replace("{{date}}", date);
}

export function NotificationSlot() {
  const { locale } = useLocale();
  const [open, setOpen] = useState(false);
  const session = useSessionQuery();
  const me = session.data;
  const organizationId = me && me.auth_kind === "user" ? me.organization_id : null;

  const unreadQuery = useUnreadNotificationCount(organizationId, Boolean(organizationId));
  const listQuery = useNotifications(organizationId, Boolean(organizationId && open));
  const markRead = useMarkNotificationRead(organizationId);
  const markAllRead = useMarkAllNotificationsRead(organizationId);
  const dismiss = useDismissNotification(organizationId);

  if (!organizationId) {
    return <span data-slot="notifications" className="sr-only" aria-hidden />;
  }

  const unreadCount = unreadQuery.data?.unread_count ?? 0;
  const items = listQuery.data?.items ?? [];

  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger asChild>
        <button
          type="button"
          data-slot="notifications"
          aria-label={
            unreadCount > 0
              ? t(locale, "notificationsUnreadAria").replace("{{count}}", String(unreadCount))
              : t(locale, "notificationsTitle")
          }
          className="relative inline-flex h-10 w-10 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
        >
          <Bell aria-hidden size={18} />
          {unreadCount > 0 ? (
            <span className="absolute -right-1 -top-1 flex h-5 min-w-5 items-center justify-center rounded-full bg-rose-600 px-1 text-[11px] font-bold text-white">
              {unreadCount > 99 ? "99+" : unreadCount}
            </span>
          ) : null}
        </button>
      </PopoverTrigger>
      <PopoverContent align="end" className="w-80 p-0 sm:w-96">
        <div className="flex items-center justify-between border-b border-slate-200 px-3 py-2.5">
          <p className="text-sm font-semibold text-ink">{t(locale, "notificationsTitle")}</p>
          {unreadCount > 0 ? (
            <button
              type="button"
              onClick={() => markAllRead.mutate()}
              disabled={markAllRead.isPending}
              className="inline-flex items-center gap-1 text-xs font-medium text-teal-700 hover:underline disabled:opacity-50"
            >
              <CheckCheck aria-hidden size={14} />
              {t(locale, "notificationsMarkAllRead")}
            </button>
          ) : null}
        </div>
        <div className="max-h-96 overflow-y-auto divide-y divide-slate-100">
          {items.length === 0 ? (
            <p className="px-3 py-6 text-center text-sm text-slate-500">{t(locale, "notificationsEmpty")}</p>
          ) : (
            items.map((item) => {
              const isUnread = !item.read_at;
              return (
                <div
                  key={item.id}
                  className={`flex items-start gap-2 px-3 py-2.5 ${isUnread ? "bg-teal-50/40" : "bg-white"}`}
                >
                  <div className="min-w-0 flex-1">
                    <p className={`text-sm ${isUnread ? "font-semibold text-ink" : "text-slate-700"}`}>
                      {formatNotificationText(locale, item)}
                    </p>
                    <p className="mt-0.5 text-xs text-slate-500">
                      {new Date(item.created_at).toLocaleString(locale === "de" ? "de-DE" : "en-US")}
                    </p>
                  </div>
                  <div className="flex shrink-0 items-center gap-1">
                    {isUnread ? (
                      <button
                        type="button"
                        title={t(locale, "notificationsMarkRead")}
                        aria-label={t(locale, "notificationsMarkRead")}
                        onClick={() => markRead.mutate(item.id)}
                        className="inline-flex h-7 w-7 items-center justify-center rounded text-slate-600 hover:bg-slate-100"
                      >
                        <Check aria-hidden size={14} />
                      </button>
                    ) : null}
                    <button
                      type="button"
                      title={t(locale, "notificationsDismiss")}
                      aria-label={t(locale, "notificationsDismiss")}
                      onClick={() => dismiss.mutate(item.id)}
                      className="inline-flex h-7 w-7 items-center justify-center rounded text-slate-500 hover:bg-slate-100"
                    >
                      <X aria-hidden size={14} />
                    </button>
                  </div>
                </div>
              );
            })
          )}
        </div>
      </PopoverContent>
    </Popover>
  );
}
