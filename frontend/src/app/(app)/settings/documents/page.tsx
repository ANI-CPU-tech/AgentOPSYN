'use client';

import { useCallback, useEffect, useState } from 'react';
import { BookIcon, TrashIcon } from '@/components/icons';
import { Badge, buttonClass, ConfirmBar, EmptyState, Field, inputClass, LoadingState, Notice, Panel, Spinner } from '@/components/ui';
import { relativeTime, type Tone } from '@/lib/format';
import { useSession } from '@/lib/session';
import { api, errorText } from '@/utils/api';

interface Doc {
  id: string;
  label: string;
  characters: number;
  status: string;
  searchable: boolean;
  added_at: string;
}

function state(doc: Doc): { label: string; tone: Tone } {
  if (doc.searchable) return { label: 'Searchable', tone: 'success' };
  if (doc.status === 'failed') return { label: 'Could not be read. Save it again.', tone: 'destructive' };
  return { label: 'Getting ready to search…', tone: 'info' };
}

/** 4.6: company documents the AI searches, such as runbooks and notes. */
export default function DocumentsPage() {
  const { user } = useSession();
  const canEdit = user.role !== 'viewer';
  const [docs, setDocs] = useState<Doc[] | null>(null);
  const [label, setLabel] = useState('');
  const [text, setText] = useState('');
  const [busy, setBusy] = useState(false);
  const [removing, setRemoving] = useState<string | null>(null);
  const [error, setError] = useState('');
  const [info, setInfo] = useState('');

  const load = useCallback(() => {
    api<Doc[]>('/knowledge/documents/')
      .then(setDocs)
      .catch((err) => setError(errorText(err)));
  }, []);
  useEffect(load, [load]);

  // Check again while a document is still being prepared.
  const waiting = docs?.some((d) => !d.searchable && d.status !== 'failed');
  useEffect(() => {
    if (!waiting) return;
    const timer = setInterval(load, 4000);
    return () => clearInterval(timer);
  }, [waiting, load]);

  const act = async (work: () => Promise<string>) => {
    setBusy(true);
    setError('');
    setInfo('');
    try {
      setInfo(await work());
      load();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  };

  const save = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    return act(async () => {
      const reply = await api<{ detail: string }>('/embeddings/ingest/', 'POST', { label: label.trim(), text });
      setLabel('');
      setText('');
      return reply.detail === 'Updated.' ? 'Document replaced. The old text is no longer searched.' : 'Document added.';
    });
  };

  const remove = (doc: Doc) =>
    act(async () => {
      await api(`/knowledge/documents/${doc.id}/`, 'DELETE');
      setRemoving(null);
      return `${doc.label} removed.`;
    });

  return (
    <>
      <Notice text={error} />
      <Notice text={info} kind="success" />
      {canEdit && (
        <Panel title="Add a document" icon={<BookIcon />}>
          <form onSubmit={save} className="space-y-3">
            <p className="text-sm text-muted-foreground">
              Paste a runbook or notes. The AI searches them when it answers. Saving the same name again replaces the old text.
            </p>
            <Field label="Name">
              <input value={label} onChange={(e) => setLabel(e.target.value)} required maxLength={200} className={inputClass} placeholder="Database failover runbook" />
            </Field>
            <Field label="Text">
              <textarea value={text} onChange={(e) => setText(e.target.value)} required rows={8} className={inputClass} />
            </Field>
            <button type="submit" disabled={busy || !label.trim() || !text.trim()} className={buttonClass('primary')}>
              {busy && <Spinner />}
              Save document
            </button>
          </form>
        </Panel>
      )}
      <Panel title="Documents" icon={<BookIcon />}>
        {!docs ? (
          !error && <LoadingState label="Loading documents…" />
        ) : docs.length === 0 ? (
          <EmptyState icon={<BookIcon />} title="No documents yet.">
            {canEdit ? 'Add a runbook above so the AI can use it.' : 'An engineer or admin can add runbooks here.'}
          </EmptyState>
        ) : (
          <ul className="divide-y">
            {docs.map((doc) => {
              const s = state(doc);
              return (
                <li key={doc.id} className="space-y-2 py-3">
                  <div className="flex flex-wrap items-center gap-3">
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-sm font-medium">{doc.label || 'Untitled'}</p>
                      <p className="text-xs text-muted-foreground">
                        {doc.characters.toLocaleString()} characters, added {relativeTime(doc.added_at)}
                      </p>
                    </div>
                    <Badge tone={s.tone}>{s.label}</Badge>
                    {canEdit && removing !== doc.id && (
                      <button type="button" className={buttonClass('ghost', 'sm')} disabled={busy} onClick={() => setRemoving(doc.id)} aria-label={`Remove ${doc.label}`}>
                        <TrashIcon />
                        Remove
                      </button>
                    )}
                  </div>
                  {removing === doc.id && (
                    <ConfirmBar
                      message={`Remove ${doc.label}? The AI stops searching it at once.`}
                      confirmLabel="Remove"
                      busy={busy}
                      onConfirm={() => remove(doc)}
                      onCancel={() => setRemoving(null)}
                    />
                  )}
                </li>
              );
            })}
          </ul>
        )}
      </Panel>
    </>
  );
}
