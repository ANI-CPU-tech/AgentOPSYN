'use client';

import Link from 'next/link';
import { useParams } from 'next/navigation';
import { useCallback, useEffect, useState } from 'react';
import { ArrowLeftIcon, CheckIcon, HistoryIcon } from '@/components/icons';
import { Badge, buttonClass, CopyButton, Field, inputClass, LoadingState, Notice, Panel, Spinner } from '@/components/ui';
import { dateTime, relativeTime, RUNBOOK_STATUS } from '@/lib/format';
import { canDecide, useSession } from '@/lib/session';
import { api, errorText } from '@/utils/api';

interface Runbook {
  id: string;
  title: string;
  content: string;
  version: number;
  status: 'draft' | 'published' | 'archived';
  success_count: number;
  failure_count: number;
  success_score: number;
  created_by_email?: string | null;
  reviewed_by_email?: string | null;
  reviewed_at?: string | null;
  updated_at: string;
}

interface Version {
  id: string;
  version: number;
  title: string;
  content: string;
  changed_by_email?: string | null;
  change_note: string;
  created_at: string;
}

export default function RunbookPage() {
  const params = useParams<{ id: string }>();
  const { user } = useSession();
  const [runbook, setRunbook] = useState<Runbook | null>(null);
  const [versions, setVersions] = useState<Version[]>([]);
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [info, setInfo] = useState('');

  const load = useCallback(async () => {
    try {
      const [book, history] = await Promise.all([api<Runbook>(`/runbooks/${params.id}/`), api<Version[]>(`/runbooks/${params.id}/versions/`)]);
      setRunbook(book);
      setDraft(book.content);
      setVersions(history);
    } catch (err) {
      setError(errorText(err));
    }
  }, [params.id]);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- state is set after the request
    void load();
  }, [load]);

  const act = async (work: () => Promise<Runbook>, done: string) => {
    setBusy(true);
    setError('');
    setInfo('');
    try {
      setRunbook(await work());
      setEditing(false);
      setInfo(done);
      await load();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  };

  const save = () => act(() => api<Runbook>(`/runbooks/${params.id}/`, 'PUT', { content: draft, note: 'Edited on the website' }), 'Saved as a new version.');
  const publish = () => act(() => api<Runbook>(`/runbooks/${params.id}/publish/`, 'POST', {}), 'Published. Everyone can now find it in search.');

  if (!runbook) {
    return error ? (
      <div className="space-y-3">
        <Notice text={error} />
        <Link href="/runbooks" className={buttonClass()}>
          <ArrowLeftIcon />
          All runbooks
        </Link>
      </div>
    ) : (
      <LoadingState label="Loading runbook…" />
    );
  }

  const canEdit = canDecide(user);
  const status = RUNBOOK_STATUS[runbook.status];
  const tries = runbook.success_count + runbook.failure_count;

  return (
    <div className="mx-auto w-full max-w-4xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Link href="/runbooks" className="inline-flex items-center gap-1.5 rounded-sm text-sm text-muted-foreground hover:text-foreground">
          <ArrowLeftIcon />
          All runbooks
        </Link>
        <div className="flex flex-wrap gap-2">
          {!editing && <CopyButton text={runbook.content} label="Copy text" size="md" />}
          {canEdit && !editing && runbook.status !== 'archived' && (
            <button type="button" onClick={() => setEditing(true)} className={buttonClass()}>
              Edit
            </button>
          )}
          {user.role === 'admin' && runbook.status === 'draft' && !editing && (
            <button type="button" onClick={publish} disabled={busy} className={buttonClass('primary')}>
              {busy ? <Spinner /> : <CheckIcon />}
              {busy ? 'Publishing…' : 'Publish'}
            </button>
          )}
        </div>
      </div>

      {runbook.status === 'draft' && (
        <Notice
          kind="warning"
          text={user.role === 'admin' ? 'This is a draft. Check the steps, then publish it so search can find it.' : 'This is a draft. An admin must review and publish it before search can find it.'}
        />
      )}
      <Notice text={error} />
      <Notice text={info} kind="success" />

      <Panel bodyClassName="p-6 md:p-8">
        <div className="mb-4 flex flex-wrap items-center gap-2">
          <Badge tone={status.tone}>{status.label}</Badge>
          <Badge>v{runbook.version}</Badge>
          <Badge tone={tries ? 'info' : 'neutral'}>{tries ? `Worked ${runbook.success_count} of ${tries} times` : 'Not used yet'}</Badge>
        </div>

        <h1 className="font-display text-2xl font-bold break-words sm:text-3xl">{runbook.title}</h1>
        <p className="mt-2 text-xs text-muted-foreground">
          Updated <time dateTime={runbook.updated_at} title={dateTime(runbook.updated_at)}>{relativeTime(runbook.updated_at)}</time>
          {runbook.created_by_email ? ` · created by ${runbook.created_by_email}` : ''}
          {runbook.reviewed_by_email ? ` · reviewed by ${runbook.reviewed_by_email}` : ''}
        </p>

        {editing ? (
          <div className="mt-6 space-y-3">
            <Field label="Runbook text" hint="Saving keeps the old text as a permanent version.">
              <textarea
                value={draft}
                onChange={(event) => setDraft(event.target.value)}
                rows={20}
                className={`${inputClass} font-mono leading-relaxed`}
              />
            </Field>
            <div className="flex flex-wrap gap-2">
              <button type="button" onClick={save} disabled={busy || !draft.trim() || draft === runbook.content} className={buttonClass('primary')}>
                {busy && <Spinner />}
                {busy ? 'Saving…' : 'Save new version'}
              </button>
              <button
                type="button"
                onClick={() => {
                  setEditing(false);
                  setDraft(runbook.content);
                }}
                disabled={busy}
                className={buttonClass()}
              >
                Cancel
              </button>
            </div>
          </div>
        ) : (
          // Written by the AI from untrusted text: shown as plain text only.
          <div className="mt-6 text-sm leading-relaxed whitespace-pre-wrap break-words">{runbook.content}</div>
        )}
      </Panel>

      <Panel title="Version history" icon={<HistoryIcon />}>
        {versions.length === 0 ? (
          <p className="text-sm text-muted-foreground">No older versions yet.</p>
        ) : (
          <ul className="divide-y">
            {versions.map((version) => (
              <li key={version.id} className="py-3 first:pt-0 last:pb-0">
                <details className="group">
                  <summary className="flex cursor-pointer flex-wrap items-center gap-2 rounded-sm text-sm">
                    <Badge>v{version.version}</Badge>
                    <span>{dateTime(version.created_at)}</span>
                    {version.changed_by_email && <span className="text-muted-foreground">· {version.changed_by_email}</span>}
                    {version.change_note && <span className="text-muted-foreground">· {version.change_note}</span>}
                  </summary>
                  <div className="mt-3 rounded-md border bg-muted/50 p-3 text-xs leading-relaxed whitespace-pre-wrap break-words text-muted-foreground">{version.content}</div>
                </details>
              </li>
            ))}
          </ul>
        )}
      </Panel>
    </div>
  );
}
