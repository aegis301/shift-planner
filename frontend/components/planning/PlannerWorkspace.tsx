"use client";

import { FormEvent, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import {
  AlertTriangle,
  ArrowDown,
  ArrowDownUp,
  ArrowUp,
  BarChart3,
  CalendarCheck,
  Columns3,
  Download,
  Heart,
  LayoutList,
  Plus,
  RotateCw,
  RefreshCw,
  Users,
  ChevronDown,
  Save,
  Sparkles,
  Trash2,
  X
} from "lucide-react";
import { AlertDialog, AlertDialogContent, AlertDialogTitle } from "@/components/ui/alert-dialog";
import { Dialog, DialogContent, DialogTitle } from "@/components/ui/dialog";
import { SplitPane, type SplitPaneItem } from "@/components/ui/SplitPane";
import { PlanningPeriodStatusMenu } from "@/components/PlanningPeriodStatusMenu";
import { PlanVersionPanel } from "@/components/PlanVersionPanel";
import { CommandPalette } from "@/components/workbench/CommandPalette";
import { ContextBar } from "@/components/workbench/ContextBar";
import { Inspector, inspectorAsideClassName } from "@/components/workbench/Inspector";
import { PlanningInspector } from "@/components/workbench/PlanningInspector";
import { ShortcutHelp } from "@/components/workbench/ShortcutHelp";
import { Card, Field, inputClass } from "@/components/Card";
import { PlanningDayStatusLegend } from "@/components/PlanningDayStatusLegend";
import { useLocale, useSession, type MeUser } from "@/components/LocaleProvider";
import { isUserSession } from "@/lib/membershipRouting";
import type { RosterMatrix } from "@/components/RosterMatrixEditor";
import { RosterGrid, type RosterChangeNotice } from "@/components/planning/RosterGrid";
import { WishesGrid } from "@/components/planning/WishesGrid";
import { WishesHistoryProvider } from "@/components/planning/WishesHistory";
import { API_BASE_URL, ApiError, apiFetch } from "@/lib/api";
import { buildMemberWorkloadRows, formatWorkloadPeriodLabel, type TeamMemberWorkloadRow } from "@/lib/rosterWorkload";
import {
  useDayStatusDefinitions,
  useFairness,
  usePlanningOrganizationId,
  usePlanningPeriods,
  useRosterMatrix,
  useShiftGroups,
  useSuggestedPlanVersion,
  useValidation,
  useWishesMatrix
} from "@/lib/queries/planning";
import { invalidateQueryKeys, rosterAssignmentKeys, statusTransitionKeys, wishesEditKeys } from "@/lib/queries/invalidation";
import { writeRosterBundle } from "@/lib/queries/rosterEdit";
import { useRosterAssignmentMutation } from "@/lib/queries/rosterEdit";
import { buildPaletteCommands } from "@/lib/paletteCommands";
import { parseRosterView } from "@/lib/rosterColumns";
import { isTypingTarget } from "@/lib/shortcuts";
import { readWorkbenchSelection, selectionQuery } from "@/lib/workbenchSelection";
import { ComplianceReportPanel } from "@/components/ComplianceReportPanel";
import { FairnessAccountsPanel } from "@/components/FairnessAccountsPanel";
import { SolverGenerateDialog } from "@/components/SolverGenerateDialog";
import { SolverRunPanel } from "@/components/SolverRunPanel";
import { ShiftSwapApprovalQueue } from "@/components/ShiftSwapApprovalQueue";
import { type FairnessAccountsRead } from "@/lib/fairness";
import { type SolverRunRead } from "@/lib/solver";
import { teamMemberPlanningDisplayName } from "@/lib/teamMemberDisplay";
import { labelForPlanningDayStatusCode, type PlanningDayStatusDefinition } from "@/lib/planningDayStatus";
import type { components } from "@/lib/api/schema";
import { t, type Locale, type TranslationKey } from "@/lib/i18n";

type ShiftGroupPlanningStatus = {
  shift_group_id: number;
  status: "draft" | "preliminary" | "published";
  published_at?: string | null;
  working_major_version?: number | null;
  working_minor_version?: number | null;
};

type PlanningPeriod = {
  id: number;
  year: number;
  month: number;
  status: string;
  published_at?: string | null;
  shift_group_statuses?: ShiftGroupPlanningStatus[];
};

type ValidationWarning = {
  code: string;
  severity: "info" | "warning" | "error";
  message: string;
  team_member_id: number | null;
  date: string | null;
  details: Record<string, unknown>;
};

const workbenchPanelClassName = "h-[calc(100dvh-9rem)] min-h-[28rem]";

type PlanningViewMode = "stacked" | "tabs";
type PlanningTab = "wishes" | "roster" | "analysis";
type DestructiveAction =
  | "delete-period"
  | "regenerate-roster"
  | "status-draft"
  | "status-preliminary"
  | "status-published";

type RosterSyncSummary = {
  added_count: number;
  removed_count: number;
  updated_count: number;
  assignments_cleared_count: number;
};

type RosterSyncResponse = {
  matrix: RosterMatrix;
  sync: RosterSyncSummary;
};

type ShiftGroupOption = { id: number; code: string; name: string };

function teamMemberLabel(member: { first_name: string; last_name: string; nickname?: string | null }): string {
  return teamMemberPlanningDisplayName(member);
}

function monthLabel(period: PlanningPeriod | undefined) {
  if (!period) {
    return "";
  }
  return formatWorkloadPeriodLabel(period);
}

function periodStatusLabelKey(status: string): TranslationKey {
  if (status === "published") {
    return "periodStatusPublished";
  }
  if (status === "preliminary") {
    return "periodStatusPreliminary";
  }
  return "periodStatusDraft";
}

function duplicateMemberDayKeysFromWarnings(warnings: ValidationWarning[]): Set<string> {
  const keys = new Set<string>();
  for (const w of warnings) {
    if (w.code !== "ROSTER_MATRIX_DUPLICATE_DAY" || w.team_member_id == null || !w.date) {
      continue;
    }
    keys.add(`${w.team_member_id}:${w.date}`);
  }
  return keys;
}

function PlannerWorkspaceContent() {
  const { locale } = useLocale();
  const { me, loading: sessionLoading } = useSession();
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const currentDate = new Date();
  const queryClient = useQueryClient();
  const organizationId = usePlanningOrganizationId();
  const [periodId, setPeriodId] = useState("");
  const [newYear, setNewYear] = useState(String(currentDate.getFullYear()));
  const [newMonth, setNewMonth] = useState(String(currentDate.getMonth() + 1));
  const [message, setMessage] = useState("");
  const [viewMode, setViewMode] = useState<PlanningViewMode>("tabs");
  const [activeTab, setActiveTab] = useState<PlanningTab>("wishes");
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [helpOpen, setHelpOpen] = useState(false);
  const [inspectorOpen, setInspectorOpen] = useState(true);
  const [changeNotice, setChangeNotice] = useState<RosterChangeNotice | null>(null);
  const pendingGo = useRef(false);
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [isExportModalOpen, setIsExportModalOpen] = useState(false);
  const [destructiveAction, setDestructiveAction] = useState<DestructiveAction | null>(null);
  const [syncRosterConfirmOpen, setSyncRosterConfirmOpen] = useState(false);
  const [periodRosterPreview, setPeriodRosterPreview] = useState<components["schemas"]["PeriodRosterRefreshPreview"] | null>(null);
  const [solverDialogOpen, setSolverDialogOpen] = useState(false);
  const [shiftGroupId, setShiftGroupId] = useState("");
  const [viewingVersionId, setViewingVersionId] = useState<number | null>(null);
  const [versionMajor, setVersionMajor] = useState("");
  const [versionMinor, setVersionMinor] = useState("");
  const [versionNote, setVersionNote] = useState("");
  const [versionMajorUpdate, setVersionMajorUpdate] = useState(false);

  const userMe: MeUser | null = useMemo(() => (me && isUserSession(me) ? me : null), [me]);

  useEffect(() => {
    if (sessionLoading || !me) {
      return;
    }
    if (!isUserSession(me)) {
      router.replace("/onboarding");
    }
  }, [me, router, sessionLoading]);

  const planningUi = Boolean(userMe?.capabilities.planning);
  const adminUi = Boolean(userMe?.capabilities.admin);
  const waitingForPlannerSession = sessionLoading || !userMe;
  const plannerNeedsShiftGroup = userMe?.role === "planner";

  useEffect(() => {
    if (sessionLoading || !userMe) {
      return;
    }
    if (!userMe.capabilities.planning) {
      router.replace(userMe.capabilities.team_member_portal ? "/my" : "/");
    }
  }, [userMe, router, sessionLoading]);

  const shiftGroupQuery = useMemo(
    () => (shiftGroupId ? `?shift_group_id=${encodeURIComponent(shiftGroupId)}` : ""),
    [shiftGroupId]
  );
  const exportQuery = useMemo(() => {
    const params = new URLSearchParams();
    if (shiftGroupId) {
      params.set("shift_group_id", shiftGroupId);
    }
    const query = params.toString();
    return query ? `?${query}` : "";
  }, [shiftGroupId]);
  const exportModalOpen = isExportModalOpen && Boolean(periodId);

  useEffect(() => {
    setShiftGroupId(searchParams.get("shiftGroup") ?? "");
  }, [searchParams]);

  useEffect(() => {
    const fromUrl = searchParams.get("period");
    if (fromUrl) {
      setPeriodId(fromUrl);
    }
  }, [searchParams]);

  const resourcesReady =
    !waitingForPlannerSession &&
    Boolean(periodId) &&
    !(plannerNeedsShiftGroup && !shiftGroupId);
  const periodsQuery = usePlanningPeriods(!waitingForPlannerSession);
  const periods = periodsQuery.data;
  const shiftGroupsQuery = useShiftGroups(Boolean(planningUi && userMe?.capabilities.admin));
  const shiftGroups = userMe?.capabilities.admin
    ? (shiftGroupsQuery.data ?? []).map((group) => ({ id: group.id, code: group.code, name: group.name }))
    : (userMe?.planner_shift_groups ?? []).map((group) => ({ id: group.id, code: group.code, name: group.name }));
  const dayStatusDefinitions = useDayStatusDefinitions(Boolean(userMe)).data ?? [];
  const wishesQuery = useWishesMatrix({
    periodId,
    shiftGroupId,
    teamMemberPortal: false,
    versionId: viewingVersionId,
    enabled: resourcesReady
  });
  const rosterQuery = useRosterMatrix({
    periodId,
    shiftGroupId,
    teamMemberPortal: false,
    versionId: viewingVersionId,
    enabled: resourcesReady
  });
  const validationQuery = useValidation({ periodId, shiftGroupId, enabled: resourcesReady && planningUi });
  const fairnessQuery = useFairness({ periodId, shiftGroupId, enabled: resourcesReady && planningUi });
  const activePeriod = periods?.find((period) => String(period.id) === periodId);
  const rosterMatrix = rosterQuery.data?.matrix ?? null;
  const warnings = (validationQuery.data ?? []).map((warning) => ({
    code: warning.code,
    severity: warning.severity,
    message: warning.message,
    team_member_id: warning.team_member_id ?? null,
    date: warning.date ?? null,
    details: warning.details ?? {}
  }));
  const fairnessAccounts = fairnessQuery.data?.accounts ?? null;
  const fairnessError = fairnessQuery.isError ? t(locale, "fairnessLoadError") : "";
  const groupPlanningStatus =
    rosterMatrix?.shift_group_planning_status ?? wishesQuery.data?.matrix.shift_group_planning_status ?? null;

  const planningScope =
    organizationId != null
      ? {
          organizationId,
          periodId,
          shiftGroupId,
          teamMemberPortal: false
        }
      : null;
  const assignSlot = useRosterAssignmentMutation(planningScope);
  const selection = readWorkbenchSelection(searchParams);
  const rosterView = parseRosterView(searchParams.get("rosterView"));

  function updateRosterView(next: ReturnType<typeof parseRosterView>) {
    const params = new URLSearchParams(searchParams.toString());
    params.set("rosterView", next);
    const qs = params.toString();
    router.replace(qs ? `${pathname}?${qs}` : pathname, { scroll: false });
  }

  function patchSelection(patch: Parameters<typeof selectionQuery>[1]) {
    const qs = selectionQuery(searchParams, patch);
    router.replace(qs ? `${pathname}?${qs}` : pathname, { scroll: false });
  }

  useEffect(() => {
    setActiveTab(selection.tab);
  }, [selection.tab]);

  useEffect(() => {
    if (!periods?.length) {
      return;
    }
    const fromUrl = searchParams.get("period");
    if (fromUrl && periods.some((row) => String(row.id) === fromUrl)) {
      setPeriodId(fromUrl);
      return;
    }
    if (!periodId && periods[0]) {
      setPeriodId(String(periods[0].id));
    }
  }, [periods, periodId, searchParams]);

  const stats = useMemo(() => buildMemberWorkloadRows(rosterMatrix, warnings), [rosterMatrix, warnings]);
  const duplicateMemberDayKeys = useMemo(() => duplicateMemberDayKeysFromWarnings(warnings), [warnings]);
  const duplicateDayWarningsCount = useMemo(
    () => warnings.filter((w) => w.code === "ROSTER_MATRIX_DUPLICATE_DAY").length,
    [warnings]
  );
  const exportBlockedByShiftGroup = plannerNeedsShiftGroup && !shiftGroupId;
  const exportRosterFileReady =
    groupPlanningStatus?.status === "preliminary" || groupPlanningStatus?.status === "published";
  const swapCapabilities = { team_member_portal: Boolean(userMe?.capabilities.team_member_portal) };
  const refreshRosterDisabled =
    !periodId ||
    (plannerNeedsShiftGroup && !shiftGroupId) ||
    groupPlanningStatus?.status === "published";
  const plannerPlanningEditable =
    planningUi &&
    !viewingVersionId &&
    (groupPlanningStatus?.status === "draft" || groupPlanningStatus?.status === "preliminary");
  const wishesEditable = plannerPlanningEditable;
  const wishesReadOnly = !wishesEditable || viewingVersionId != null;
  const wishesReadOnlyReason =
    viewingVersionId != null
      ? t(locale, "wishesVersionReadOnly")
      : groupPlanningStatus?.status === "published"
        ? t(locale, "wishesPublishedReadOnly")
        : "";
  const regenerateRosterDisabled = !periodId || groupPlanningStatus?.status === "published";
  const generateRosterDisabled =
    !periodId ||
    !shiftGroupId ||
    groupPlanningStatus?.status === "published";

  function updateShiftGroup(next: string) {
    setShiftGroupId(next);
    const params = new URLSearchParams(searchParams.toString());
    if (next) {
      params.set("shiftGroup", next);
    } else {
      params.delete("shiftGroup");
    }
    const qs = params.toString();
    router.replace(qs ? `${pathname}?${qs}` : pathname, { scroll: false });
  }

  useEffect(() => {
    if (
      !userMe?.capabilities.planning ||
      userMe.capabilities.admin ||
      !userMe.planner_shift_groups?.length ||
      shiftGroupId
    ) {
      return;
    }
    if (userMe.planner_shift_groups.length === 1) {
      const id = String(userMe.planner_shift_groups[0].id);
      setShiftGroupId(id);
      const params = new URLSearchParams(searchParams.toString());
      params.set("shiftGroup", id);
      router.replace(`${pathname}?${params.toString()}`, { scroll: false });
    }
  }, [userMe, shiftGroupId, pathname, router, searchParams]);

  async function refreshAfterStatusChange() {
    if (!planningScope) {
      return;
    }
    await invalidateQueryKeys(queryClient, statusTransitionKeys(planningScope));
  }

  async function createAndLoadPeriod(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const period = await apiFetch<PlanningPeriod>("/api/v1/planning-periods", {
      method: "POST",
      body: JSON.stringify({ year: Number(newYear), month: Number(newMonth) })
    });
    const nextPeriodId = String(period.id);
    if (organizationId != null) {
      await queryClient.invalidateQueries({ queryKey: ["planning-periods", organizationId] });
    }
    setPeriodId(nextPeriodId);
    setActiveTab("wishes");
    patchSelection({ tab: "wishes" });
    setIsCreateModalOpen(false);
    setMessage(`${t(locale, "saved")}: ${monthLabel(period)}`);
  }

  const suggestTrigger =
    destructiveAction === "status-published"
      ? "status_published"
      : destructiveAction === "status-preliminary"
        ? "status_preliminary"
        : "";
  const suggestedVersion = useSuggestedPlanVersion({
    periodId,
    shiftGroupId,
    trigger: suggestTrigger,
    isMajorUpdate: destructiveAction === "status-preliminary" && groupPlanningStatus?.status === "published" && versionMajorUpdate,
    enabled: suggestTrigger !== ""
  });
  useEffect(() => {
    if (!suggestedVersion.data) {
      return;
    }
    setVersionMajor(String(suggestedVersion.data.major_version));
    setVersionMinor(String(suggestedVersion.data.minor_version));
  }, [suggestedVersion.data]);

  async function confirmDestructiveAction() {
    if (!periodId || !destructiveAction) {
      return;
    }
    const statusQuery = shiftGroupQuery;
    const groupName = shiftGroups.find((g) => String(g.id) === shiftGroupId)?.name;
    const versionBody =
      versionMajor && versionMinor
        ? {
            major_version: Number(versionMajor),
            minor_version: Number(versionMinor),
            note: versionNote.trim() || null,
            is_major_update: versionMajorUpdate
          }
        : { is_major_update: versionMajorUpdate, note: versionNote.trim() || null };
    if (destructiveAction === "status-published") {
      await apiFetch<ShiftGroupPlanningStatus>(`/api/v1/planning-periods/${periodId}/publish${statusQuery}`, {
        method: "POST",
        body: JSON.stringify(versionBody)
      });
      await refreshAfterStatusChange();
      setMessage(
        groupName ? `${t(locale, "periodPublishedGroup")} (${groupName})` : t(locale, "periodPublishedGroup")
      );
    } else if (destructiveAction === "status-preliminary") {
      await apiFetch<ShiftGroupPlanningStatus>(`/api/v1/planning-periods/${periodId}/preliminary${statusQuery}`, {
        method: "POST",
        body: JSON.stringify(versionBody)
      });
      await refreshAfterStatusChange();
      setMessage(
        groupName
          ? `${t(locale, "periodSetPreliminaryGroup")} (${groupName})`
          : t(locale, "periodSetPreliminaryGroup")
      );
    } else if (destructiveAction === "status-draft") {
      await apiFetch<ShiftGroupPlanningStatus>(`/api/v1/planning-periods/${periodId}/draft${statusQuery}`, {
        method: "POST"
      });
      await refreshAfterStatusChange();
      setMessage(
        groupName ? `${t(locale, "periodSetDraftGroup")} (${groupName})` : t(locale, "periodSetDraftGroup")
      );
    } else if (destructiveAction === "regenerate-roster") {
      await apiFetch<RosterMatrix>(`/api/v1/planning-periods/${periodId}/regenerate-roster${statusQuery}`, {
        method: "POST"
      });
      if (planningScope) {
        await invalidateQueryKeys(queryClient, rosterAssignmentKeys(planningScope));
      }
      setMessage(`${t(locale, "saved")}: ${t(locale, "regenerateRoster")}`);
    } else {
      await apiFetch(`/api/v1/planning-periods/${periodId}`, { method: "DELETE" });
      if (organizationId != null) {
        await queryClient.invalidateQueries({ queryKey: ["planning-periods", organizationId] });
        const nextPeriods = queryClient.getQueryData<{ id: number }[]>(["planning-periods", organizationId]) ?? [];
        setPeriodId(nextPeriods[0] ? String(nextPeriods[0].id) : "");
      } else {
        setPeriodId("");
      }
      setActiveTab("wishes");
    patchSelection({ tab: "wishes" });
      setMessage(t(locale, "deletePlanningPeriod"));
    }
    setDestructiveAction(null);
    setVersionNote("");
    setVersionMajorUpdate(false);
  }

  async function confirmSyncRoster() {
    if (!periodId) {
      return;
    }
    const response = await apiFetch<RosterSyncResponse>(
      `/api/v1/planning-periods/${periodId}/sync-roster${shiftGroupQuery}`,
      { method: "POST" }
    );
    if (planningScope) {
      writeRosterBundle(queryClient, planningScope, response.matrix);
      await invalidateQueryKeys(queryClient, wishesEditKeys(planningScope));
    }
    setMessage(
      t(locale, "refreshRosterResult", {
        added: String(response.sync.added_count),
        removed: String(response.sync.removed_count),
        updated: String(response.sync.updated_count)
      })
    );
    setSyncRosterConfirmOpen(false);
  }

  async function openPeriodRosterRefresh() {
    if (!periodId || !shiftGroupId) {
      return;
    }
    try {
      const preview = await apiFetch<components["schemas"]["PeriodRosterRefreshPreview"]>(
        `/api/v1/planning-periods/${periodId}/period-roster/preview${shiftGroupQuery}`
      );
      setPeriodRosterPreview(preview);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : t(locale, "warnings"));
    }
  }

  async function confirmPeriodRosterRefresh() {
    if (!periodId || !shiftGroupId || !planningScope) {
      return;
    }
    try {
      const result = await apiFetch<components["schemas"]["PeriodRosterRefreshResult"]>(
        `/api/v1/planning-periods/${periodId}/period-roster/refresh${shiftGroupQuery}`,
        { method: "POST", body: JSON.stringify({ confirm_removals: true }) }
      );
      await invalidateQueryKeys(queryClient, [...wishesEditKeys(planningScope), ...rosterAssignmentKeys(planningScope)]);
      setMessage(
        t(locale, "periodRosterRefreshResult", { added: String(result.added_count), removed: String(result.removed_count) })
      );
      setPeriodRosterPreview(null);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : t(locale, "warnings"));
    }
  }

  async function handleWishesChanged() {
    if (planningScope) {
      await invalidateQueryKeys(queryClient, wishesEditKeys(planningScope));
    }
  }

  async function handleSolverApplied(applied: SolverRunRead) {
    setSolverDialogOpen(false);
    if (planningScope) {
      await invalidateQueryKeys(queryClient, rosterAssignmentKeys(planningScope));
    }
    if (organizationId != null) {
      await queryClient.invalidateQueries({ queryKey: ["solver-runs", organizationId, periodId, shiftGroupId] });
    }
    setMessage(t(locale, "solverApplied", { count: String((applied.proposed_assignments ?? []).length) }));
  }

  function handleSolverRunChange(next: SolverRunRead) {
    if (organizationId == null) {
      return;
    }
    queryClient.setQueryData(["solver-runs", organizationId, periodId, shiftGroupId], next);
  }

  async function handleSwapApplied() {
    if (planningScope) {
      await invalidateQueryKeys(queryClient, rosterAssignmentKeys(planningScope));
    }
    if (organizationId != null) {
      await queryClient.invalidateQueries({ queryKey: ["shift-swaps", organizationId, periodId, shiftGroupId] });
    }
  }

  const inspectorHost: PlanningTab = viewMode === "stacked" ? "roster" : activeTab;
  const panelsReady = !waitingForPlannerSession && !(plannerNeedsShiftGroup && !shiftGroupId);
  const inspectorInPanel = Boolean(periodId) && panelsReady && inspectorHost !== "analysis";
  const inspectorBody = (
    <PlanningInspector
      locale={locale}
      periodId={periodId}
      shiftGroupId={shiftGroupId}
      slotId={selection.slot}
      memberId={selection.member}
      day={selection.day}
      findingKey={selection.finding}
      roster={rosterMatrix}
      warnings={warnings}
      fairness={fairnessAccounts}
      timeZone={userMe?.organization_timezone ?? "Europe/Berlin"}
      canAssign={plannerPlanningEditable && viewingVersionId == null}
      changeNotice={changeNotice}
      onAssign={(memberId) => {
        if (!plannerPlanningEditable || viewingVersionId != null || !selection.slot) {
          return;
        }
        void assignSlot.mutateAsync({ rosterSlotId: Number(selection.slot), teamMemberId: memberId, manualOverride: false });
      }}
      wishes={wishesQuery.data?.matrix ?? null}
      wishesNotes={wishesQuery.data?.notes ?? []}
      wishesReadOnly={wishesReadOnly}
      onWishesChanged={() => void handleWishesChanged()}
      onSelectDay={(day) => patchSelection({ day, slot: null, finding: null, tab: "wishes" })}
      onSelectMember={(memberId) => patchSelection({ member: memberId, slot: null, finding: null })}
      onSelectSlot={(slotId) => patchSelection({ slot: slotId, tab: "roster", member: null, day: null, finding: null })}
    />
  );
  const inspectorPane: SplitPaneItem = {
    id: "inspector",
    minSize: 320,
    maxSize: 640,
    defaultSize: 400,
    collapsible: true,
    collapsed: !inspectorOpen,
    onCollapsedChange: (collapsed) => setInspectorOpen(!collapsed),
    resizeLabel: t(locale, "splitResizeInspector"),
    className: "overflow-hidden",
    content: (
      <Inspector className="h-full" title={t(locale, "inspectorSlot")}>
        {inspectorBody}
      </Inspector>
    )
  };

  const wishesSection = periodId ? (
    <section className="grid min-w-0 gap-3">
      <div>
        <h2 className="text-xl font-semibold text-ink">{t(locale, "wishesSection")}</h2>
        <p className="mt-1 text-sm text-slate-600">{t(locale, "matrixHelp")}</p>
      </div>
      {waitingForPlannerSession ? null : plannerNeedsShiftGroup && !shiftGroupId ? (
        <p className="text-sm text-amber-800">{t(locale, "selectPlanningShiftGroup")}</p>
      ) : (
        <SplitPane
          className={workbenchPanelClassName}
          layoutKey="planning-wishes"
          panes={[
            {
              id: "grid",
              minSize: 480,
              flex: true,
              className: "overflow-hidden",
              content: (
                <WishesGrid
                  periodId={periodId}
                  readOnly={wishesReadOnly}
                  readOnlyReason={wishesReadOnlyReason}
                  shiftGroupId={shiftGroupId || undefined}
                  versionId={viewingVersionId}
                  selectedDay={selection.day}
                  selectedMemberId={selection.member}
                  onSelectCell={(date, memberId) =>
                    patchSelection({ day: date, member: String(memberId), slot: null, finding: null, tab: "wishes" })
                  }
                />
              )
            },
            ...(inspectorHost === "wishes" ? [inspectorPane] : [])
          ]}
        />
      )}
    </section>
  ) : null;

  const rosterSection = periodId ? (
    <section className="grid min-w-0 gap-3">
      <div>
        <h2 className="text-xl font-semibold text-ink">{t(locale, "rosterSection")}</h2>
        <p className="mt-1 text-sm text-slate-600">{t(locale, "finalRosterHelp")}</p>
      </div>
      {duplicateDayWarningsCount > 0 ? (
        <p className="rounded-lg bg-amber-50 px-3 py-2 text-sm font-medium text-amber-950 ring-1 ring-amber-200">
          {t(locale, "rosterDuplicateDayPlanningHint", { count: String(duplicateDayWarningsCount) })}
        </p>
      ) : null}
      {waitingForPlannerSession ? null : plannerNeedsShiftGroup && !shiftGroupId ? (
        <p className="text-sm text-amber-800">{t(locale, "selectPlanningShiftGroup")}</p>
      ) : (
        <SplitPane
          className={workbenchPanelClassName}
          layoutKey="planning-roster"
          panes={[
            {
              id: "grid",
              minSize: 480,
              flex: true,
              className: "overflow-hidden",
              content: (
                <RosterGrid
                  periodId={periodId}
                  readOnly={!plannerPlanningEditable || viewingVersionId != null}
                  shiftGroupId={shiftGroupId || undefined}
                  view={rosterView}
                  versionId={viewingVersionId}
                  validationWarnings={warnings}
                  duplicateMemberDayKeys={duplicateMemberDayKeys}
                  fairnessAccounts={fairnessAccounts}
                  onNotice={setChangeNotice}
                  onSelectSlot={(slotId) => patchSelection({ slot: String(slotId), tab: "roster", member: null, day: null, finding: null })}
                />
              )
            },
            {
              id: "workload",
              minSize: 260,
              defaultSize: 340,
              collapsible: true,
              collapsedBelow: 1280,
              label: t(locale, "workloadMonthTitle"),
              resizeLabel: t(locale, "splitResizeWorkload"),
              className: "overflow-hidden",
              content: (
                <WorkloadStats
                  rows={stats.rows}
                  unassigned={stats.unassigned}
                  periodLabel={rosterMatrix ? formatWorkloadPeriodLabel(rosterMatrix.planning_period) : ""}
                />
              )
            },
            ...(inspectorHost === "roster" ? [inspectorPane] : [])
          ]}
        />
      )}
    </section>
  ) : null;

  const analysisSection = (
    <section className="grid gap-4">
      <div>
        <h2 className="text-xl font-semibold text-ink">{t(locale, "analysisSection")}</h2>
        <p className="mt-1 text-sm text-slate-600">{t(locale, "analysisHelp")}</p>
      </div>
      {periodId ? <FairnessAccountsPanel accounts={fairnessAccounts} loadError={fairnessError} /> : null}
      <ShiftSwapApprovalQueue
        capabilities={swapCapabilities}
        groupStatus={groupPlanningStatus?.status}
        onApplied={() => void handleSwapApplied()}
        periodId={periodId}
        roster={rosterMatrix}
        shiftGroupId={shiftGroupId}
        teamMemberId={userMe?.team_member_id ?? null}
        variant="planner"
      />
      {periodId ? (
        <SolverRunPanel
          periodId={periodId}
          shiftGroupId={shiftGroupId}
          onApplied={handleSolverApplied}
        />
      ) : null}
      {periodId ? <ComplianceReportPanel periodId={periodId} shiftGroupId={shiftGroupId} /> : null}
    </section>
  );

  const planningConflictSummary =
    periodId && planningUi && !waitingForPlannerSession ? (
      <InlineValidation
        rosterMatrix={rosterMatrix}
        warnings={warnings}
        dayStatusDefinitions={dayStatusDefinitions}
        onSelect={(warning) =>
          patchSelection({
            finding: `${warning.code}|${warning.team_member_id ?? ""}|${warning.date ?? ""}`,
            member: warning.team_member_id != null ? String(warning.team_member_id) : null,
            day: warning.date,
            slot: null
          })
        }
      />
    ) : null;

  useEffect(() => {
    function onKey(event: KeyboardEvent) {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        setPaletteOpen(true);
        return;
      }
      if (isTypingTarget(event.target)) {
        return;
      }
      if (event.key === "?") {
        setHelpOpen(true);
      } else if (event.key === "i") {
        setInspectorOpen((open) => !open);
      } else if (event.key === "Escape") {
        patchSelection({ slot: null, member: null, day: null, finding: null });
      } else if (event.key === "[") {
        shiftPeriod(-1);
      } else if (event.key === "]") {
        shiftPeriod(1);
      } else if (event.key === "g") {
        pendingGo.current = true;
      } else if (pendingGo.current && (event.key === "w" || event.key === "r" || event.key === "a")) {
        pendingGo.current = false;
        const tab = event.key === "r" ? "roster" : event.key === "a" ? "analysis" : "wishes";
        setActiveTab(tab);
        patchSelection({ tab });
      } else {
        pendingGo.current = false;
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  function shiftPeriod(delta: number) {
    const rows = periods ?? [];
    const index = rows.findIndex((period) => String(period.id) === periodId);
    const next = rows[index + delta];
    if (!next) {
      return;
    }
    setPeriodId(String(next.id));
    patchSelection({ period: String(next.id) });
  }

  const palette = buildPaletteCommands({
    isAdmin: adminUi,
    hasPeriod: Boolean(periodId),
    hasShiftGroup: Boolean(shiftGroupId),
    status: groupPlanningStatus?.status ?? null,
    labels: {
      planning: t(locale, "planning"),
      hours: t(locale, "hoursNav"),
      publish: t(locale, "publishPlanningPeriod"),
      preliminary: t(locale, "setPlanningPeriodPreliminary"),
      draft: t(locale, "setPlanningPeriodDraft"),
      solver: t(locale, "solverGenerate"),
      export: t(locale, "exports"),
      deletePeriod: t(locale, "deletePlanningPeriod"),
      adminOnly: t(locale, "paletteReasonAdmin"),
      published: t(locale, "paletteReasonPublished"),
      statusForbidden: t(locale, "paletteReasonStatus"),
      needGroup: t(locale, "paletteReasonNeedGroup"),
      needPeriod: t(locale, "paletteReasonNeedPeriod"),
      sync: t(locale, "refreshRosterFromTemplates"),
      regenerate: t(locale, "regenerateRoster"),
      rosterViewTemplate: t(locale, "rosterViewTemplate"),
      rosterViewDayNight: t(locale, "rosterViewDayNight"),
      rosterViewVariant: t(locale, "rosterViewVariant")
    },
    periods: (periods ?? []).map((period) => ({ id: String(period.id), label: monthLabel(period) })),
    groups: shiftGroups.map((group) => ({ id: String(group.id), label: `${group.name} (${group.code})` })),
    members: (rosterMatrix?.team_members ?? []).map((member) => ({
      id: String(member.id),
      label: teamMemberPlanningDisplayName(member)
    })),
    days: (rosterMatrix?.days ?? []).map((day) => ({ id: day.date, label: day.date })),
    go: (href) => router.push(href),
    selectPeriod: (id) => {
      setPeriodId(id);
      patchSelection({ period: id });
    },
    selectGroup: updateShiftGroup,
    selectMember: (id) => patchSelection({ member: id, slot: null, finding: null }),
    selectDay: (id) => patchSelection({ day: id, slot: null, member: null, finding: null }),
    sync: () => setSyncRosterConfirmOpen(true),
    regenerate: () => setDestructiveAction("regenerate-roster"),
    selectRosterView: updateRosterView,
    publish: () => setDestructiveAction("status-published"),
    preliminary: () => setDestructiveAction("status-preliminary"),
    draft: () => setDestructiveAction("status-draft"),
    solver: () => setSolverDialogOpen(true),
    export: () => setIsExportModalOpen(true),
    deletePeriod: () => setDestructiveAction("delete-period")
  });

  return (
    <WishesHistoryProvider periodId={periodId} readOnly={wishesReadOnly} shiftGroupId={shiftGroupId}>
    <div className="flex min-w-0 items-start gap-4">
    <div className="grid min-w-0 flex-1 gap-6">
      <ContextBar
        locale={locale}
        periods={(periods ?? []).map((period) => ({ id: String(period.id), label: monthLabel(period) }))}
        periodId={periodId}
        onPeriod={(id) => {
          setPeriodId(id);
          patchSelection({ period: id || null });
        }}
        groups={shiftGroups.map((group) => ({ id: String(group.id), label: `${group.name} (${group.code})` }))}
        shiftGroupId={shiftGroupId}
        onShiftGroup={updateShiftGroup}
        allowAllGroups={adminUi}
        status={groupPlanningStatus?.status ?? null}
        statusDisabled={!periodId || !shiftGroupId}
        onStatus={setDestructiveAction}
        versionLabel={
          groupPlanningStatus?.working_major_version != null
            ? `${groupPlanningStatus.working_major_version}.${groupPlanningStatus.working_minor_version ?? 0}`
            : null
        }
        statusReason={wishesReadOnlyReason || null}
        rosterView={rosterView}
        onRosterView={updateRosterView}
      />
      <Card>
        <div className="grid gap-3">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h1 className="text-2xl font-semibold text-ink">{t(locale, "planning")}</h1>
            <div className="flex flex-wrap items-center gap-2">
              {planningUi ? (
                <>
                  {adminUi ? (
                    <button
                      aria-label={t(locale, "createPeriod")}
                      className="mt-5 inline-flex h-10 w-10 items-center justify-center rounded-lg bg-mint text-ink ring-1 ring-mint/60"
                      onClick={() => setIsCreateModalOpen(true)}
                      title={t(locale, "createPeriod")}
                      type="button"
                    >
                      <Plus size={19} />
                    </button>
                  ) : null}
                  <button
                    aria-label={t(locale, "exports")}
                    className="mt-5 inline-flex h-10 w-10 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-700 shadow-sm disabled:cursor-not-allowed disabled:opacity-40"
                    disabled={!periodId}
                    onClick={() => setIsExportModalOpen(true)}
                    title={t(locale, "exports")}
                    type="button"
                  >
                    <Download size={18} />
                  </button>
                  {periodId && shiftGroupId ? (
                    <div className="mt-5">
                      <PlanVersionPanel
                        locale={locale}
                        periodId={periodId}
                        shiftGroupId={shiftGroupId}
                        status={groupPlanningStatus?.status ?? null}
                        viewingVersionId={viewingVersionId}
                        onViewVersion={setViewingVersionId}
                      />
                    </div>
                  ) : null}
                  <button
                    aria-label={t(locale, "refreshRosterFromTemplates")}
                    className="mt-5 inline-flex h-10 w-10 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-700 shadow-sm disabled:cursor-not-allowed disabled:opacity-40"
                    disabled={refreshRosterDisabled}
                    onClick={() => setSyncRosterConfirmOpen(true)}
                    title={
                      groupPlanningStatus?.status === "published"
                        ? t(locale, "refreshRosterPublishedBlocked")
                        : t(locale, "refreshRosterFromTemplates")
                    }
                    type="button"
                  >
                    <RefreshCw size={18} />
                  </button>
                  <button
                    aria-label={t(locale, "periodRosterRefresh")}
                    className="mt-5 inline-flex h-10 w-10 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-700 shadow-sm disabled:cursor-not-allowed disabled:opacity-40"
                    disabled={!periodId || !shiftGroupId || groupPlanningStatus?.status === "published"}
                    onClick={() => void openPeriodRosterRefresh()}
                    title={
                      groupPlanningStatus?.status === "published"
                        ? t(locale, "refreshRosterPublishedBlocked")
                        : t(locale, "periodRosterRefresh")
                    }
                    type="button"
                  >
                    <Users size={18} />
                  </button>
                  <button
                    aria-label={t(locale, "regenerateRoster")}
                    className="mt-5 inline-flex h-10 w-10 items-center justify-center rounded-lg border border-amber-200 bg-amber-50 text-amber-800 shadow-sm disabled:cursor-not-allowed disabled:opacity-40"
                    disabled={regenerateRosterDisabled}
                    onClick={() => setDestructiveAction("regenerate-roster")}
                    title={t(locale, "regenerateRoster")}
                    type="button"
                  >
                    <RotateCw size={18} />
                  </button>
                  <button
                    aria-label={t(locale, "solverGenerate")}
                    className="mt-5 inline-flex h-10 w-10 items-center justify-center rounded-lg border border-mint/40 bg-mint/10 text-ink shadow-sm disabled:cursor-not-allowed disabled:opacity-40"
                    disabled={generateRosterDisabled}
                    onClick={() => setSolverDialogOpen(true)}
                    title={
                      groupPlanningStatus?.status === "published"
                        ? t(locale, "solverGeneratePublishedBlocked")
                        : t(locale, "solverGenerate")
                    }
                    type="button"
                  >
                    <Sparkles size={18} />
                  </button>
                  {adminUi ? (
                    <button
                      aria-label={t(locale, "deletePlanningPeriod")}
                      className="mt-5 inline-flex h-10 w-10 items-center justify-center rounded-lg border border-rose-200 bg-rose-50 text-rose-700 shadow-sm disabled:cursor-not-allowed disabled:opacity-40"
                      disabled={!periodId}
                      onClick={() => setDestructiveAction("delete-period")}
                      title={t(locale, "deletePlanningPeriod")}
                      type="button"
                    >
                      <Trash2 size={18} />
                    </button>
                  ) : null}
                  <div className="mt-5 inline-flex rounded-lg border border-slate-200 bg-white p-1 shadow-sm">
                    <button
                      aria-label={t(locale, "stackedView")}
                      className={`inline-flex h-8 w-9 items-center justify-center rounded-md text-sm font-semibold ${viewMode === "stacked" ? "bg-ink text-white" : "text-slate-600"}`}
                      onClick={() => setViewMode("stacked")}
                      title={t(locale, "stackedView")}
                      type="button"
                    >
                      <LayoutList size={17} />
                    </button>
                    <button
                      aria-label={t(locale, "tabbedView")}
                      className={`inline-flex h-8 w-9 items-center justify-center rounded-md text-sm font-semibold ${viewMode === "tabs" ? "bg-ink text-white" : "text-slate-600"}`}
                      onClick={() => setViewMode("tabs")}
                      title={t(locale, "tabbedView")}
                      type="button"
                    >
                      <Columns3 size={17} />
                    </button>
                  </div>
                </>
              ) : null}
            </div>
          </div>
          <details className="group rounded-lg border border-slate-200 bg-slate-50/60">
            <summary className="flex cursor-pointer list-none items-center justify-between gap-3 px-3 py-2.5 text-sm [&::-webkit-details-marker]:hidden">
              <div className="flex min-w-0 flex-wrap items-center gap-2 text-slate-600">
                {activePeriod ? (
                  <>
                    <span className="font-medium text-slate-700">
                      {t(locale, "selectedMonth")}: {monthLabel(activePeriod)}
                    </span>
                    {groupPlanningStatus ? (
                      <span
                        className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ring-1 ${
                          groupPlanningStatus.status === "published"
                            ? "bg-emerald-50 text-emerald-900 ring-emerald-200"
                            : groupPlanningStatus.status === "preliminary"
                              ? "bg-sky-50 text-sky-900 ring-sky-200"
                              : "bg-amber-50 text-amber-900 ring-amber-200"
                        }`}
                      >
                        {t(locale, periodStatusLabelKey(groupPlanningStatus.status))}
                      </span>
                    ) : shiftGroupId ? null : (
                      <span className="text-xs text-slate-500">{t(locale, "planningPeriodStatusSelectGroup")}</span>
                    )}
                    {message ? (
                      <span className="truncate text-xs font-medium text-emerald-700">{message}</span>
                    ) : null}
                  </>
                ) : (
                  <span className="text-slate-500">{t(locale, "planningToolbarDetailsHint")}</span>
                )}
              </div>
              <span className="inline-flex shrink-0 items-center gap-1 text-xs font-semibold text-slate-500">
                {t(locale, "details")}
                <ChevronDown size={14} className="transition group-open:rotate-180" aria-hidden />
              </span>
            </summary>
            <div className="grid gap-3 border-t border-slate-200 px-3 py-3">
              {message ? <p className="text-sm text-emerald-700">{message}</p> : null}
              <PlanningDayStatusLegend locale={locale} definitions={dayStatusDefinitions} />
            </div>
          </details>
        </div>
      </Card>

      <Dialog open={isCreateModalOpen} onOpenChange={(next) => { if (!next) setIsCreateModalOpen(false); }}>
        <DialogContent className="max-w-md" aria-labelledby="create-period-title">
          <div>
            <div className="mb-4 flex items-center justify-between gap-3">
              <DialogTitle id="create-period-title">{t(locale, "createPeriod")}</DialogTitle>
              <button
                aria-label={t(locale, "close")}
                className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-600"
                onClick={() => setIsCreateModalOpen(false)}
                type="button"
              >
                <X size={17} />
              </button>
            </div>
            <form className="grid gap-4 sm:grid-cols-2" onSubmit={createAndLoadPeriod}>
              <Field label={t(locale, "year")}>
                <input className={inputClass} value={newYear} onChange={(event) => setNewYear(event.target.value)} type="number" min="2020" max="2100" />
              </Field>
              <Field label={t(locale, "month")}>
                <input className={inputClass} value={newMonth} onChange={(event) => setNewMonth(event.target.value)} type="number" min="1" max="12" />
              </Field>
              <button className="inline-flex h-11 items-center justify-center gap-2 rounded-lg bg-mint px-4 text-sm font-semibold text-ink sm:col-span-2">
                <Save size={17} />
                {t(locale, "createAndLoadPeriod")}
              </button>
            </form>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={exportModalOpen} onOpenChange={(next) => { if (!next) setIsExportModalOpen(false); }}>
        <DialogContent className="max-w-md" aria-labelledby="export-title">
          <div>
            <div className="mb-4 flex items-center justify-between gap-3">
              <DialogTitle id="export-title">{t(locale, "exports")}</DialogTitle>
              <button
                aria-label={t(locale, "close")}
                className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-600"
                onClick={() => setIsExportModalOpen(false)}
                type="button"
              >
                <X size={17} />
              </button>
            </div>
            <div className="grid gap-3">
              {planningUi && periodId ? (
                <>
                  <a
                    className={`inline-flex h-11 items-center justify-center gap-2 rounded-lg border border-slate-200 bg-white px-4 text-sm font-semibold text-slate-700 ${
                      exportBlockedByShiftGroup ? "pointer-events-none opacity-40" : ""
                    }`}
                    href={`${API_BASE_URL}/api/v1/exports/matrix/${periodId}.csv${shiftGroupQuery}`}
                  >
                    <Download size={17} />
                    {t(locale, "wishesCsvExport")}
                  </a>
                  <a
                    className={`inline-flex h-11 items-center justify-center gap-2 rounded-lg border border-slate-200 bg-white px-4 text-sm font-semibold text-slate-700 ${
                      exportBlockedByShiftGroup ? "pointer-events-none opacity-40" : ""
                    }`}
                    href={`${API_BASE_URL}/api/v1/exports/roster-matrix/${periodId}.csv${shiftGroupQuery}`}
                  >
                    <Download size={17} />
                    {t(locale, "rosterCsvExport")}
                  </a>
                </>
              ) : null}
              {periodId ? (
                <>
                  <a
                    className={`inline-flex h-11 items-center justify-center gap-2 rounded-lg border border-slate-200 bg-white px-4 text-sm font-semibold text-slate-700 ${
                      exportBlockedByShiftGroup || !exportRosterFileReady ? "pointer-events-none opacity-40" : ""
                    }`}
                    href={`${API_BASE_URL}/api/v1/exports/roster-matrix/${periodId}.xlsx${exportQuery}`}
                  >
                    <Download size={17} />
                    {t(locale, "rosterXlsxExport")}
                  </a>
                  <a
                    className={`inline-flex h-11 items-center justify-center gap-2 rounded-lg border border-slate-200 bg-white px-4 text-sm font-semibold text-slate-700 ${
                      exportBlockedByShiftGroup || !exportRosterFileReady ? "pointer-events-none opacity-40" : ""
                    }`}
                    href={`${API_BASE_URL}/api/v1/exports/roster-matrix/${periodId}.pdf${exportQuery}`}
                  >
                    <Download size={17} />
                    {t(locale, "rosterPdfExport")}
                  </a>
                </>
              ) : null}
              {periodId && !exportRosterFileReady ? (
                <p className="text-xs text-slate-500">{t(locale, "exportRosterFileReadyHint")}</p>
              ) : null}
            </div>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={periodRosterPreview != null} onOpenChange={(next) => { if (!next) setPeriodRosterPreview(null); }}>
        <DialogContent className="max-w-lg" aria-labelledby="period-roster-title">
          <DialogTitle id="period-roster-title">{t(locale, "periodRosterRefreshTitle")}</DialogTitle>
          <p className="mt-2 text-sm text-slate-600">{t(locale, "periodRosterRefreshHelp")}</p>
          {periodRosterPreview && periodRosterPreview.added.length === 0 && periodRosterPreview.removed.length === 0 ? (
            <p className="mt-3 text-sm text-slate-600">{t(locale, "periodRosterRefreshEmpty")}</p>
          ) : null}
          {periodRosterPreview && periodRosterPreview.added.length > 0 ? (
            <div className="mt-3">
              <h3 className="text-sm font-semibold text-ink">{t(locale, "periodRosterRefreshAdded")}</h3>
              <ul className="mt-1 text-sm text-slate-700">
                {periodRosterPreview.added.map((row) => (
                  <li key={row.team_member_id}>{row.display_name}</li>
                ))}
              </ul>
            </div>
          ) : null}
          {periodRosterPreview && periodRosterPreview.removed.length > 0 ? (
            <div className="mt-3">
              <h3 className="text-sm font-semibold text-ink">{t(locale, "periodRosterRefreshRemoved")}</h3>
              <ul className="mt-1 grid gap-2 text-sm text-slate-700">
                {periodRosterPreview.removed.map((row) => (
                  <li key={row.team_member_id}>
                    <span className="font-medium">{row.display_name}</span>
                    {row.wishes + row.intents + row.notes + row.assignments > 0 ? (
                      <span className="mt-0.5 block text-amber-900">
                        {t(locale, "periodRosterRefreshDrops", {
                          wishes: String(row.wishes),
                          intents: String(row.intents),
                          notes: String(row.notes),
                          assignments: String(row.assignments)
                        })}
                      </span>
                    ) : null}
                  </li>
                ))}
              </ul>
            </div>
          ) : null}
          <div className="mt-4 flex justify-end gap-2">
            <button className="h-10 rounded-lg border border-slate-200 px-3 text-sm" type="button" onClick={() => setPeriodRosterPreview(null)}>
              {t(locale, "close")}
            </button>
            <button
              className="h-10 rounded-lg bg-ink px-3 text-sm font-semibold text-white disabled:opacity-40"
              disabled={!periodRosterPreview || (periodRosterPreview.added.length === 0 && periodRosterPreview.removed.length === 0)}
              type="button"
              onClick={() => void confirmPeriodRosterRefresh()}
            >
              {t(locale, "confirm")}
            </button>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={syncRosterConfirmOpen} onOpenChange={(next) => { if (!next) setSyncRosterConfirmOpen(false); }}>
        <DialogContent className="max-w-md" aria-labelledby="sync-roster-title">
          <div>
            <div className="mb-4 flex items-start justify-between gap-3">
              <div>
                <DialogTitle id="sync-roster-title">
                  {t(locale, "refreshRosterConfirmTitle")}
                </DialogTitle>
                <p className="mt-2 text-sm text-slate-600">{t(locale, "refreshRosterConfirmBody")}</p>
              </div>
              <button
                aria-label={t(locale, "close")}
                className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-600"
                onClick={() => setSyncRosterConfirmOpen(false)}
                type="button"
              >
                <X size={17} />
              </button>
            </div>
            <div className="mt-5 flex flex-wrap justify-end gap-2">
              <button
                className="inline-flex h-10 items-center justify-center rounded-lg border border-slate-200 bg-white px-4 text-sm font-semibold text-slate-700"
                onClick={() => setSyncRosterConfirmOpen(false)}
                type="button"
              >
                {t(locale, "close")}
              </button>
              <button
                className="inline-flex h-10 items-center justify-center gap-2 rounded-lg bg-ink px-4 text-sm font-semibold text-white"
                onClick={confirmSyncRoster}
                type="button"
              >
                <RefreshCw size={16} />
                {t(locale, "refresh")}
              </button>
            </div>
          </div>
        </DialogContent>
      </Dialog>

      {planningUi && periodId ? (
        <SolverGenerateDialog
          locale={locale}
          open={solverDialogOpen}
          periodId={periodId}
          shiftGroupId={shiftGroupId}
          onClose={() => setSolverDialogOpen(false)}
          onApplied={(run) => {
            void handleSolverApplied(run);
          }}
          onRunChange={handleSolverRunChange}
        />
      ) : null}

      <AlertDialog open={destructiveAction != null} onOpenChange={(next) => { if (!next) setDestructiveAction(null); }}>
        <AlertDialogContent aria-labelledby="destructive-title">
          <div>
            <div className="mb-4 flex items-start justify-between gap-3">
              <div className="flex gap-3">
                <span className="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-rose-50 text-rose-700 ring-1 ring-rose-200">
                  <AlertTriangle size={19} />
                </span>
                <div>
                  <AlertDialogTitle id="destructive-title">
                    {destructiveAction === "delete-period"
                      ? t(locale, "deletePlanningPeriod")
                      : destructiveAction === "status-published"
                        ? t(locale, "publishPlanningPeriod")
                        : destructiveAction === "status-preliminary"
                          ? t(locale, "setPlanningPeriodPreliminary")
                          : destructiveAction === "status-draft"
                            ? t(locale, "setPlanningPeriodDraft")
                        : t(locale, "regenerateRoster")}
                  </AlertDialogTitle>
                  <p className="mt-1 text-sm text-slate-600">{t(locale, "destructiveAction")}</p>
                </div>
              </div>
              <button
                aria-label={t(locale, "close")}
                className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-600"
                onClick={() => setDestructiveAction(null)}
                type="button"
              >
                <X size={17} />
              </button>
            </div>
            <p
              className={`rounded-lg p-3 text-sm ring-1 ${
                destructiveAction === "status-published" || destructiveAction === "status-preliminary" || destructiveAction === "status-draft"
                  ? "bg-emerald-50 text-emerald-950 ring-emerald-100"
                  : "bg-rose-50 text-rose-900 ring-rose-100"
              }`}
            >
              {destructiveAction === "delete-period"
                ? t(locale, "deletePlanningPeriodWarning")
                : destructiveAction === "status-published"
                  ? t(locale, "publishPlanningPeriodConfirm")
                  : destructiveAction === "status-preliminary"
                    ? groupPlanningStatus?.status === "published"
                      ? t(locale, "setPlanningPeriodPreliminaryReopenConfirm")
                      : t(locale, "setPlanningPeriodPreliminaryConfirm")
                    : destructiveAction === "status-draft"
                      ? t(locale, "setPlanningPeriodDraftConfirm")
                  : t(locale, "regenerateRosterWarning")}
            </p>
            {destructiveAction === "status-published" || destructiveAction === "status-preliminary" ? (
              <div className="mt-4 grid gap-3 rounded-lg border border-slate-200 p-3">
                <p className="text-sm font-medium text-slate-800">{t(locale, "planVersionTransitionLabel")}</p>
                <div className="grid grid-cols-2 gap-3">
                  <label className="grid gap-1 text-sm">
                    <span>{t(locale, "planVersionMajor")}</span>
                    <input
                      value={versionMajor}
                      onChange={(event) => setVersionMajor(event.target.value)}
                      className="rounded-lg border border-slate-200 px-3 py-2"
                    />
                  </label>
                  <label className="grid gap-1 text-sm">
                    <span>{t(locale, "planVersionMinor")}</span>
                    <input
                      value={versionMinor}
                      onChange={(event) => setVersionMinor(event.target.value)}
                      className="rounded-lg border border-slate-200 px-3 py-2"
                    />
                  </label>
                </div>
                {destructiveAction === "status-preliminary" && groupPlanningStatus?.status === "published" ? (
                  <label className="inline-flex items-center gap-2 text-sm text-slate-800">
                    <input
                      type="checkbox"
                      checked={versionMajorUpdate}
                      onChange={(event) => setVersionMajorUpdate(event.target.checked)}
                    />
                    {t(locale, "planVersionMajorUpdate")}
                  </label>
                ) : null}
                <label className="grid gap-1 text-sm">
                  <span>{t(locale, "planVersionNote")}</span>
                  <textarea
                    value={versionNote}
                    onChange={(event) => setVersionNote(event.target.value)}
                    className="min-h-16 rounded-lg border border-slate-200 px-3 py-2"
                  />
                </label>
              </div>
            ) : null}
            {destructiveAction === "status-published" ? (
              <p className="mt-3 text-sm text-slate-700">{t(locale, "planVersionPublishedReadOnly")}</p>
            ) : null}
            <div className="mt-5 flex flex-wrap justify-end gap-2">
              <button
                className="inline-flex h-10 items-center justify-center rounded-lg border border-slate-200 bg-white px-4 text-sm font-semibold text-slate-700"
                onClick={() => setDestructiveAction(null)}
                type="button"
              >
                {t(locale, "close")}
              </button>
              <button
                className={`inline-flex h-10 items-center justify-center gap-2 rounded-lg px-4 text-sm font-semibold text-white ${
                  destructiveAction === "status-published" || destructiveAction === "status-preliminary" || destructiveAction === "status-draft"
                    ? "bg-emerald-700"
                    : "bg-rose-700"
                }`}
                onClick={confirmDestructiveAction}
                type="button"
              >
                {destructiveAction === "delete-period" ? (
                  <Trash2 size={16} />
                ) : destructiveAction === "status-published" || destructiveAction === "status-preliminary" || destructiveAction === "status-draft" ? (
                  <CalendarCheck size={16} />
                ) : (
                  <RotateCw size={16} />
                )}
                {t(locale, "confirm")}
              </button>
            </div>
          </div>
        </AlertDialogContent>
      </AlertDialog>

      {waitingForPlannerSession ? (
        <Card>
          <p className="text-sm text-slate-600">{t(locale, "planningSessionLoading")}</p>
        </Card>
      ) : periodId ? (
        viewMode === "stacked" ? (
          <>
            {wishesSection}
            {planningConflictSummary}
            {rosterSection}
            {analysisSection}
          </>
        ) : (
          <div className="grid gap-5">
            <div className="flex gap-2 overflow-x-auto rounded-lg border border-slate-200 bg-white p-1 shadow-sm">
              {([
                ["wishes", "wishesSection", Heart],
                ["roster", "rosterSection", CalendarCheck],
                ["analysis", "analysisSection", BarChart3]
              ] as const).map(([tab, label, Icon]) => (
                <button
                  key={tab}
                  aria-label={t(locale, label)}
                  className={`inline-flex h-10 w-12 shrink-0 items-center justify-center rounded-md text-sm font-semibold ${activeTab === tab ? "bg-ink text-white" : "text-slate-600"}`}
                  onClick={() => {
                    setActiveTab(tab);
                    patchSelection({ tab });
                  }}
                  title={t(locale, label)}
                  type="button"
                >
                  <Icon size={19} />
                </button>
              ))}
            </div>
            {activeTab === "wishes" ? wishesSection : null}
            {activeTab === "roster" ? (
              <>
                {planningConflictSummary}
                {rosterSection}
              </>
            ) : null}
            {activeTab === "analysis" ? (
              <>
                {planningConflictSummary}
                {analysisSection}
              </>
            ) : null}
          </div>
        )
      ) : (
        <Card>
          <p className="text-sm text-slate-500">{t(locale, "noPlanningPeriodSelected")}</p>
        </Card>
      )}
    </div>
      {inspectorOpen && !inspectorInPanel ? (
        <Inspector className={inspectorAsideClassName} title={t(locale, "inspectorSlot")}>
          {inspectorBody}
        </Inspector>
      ) : null}
      <CommandPalette locale={locale} open={paletteOpen} commands={palette} onOpenChange={setPaletteOpen} />
      <ShortcutHelp locale={locale} open={helpOpen} onOpenChange={setHelpOpen} />
    </div>
    </WishesHistoryProvider>
  );
}

function summarizeRosterSlot(slot: RosterMatrix["slots"][number], locale: Locale): string {
  const name = slot.template_name;
  const base = name || slot.label || slot.template_code || `#${slot.id}`;
  return slot.variant_label ? `${base} (${slot.variant_label})` : base;
}

function shiftVariantLabelFromMatrix(matrix: RosterMatrix, variantId: number, locale: Locale): string {
  const slot = matrix.slots.find((row) => row.shift_variant_id === variantId);
  if (slot) {
    return summarizeRosterSlot(slot, locale);
  }
  return `#${variantId}`;
}

const PROPERTY_REQ_OP_KEYS: Record<string, TranslationKey> = {
  eq: "propertyReqOpEq",
  neq: "propertyReqOpNeq",
  gte: "propertyReqOpGte",
  lte: "propertyReqOpLte",
  before: "propertyReqOpBefore",
  after: "propertyReqOpAfter",
  contains: "propertyReqOpContains",
  one_of: "propertyReqOpOneOf",
  contains_all: "propertyReqOpContainsAll",
  contains_any: "propertyReqOpContainsAny",
  eq_set: "propertyReqOpEqSet"
};

function formatPropertyRequirementValue(value: unknown, locale: Locale): string {
  if (value === null || value === undefined) {
    return t(locale, "emptyValue");
  }
  if (Array.isArray(value)) {
    return value.map((item) => String(item)).join(", ");
  }
  return String(value);
}

function teamMemberPropertyViolationDetailText(warning: ValidationWarning, locale: Locale): string {
  const raw = warning.details?.violations;
  if (!Array.isArray(raw) || !raw.length) {
    return t(locale, "validationDetailConstraintTeamMemberProperties");
  }
  const lines: string[] = [];
  for (const item of raw) {
    if (!item || typeof item !== "object") {
      continue;
    }
    const row = item as Record<string, unknown>;
    const property = String(row.property_name ?? "—");
    const op = typeof row.op === "string" ? row.op : "";
    const opKey = PROPERTY_REQ_OP_KEYS[op];
    const opLabel = opKey ? t(locale, opKey) : op;
    const required = formatPropertyRequirementValue(row.required_value, locale);
    if (row.missing === true) {
      lines.push(t(locale, "validationDetailPropertyViolationMissing", { property, op: opLabel, required }));
    } else {
      const actual = formatPropertyRequirementValue(row.actual_value, locale);
      lines.push(t(locale, "validationDetailPropertyViolationMismatch", { property, op: opLabel, required, actual }));
    }
  }
  if (!lines.length) {
    return t(locale, "validationDetailConstraintTeamMemberProperties");
  }
  return lines.join(" · ");
}

function shiftTypeLabelForMaxAssignmentsWarning(warning: ValidationWarning, matrix: RosterMatrix, locale: Locale): string {
  const templateId = warning.details?.shift_template_id;
  if (typeof templateId === "number") {
    const summary = matrix.shift_templates?.find((row) => row.id === templateId);
    if (summary) {
      const name = summary.name;
      const label = name.trim() || summary.code;
      return `${label} (${summary.code})`;
    }
  }
  const slotIds = warning.details?.violating_roster_slot_ids as number[] | undefined;
  const firstSlotId = Array.isArray(slotIds) && slotIds.length ? slotIds[0] : undefined;
  const slot =
    typeof firstSlotId === "number" ? matrix.slots.find((row) => row.id === firstSlotId) : undefined;
  if (slot) {
    return summarizeRosterSlot(slot, locale);
  }
  return "—";
}

function validationWarningDetailText(
  warning: ValidationWarning,
  matrix: RosterMatrix | null,
  locale: Locale,
  dayStatusDefinitions: PlanningDayStatusDefinition[]
): string | null {
  if (!matrix) {
    return null;
  }
  if (warning.code === "ROSTER_MATRIX_DUPLICATE_DAY") {
    const ids = (warning.details?.roster_slot_ids as number[] | undefined) ?? [];
    const labels = ids
      .map((id) => matrix.slots.find((slot) => slot.id === id))
      .filter((slot): slot is NonNullable<typeof slot> => Boolean(slot))
      .map((slot) => summarizeRosterSlot(slot, locale));
    const count = (warning.details?.count as number | undefined) ?? labels.length;
    const slotsText = labels.length ? labels.join(" · ") : ids.map(String).join(", ");
    if (!slotsText) {
      return null;
    }
    return t(locale, "validationDetailDuplicateDay", { count: String(count), slots: slotsText });
  }
  if (warning.code === "ROSTER_MATRIX_UNAVAILABLE_OVERLAP" || warning.code === "ROSTER_MATRIX_UNAVAILABLE_CONFLICT") {
    const st = String(warning.details?.unavailable_status ?? "");
    const wishLabel = labelForPlanningDayStatusCode(st, dayStatusDefinitions, locale);
    const slotId = warning.details?.roster_slot_id as number | undefined;
    const slot = slotId != null ? matrix.slots.find((s) => s.id === slotId) : undefined;
    const slotLabel = slot ? summarizeRosterSlot(slot, locale) : "—";
    const overlapDays = (warning.details?.overlap_days as string[] | undefined) ?? [];
    if (overlapDays.length > 1) {
      return t(locale, "validationDetailUnavailableOverlap", {
        wish: wishLabel,
        slot: slotLabel,
        days: overlapDays.join(", ")
      });
    }
    return t(locale, "validationDetailUnavailable", { wish: wishLabel, slot: slotLabel });
  }
  if (warning.code === "ROSTER_TEMPLATE_NO_GO_CONFLICT") {
    const slotId = warning.details?.roster_slot_id as number | undefined;
    const slot = slotId != null ? matrix.slots.find((s) => s.id === slotId) : undefined;
    const slotLabel = slot ? summarizeRosterSlot(slot, locale) : "—";
    return t(locale, "validationDetailNoGo", { slot: slotLabel });
  }
  if (warning.code === "ROSTER_CONSTRAINT_SAME_DAY") {
    const ids = (warning.details?.conflicting_roster_slot_ids as number[] | undefined) ?? [];
    const labels = ids
      .map((id) => matrix.slots.find((slot) => slot.id === id))
      .filter((slot): slot is NonNullable<typeof slot> => Boolean(slot))
      .map((slot) => summarizeRosterSlot(slot, locale));
    const slotsText = labels.length ? labels.join(" · ") : ids.map(String).join(", ");
    return t(locale, "validationDetailConstraintSameDay", { slots: slotsText || "—" });
  }
  if (warning.code === "ROSTER_CONSTRAINT_MIN_REST_HOURS") {
    const slotId = warning.details?.related_roster_slot_id as number | undefined;
    const slot = slotId != null ? matrix.slots.find((s) => s.id === slotId) : undefined;
    const slotLabel = slot ? summarizeRosterSlot(slot, locale) : "—";
    const required = String(warning.details?.required_rest_hours ?? "—");
    const actual = String(warning.details?.actual_rest_hours ?? "—");
    return t(locale, "validationDetailConstraintRestHours", { required, actual, slot: slotLabel });
  }
  if (warning.code === "ROSTER_CONSTRAINT_CROSS_DAY_UNAVAILABLE") {
    return t(locale, "validationDetailConstraintCrossDayUnavailable", {
      endDay: String(warning.details?.end_day ?? warning.date ?? "—")
    });
  }
  if (warning.code === "ROSTER_CONSTRAINT_MAX_ASSIGNMENTS_PER_MONTH") {
    const max = String(warning.details?.max_assignments_per_month ?? "—");
    const actual = String(warning.details?.actual_assignments_per_month ?? "—");
    const shift = shiftTypeLabelForMaxAssignmentsWarning(warning, matrix, locale);
    return t(locale, "validationDetailConstraintMaxAssignmentsPerMonth", { max, actual, shift });
  }
  if (warning.code === "ROSTER_CONSTRAINT_COUPLED_SHIFT_REQUIRED") {
    const pid = warning.details?.paired_shift_variant_id as number | undefined;
    const partner = typeof pid === "number" ? shiftVariantLabelFromMatrix(matrix, pid, locale) : "—";
    const partnerDate = String(warning.details?.partner_date ?? "—");
    const sid = warning.details?.shift_variant_id as number | undefined;
    const source = typeof sid === "number" ? shiftVariantLabelFromMatrix(matrix, sid, locale) : "—";
    return t(locale, "validationDetailConstraintCoupledShift", { source, partner, partnerDate });
  }
  if (warning.code === "ROSTER_CONSTRAINT_TEAM_MEMBER_PROPERTIES") {
    return teamMemberPropertyViolationDetailText(warning, locale);
  }
  if (warning.code === "MEMBER_PATTERN_AVOID_TIME_WINDOW") {
    return t(locale, "validationDetailMemberPatternAvoidTimeWindow", {
      label: String(warning.details?.pattern_label ?? "—"),
      windowStart: String(warning.details?.window_start ?? "—"),
      windowEnd: String(warning.details?.window_end ?? "—"),
      weekday: String(warning.details?.weekday ?? "—"),
      severity: String(warning.details?.constraint_severity ?? warning.severity)
    });
  }
  if (warning.code === "MEMBER_PATTERN_ISO_WEEK_CYCLE") {
    return t(locale, "validationDetailMemberPatternIsoWeekCycle", {
      label: String(warning.details?.pattern_label ?? "—"),
      isoWeek: String(warning.details?.iso_week ?? "—"),
      cycleWeeks: String(warning.details?.cycle_weeks ?? "—"),
      onWeeks: String(warning.details?.on_weeks ?? "—"),
      severity: String(warning.details?.constraint_severity ?? warning.severity)
    });
  }
  if (warning.code === "MEMBER_PATTERN_WEEK_PARITY") {
    return t(locale, "validationDetailMemberPatternWeekParity", {
      label: String(warning.details?.pattern_label ?? "—"),
      requiredParity: String(warning.details?.required_parity ?? "—"),
      isoWeek: String(warning.details?.iso_week ?? "—"),
      severity: String(warning.details?.constraint_severity ?? warning.severity)
    });
  }
  if (warning.code === "ROSTER_CONSECUTIVE_WEEKENDS") {
    const raw = warning.details?.pairs;
    if (!Array.isArray(raw) || raw.length === 0) {
      return null;
    }
    const parts: string[] = [];
    for (const item of raw) {
      if (item && typeof item === "object") {
        const row = item as { first_weekend_saturday?: string; second_weekend_saturday?: string };
        if (row.first_weekend_saturday && row.second_weekend_saturday) {
          parts.push(`${row.first_weekend_saturday} → ${row.second_weekend_saturday}`);
        }
      }
    }
    if (!parts.length) {
      return null;
    }
    return t(locale, "validationDetailConsecutiveWeekends", { ranges: parts.join("; ") });
  }
  return null;
}

function rosterWarningSeverityRank(severity: ValidationWarning["severity"]): number {
  if (severity === "error") {
    return 2;
  }
  if (severity === "warning") {
    return 1;
  }
  return 0;
}

function worstRosterWarningSeverity(warnings: ValidationWarning[]): ValidationWarning["severity"] {
  let best = -1;
  let picked: ValidationWarning["severity"] = "info";
  for (const warning of warnings) {
    const rank = rosterWarningSeverityRank(warning.severity);
    if (rank > best) {
      best = rank;
      picked = warning.severity;
    }
  }
  return picked;
}

function inlineValidationBadgeTone(warnings: ValidationWarning[]): "clear" | ValidationWarning["severity"] {
  if (!warnings.length) {
    return "clear";
  }
  return worstRosterWarningSeverity(warnings);
}

function inlineValidationBadgeClass(tone: ReturnType<typeof inlineValidationBadgeTone>): string {
  if (tone === "clear") {
    return "bg-emerald-100 text-emerald-800 ring-emerald-200";
  }
  if (tone === "error") {
    return "bg-rose-100 text-rose-800 ring-rose-200";
  }
  if (tone === "warning") {
    return "bg-amber-100 text-amber-900 ring-amber-200";
  }
  return "bg-sky-100 text-sky-900 ring-sky-200";
}

function inlineValidationRowTone(severity: ValidationWarning["severity"]): "info" | "warning" | "error" {
  if (severity === "error" || severity === "warning" || severity === "info") {
    return severity;
  }
  return "warning";
}

function inlineValidationRowClasses(tone: ReturnType<typeof inlineValidationRowTone>): {
  wrap: string;
  lead: string;
  sep: string;
  detail: string;
  fallback: string;
} {
  if (tone === "error") {
    return {
      wrap: "rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-900 ring-1 ring-rose-200",
      lead: "flex flex-wrap items-baseline gap-x-2 gap-y-0.5 font-semibold text-rose-950",
      sep: "text-rose-800/80",
      detail: "text-xs font-medium leading-snug text-rose-900/95",
      fallback: "text-xs leading-snug text-rose-900/90"
    };
  }
  if (tone === "warning") {
    return {
      wrap: "rounded-lg bg-amber-50 px-3 py-2 text-sm text-amber-950 ring-1 ring-amber-200",
      lead: "flex flex-wrap items-baseline gap-x-2 gap-y-0.5 font-semibold text-amber-950",
      sep: "text-amber-900/80",
      detail: "text-xs font-medium leading-snug text-amber-950/95",
      fallback: "text-xs leading-snug text-amber-950/90"
    };
  }
  return {
    wrap: "rounded-lg bg-sky-50 px-3 py-2 text-sm text-sky-950 ring-1 ring-sky-200",
    lead: "flex flex-wrap items-baseline gap-x-2 gap-y-0.5 font-semibold text-sky-950",
    sep: "text-sky-900/80",
    detail: "text-xs font-medium leading-snug text-sky-950/95",
    fallback: "text-xs leading-snug text-sky-950/90"
  };
}

function InlineValidation({
  rosterMatrix,
  warnings,
  dayStatusDefinitions,
  onSelect
}: {
  rosterMatrix: RosterMatrix | null;
  warnings: ValidationWarning[];
  dayStatusDefinitions: PlanningDayStatusDefinition[];
  onSelect?: (warning: ValidationWarning) => void;
}) {
  const { locale } = useLocale();
  const rosterWarnings = warnings.filter(
    (warning) =>
      warning.code.startsWith("ROSTER_MATRIX") ||
      warning.code === "ROSTER_TEMPLATE_NO_GO_CONFLICT" ||
      warning.code.startsWith("ROSTER_CONSTRAINT") ||
      warning.code.startsWith("MEMBER_PATTERN") ||
      warning.code === "ROSTER_CONSECUTIVE_WEEKENDS"
  );
  const badgeTone = inlineValidationBadgeTone(rosterWarnings);
  return (
    <Card>
      <div className="grid gap-3" data-testid="planning-validation-summary">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-lg font-semibold text-ink">{t(locale, "conflictSummary")}</h2>
          <span
            data-testid="planning-validation-count"
            className={`rounded-full px-3 py-1 text-xs font-semibold ring-1 ${inlineValidationBadgeClass(badgeTone)}`}
          >
            {rosterWarnings.length}
          </span>
        </div>
        {rosterWarnings.length ? (
          <div className="grid gap-2">
            {rosterWarnings.slice(0, 6).map((warning, index) => {
              const member =
                warning.team_member_id != null
                  ? rosterMatrix?.team_members.find((row) => row.id === warning.team_member_id)
                  : null;
              const memberName = member ? teamMemberLabel(member) : null;
              const detail = validationWarningDetailText(warning, rosterMatrix, locale, dayStatusDefinitions);
              const hasLead = Boolean(warning.date || memberName || warning.team_member_id != null);
              const rowTone = inlineValidationRowTone(warning.severity);
              const rowClass = inlineValidationRowClasses(rowTone);
              return (
                <button
                  key={`${warning.code}-${warning.team_member_id}-${warning.date}-${index}`}
                  className={`${rowClass.wrap} text-left`}
                  type="button"
                  onClick={() => onSelect?.(warning)}
                >
                  {hasLead ? (
                    <div className={rowClass.lead}>
                      {warning.date ? <span className="tabular-nums">{warning.date}</span> : null}
                      {warning.date && (memberName || warning.team_member_id != null) ? <span className={rowClass.sep}>·</span> : null}
                      {memberName ? <span>{memberName}</span> : warning.team_member_id != null ? <span>ID {warning.team_member_id}</span> : null}
                    </div>
                  ) : null}
                  {detail ? (
                    <p className={`${rowClass.detail} ${hasLead ? "mt-1" : ""}`}>{detail}</p>
                  ) : (
                    <p className={`${rowClass.fallback} ${hasLead ? "mt-1" : ""}`}>{warning.message}</p>
                  )}
                </button>
              );
            })}
          </div>
        ) : (
          <p className="text-sm text-slate-600">{t(locale, "noConflicts")}</p>
        )}
      </div>
    </Card>
  );
}

type WorkloadSortColumn =
  | "name"
  | "employmentPercentage"
  | "total"
  | "onCallDuty"
  | "standbyDuty"
  | "lateDuty"
  | "other"
  | "weekendHolidayShifts"
  | "conflicts";

function defaultWorkloadSortDir(col: WorkloadSortColumn): "asc" | "desc" {
  return col === "name" ? "asc" : "desc";
}

function compareWorkloadRows(
  a: TeamMemberWorkloadRow,
  b: TeamMemberWorkloadRow,
  col: WorkloadSortColumn,
  dir: "asc" | "desc"
): number {
  const mul = dir === "asc" ? 1 : -1;
  if (col === "name") {
    return a.name.localeCompare(b.name, undefined, { sensitivity: "base" }) * mul;
  }
  const av = a[col];
  const bv = b[col];
  if (av !== bv) {
    return (av - bv) * mul;
  }
  return a.name.localeCompare(b.name, undefined, { sensitivity: "base" });
}

function SortableWorkloadTh({
  locale,
  labelKey,
  column,
  active,
  dir,
  onSort,
  numeric
}: {
  locale: Locale;
  labelKey: TranslationKey;
  column: WorkloadSortColumn;
  active: boolean;
  dir: "asc" | "desc";
  onSort: (col: WorkloadSortColumn) => void;
  numeric?: boolean;
}) {
  return (
    <th
      scope="col"
      aria-sort={active ? (dir === "asc" ? "ascending" : "descending") : "none"}
      className={`sticky top-0 z-10 bg-slate-50 p-0 font-semibold shadow-[0_1px_0_0_rgb(226_232_240)] ${numeric ? "text-right" : "text-left"}`}
    >
      <button
        type="button"
        title={t(locale, "workloadTableSortHint")}
        onClick={() => onSort(column)}
        className={`flex w-full items-center gap-1 px-2 py-2 text-slate-700 hover:bg-slate-100/80 ${numeric ? "justify-end" : "justify-start"}`}
      >
        <span>{t(locale, labelKey)}</span>
        {active ? (
          dir === "asc" ? (
            <ArrowUp className="h-3.5 w-3.5 shrink-0 text-ink" strokeWidth={2} aria-hidden />
          ) : (
            <ArrowDown className="h-3.5 w-3.5 shrink-0 text-ink" strokeWidth={2} aria-hidden />
          )
        ) : (
          <ArrowDownUp className="h-3.5 w-3.5 shrink-0 opacity-35" strokeWidth={2} aria-hidden />
        )}
      </button>
    </th>
  );
}

function WorkloadStats({
  rows,
  unassigned,
  periodLabel
}: {
  rows: TeamMemberWorkloadRow[];
  unassigned: number;
  periodLabel: string;
}) {
  const { locale } = useLocale();
  const [sort, setSort] = useState<{ col: WorkloadSortColumn; dir: "asc" | "desc" }>({ col: "name", dir: "asc" });

  const sortedRows = useMemo(() => {
    const next = [...rows];
    next.sort((a, b) => compareWorkloadRows(a, b, sort.col, sort.dir));
    return next;
  }, [rows, sort]);

  const activateSort = useCallback((col: WorkloadSortColumn) => {
    setSort((prev) =>
      prev.col === col ? { col, dir: prev.dir === "asc" ? "desc" : "asc" } : { col, dir: defaultWorkloadSortDir(col) }
    );
  }, []);

  return (
    <div className="flex h-full min-h-0 flex-col gap-4 p-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <p className="text-[0.65rem] font-semibold uppercase tracking-wide text-slate-500">{t(locale, "fairnessModalMonthTitle")}</p>
          <h2 className="text-lg font-semibold text-ink">{t(locale, "workloadMonthTitle")}</h2>
          <p className="mt-1 text-sm text-slate-600">{t(locale, "unassignedSlots")}: {unassigned}</p>
          {periodLabel ? (
            <p className="mt-1 text-sm text-slate-500">{t(locale, "workloadMonthHelp", { period: periodLabel })}</p>
          ) : null}
        </div>
      </div>
      {rows.length ? (
        <div className="min-h-0 min-w-0 flex-1 overflow-auto rounded-lg border border-slate-200">
          <table className="min-w-full text-xs">
            <thead className="text-left text-slate-600">
              <tr className="border-b border-slate-200">
                <SortableWorkloadTh
                  locale={locale}
                  labelKey="teamMembers"
                  column="name"
                  active={sort.col === "name"}
                  dir={sort.dir}
                  onSort={activateSort}
                />
                <SortableWorkloadTh
                  locale={locale}
                  labelKey="employment"
                  column="employmentPercentage"
                  active={sort.col === "employmentPercentage"}
                  dir={sort.dir}
                  onSort={activateSort}
                  numeric
                />
                <SortableWorkloadTh
                  locale={locale}
                  labelKey="totalShifts"
                  column="total"
                  active={sort.col === "total"}
                  dir={sort.dir}
                  onSort={activateSort}
                  numeric
                />
                <SortableWorkloadTh
                  locale={locale}
                  labelKey="onCallDutyCategory"
                  column="onCallDuty"
                  active={sort.col === "onCallDuty"}
                  dir={sort.dir}
                  onSort={activateSort}
                  numeric
                />
                <SortableWorkloadTh
                  locale={locale}
                  labelKey="standbyDutyCategory"
                  column="standbyDuty"
                  active={sort.col === "standbyDuty"}
                  dir={sort.dir}
                  onSort={activateSort}
                  numeric
                />
                <SortableWorkloadTh
                  locale={locale}
                  labelKey="lateDutyCategory"
                  column="lateDuty"
                  active={sort.col === "lateDuty"}
                  dir={sort.dir}
                  onSort={activateSort}
                  numeric
                />
                <SortableWorkloadTh
                  locale={locale}
                  labelKey="other"
                  column="other"
                  active={sort.col === "other"}
                  dir={sort.dir}
                  onSort={activateSort}
                  numeric
                />
                <SortableWorkloadTh
                  locale={locale}
                  labelKey="workloadWeekendHolidayShifts"
                  column="weekendHolidayShifts"
                  active={sort.col === "weekendHolidayShifts"}
                  dir={sort.dir}
                  onSort={activateSort}
                  numeric
                />
                <SortableWorkloadTh
                  locale={locale}
                  labelKey="conflicts"
                  column="conflicts"
                  active={sort.col === "conflicts"}
                  dir={sort.dir}
                  onSort={activateSort}
                  numeric
                />
              </tr>
            </thead>
            <tbody>
              {sortedRows.map((row) => (
                <tr key={row.memberId} className="border-t border-slate-100">
                  <td className="px-2 py-1.5 font-medium text-ink">{row.name}</td>
                  <td className="px-2 py-1.5 text-right tabular-nums">{row.employmentPercentage}%</td>
                  <td className="px-2 py-1.5 text-right tabular-nums">{row.total}</td>
                  <td className="px-2 py-1.5 text-right tabular-nums">{row.onCallDuty}</td>
                  <td className="px-2 py-1.5 text-right tabular-nums">{row.standbyDuty}</td>
                  <td className="px-2 py-1.5 text-right tabular-nums">{row.lateDuty}</td>
                  <td className="px-2 py-1.5 text-right tabular-nums">{row.other}</td>
                  <td className="px-2 py-1.5 text-right tabular-nums">{row.weekendHolidayShifts}</td>
                  <td className={row.conflicts ? "px-2 py-1.5 text-right font-semibold tabular-nums text-rose-700" : "px-2 py-1.5 text-right tabular-nums"}>
                    {row.conflicts}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <p className="text-sm text-slate-500">{t(locale, "noData")}</p>
      )}
    </div>
  );
}

export function PlannerWorkspace() {
  return <PlannerWorkspaceContent />;
}
