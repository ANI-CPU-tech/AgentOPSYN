'use client';

import { useCallback, useEffect, useState } from 'react';
import { Proposal, type ArgumentWarning, type RunAction } from '@/components/RunView';
import { ApprovalIcon, RefreshIcon } from '@/components/icons';
import { buttonClass, EmptyState, Notice, PageHeader, Panel, Skeleton } from '@/components/ui';
import { dateTime, relativeTime } from '@/lib/format';
import { canDecide, useSession } from '@/lib/session';
import { api, errorText } from '@/utils/api';

/** An action as actions/ returns it; payload carries the tool and inputs (agent/graph.py). */
interface QueuedAction {
  id: string;
  action_type: string;
  payload: { server?: string; tool?: string; risk_tier?: number; arguments?: Record<string, unknown>; warnings?: ArgumentWarning[] };
  impact_summary: string;
  status: RunAction['status'];
  approved_at: string | null;
  executed_at: string | null;
  execution_result: Record<string, unknown>;
  verification: Record<string, unknown>;
  rejection_reason: string;
  retry_count: number;
  undo_status: RunAction['undo_status'];
  undo_result: Record<string, unknown>;
  paged_at: string | null;
  page_result: RunAction['page_result'];
  runbook_id: string | null;
  created_at: string;
  updated_at: string;
}

const asRunAction = (a: QueuedAction): RunAction => ({
  ...a,
  server: a.payload.server ?? a.action_type,
  tool: a.payload.tool ?? a.action_type,
  risk_tier: a.payload.risk_tier ?? 1,
  arguments: a.payload.arguments ?? {},
  warnings: a.payload.warnings ?? [],
});

export default function ApprovalsPage() {
  const { user, refreshPending } = useSession();
  const [pending, setPending] = useState<QueuedAction[] | null>(null);
  // Changes decided on this page stay visible, so people see the run, the check and undo.
  const [decided, setDecided] = useState<Record<string, QueuedAction>>({});
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    try {
      setPending(await api<QueuedAction[]>('/actions/pending/'));
      setError('');
    } catch (err) {
      setError(errorText(err));
    }
    refreshPending();
  }, [refreshPending]);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- state is set after the request
    if (canDecide(user)) void load();
  }, [load, user]);

  const changed = async (id: string) => {
    try {
      const fresh = await api<QueuedAction>(`/actions/${id}/`);
      setDecided((old) => ({ ...old, [id]: fresh }));
    } catch (err) {
      setError(errorText(err));
    }
    await load();
  };

  if (!canDecide(user)) {
    return (
      <>
        <PageHeader title="Approvals" />
        <Notice kind="info" text="Only admins and engineers can approve changes." />
      </>
    );
  }

  const shown = [...(pending ?? []).filter((a) => !decided[a.id]), ...Object.values(decided)].sort((a, b) => b.created_at.localeCompare(a.created_at));

  return (
    <>
      <PageHeader
        title="Approvals"
        description="Changes the AI suggested. Nothing runs until a person approves the exact inputs, and every run is checked and can be undone where the tool allows."
        actions={
          <button type="button" className={buttonClass('secondary', 'sm')} onClick={load}>
            <RefreshIcon /> Refresh
          </button>
        }
      />
      <Notice text={error} />
      {!pending && !error && (
        <div className="space-y-4">
          <Skeleton className="h-40" />
          <Skeleton className="h-40" />
        </div>
      )}
      {pending && shown.length === 0 && (
        <Panel>
          <EmptyState icon={<ApprovalIcon />} title="Nothing is waiting for a decision">
            When the AI suggests a change in a question or an alert, it shows up here too.
          </EmptyState>
        </Panel>
      )}
      <ul className="space-y-4">
        {shown.map((action) => (
          <Panel
            as="li"
            key={`${action.id}-${action.updated_at}`}
            title={action.impact_summary || action.action_type}
            icon={<ApprovalIcon />}
            action={
              <time dateTime={action.created_at} title={dateTime(action.created_at)} className="text-xs text-muted-foreground">
                Suggested {relativeTime(action.created_at)}
              </time>
            }
          >
            <Proposal action={asRunAction(action)} canDecide onChange={() => changed(action.id)} />
          </Panel>
        ))}
      </ul>
    </>
  );
}
