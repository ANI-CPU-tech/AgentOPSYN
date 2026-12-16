'use client';

import { useCallback, useEffect, useState } from 'react';
import { HistoryIcon, ShieldIcon } from '@/components/icons';
import { buttonClass, EmptyState, LoadingState, Notice, Panel } from '@/components/ui';
import { dateTime } from '@/lib/format';
import { api, errorText } from '@/utils/api';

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
        <p className="text-sm text-muted-foreground">Every connection and tool call. The database refuses edits and deletions.</p>
        <button type="button" className={buttonClass()} onClick={verify}>
          <ShieldIcon aria-hidden="true" />
          Check for tampering
        </button>
      </div>
      <Notice text={error} />
      {check && (
        <Notice
          kind={check.ok ? 'success' : 'error'}
          text={check.ok ? `${check.checked} records checked. No problem found.` : `Record ${check.first_bad} does not match. Someone may have changed the history.`}
        />
      )}
      {!entries ? (
        !error && <LoadingState label="Loading activity…" />
      ) : entries.length === 0 ? (
        <Panel>
          <EmptyState icon={<HistoryIcon />} title="Nothing has happened yet." />
        </Panel>
      ) : (
        <Panel bodyClassName="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <caption className="sr-only">Connector activity, newest first</caption>
            <thead className="border-b bg-muted/60 text-muted-foreground">
              <tr>
                {['Time', 'Event', 'Person', 'Connector', 'Tool', 'Details'].map((h) => (
                  <th key={h} scope="col" className="px-4 py-3 font-medium">
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y">
              {entries.map((e) => (
                <tr key={e.sequence} className="align-top transition-colors hover:bg-muted/40">
                  <td className="px-4 py-3 whitespace-nowrap text-muted-foreground">{dateTime(e.created_at)}</td>
                  <td className="px-4 py-3 font-medium">{e.event.replaceAll('_', ' ')}</td>
                  <td className="px-4 py-3">{e.actor_email}</td>
                  <td className="px-4 py-3">{e.server_name}</td>
                  <td className="px-4 py-3 font-mono break-all">{e.tool_name}</td>
                  <td className="max-w-xs px-4 py-3 font-mono text-xs break-words text-muted-foreground">
                    {Object.keys(e.detail).length > 0 && JSON.stringify(e.detail)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Panel>
      )}
      {more && entries && (
        <button type="button" className={buttonClass()} onClick={() => load(entries[entries.length - 1].sequence)}>
          Show older
        </button>
      )}
    </div>
  );
}
