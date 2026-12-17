'use client';

import { useEffect, useId, useRef, useState } from 'react';
import { api, errorText } from '@/utils/api';
import { blocks, safeUrl, type Inline } from '@/lib/answer';
import { dateTime, riskOf } from '@/lib/format';
import { AlertIcon, ExternalIcon, InfoIcon, ShieldIcon, ToolIcon } from './icons';
import { Badge, buttonClass, inputClass, JsonBlock, Notice, Spinner, StatusDot } from './ui';

export interface RunAction {
  id: string;
  status: 'pending' | 'approved' | 'executing' | 'rejected' | 'executed' | 'failed' | 'undone' | 'undo_failed';
  server: string;
  tool: string;
  risk_tier: number;
  arguments: Record<string, unknown>;
  approved_at: string | null;
  executed_at: string | null;
  execution_result: Record<string, unknown>;
  verification: Record<string, unknown>;
  undo_status: 'not_supported' | 'available' | 'running' | 'succeeded' | 'failed';
  undo_result: Record<string, unknown>;
  retry_count: number;
  paged_at: string | null;
  page_result: PageResult;
  warnings?: ArgumentWarning[];
  rejection_reason: string;
  runbook_id: string | null;
}

interface PageResult {
  sent?: boolean;
  reason?: string;
}

/** D31: a change input that came from outside text, shown to the approver. */
export interface ArgumentWarning {
  field: string;
  reason: string;
  source?: string;
  source_label?: string;
}

/** The AI wants a read-only tool the person has not allowed yet (D19). */
export interface ToolRequest {
  id: string;
  status: 'pending' | 'allowed' | 'denied' | 'done';
  server: string;
  tool: string;
  title: string;
  arguments: Record<string, unknown>;
  always: boolean;
}

interface ActionStatus {
  status: RunAction['status'];
  retry_count: number;
  execution_result: Record<string, unknown>;
  verification: Record<string, unknown>;
  undo_status: RunAction['undo_status'];
  undo_result: Record<string, unknown>;
  paged_at: string | null;
  page_result: PageResult;
  executed_at: string | null;
}

interface Source {
  id: string;
  kind: 'tool' | 'knowledge';
  label: string;
  arguments: Record<string, unknown> | null;
  url?: string | null;
  time: string | null;
  failed: boolean;
  cited: boolean;
  excerpt: string;
}

export interface RunSummary {
  id: string;
  status: 'queued' | 'running' | 'waiting_approval' | 'done' | 'failed' | 'cancelled';
  input_text: string;
  service: string;
  urgency: string;
  created_at: string;
}

export interface Run extends RunSummary {
  answer: string;
  grounded: boolean;
  sources: Source[];
  notice: string;
  error: string;
  steps: { stage: string; text: string }[];
  actions: RunAction[];
  tool_requests?: ToolRequest[];
  /** What an unfinished run waits for (worker, AI limit, permission, approval). */
  waiting?: { for: 'worker' | 'ai_limit' | 'permission' | 'approval'; until: string | null; detail: string } | null;
  elapsed_seconds?: number;
}

/** Seconds left until an ISO time, updated every second. */
function useSecondsLeft(until: string | null | undefined) {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    if (!until) return;
    const timer = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(timer);
  }, [until]);
  return until ? Math.max(0, Math.ceil((new Date(until).getTime() - now) / 1000)) : 0;
}

const minutesAndSeconds = (total: number) => (total >= 60 ? `${Math.floor(total / 60)} min ${total % 60} s` : `${total} s`);

