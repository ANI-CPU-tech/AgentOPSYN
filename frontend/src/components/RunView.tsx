'use client';

import { useEffect, useRef, useState } from 'react';
import { api, errorText } from '@/utils/api';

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
  rejection_reason: string;
  runbook_id: string | null;
}

interface ActionStatus {
  status: RunAction['status'];
  retry_count: number;
  execution_result: Record<string, unknown>;
  verification: Record<string, unknown>;
  undo_status: RunAction['undo_status'];
  undo_result: Record<string, unknown>;
  paged_at: string | null;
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
}

export const isActive = (run: RunSummary | null) => run?.status === 'queued' || run?.status === 'running';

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

const RISK = ['Reads only', 'Small change', 'Bigger change', 'Dangerous'];

interface Props {
  run: Run;
  canDecide: boolean;
  onChange: () => Promise<void>;
}

/** Everything the AI did for one question or alert. All text is shown as plain text. */
export default function RunView({ run, canDecide, onChange }: Props) {
  if (isActive(run)) {
    return (
      <div role="status">
        <ul className="space-y-1 text-sm text-gray-500">
          {run.steps.map((step, i) => {
            const last = i === run.steps.length - 1;
            return (
              <li key={i} className={`flex items-center gap-2 break-words ${last ? 'text-[#1e2030] font-medium' : ''}`}>
                <span aria-hidden="true" className={`w-2 h-2 rounded-full shrink-0 ${last ? 'bg-[#e03a55] animate-pulse' : 'bg-gray-300'}`} />
                {step.text}
              </li>
            );
          })}
          {run.steps.length === 0 && <li>Waiting to start...</li>}
        </ul>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {run.answer && <div className="whitespace-pre-wrap leading-relaxed break-words">{run.answer}</div>}
      {run.status === 'failed' && <p role="alert" className="text-sm text-red-700 bg-red-50 border border-red-200 rounded-lg p-3">{run.error}</p>}
      {run.status === 'cancelled' && <p className="text-sm text-gray-500 italic">Stopped.</p>}
      {run.answer && !run.grounded && (
        <p className="text-sm text-amber-800 bg-amber-50 border border-amber-200 rounded-lg p-3">
          This answer names no source, so check it before you rely on it.
        </p>
      )}
      {run.notice && <p className="text-sm text-gray-700 bg-gray-50 border border-gray-200 rounded-lg p-3 whitespace-pre-wrap">{run.notice}</p>}
      {run.actions.map((action) => (
        <Proposal key={action.id} action={action} canDecide={canDecide} onChange={onChange} />
      ))}
      {run.sources.length > 0 && <Sources sources={run.sources} />}
    </div>
  );
}

function Sources({ sources }: { sources: Source[] }) {
  return (
    <details className="text-sm">
      <summary className="cursor-pointer text-gray-600 font-medium">Sources ({sources.length})</summary>
      <ul className="mt-2 space-y-2">
        {sources.map((s) => (
          <li key={s.id} className="border border-gray-200 rounded-lg p-3 bg-gray-50">
            <p className="font-medium text-[#1e2030] break-words">
              [{s.id}] {s.label}
              {s.failed && <span className="ml-2 text-red-700">did not work</span>}
              {!s.cited && !s.failed && <span className="ml-2 text-gray-500 font-normal">not used in the answer</span>}
            </p>
            {s.url && (
              <a href={s.url} target="_blank" rel="noreferrer" className="text-xs text-blue-700 underline break-all">
                Open source
              </a>
            )}
            {s.arguments && <p className="text-xs text-gray-600 font-mono break-all mt-1">{JSON.stringify(s.arguments)}</p>}
            {s.time && <p className="text-xs text-gray-500 mt-1">Read {new Date(s.time).toLocaleString()}</p>}
            <pre className="mt-2 text-xs text-gray-700 whitespace-pre-wrap break-all max-h-48 overflow-y-auto">{s.excerpt}</pre>
          </li>
        ))}
      </ul>
    </details>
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

function Proposal({ action, canDecide, onChange }: { action: RunAction; canDecide: boolean; onChange: () => Promise<void> }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState(JSON.stringify(action.arguments, null, 2));
  const [status, setStatus] = useState<ActionStatus>({
    status: action.status,
    retry_count: action.retry_count,
    execution_result: action.execution_result,
    verification: action.verification,
    undo_status: action.undo_status,
    undo_result: action.undo_result,
    paged_at: action.paged_at,
  });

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
  const paged = Boolean(status.paged_at);

  return (
    <div className="p-4 bg-yellow-50/50 border border-yellow-200 rounded-lg text-sm">
      <p className="font-bold text-yellow-800">Suggested change</p>
      <p className="mt-1 text-[#1e2030] break-words">
        {action.server}: {action.tool} · risk {action.risk_tier} ({RISK[action.risk_tier]})
      </p>
      <p className="mt-1 text-gray-600">{actionLabel(status.status)}</p>

      {editing ? (
        <div className="mt-2">
          <label className="text-xs font-bold text-gray-700" htmlFor={`args-${action.id}`}>Inputs (JSON)</label>
          <textarea
            id={`args-${action.id}`}
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            rows={8}
            className="mt-1 w-full text-xs font-mono bg-white border border-yellow-300 rounded p-2"
          />
          <p className="mt-1 text-xs text-gray-500">The risk is checked again for the new inputs. The tool cannot be changed.</p>
        </div>
      ) : (
        <pre className="mt-2 text-xs bg-white border border-yellow-200 rounded p-2 whitespace-pre-wrap break-all max-h-60 overflow-y-auto">{JSON.stringify(action.arguments, null, 2)}</pre>
      )}

      {status.status === 'pending' && canDecide && (
        <div className="mt-3 flex flex-wrap gap-2">
          {editing ? (
            <>
              <button onClick={save} disabled={busy} className="px-4 py-2 bg-[#e03a55] hover:bg-[#c42f48] text-white rounded font-bold disabled:opacity-50">
                {busy ? 'Saving…' : 'Save inputs'}
              </button>
              <button onClick={() => { setEditing(false); setDraft(JSON.stringify(action.arguments, null, 2)); }} disabled={busy} className="px-4 py-2 bg-white border border-gray-300 hover:bg-gray-50 text-gray-700 rounded font-bold disabled:opacity-50">
                Cancel
              </button>
            </>
          ) : (
            <>
              <button onClick={approve} disabled={busy} className="px-4 py-2 bg-[#1e2030] hover:bg-black text-white rounded font-bold disabled:opacity-50">
                {busy ? 'Approving…' : 'Approve and run'}
              </button>
              <button onClick={() => setEditing(true)} disabled={busy} className="px-4 py-2 bg-white border border-gray-300 hover:bg-gray-50 text-gray-700 rounded font-bold disabled:opacity-50">
                Edit inputs
              </button>
              <button onClick={reject} disabled={busy} className="px-4 py-2 bg-white border border-gray-300 hover:bg-gray-50 text-gray-700 rounded font-bold disabled:opacity-50">
                Reject
              </button>
            </>
          )}
        </div>
      )}
      {status.status === 'pending' && !canDecide && (
        <p className="mt-2 text-gray-600 italic">An admin or engineer can approve this.</p>
      )}

      {status.status === 'executed' && (
        <div className="mt-2 text-gray-700">
          <p>Check: {verification === 'passed' ? 'passed' : verification === 'failed' ? 'failed' : 'not available'}</p>
          {Object.keys(status.execution_result ?? {}).length > 0 && (
            <details className="mt-1">
              <summary className="cursor-pointer text-xs text-gray-600">Result</summary>
              <pre className="mt-1 text-xs bg-white border border-yellow-200 rounded p-2 whitespace-pre-wrap break-all max-h-60 overflow-y-auto">{JSON.stringify(status.execution_result, null, 2)}</pre>
            </details>
          )}
          {status.undo_status === 'available' && canDecide && (
            <button onClick={undo} disabled={busy} className="mt-2 px-4 py-2 bg-white border border-gray-300 hover:bg-gray-50 text-gray-700 rounded font-bold disabled:opacity-50">
              {busy ? 'Undoing…' : 'Undo this change'}
            </button>
          )}
          {status.undo_status === 'running' && <p className="mt-2 text-gray-600">Undoing…</p>}
          {status.undo_status === 'failed' && <p className="mt-2 text-red-700">The undo failed. The on-call person was paged.</p>}
        </div>
      )}

      {status.status === 'failed' && (
        <div className="mt-2 text-red-700">
          <p>{failure || 'The tool reported a failure.'}</p>
          {paged && <p className="text-xs mt-1">The on-call person was paged.</p>}
        </div>
      )}
      {status.status === 'undo_failed' && <p className="mt-2 text-red-700">The undo failed. The on-call person was paged.</p>}
      {status.status === 'rejected' && action.rejection_reason && <p className="mt-2 text-gray-600 italic">{action.rejection_reason}</p>}
      {status.retry_count > 0 && <p className="mt-1 text-xs text-gray-500">Tried {status.retry_count + 1} times.</p>}
      {error && <p role="alert" className="mt-2 text-red-700">{error}</p>}
    </div>
  );
}
