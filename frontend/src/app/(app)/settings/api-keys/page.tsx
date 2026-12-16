'use client';

import { useCallback, useEffect, useState } from 'react';
import { KeyIcon, PlusIcon, TrashIcon } from '@/components/icons';
import { Badge, buttonClass, Callout, ConfirmBar, EmptyState, Field, inputClass, LoadingState, Notice, Panel, SecretValue, Spinner } from '@/components/ui';
import { dateTime, relativeTime, ROLE_LABEL } from '@/lib/format';
import { useSession } from '@/lib/session';
import { api, errorText } from '@/utils/api';

interface ApiKey {
  id: string;
  label: string;
  raw_key: string | null;
  created_at: string;
  revoked_at: string | null;
  is_active: boolean;
}

export default function ApiKeysPage() {
  const { user } = useSession();
  const [keys, setKeys] = useState<ApiKey[] | null>(null);
  const [label, setLabel] = useState('');
  const [created, setCreated] = useState<{ label: string; key: string } | null>(null);
  const [confirming, setConfirming] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [info, setInfo] = useState('');

  const load = useCallback(async () => {
    try {
      setKeys(await api<ApiKey[]>('/auth/api-keys/'));
      setError('');
    } catch (err) {
      setError(errorText(err));
    }
  }, []);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- state is set after the request
    void load();
  }, [load]);

  const create = async (event: React.FormEvent) => {
    event.preventDefault();
    setBusy(true);
    setError('');
    setInfo('');
    setCreated(null);
    try {
      const key = await api<ApiKey>('/auth/api-keys/', 'POST', { label: label.trim() });
      if (key.raw_key) setCreated({ label: key.label, key: key.raw_key });
      setLabel('');
      await load();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  };

  const revoke = async (key: ApiKey) => {
    setBusy(true);
    setError('');
    setInfo('');
    try {
      await api(`/auth/api-keys/${key.id}/`, 'DELETE');
      setConfirming(null);
      setInfo(`"${key.label}" no longer works.`);
      await load();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  };

  // Working keys first, newest first within each group.
  const sorted = keys
    ? [...keys].sort((a, b) => Number(b.is_active) - Number(a.is_active) || b.created_at.localeCompare(a.created_at))
    : null;

  return (
    <>
      <Panel title="Create a personal API key" icon={<KeyIcon />}>
        <p className="mb-4 text-sm text-muted-foreground">
          Use a key to ask RunWISE from VS Code: run <span className="font-medium text-foreground">RunWISE: Set API key</span> and paste it. A key acts as you,
          with your role ({ROLE_LABEL[user.role]}). Make one key per device, so you can turn one off without touching the rest.
        </p>
        <form onSubmit={create} className="flex flex-col gap-3 sm:flex-row sm:items-end">
          <Field label="Name" hint="Something you will recognise later, such as “Work laptop”." className="flex-1">
            <input className={inputClass} required maxLength={100} value={label} onChange={(e) => setLabel(e.target.value)} placeholder="Work laptop" autoComplete="off" />
          </Field>
          <button type="submit" disabled={busy || !label.trim()} className={`${buttonClass('primary')} sm:mb-5`}>
            {busy ? <Spinner /> : <PlusIcon />}
            Create key
          </button>
        </form>
      </Panel>

      {created && (
        <Callout tone="success" icon={<KeyIcon />} title={`Key "${created.label}" is ready`}>
          <p className="mb-2">Copy it now. RunWISE keeps only a fingerprint of it, so it cannot show it again.</p>
          <SecretValue value={created.key} label="New API key" />
        </Callout>
      )}

      <Notice text={error} />
      <Notice text={info} kind="success" />

      <Panel title={user.role === 'admin' ? 'All keys in your company' : 'Your keys'} bodyClassName="">
        {!sorted ? (
          !error && <LoadingState label="Loading keys…" />
        ) : sorted.length === 0 ? (
          <EmptyState icon={<KeyIcon />} title="No keys yet.">
            You only need one if you use RunWISE from VS Code.
          </EmptyState>
        ) : (
          <ul className="divide-y">
            {sorted.map((key) => (
              <li key={key.id} className="px-4 py-3">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div className="min-w-0">
                    <p className="flex flex-wrap items-center gap-2 font-medium">
                      {key.label}
                      {key.is_active ? <Badge tone="success">Works</Badge> : <Badge>Turned off</Badge>}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      Created <time dateTime={key.created_at} title={dateTime(key.created_at)}>{relativeTime(key.created_at)}</time>
                      {key.revoked_at && ` · turned off ${relativeTime(key.revoked_at)}`}
                    </p>
                  </div>
                  {key.is_active && confirming !== key.id && (
                    <button type="button" className={buttonClass('ghost', 'sm')} disabled={busy} onClick={() => setConfirming(key.id)} aria-label={`Turn off ${key.label}`}>
                      <TrashIcon />
                      Turn off
                    </button>
                  )}
                </div>
                {confirming === key.id && (
                  <div className="mt-3">
                    <ConfirmBar
                      message={`Turn off "${key.label}"? Anything using it stops working at once. This cannot be undone.`}
                      confirmLabel="Turn off key"
                      busy={busy}
                      onConfirm={() => revoke(key)}
                      onCancel={() => setConfirming(null)}
                    />
                  </div>
                )}
              </li>
            ))}
          </ul>
        )}
      </Panel>
    </>
  );
}
