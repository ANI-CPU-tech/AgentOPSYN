'use client';

import { useCallback, useEffect, useState } from 'react';
import { api, errorText } from '@/utils/api';
import { Notice, plainButton } from './shared';

interface Entry {
  sequence: number;
  event: string;
  actor_email: string;
  server_name: string;
  tool_name: string;
  detail: Record<string, unknown>;
  created_at: string;
}

const PAGE = 100;

export default function ActivityLog() {
  const [entries, setEntries] = useState<Entry[] | null>(null);
  const [more, setMore] = useState(false);
  const [error, setError] = useState('');
  const [check, setCheck] = useState<{ ok: boolean; checked: number; first_bad: number | null } | null>(null);

  const load = useCallback(async (before?: number) => {
    try {
      const page = await api<Entry[]>(`/mcp/audit/${before ? `?before=${before}` : ''}`);
      setEntries((old) => (before ? [...(old ?? []), ...page] : page));
      setMore(page.length === PAGE);
      setError('');
    } catch (err) {
      setError(errorText(err));
    }
  }, []);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- state is set after the request
    void load();
  }, [load]);

  const verify = async () => {
    try {
      setCheck(await api('/mcp/audit/verify/'));
      setError('');
    } catch (err) {
      setError(errorText(err));
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <p className="text-sm text-gray-400">Every connection and tool call. The database refuses edits and deletions.</p>
        <button className={plainButton} onClick={verify}>Check for tampering</button>
      </div>
      <Notice text={error} />
      {check && (
        <Notice
          kind={check.ok ? 'info' : 'error'}
          text={check.ok ? `${check.checked} records checked. No problem found.` : `Record ${check.first_bad} does not match. Someone may have changed the history.`}
        />
      )}
      {!entries ? (
        !error && <p className="text-sm text-gray-400">Loading activity...</p>
      ) : entries.length === 0 ? (
        <p className="text-sm text-gray-400">Nothing has happened yet.</p>
      ) : (
        <div className="overflow-x-auto border border-gray-700/50 rounded-xl">
          <table className="w-full text-sm text-left">
            <thead className="bg-[#1e2030] text-gray-400">
              <tr>
                {['Time', 'Event', 'Person', 'Connector', 'Tool', 'Details'].map((h) => (
                  <th key={h} scope="col" className="px-4 py-3 font-medium">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-800">
              {entries.map((e) => (
                <tr key={e.sequence} className="align-top">
                  <td className="px-4 py-3 whitespace-nowrap text-gray-400">{new Date(e.created_at).toLocaleString()}</td>
                  <td className="px-4 py-3 text-white">{e.event.replaceAll('_', ' ')}</td>
                  <td className="px-4 py-3 text-gray-300">{e.actor_email}</td>
                  <td className="px-4 py-3 text-gray-300">{e.server_name}</td>
                  <td className="px-4 py-3 text-gray-300 font-mono break-all">{e.tool_name}</td>
                  <td className="px-4 py-3 text-xs text-gray-400 font-mono max-w-xs break-words">
                    {Object.keys(e.detail).length > 0 && JSON.stringify(e.detail)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {more && entries && (
        <button className={plainButton} onClick={() => load(entries[entries.length - 1].sequence)}>Show older</button>
      )}
    </div>
  );
}
