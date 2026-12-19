const LEGACY_UNCONFIRMED_SUFFIX = " — Werte vor Verwendung bestätigen";

export function stripLegacyUnconfirmedSuffix(sourceNote: string): string {
  return sourceNote.endsWith(LEGACY_UNCONFIRMED_SUFFIX)
    ? sourceNote.slice(0, -LEGACY_UNCONFIRMED_SUFFIX.length)
    : sourceNote;
}

export function formatWorkTimeRuleSourceNote(
  sourceNote: string,
  options?: { unconfirmed?: boolean; unconfirmedLabel?: string }
): string {
  const cleaned = stripLegacyUnconfirmedSuffix(sourceNote).trim();
  if (options?.unconfirmed && options.unconfirmedLabel) {
    return cleaned ? `${cleaned} — ${options.unconfirmedLabel}` : options.unconfirmedLabel;
  }
  return cleaned;
}
