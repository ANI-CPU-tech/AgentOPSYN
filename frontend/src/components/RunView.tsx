'use client';

import { useState } from 'react';
import { api, errorText } from '@/utils/api';

export interface RunAction {
  id: string;
  status: 'pending' | 'approved' | 'rejected' | 'executed' | 'failed';
  server: string;
  tool: string;
  risk_tier: number;
  arguments: Record<string, unknown>;
}

interface Source {
  id: string;
  kind: 'tool' | 'knowledge';
  label: string;
  arguments: Record<string, unknown> | null;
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
            {s.arguments && <p className="text-xs text-gray-600 font-mono break-all mt-1">{JSON.stringify(s.arguments)}</p>}
            {s.time && <p className="text-xs text-gray-500 mt-1">Read {new Date(s.time).toLocaleString()}</p>}
            <pre className="mt-2 text-xs text-gray-700 whitespace-pre-wrap break-all max-h-48 overflow-y-auto">{s.excerpt}</pre>
          </li>
        ))}
      </ul>
    </details>
  );
}

function Proposal({ action, canDecide, onChange }: { action: RunAction; canDecide: boolean; onChange: () => Promise<void> }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  const reject = async () => {
    setBusy(true);
    setError('');
    try {
      await api(`/actions/${action.id}/reject/`, 'POST', { reason: 'Rejected on the website.' });
      await onChange();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="p-4 bg-yellow-50/50 border border-yellow-200 rounded-lg text-sm">
      <p className="font-bold text-yellow-800">Suggested change: not made</p>
      <p className="mt-1 text-[#1e2030] break-words">
        {action.server}: {action.tool} · risk {action.risk_tier} ({RISK[action.risk_tier]})
      </p>
      <pre className="mt-2 text-xs bg-white border border-yellow-200 rounded p-2 whitespace-pre-wrap break-all max-h-60 overflow-y-auto">{JSON.stringify(action.arguments, null, 2)}</pre>
      {action.status === 'pending' ? (
        <>
          <p className="mt-2 text-gray-600">AgentOPSYN cannot make changes yet. You can reject this or leave it.</p>
          {canDecide && (
            <button onClick={reject} disabled={busy} className="mt-3 px-4 py-2 bg-white border border-gray-300 hover:bg-gray-50 text-gray-700 rounded font-bold disabled:opacity-50">
              {busy ? 'Rejecting...' : 'Reject'}
            </button>
          )}
        </>
      ) : (
        <p className="mt-2 text-gray-600 italic">{action.status === 'rejected' ? 'Rejected.' : action.status}</p>
      )}
      {error && <p role="alert" className="mt-2 text-red-700">{error}</p>}
    </div>
  );
}