/** Time used and what the run waits for (1.8, 1.12, 5.2). */
function Waiting({ run }: { run: Run }) {
  const left = useSecondsLeft(run.waiting?.for === 'ai_limit' ? run.waiting.until : null);
  const waiting = run.waiting;
  return (
    <div className="space-y-2 text-sm">
      {waiting?.for === 'worker' && <Notice text={waiting.detail} />}
      {waiting?.for === 'ai_limit' && (
        <p className="text-warning" aria-live="polite">
          Waiting for the AI service&apos;s limit: {left} s left.
        </p>
      )}
      {(waiting?.for === 'permission' || waiting?.for === 'approval') && <p className="text-warning">{waiting.detail}</p>}
      {typeof run.elapsed_seconds === 'number' && <p className="text-xs text-muted-foreground">Time used: {minutesAndSeconds(run.elapsed_seconds)}</p>}
    </div>
  );
}

/** Still working: queued, running, or paused mid-way for tool permission (no answer yet). */
export const isActive = (run: RunSummary | Run | null) =>
  run?.status === 'queued' ||
  run?.status === 'running' ||
  (run?.status === 'waiting_approval' && 'answer' in run && !run.answer && Boolean(run.tool_requests?.length));

/** 5.5: a change waits for someone; check slowly so another person's decision shows up. */
export const waitsForDecision = (run: Run | null) => Boolean(run?.actions.some((action) => action.status === 'pending'));

/** Also follow a finished answer while an approved change is still running. */
export const needsPolling = (run: Run | null) =>
  isActive(run) ||
  Boolean(
    run?.actions.some(
      (action) =>
        action.status === 'approved' ||
        action.status === 'executing' ||
        action.undo_status === 'running',
    ),
  );

interface Props {
  run: Run;
  canDecide: boolean;
  onChange: () => Promise<void>;
  /** The question's id. Only the person who asked can allow tools. */
  queryId?: string;
}

