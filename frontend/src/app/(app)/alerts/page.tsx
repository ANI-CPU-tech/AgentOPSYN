'use client';

import Link from 'next/link';
import { useCallback, useEffect, useState } from 'react';
import { BellIcon, ChevronDownIcon } from '@/components/icons';
import RunView, { isActive, Run, RunSummary } from '@/components/RunView';
import { Badge, EmptyState, Notice, PageHeader, Panel, Skeleton, Spinner, LoadingState } from '@/components/ui';
import { dateTime, relativeTime, RUN_STATUS } from '@/lib/format';
import { canDecide, useSession } from '@/lib/session';
import { api, errorText } from '@/utils/api';

const REFRESH_MS = 5000;

export default function AlertsPage() {
  const { user } = useSession();
  const [alerts, setAlerts] = useState<RunSummary[] | null>(null);
  const [open, setOpen] = useState<string | null>(null);
  const [run, setRun] = useState<Run | null>(null);
  const [error, setError] = useState('');
  const allowed = canDecide(user);

  const load = useCallback(async () => {
    try {
      const [list, detail] = await Promise.all([api<RunSummary[]>('/alerts/'), open ? api<Run>(`/alerts/${open}/`) : null]);
      setAlerts(list);
      setRun(detail);
      setError('');
    } catch (err) {
      setError(errorText(err));
    }
  }, [open]);

  useEffect(() => {
    if (!allowed) return;
    // eslint-disable-next-line react-hooks/set-state-in-effect -- state is set after the request
    void load();
    const timer = setInterval(load, REFRESH_MS);
    return () => clearInterval(timer);
  }, [load, allowed]);

  if (!allowed) {
    return (
      <>
        <PageHeader title="Alerts" />
        <Notice kind="info" text="Only admins and engineers can read alert investigations." />
      </>
    );
  }

  return (
    <>
      <PageHeader title="Alerts" description="The AI looks into signed Datadog alerts. It only reads; any change it suggests waits for a person." />
      <Notice text={error} />
      {!error && !alerts && (
        <div className="space-y-3">
          <Skeleton className="h-20" />
          <Skeleton className="h-20" />
        </div>
      )}
      {alerts?.length === 0 && (
        <Panel>
          <EmptyState icon={<BellIcon />} title="No alerts yet">
            An admin adds a signed Datadog address in{' '}
            <Link className="text-primary hover:underline" href="/settings/webhooks">
              Settings
            </Link>{' '}
            and chooses <em>Use my sign-in for alerts</em> on a connector.
          </EmptyState>
        </Panel>
      )}
      <ul className="space-y-3">
        {alerts?.map((alert) => {
          const status = RUN_STATUS[alert.status];
          const expanded = open === alert.id;
          const working = alert.status === 'queued' || alert.status === 'running';
          return (
            <Panel as="li" key={alert.id} bodyClassName="">
              <button type="button" className="flex w-full items-start gap-3 p-4 text-left" aria-expanded={expanded} onClick={() => setOpen(expanded ? null : alert.id)}>
                <span className="min-w-0 flex-1">
                  <span className="block font-medium break-words">{alert.input_text.split('\n')[0] || 'Alert'}</span>
                  <span className="mt-1.5 flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
                    <Badge tone={status.tone}>
                      {working && <Spinner />}
                      {status.label}
                    </Badge>
                    {alert.urgency && <Badge tone={alert.urgency === 'high' ? 'destructive' : 'neutral'}>{alert.urgency} urgency</Badge>}
                    {alert.service && <span className="font-mono">{alert.service}</span>}
                    <time dateTime={alert.created_at} title={dateTime(alert.created_at)}>
                      {relativeTime(alert.created_at)}
                    </time>
                  </span>
                </span>
                <ChevronDownIcon className={`mt-1 text-muted-foreground transition-transform ${expanded ? 'rotate-180' : ''}`} />
              </button>
              {expanded && (
                <div className="border-t p-4">
                  {run?.id === alert.id ? <RunView run={run} canDecide onChange={load} /> : <LoadingState label="Loading the investigation..." />}
                  {run?.id === alert.id && !isActive(run) && (
                    <details className="mt-4 text-sm">
                      <summary className="cursor-pointer font-medium text-muted-foreground hover:text-foreground">Alert text</summary>
                      <p className="mt-2 break-words whitespace-pre-wrap text-muted-foreground">{run.input_text}</p>
                    </details>
                  )}
                </div>
              )}
            </Panel>
          );
        })}
      </ul>
    </>
  );
}
