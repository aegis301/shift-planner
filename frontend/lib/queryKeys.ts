export type PlanningScope = {
  organizationId: number;
  periodId: string;
  shiftGroupId: string;
  teamMemberPortal: boolean;
};

export const queryKeys = {
  session: () => ["session"] as const,
  deviceSessions: () => ["device-sessions"] as const,
  planningPeriods: (organizationId: number) => ["planning-periods", organizationId] as const,
  shiftGroups: (organizationId: number) => ["shift-groups", organizationId] as const,
  shiftGroupsIncludingInactive: (organizationId: number) => ["shift-groups", organizationId, "all"] as const,
  dayStatuses: (organizationId: number) => ["day-statuses", organizationId] as const,
  organizationHolidays: (organizationId: number) => ["organization-holidays", organizationId] as const,
  wishesMatrix: (organizationId: number, periodId: string, shiftGroupId: string, teamMemberPortal: boolean) =>
    ["wishes-matrix", organizationId, periodId, shiftGroupId, teamMemberPortal] as const,
  wishesMatrixVersion: (organizationId: number, periodId: string, versionId: number) =>
    ["wishes-matrix-version", organizationId, periodId, versionId] as const,
  rosterMatrix: (organizationId: number, periodId: string, shiftGroupId: string, teamMemberPortal: boolean) =>
    ["roster-matrix", organizationId, periodId, shiftGroupId, teamMemberPortal] as const,
  rosterMatrixVersion: (organizationId: number, periodId: string, versionId: number) =>
    ["roster-matrix-version", organizationId, periodId, versionId] as const,
  rosterChangeSets: (organizationId: number, periodId: string, shiftGroupId: string) =>
    ["roster-change-sets", organizationId, periodId, shiftGroupId] as const,
  validation: (organizationId: number, periodId: string, shiftGroupId: string) =>
    ["validation", organizationId, periodId, shiftGroupId] as const,
  fairness: (organizationId: number, periodId: string, shiftGroupId: string) =>
    ["fairness", organizationId, periodId, shiftGroupId] as const,
  solverRuns: (organizationId: number, periodId: string, shiftGroupId: string) =>
    ["solver-runs", organizationId, periodId, shiftGroupId] as const,
  shiftSwaps: (organizationId: number, periodId: string, shiftGroupId: string, scope: string) =>
    ["shift-swaps", organizationId, periodId, shiftGroupId, scope] as const,
  planVersions: (organizationId: number, periodId: string, shiftGroupId: string) =>
    ["plan-versions", organizationId, periodId, shiftGroupId] as const,
  memberDashboard: (organizationId: number, year: number, shiftGroupId: string) =>
    ["member-dashboard", organizationId, year, shiftGroupId] as const,
  memberHome: (organizationId: number) => ["member-home", organizationId] as const,
  memberDuties: (organizationId: number, from: string, to: string) =>
    ["member-duties", organizationId, from, to] as const,
  memberSwaps: (organizationId: number, status: string) => ["member-swaps", organizationId, status] as const,
  complianceReport: (organizationId: number, periodId: string, shiftGroupId: string) =>
    ["compliance-report", organizationId, periodId, shiftGroupId] as const,
  dutyUtilization: (organizationId: number, rosterSlotId: number) =>
    ["duty-utilization", organizationId, rosterSlotId] as const,
  solverConfig: (organizationId: number) => ["solver-config", organizationId] as const,
  notifications: (organizationId: number) => ["notifications", organizationId] as const,
  unreadNotifications: (organizationId: number) => ["notifications-unread", organizationId] as const,
  notificationPreferences: (organizationId: number) =>
    ["notification-preferences", organizationId] as const
};