/** Everything the AI did for one question or alert. All text is shown as plain text. */
export default function RunView({ run, canDecide, onChange, queryId }: Props) {
  const sourcesId = `sources${useId().replace(/[^\w-]/g, '')}`;
  const asking = (run.tool_requests ?? []).filter((r) => r.status === 'pending');
  if (isActive(run)) {
    return (
      <div className="space-y-3">
        <div role="status" aria-live="polite">
          <ol className="space-y-1.5 text-sm">
            {run.steps.map((step, i) => {
              const last = i === run.steps.length - 1;
              return (
                <li key={i} className={`flex items-start gap-2.5 break-words ${last ? 'font-medium text-foreground' : 'text-muted-foreground'}`}>
                  <span className="mt-1.5">
                    <StatusDot tone={last ? 'info' : 'neutral'} live={last} />
                  </span>
                  {step.text}
                </li>
              );
            })}
            {run.steps.length === 0 && (
              <li className="flex items-center gap-2 text-muted-foreground">
                <Spinner className="text-primary" /> Waiting to start...
              </li>
            )}
          </ol>
        </div>
        <Waiting run={run} />
        {asking.map((request) => (
          <ToolAsk key={request.id} request={request} queryId={queryId} onChange={onChange} />
        ))}
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {run.answer && <Answer text={run.answer} sourcesId={sourcesId} />}
      {run.status === 'failed' && (
        <div className="space-y-1">
          <Notice text={run.error || 'The investigation failed.'} />
          <p className="text-sm text-muted-foreground">Next: {nextStep(run.error)}</p>
        </div>
      )}
      {run.status === 'cancelled' && <p className="text-sm text-muted-foreground italic">Stopped.</p>}
      {run.answer && !run.grounded && <Notice kind="warning" text="This answer names no source, so check it before you rely on it." />}
      {run.notice && <p className="rounded-md border bg-muted p-3 text-sm whitespace-pre-wrap">{run.notice}</p>}
      {run.actions.map((action) => (
        <Proposal key={action.id} action={action} canDecide={canDecide} onChange={onChange} />
      ))}
      {run.sources.length > 0 && <Sources sources={run.sources} id={sourcesId} />}
    </div>
  );
}

/** 5.4: every failure says what to do next. */
function nextStep(error: string) {
  const e = (error || '').toLowerCase();
  if (e.includes('sign in') || e.includes('sign-in')) return 'sign in again on the Connectors page, then ask again.';
  if (e.includes('limit')) return 'wait for the limit to reset, or ask an admin to raise it, then ask again.';
  if (e.includes('worker') || e.includes('no worker')) return 'ask an admin to start the AI worker, then ask again.';
  if (e.includes('permission')) return 'ask again and allow the tool when RunWISE asks.';
  return 'ask again. If it fails the same way, send this message to an admin.';
}

function Parts({ parts, sourcesId }: { parts: Inline[]; sourcesId: string }) {
  return parts.map((p, i) => {
    if (p.t === 'bold') return <strong key={i}>{p.v}</strong>;
    if (p.t === 'code') return <code key={i} className="rounded bg-muted px-1 font-mono text-[0.9em]">{p.v}</code>;
    if (p.t === 'cite')
      return (
        <a
          key={i}
          href={`#${sourcesId}-${p.id}`}
          onClick={() => {
            const box = document.getElementById(sourcesId);
            if (box instanceof HTMLDetailsElement) box.open = true;
          }}
          className="rounded-sm font-mono text-xs text-primary hover:underline"
          aria-label={`Source ${p.id}`}
        >
          [{p.id}]
        </a>
      );
    return p.v;
  });
}

/** 5.3: lists, headings, bold, code and clickable [S1]. Built from React elements, so outside text stays escaped. */
function Answer({ text, sourcesId }: { text: string; sourcesId: string }) {
  const items = blocks(text);
  const out: React.ReactNode[] = [];
  for (let i = 0; i < items.length; i++) {
    const b = items[i];
    if (b.kind === 'li') {
      const list = [];
      while (i < items.length && items[i].kind === 'li') list.push(items[i++]);
      i--;
      out.push(
        <ul key={`l${i}`} className="list-disc space-y-1 pl-5">
          {list.map((li, j) => (
            <li key={j}>
              <Parts parts={li.parts} sourcesId={sourcesId} />
            </li>
          ))}
        </ul>,
      );
    } else if (b.kind === 'h') {
      out.push(
        <p key={i} className="font-display font-bold">
          <Parts parts={b.parts} sourcesId={sourcesId} />
        </p>,
      );
    } else {
      out.push(
        <p key={i} className="whitespace-pre-wrap">
          <Parts parts={b.parts} sourcesId={sourcesId} />
        </p>,
      );
    }
  }
  return <div className="space-y-3 leading-relaxed break-words">{out}</div>;
}

function Sources({ sources, id }: { sources: Source[]; id: string }) {
  return (
    <details id={id} className="group text-sm">
      <summary className="inline-flex cursor-pointer items-center gap-1.5 rounded-sm font-medium text-muted-foreground hover:text-foreground">
        <InfoIcon /> Sources ({sources.length})
      </summary>
      <ul className="mt-2 space-y-2">
        {sources.map((s) => (
          <li key={s.id} id={`${id}-${s.id}`} className="scroll-mt-20 rounded-md border bg-card p-3">
            <div className="flex flex-wrap items-center gap-2">
              <span className="font-mono text-xs text-muted-foreground">[{s.id}]</span>
              <span className="font-medium break-words">{s.label}</span>
              {s.kind === 'tool' ? <Badge>Tool</Badge> : <Badge tone="info">Knowledge</Badge>}
              {s.failed && <Badge tone="destructive">Did not work</Badge>}
              {!s.cited && !s.failed && <Badge>Not used in the answer</Badge>}
            </div>
            {safeUrl(s.url) && (
              <a href={safeUrl(s.url)!} target="_blank" rel="noreferrer" className="mt-1 inline-flex items-center gap-1 text-xs text-primary hover:underline">
                Open source <ExternalIcon />
              </a>
            )}
            {s.arguments && <p className="mt-1 font-mono text-xs break-all text-muted-foreground">{JSON.stringify(s.arguments)}</p>}
            {s.time && <p className="mt-1 text-xs text-muted-foreground">Read {dateTime(s.time)}</p>}
            {s.excerpt && <pre className="mt-2 max-h-48 overflow-y-auto text-xs break-all whitespace-pre-wrap text-muted-foreground">{s.excerpt}</pre>}
          </li>
        ))}
      </ul>
    </details>
  );
}

function ToolAsk({ request, queryId, onChange }: { request: ToolRequest; queryId?: string; onChange: () => Promise<void> }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  const answer = async (decision: 'once' | 'always' | 'deny') => {
    if (!queryId) return;
    setBusy(true);
    setError('');
    try {
      await api(`/query/${queryId}/tools/${request.id}/`, 'POST', { decision });
      await onChange();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-2 rounded-lg border border-info/40 bg-info/5 p-4 text-sm" role="group" aria-label={`Allow ${request.server}: ${request.tool}?`}>
      <p className="flex items-center gap-2 font-semibold text-info">
        <ToolIcon /> Allow this tool?
      </p>
      <p className="break-words">
        {request.server}: <span className="font-mono">{request.tool}</span>
        {request.title && <span className="text-muted-foreground"> · {request.title}</span>}
      </p>
      <p className="text-muted-foreground">The AI wants to read with your account. It cannot change anything with this tool.</p>
      <JsonBlock value={request.arguments} label="Tool inputs" className="max-h-48" />
      {queryId ? (
        <div className="flex flex-wrap gap-2 pt-1">
          <button type="button" onClick={() => answer('once')} disabled={busy} className={buttonClass('primary')}>
            Allow once
          </button>
          <button type="button" onClick={() => answer('always')} disabled={busy} title="Saved for you only. You will not be asked again for this tool." className={buttonClass('secondary')}>
            Always allow
          </button>
          <button type="button" onClick={() => answer('deny')} disabled={busy} className={buttonClass('ghost')}>
            Don&apos;t allow
          </button>
        </div>
      ) : (
        <p className="text-muted-foreground italic">Only the person who asked can allow this.</p>
      )}
      <Notice text={error} />
    </div>
  );
}

function actionLabel(status: RunAction['status']) {
  if (status === 'approved') return 'Approved. Running…';
  if (status === 'executing') return 'Running the approved change…';
  if (status === 'executed') return 'Done.';
  if (status === 'failed') return 'The change failed.';
  if (status === 'rejected') return 'Rejected.';
  if (status === 'undone') return 'Undone.';
  if (status === 'undo_failed') return 'The undo failed.';
  return 'Waiting for your decision.';
}

const STATUS_TONE: Record<RunAction['status'], 'neutral' | 'success' | 'warning' | 'destructive' | 'info'> = {
  pending: 'warning',
  approved: 'info',
  executing: 'info',
  executed: 'success',
  rejected: 'neutral',
  failed: 'destructive',
  undone: 'neutral',
  undo_failed: 'destructive',
};

/** A change the AI suggested: approve, edit, reject, then follow the run and offer undo. */
export function Proposal({ action, canDecide, onChange }: { action: RunAction; canDecide: boolean; onChange: () => Promise<void> }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState(JSON.stringify(action.arguments, null, 2));
  const fromAction = (): ActionStatus => ({
    status: action.status,
    retry_count: action.retry_count,
    execution_result: action.execution_result,
    verification: action.verification,
    undo_status: action.undo_status,
    undo_result: action.undo_result,
    paged_at: action.paged_at,
    page_result: action.page_result,
    executed_at: action.executed_at,
  });
  const [status, setStatus] = useState<ActionStatus>(fromAction);
  // 5.5: the chat polls the run; a decision made elsewhere (another person, Stop) must show here too.
  const seenKey = `${action.status}|${action.undo_status}|${action.executed_at}`;
  const [seen, setSeen] = useState(seenKey);
  if (seen !== seenKey) {
    setSeen(seenKey);
    setStatus(fromAction());
  }

  const working = status.status === 'approved' || status.status === 'executing' || status.undo_status === 'running';
  const onChangeRef = useRef(onChange);
  useEffect(() => {
    onChangeRef.current = onChange;
  }, [onChange]);

  useEffect(() => {
    if (!working) return;
    let stopped = false;
    let timer: ReturnType<typeof setTimeout>;
    const poll = async () => {
      try {
        const fresh = await api<ActionStatus>(`/actions/${action.id}/status/`);
        if (stopped) return;
        setStatus(fresh);
        if (fresh.status !== 'approved' && fresh.status !== 'executing' && fresh.undo_status !== 'running') {
          await onChangeRef.current();
          return;
        }
      } catch (err) {
        if (!stopped) setError(errorText(err));
      }
      if (!stopped) timer = setTimeout(poll, 1500);
    };
    timer = setTimeout(poll, 1000);
    return () => {
      stopped = true;
      clearTimeout(timer);
    };
  }, [action.id, working]);

  const run = async (work: () => Promise<void>) => {
    setBusy(true);
    setError('');
    try {
      await work();
      await onChange();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  };

  const approve = () =>
    run(async () => {
      await api(`/actions/${action.id}/approve/`, 'POST', {});
      setStatus((old) => ({ ...old, status: 'approved' }));
    });

  const reject = () =>
    run(async () => {
      await api(`/actions/${action.id}/reject/`, 'POST', { reason: 'Rejected on the website.' });
      setStatus((old) => ({ ...old, status: 'rejected' }));
    });

  const save = () => {
    let parsed: Record<string, unknown>;
    try {
      parsed = JSON.parse(draft);
    } catch {
      setError('The inputs must be valid JSON.');
      return;
    }
    void run(async () => {
      await api(`/actions/${action.id}/`, 'PUT', { arguments: parsed });
      setEditing(false);
    });
  };

  const undo = () =>
    run(async () => {
      await api(`/actions/${action.id}/undo/`, 'POST', {});
      setStatus((old) => ({ ...old, undo_status: 'running' }));
    });

  const verification = (status.verification?.status as string) || '';
  const failure = (status.execution_result?.error as string) || '';
  // 2.4: say whether someone was really paged, never assume it.
  const page = status.page_result ?? {};
  const pageLine = page.sent ? 'The on-call person was paged.' : page.reason || '';
  // B30: a change that ran but failed its check can still be undone.
  const ranButCheckFailed = status.status === 'failed' && Boolean(status.executed_at);

  const risk = riskOf(action.risk_tier);

  return (
    <div className="space-y-3 rounded-lg border border-warning/40 bg-warning/5 p-4 text-sm">
      <div className="flex flex-wrap items-center gap-2">
        <span className="flex items-center gap-2 font-semibold text-warning">
          <ShieldIcon /> Suggested change
        </span>
        <Badge tone={risk.tone}>
          Risk {action.risk_tier} · {risk.label}
        </Badge>
        <Badge tone={STATUS_TONE[status.status]}>
          {working && <Spinner />}
          {actionLabel(status.status)}
        </Badge>
      </div>
      <p className="break-words">
        {action.server}: <span className="font-mono">{action.tool}</span>
      </p>

      {editing ? (
        <label className="block space-y-1">
          <span className="text-xs font-semibold">Inputs (JSON)</span>
          <textarea value={draft} onChange={(e) => setDraft(e.target.value)} rows={8} className={`${inputClass} font-mono text-xs`} />
          <span className="block text-xs text-muted-foreground">The risk is checked again for the new inputs. The tool cannot be changed.</span>
        </label>
      ) : (
        <JsonBlock value={action.arguments} label="Change inputs" className="max-h-60" />
      )}

      {(action.warnings ?? []).length > 0 && (
        <div className="space-y-1 rounded-md border border-warning/40 p-2 text-xs" role="note">
          <p className="flex items-center gap-2 font-semibold text-warning">
            <AlertIcon /> Check these inputs before approving. They came from text RunWISE does not trust.
          </p>
          <ul className="list-disc space-y-0.5 pl-5">
            {(action.warnings ?? []).map((w) => (
              <li key={w.field + w.reason}>
                <span className="font-mono">{w.field}</span>: {w.reason}
                {w.source && (
                  <span className="text-muted-foreground">
                    {' '}
                    Source: [{w.source}] {w.source_label}
                  </span>
                )}
              </li>
            ))}
          </ul>
        </div>
      )}

      {status.status === 'pending' && canDecide && (
        <div className="flex flex-wrap gap-2">
          {editing ? (
            <>
              <button type="button" onClick={save} disabled={busy} className={buttonClass('primary')}>
                {busy ? 'Saving…' : 'Save inputs'}
              </button>
              <button
                type="button"
                onClick={() => {
                  setEditing(false);
                  setDraft(JSON.stringify(action.arguments, null, 2));
                }}
                disabled={busy}
                className={buttonClass('secondary')}
              >
                Cancel
              </button>
            </>
          ) : (
            <>
              <button type="button" onClick={approve} disabled={busy} className={buttonClass('primary')}>
                {busy ? 'Approving…' : 'Approve and run'}
              </button>
              <button type="button" onClick={() => setEditing(true)} disabled={busy} className={buttonClass('secondary')}>
                Edit inputs
              </button>
              <button type="button" onClick={reject} disabled={busy} className={buttonClass('ghost')}>
                Reject
              </button>
            </>
          )}
        </div>
      )}
      {status.status === 'pending' && !canDecide && <p className="text-muted-foreground italic">An admin or engineer can approve this.</p>}

      {status.status === 'executed' && (
        <div className="space-y-2">
          <p>
            Check:{' '}
            {verification === 'passed' ? <Badge tone="success">passed</Badge> : verification === 'failed' ? <Badge tone="destructive">failed</Badge> : <Badge>not available</Badge>}
          </p>
          {Object.keys(status.execution_result ?? {}).length > 0 && (
            <details>
              <summary className="cursor-pointer text-xs text-muted-foreground hover:text-foreground">Result</summary>
              <JsonBlock value={status.execution_result} label="Change result" className="mt-1 max-h-60" />
            </details>
          )}
          {status.undo_status === 'available' && canDecide && (
            <button type="button" onClick={undo} disabled={busy} className={buttonClass('secondary')}>
              {busy ? 'Undoing…' : 'Undo this change'}
            </button>
          )}
          {status.undo_status === 'running' && <p className="text-muted-foreground">Undoing…</p>}
          {status.undo_status === 'failed' && (
            <p className="text-destructive">
              The undo failed. {pageLine}
            </p>
          )}
        </div>
      )}

      {status.status === 'failed' && (
        <div className="space-y-2">
          <p className="flex items-center gap-2 text-destructive">
            <AlertIcon /> {ranButCheckFailed ? 'The change ran, but the check failed.' : failure || 'The tool reported a failure.'}
          </p>
          {ranButCheckFailed && failure && <p className="text-xs text-muted-foreground">{failure}</p>}
          {pageLine && <p className="text-xs">{pageLine}</p>}
          {ranButCheckFailed && status.undo_status === 'available' && canDecide && (
            <button type="button" onClick={undo} disabled={busy} className={buttonClass('secondary')}>
              {busy ? 'Undoing…' : 'Undo this change'}
            </button>
          )}
          {status.undo_status === 'running' && <p className="text-muted-foreground">Undoing…</p>}
        </div>
      )}
      {status.status === 'undo_failed' && (
        <div className="text-destructive">
          <p>The undo failed.</p>
          {pageLine && <p className="mt-1 text-xs">{pageLine}</p>}
        </div>
      )}
      {status.status === 'rejected' && action.rejection_reason && <p className="text-muted-foreground italic">{action.rejection_reason}</p>}
      {status.retry_count > 0 && <p className="text-xs text-muted-foreground">Tried {status.retry_count + 1} times.</p>}
      <Notice text={error} />
    </div>
  );
}
