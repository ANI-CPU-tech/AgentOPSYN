'use client';

import { useState } from 'react';
import { ExternalIcon, PlugIcon, ToolIcon } from '@/components/icons';
import { Badge, buttonClass, ConfirmBar, Field, inputClass, Notice, Panel, SecretValue, Spinner, StatusDot } from '@/components/ui';
import type { Tone } from '@/lib/format';
import { api, errorText } from '@/utils/api';
import type { Server } from './shared';
import ToolList from './ToolList';

interface Props {
  server: Server;
  redirectUri: string;
  isAdmin: boolean;
  onChange: () => Promise<void>;
}

const STATUS: Record<Server['my_status'], { label: string; tone: Tone }> = {
  connected: { label: 'You are signed in', tone: 'success' },
  not_needed: { label: 'No sign-in needed', tone: 'success' },
  needs_sign_in: { label: 'Sign in again', tone: 'warning' },
  not_connected: { label: 'Not signed in', tone: 'neutral' },
};

const linkButton = 'rounded-sm text-sm font-medium text-muted-foreground transition-colors hover:text-foreground disabled:opacity-50';

export default function ServerCard({ server, redirectUri, isAdmin, onChange }: Props) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [info, setInfo] = useState('');
  const [showTools, setShowTools] = useState(false);
  const [showApp, setShowApp] = useState(false);
  const [confirming, setConfirming] = useState<'remove' | 'app' | null>(null);
  const [toolsVersion, setToolsVersion] = useState(0);
  const [clientId, setClientId] = useState('');
  const [clientSecret, setClientSecret] = useState('');

  const path = `/mcp/servers/${server.id}/`;
  const ready = server.my_status === 'connected' || server.my_status === 'not_needed';
  const appMissing = server.needs_app && !server.has_app;
  const status = STATUS[server.my_status];

  const run = async (work: () => Promise<string | void>) => {
    setBusy(true);
    setError('');
    setInfo('');
    try {
      setInfo((await work()) || '');
      await onChange();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
      setConfirming(null);
    }
  };

  const signIn = () =>
    run(async () => {
      const { authorization_url } = await api<{ authorization_url: string }>(`${path}connection/`, 'POST');
      if (!['https:', 'http:'].includes(new URL(authorization_url).protocol)) {
        throw new Error('Unsafe sign-in address');
      }
      window.location.assign(authorization_url);
    });

  const signOut = () =>
    run(async () => {
      await api(`${path}connection/`, 'DELETE');
      return 'You are signed out.';
    });

  const test = () =>
    run(async () => {
      const { tools } = await api<{ tools: number }>(`${path}test/`, 'POST');
      return `It works. This server offers ${tools} tools.`;
    });

  const sync = () =>
    run(async () => {
      const c = await api<{ total: number; new: number; changed: number; missing: number }>(`${path}sync-tools/`, 'POST');
      setShowTools(true);
      setToolsVersion((v) => v + 1);
      return `Found ${c.total} tools: ${c.new} new, ${c.changed} changed, ${c.missing} removed.`;
    });

  const toggle = () =>
    run(async () => {
      await api(path, 'PATCH', { is_enabled: !server.is_enabled });
    });

  const setAlertAccount = (on: boolean) =>
    run(async () => {
      await api(`${path}alert-account/`, on ? 'PUT' : 'DELETE');
      return on ? 'Alerts will be investigated with your sign-in.' : 'Alerts no longer use this connector.';
    });

  const saveApp = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    return run(async () => {
      await api(`${path}app/`, 'PUT', { client_id: clientId, client_secret: clientSecret });
      setClientId('');
      setClientSecret('');
      setShowApp(false);
      return 'App details saved. You can sign in now.';
    });
  };

  return (
    <Panel as="li" bodyClassName="p-5">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="flex min-w-0 gap-3">
          <span aria-hidden="true" className="grid h-10 w-10 shrink-0 place-items-center rounded-md bg-muted text-xl text-accent">
            <PlugIcon />
          </span>
          <div className="min-w-0">
            <h2 className="flex flex-wrap items-center gap-2 font-display text-base font-bold">
              {server.name}
              {!server.is_enabled && <Badge>Turned off</Badge>}
            </h2>
            <p className="font-mono text-xs break-all text-muted-foreground">{server.url}</p>
            <p className="mt-2 flex items-center gap-2 text-sm">
              <StatusDot tone={status.tone} />
              {status.label}
            </p>
            {server.tools_synced_at && (
              <p className="mt-1 flex flex-wrap items-center gap-2 text-sm text-muted-foreground">
                <ToolIcon aria-hidden="true" />
                {isAdmin
                  ? `${server.tool_count.allowed} of ${server.tool_count.total} tools allowed`
                  : `${server.tool_count.allowed} tools allowed`}
                {isAdmin && server.tool_count.to_review > 0 && <Badge tone="warning">{server.tool_count.to_review} to review</Badge>}
              </p>
            )}
          </div>
        </div>

        <div className="flex flex-wrap gap-2">
          {server.auth_type === 'oauth' && !ready && (
            <button type="button" className={buttonClass('primary')} disabled={busy || !server.is_enabled || appMissing} onClick={signIn}>
              Sign in
            </button>
          )}
          {ready && (
            <button type="button" className={buttonClass()} disabled={busy || !server.is_enabled} onClick={test}>
              Test
            </button>
          )}
          {ready && isAdmin && (
            <button type="button" className={buttonClass(server.tools_synced_at ? 'secondary' : 'primary')} disabled={busy || !server.is_enabled} onClick={sync}>
              {server.tools_synced_at ? 'Reload tools' : 'Load tools'}
            </button>
          )}
          {server.tools_synced_at && (
            <button type="button" className={buttonClass()} aria-expanded={showTools} onClick={() => setShowTools(!showTools)}>
              {showTools ? 'Hide tools' : 'Show tools'}
            </button>
          )}
          {server.my_status === 'connected' && (
            <button type="button" className={buttonClass('ghost')} disabled={busy} onClick={signOut}>
              Sign out
            </button>
          )}
          {busy && <Spinner className="self-center text-primary" />}
        </div>
      </div>

      {isAdmin && server.alert_account && (
        <p className="mt-3 text-sm text-muted-foreground">
          Alerts use the sign-in of {server.alert_account}. Admins and engineers can read what it finds. Only read-only tools can run.
        </p>
      )}

      {appMissing && (
        <div className="mt-3">
          <Notice kind="warning" text={isAdmin ? 'Add app details before anyone can sign in.' : 'An admin must finish setup first.'} />
        </div>
      )}

      {(error || info) && (
        <div className="mt-3 space-y-2">
          <Notice text={error} />
          <Notice text={info} kind="success" />
        </div>
      )}

      {isAdmin && (
        <div className="mt-4 flex flex-wrap gap-x-5 gap-y-2 border-t pt-3">
          <button type="button" className={linkButton} disabled={busy} onClick={toggle}>
            {server.is_enabled ? 'Turn off' : 'Turn on'}
          </button>
          {server.auth_type === 'oauth' && (
            <button type="button" className={linkButton} aria-expanded={showApp} onClick={() => setShowApp(!showApp)}>
              App details
            </button>
          )}
          {(server.alert_account || ready) && (
            <button type="button" className={linkButton} disabled={busy} onClick={() => setAlertAccount(!server.alert_account)}>
              {server.alert_account ? 'Stop using for alerts' : 'Use my sign-in for alerts'}
            </button>
          )}
          <button type="button" className={`${linkButton} text-destructive hover:text-destructive`} disabled={busy} onClick={() => setConfirming('remove')}>
            Remove
          </button>
        </div>
      )}

      {confirming && (
        <div className="mt-3">
          <ConfirmBar
            message={
              confirming === 'remove'
                ? `Remove ${server.name}? This signs everyone out and deletes its tool choices. History is kept.`
                : 'Remove the app details? Everyone who signed in with them is signed out.'
            }
            confirmLabel="Yes, remove"
            busy={busy}
            onConfirm={() =>
              run(async () => {
                await api(confirming === 'remove' ? path : `${path}app/`, 'DELETE');
              })
            }
            onCancel={() => setConfirming(null)}
          />
        </div>
      )}

      {showApp && (
        <form onSubmit={saveApp} className="mt-4 space-y-3 rounded-md border bg-muted/50 p-4">
          <p className="text-sm">
            Create an OAuth app at the provider
            {server.setup_url && (
              <>
                {' ('}
                <a className="inline-flex items-center gap-1 text-primary underline" href={server.setup_url} target="_blank" rel="noopener noreferrer">
                  open its page
                  <ExternalIcon aria-hidden="true" />
                </a>
                )
              </>
            )}
            . Use this redirect address:
          </p>
          <SecretValue value={redirectUri} label="Redirect address" />
          <Field label="Client ID">
            <input className={inputClass} required maxLength={500} autoComplete="off" value={clientId} onChange={(e) => setClientId(e.target.value)} />
          </Field>
          <Field label="Client secret" hint="Leave empty if the app has no secret.">
            <input className={inputClass} type="password" maxLength={2000} autoComplete="new-password" value={clientSecret} onChange={(e) => setClientSecret(e.target.value)} />
          </Field>
          <div className="flex flex-wrap gap-2">
            <button className={buttonClass('primary')} disabled={busy}>
              {server.has_app ? 'Replace' : 'Save'}
            </button>
            {server.has_app && (
              <button type="button" className={buttonClass()} onClick={() => setConfirming('app')}>
                Remove app details
              </button>
            )}
          </div>
        </form>
      )}

      {showTools && <ToolList key={toolsVersion} server={server} isAdmin={isAdmin} canRun={ready && server.is_enabled} onChange={onChange} />}
    </Panel>
  );
}
