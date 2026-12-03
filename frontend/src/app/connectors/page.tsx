'use client';

import { useCallback, useEffect, useState } from 'react';
import Link from 'next/link';
import { api, errorText } from '@/utils/api';
import ActivityLog from '@/components/connectors/ActivityLog';
import Catalogue from '@/components/connectors/Catalogue';
import ServerCard from '@/components/connectors/ServerCard';
import { Catalog, Notice, plainButton, primaryButton, Server } from '@/components/connectors/shared';

type Tab = 'mine' | 'browse' | 'activity';

export default function ConnectorsPage() {
  const [tab, setTab] = useState<Tab>('mine');
  const [isAdmin, setIsAdmin] = useState(false);
  const [catalog, setCatalog] = useState<Catalog | null>(null);
  const [servers, setServers] = useState<Server[] | null>(null);
  const [error, setError] = useState('');

  const loadServers = useCallback(async () => {
    setServers(await api<Server[]>('/mcp/servers/'));
  }, []);

  const load = useCallback(async () => {
    try {
      const [me, list] = await Promise.all([
        api<{ role: string }>('/auth/me/'),
        api<Catalog>('/mcp/catalog/'),
        loadServers(),
      ]);
      setIsAdmin(me.role === 'admin');
      setCatalog(list);
      setError('');
    } catch (err) {
      setError(errorText(err));
    }
  }, [loadServers]);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- state is set after the request
    void load();
  }, [load]);

  const tabs: [Tab, string][] = [['mine', 'Connected'], ['browse', 'Browse']];
  if (isAdmin) tabs.push(['activity', 'Activity']);

  return (
    <div className="min-h-screen bg-[#161722] text-gray-200 p-4 sm:p-8 font-sans">
      <div className="max-w-6xl mx-auto">
        <div className="flex flex-col sm:flex-row justify-between items-start gap-4 mb-8">
          <div>
            <div className="text-xs font-mono text-rose-500 mb-2 uppercase tracking-widest">{'// Tools'}</div>
            <h1 className="text-4xl font-bold text-white tracking-tight">Connectors</h1>
            <p className="text-gray-400 mt-2 text-sm">Connect the tools your team uses. Everyone signs in with their own account.</p>
          </div>
          <Link href="/dashboard" className={plainButton}>Dashboard</Link>
        </div>

        <nav aria-label="Connector sections" className="flex gap-1 p-1 bg-[#1e2030] rounded-lg border border-gray-700/50 mb-6 w-fit">
          {tabs.map(([key, label]) => (
            <button
              key={key}
              aria-current={tab === key ? 'page' : undefined}
              onClick={() => setTab(key)}
              className={`px-4 py-2 text-sm font-medium rounded-md transition-colors ${tab === key ? 'bg-[#e03a55] text-white' : 'text-gray-300 hover:text-white'}`}
            >
              {label}
            </button>
          ))}
        </nav>

        {error && (
          <div className="space-y-3">
            <Notice text={error} />
            <button className={plainButton} onClick={load}>Try again</button>
          </div>
        )}
        {!error && (!catalog || !servers) && <p className="text-gray-400 text-sm">Loading connectors...</p>}

        {catalog && servers && tab === 'mine' &&
          (servers.length === 0 ? (
            <div className="text-center py-16 bg-[#1e2030] rounded-xl border border-dashed border-gray-700">
              <p className="text-gray-300">No connectors yet.</p>
              <button className={`${primaryButton} mt-4`} onClick={() => setTab('browse')}>Browse connectors</button>
            </div>
          ) : (
            <ul className="space-y-4">
              {servers.map((s) => (
                <ServerCard key={s.id} server={s} redirectUri={catalog.redirect_uri} isAdmin={isAdmin} onChange={loadServers} />
              ))}
            </ul>
          ))}

        {catalog && servers && tab === 'browse' && (
          <Catalogue
            catalog={catalog}
            servers={servers}
            isAdmin={isAdmin}
            onAdded={(server) => {
              setServers((old) => [...(old ?? []), server]);
              setTab('mine');
            }}
          />
        )}

        {tab === 'activity' && isAdmin && <ActivityLog />}
      </div>
    </div>
  );
}
