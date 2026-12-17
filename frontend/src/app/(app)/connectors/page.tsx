'use client';

import { useCallback, useEffect, useState } from 'react';
import ActivityLog from '@/components/connectors/ActivityLog';
import Catalogue from '@/components/connectors/Catalogue';
import ServerCard from '@/components/connectors/ServerCard';
import type { Catalog, Server } from '@/components/connectors/shared';
import { PlugIcon, PlusIcon } from '@/components/icons';
import { Badge, buttonClass, EmptyState, Notice, PageHeader, Panel, Skeleton, Tabs, type TabSpec } from '@/components/ui';
import { useSession } from '@/lib/session';
import { api, errorText } from '@/utils/api';

export default function ConnectorsPage() {
  const { user } = useSession();
  const isAdmin = user.role === 'admin';
  const [tab, setTab] = useState('mine');
  const [catalog, setCatalog] = useState<Catalog | null>(null);
  const [servers, setServers] = useState<Server[] | null>(null);
  const [error, setError] = useState('');

  const loadServers = useCallback(async () => {
    setServers(await api<Server[]>('/mcp/servers/'));
  }, []);

  const load = useCallback(async () => {
    try {
      const [list] = await Promise.all([api<Catalog>('/mcp/catalog/'), loadServers()]);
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

  const waiting = (servers ?? []).reduce((sum, s) => sum + (s.tool_count.needs_admin ?? 0), 0);

  const tabs: TabSpec[] = [
    { id: 'mine', label: <>Connected{servers && servers.length > 0 && <Badge>{servers.length}</Badge>}</> },
    { id: 'browse', label: 'Browse' },
  ];
  if (isAdmin) tabs.push({ id: 'activity', label: 'Activity' });

  return (
    <>
      <PageHeader title="Connectors" description="Connect the tools your team uses. Everyone signs in with their own account." />

      {error && (
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex-1">
            <Notice text={error} />
          </div>
          <button type="button" className={buttonClass()} onClick={load}>
            Try again
          </button>
        </div>
      )}

      {waiting > 0 && (
        <p role="status" className="rounded-md border border-warning/40 bg-warning/5 p-3 text-sm">
          {waiting} {waiting === 1 ? 'tool needs' : 'tools need'} an admin&apos;s review before the AI can use{' '}
          {waiting === 1 ? 'it' : 'them'}.{' '}
          {isAdmin ? 'Open a connector below and review its tools.' : 'Ask an admin to review them here.'}
        </p>
      )}

      <Tabs tabs={tabs} active={tab} onChange={setTab} label="Connector sections">
        {tab === 'activity' && isAdmin ? (
          <ActivityLog />
        ) : !catalog || !servers ? (
          !error && (
            <div role="status" aria-label="Loading connectors" className="space-y-4">
              <Skeleton className="h-28" />
              <Skeleton className="h-28" />
            </div>
          )
        ) : tab === 'browse' ? (
          <Catalogue
            catalog={catalog}
            servers={servers}
            isAdmin={isAdmin}
            onAdded={(server) => {
              setServers((old) => [...(old ?? []), server]);
              setTab('mine');
            }}
          />
        ) : servers.length === 0 ? (
          <Panel>
            <EmptyState
              icon={<PlugIcon />}
              title="No connectors yet."
              action={
                <button type="button" className={buttonClass('primary')} onClick={() => setTab('browse')}>
                  <PlusIcon />
                  Browse connectors
                </button>
              }
            >
              Connect GitHub, Sentry or another tool so RunWISE can look things up for you.
            </EmptyState>
          </Panel>
        ) : (
          <ul className="space-y-4">
            {servers.map((s) => (
              <ServerCard key={s.id} server={s} redirectUri={catalog.redirect_uri} isAdmin={isAdmin} onChange={loadServers} />
            ))}
          </ul>
        )}
      </Tabs>
    </>
  );
}
