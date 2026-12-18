"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import type {
  NotificationListRead,
  NotificationPreferenceItemUpdate,
  NotificationPreferenceRead,
  NotificationRead,
  UnreadNotificationCountRead,
} from "@shift-planner/api-client";

import { apiFetch } from "@/lib/api";
import { queryKeys } from "@/lib/queryKeys";

export function useNotifications(organizationId: number | null, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.notifications(organizationId ?? 0),
    queryFn: () => apiFetch<NotificationListRead>("/api/v1/notifications"),
    enabled: Boolean(organizationId && enabled),
  });
}

export function useUnreadNotificationCount(organizationId: number | null, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.unreadNotifications(organizationId ?? 0),
    queryFn: () => apiFetch<UnreadNotificationCountRead>("/api/v1/notifications/unread-count"),
    enabled: Boolean(organizationId && enabled),
    refetchInterval: 60_000,
  });
}

export function useMarkNotificationRead(organizationId: number | null) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (notificationId: number) =>
      apiFetch<NotificationRead>(`/api/v1/notifications/${notificationId}/read`, {
        method: "POST",
      }),
    onSuccess: () => {
      if (organizationId) {
        qc.invalidateQueries({ queryKey: queryKeys.notifications(organizationId) });
        qc.invalidateQueries({ queryKey: queryKeys.unreadNotifications(organizationId) });
      }
    },
  });
}

export function useMarkAllNotificationsRead(organizationId: number | null) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () =>
      apiFetch<{ marked_count: number }>("/api/v1/notifications/read-all", {
        method: "POST",
      }),
    onSuccess: () => {
      if (organizationId) {
        qc.invalidateQueries({ queryKey: queryKeys.notifications(organizationId) });
        qc.invalidateQueries({ queryKey: queryKeys.unreadNotifications(organizationId) });
      }
    },
  });
}

export function useDismissNotification(organizationId: number | null) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (notificationId: number) =>
      apiFetch<NotificationRead>(`/api/v1/notifications/${notificationId}/dismiss`, {
        method: "POST",
      }),
    onSuccess: () => {
      if (organizationId) {
        qc.invalidateQueries({ queryKey: queryKeys.notifications(organizationId) });
        qc.invalidateQueries({ queryKey: queryKeys.unreadNotifications(organizationId) });
      }
    },
  });
}

export function useNotificationPreferences(organizationId: number | null, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.notificationPreferences(organizationId ?? 0),
    queryFn: () => apiFetch<NotificationPreferenceRead[]>("/api/v1/notifications/preferences"),
    enabled: Boolean(organizationId && enabled),
  });
}

export function useUpdateNotificationPreferences(organizationId: number | null) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (preferences: NotificationPreferenceItemUpdate[]) =>
      apiFetch<NotificationPreferenceRead[]>("/api/v1/notifications/preferences", {
        method: "PUT",
        body: JSON.stringify({ preferences }),
      }),
    onSuccess: () => {
      if (organizationId) {
        qc.invalidateQueries({ queryKey: queryKeys.notificationPreferences(organizationId) });
      }
    },
  });
}
