'use client';

import { useCallback, useEffect, useState } from 'react';
import Link from 'next/link';
import { api, errorText } from '@/utils/api';
import { card, Notice, plainButton } from '@/components/connectors/shared';
import RunView, { isActive, Run, RunSummary } from '@/components/RunView';

const REFRESH_MS = 5000;
const STATUS = {
  queued: 'Waiting to start',
  running: 'Investigating',
  waiting_approval: 'Suggested a change',
  done: 'Done',
  failed: 'Failed',
  cancelled: 'Stopped',
};

export default function AlertsPage() {
  const [alerts, setAlerts] = useState<RunSummary[] | null>(null);
  const [open, setOpen] = useState<string | null>(null);
  const [run, setRun] = useState<Run | null>(null);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    try {
      const [list, detail] = await Promise.all([
        api<RunSummary[]>('/alerts/'),
        open ? api<Run>(`/alerts/${open}/`) : null,
      ]);
      setAlerts(list);
      setRun(detail);
      setError('');
    } catch (err) {
      setError(errorText(err));
    }
  }, [open]);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- state is set after the request
    void load();
    const timer = setInterval(load, REFRESH_MS);
    return () => clearInterval(timer);
  }, [load]);

  return (
    <div className="min-h-screen bg-[#161722] text-gray-200 p-4 sm:p-8 font-sans">
      <div className="max-w-4xl mx-auto">
        <div className="flex flex-col sm:flex-row justify-between items-start gap-4 mb-8">
          <div>
            <div className="text-xs font-mono text-rose-500 mb-2 uppercase tracking-widest">{'// Investigations'}</div>
            <h1 className="text-4xl font-bold text-white tracking-tight">Alerts</h1>
            <p className="text-gray-400 mt-2 text-sm">The AI looks into signed Datadog alerts. It only reads; it changes nothing.</p>
          </div>
          <Link href="/dashboard" className={plainButton}>Dashboard</Link>
        </div>

        <Notice text={error} />
        {!error && !alerts && <p className="text-gray-400 text-sm">Loading alerts...</p>}
        {alerts?.length === 0 && (
          <div className="text-center py-16 bg-[#1e2030] rounded-xl border border-dashed border-gray-700 px-4">
            <p className="text-gray-300">No alerts yet.</p>
            <p className="text-gray-400 text-sm mt-2">
              An admin must add a signed Datadog address and choose <em>Use my sign-in for alerts</em> on the Connectors page.
            </p>
          </div>
        )}

        <ul className="space-y-4">
          {alerts?.map((alert) => (
            <li key={alert.id} className={card}>
              <button className="w-full text-left" aria-expanded={open === alert.id} onClick={() => setOpen(open === alert.id ? null : alert.id)}>
                <span className="block text-lg font-bold text-white break-words">{alert.input_text.split('\n')[0] || 'Alert'}</span>
                <span className="block text-sm text-gray-400 mt-1">
                  {STATUS[alert.status]}
                  {alert.urgency && ` · ${alert.urgency} urgency`}
                  {alert.service && ` · ${alert.service}`}
                  {` · ${new Date(alert.created_at).toLocaleString()}`}
                </span>
              </button>
              {open === alert.id && (
                <div className="mt-4 bg-white text-[#1e2030] rounded-lg p-5">
                  {run?.id === alert.id ? <RunView run={run} canDecide onChange={load} /> : <p className="text-sm text-gray-500">Loading...</p>}
                  {run?.id === alert.id && !isActive(run) && (
                    <details className="mt-4 text-sm">
                      <summary className="cursor-pointer text-gray-600 font-medium">Alert text</summary>
                      <p className="mt-2 whitespace-pre-wrap break-words text-gray-700">{run.input_text}</p>
                    </details>
                  )}
                </div>
              )}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
