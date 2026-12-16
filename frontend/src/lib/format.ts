/** Shared wording and formatting. Plain functions, no React. */

export type Tone = 'neutral' | 'success' | 'warning' | 'destructive' | 'info';

export type RunStatus = 'queued' | 'running' | 'waiting_approval' | 'done' | 'failed' | 'cancelled';

export const RUN_STATUS: Record<RunStatus, { label: string; tone: Tone }> = {
  queued: { label: 'Waiting to start', tone: 'neutral' },
  running: { label: 'Investigating', tone: 'info' },
  waiting_approval: { label: 'Needs a decision', tone: 'warning' },
  done: { label: 'Done', tone: 'success' },
  failed: { label: 'Failed', tone: 'destructive' },
  cancelled: { label: 'Stopped', tone: 'neutral' },
};

/** Risk tiers set by code and policy, never by the AI. */
export const RISK: { label: string; tone: Tone }[] = [
  { label: 'Reads only', tone: 'success' },
  { label: 'Small change', tone: 'info' },
  { label: 'Bigger change', tone: 'warning' },
  { label: 'Dangerous', tone: 'destructive' },
];

export const riskOf = (tier: number) => RISK[tier] ?? { label: `Risk ${tier}`, tone: 'warning' as Tone };

export const RUNBOOK_STATUS: Record<'draft' | 'published' | 'archived', { label: string; tone: Tone }> = {
  published: { label: 'Published', tone: 'success' },
  draft: { label: 'Draft', tone: 'warning' },
  archived: { label: 'Archived', tone: 'neutral' },
};

export const ROLE_LABEL: Record<string, string> = { admin: 'Admin', engineer: 'Engineer', viewer: 'Viewer' };

const UNITS: [Intl.RelativeTimeFormatUnit, number][] = [
  ['year', 365 * 24 * 3600],
  ['month', 30 * 24 * 3600],
  ['week', 7 * 24 * 3600],
  ['day', 24 * 3600],
  ['hour', 3600],
  ['minute', 60],
];

/** "5 minutes ago", "in 3 days"; "just now" under a minute. */
export function relativeTime(iso: string, now = Date.now()): string {
  const seconds = (new Date(iso).getTime() - now) / 1000;
  if (Number.isNaN(seconds)) return '';
  const format = new Intl.RelativeTimeFormat(undefined, { numeric: 'auto' });
  for (const [unit, size] of UNITS) {
    if (Math.abs(seconds) >= size) return format.format(Math.round(seconds / size), unit);
  }
  return 'just now';
}

export const dateTime = (iso: string) => new Date(iso).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' });
