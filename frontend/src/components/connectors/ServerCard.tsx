'use client';

import { useState } from 'react';
import { api, errorText } from '@/utils/api';
import { card, input, Notice, plainButton, primaryButton, Server } from './shared';
import ToolList from './ToolList';

interface Props {
  server: Server;
  redirectUri: string;
  isAdmin: boolean;
  onChange: () => Promise<void>;
}

const STATUS = {
  connected: ['You are signed in', 'bg-green-400'],
  not_needed: ['No sign-in needed', 'bg-green-400'],
  needs_sign_in: ['Sign in again', 'bg-amber-400'],
  not_connected: ['Not signed in', 'bg-gray-500'],
} as const;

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
  const [statusText, dot] = STATUS[server.my_status];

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
    <li className={card}>
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="min-w-0">
          <h2 className="text-lg font-bold text-white">
            {server.name}
            {!server.is_enabled && <span className="ml-2 text-xs font-medium text-gray-400">Turned off</span>}
          </h2>
          <p className="text-xs text-gray-400 font-mono break-all">{server.url}</p>
          <p className="text-sm text-gray-300 mt-2 flex items-center gap-2">
            <span className={`w-2 h-2 rounded-full ${dot}`} aria-hidden="true" />
            {statusText}
          </p>
          {server.tools_synced_at && (
            <p className="text-sm text-gray-400 mt-1">
              {isAdmin
                ? `${server.tool_count.allowed} of ${server.tool_count.total} tools allowed`
                : `${server.tool_count.allowed} tools allowed`}
              {isAdmin && server.tool_count.to_review > 0 && (
                <span className="text-amber-300"> · {server.tool_count.to_review} to review</span>
              )}
            </p>
          )}
        </div>

        <div className="flex flex-wrap gap-2">
          {server.auth_type === 'oauth' && !ready && (
            <button className={primaryButton} disabled={busy || !server.is_enabled || appMissing} onClick={signIn}>
              Sign in
            </button>
          )}
          {ready && (
            <button className={plainButton} disabled={busy || !server.is_enabled} onClick={test}>
              Test
            </button>
          )}
          {ready && isAdmin && (
            <button className={server.tools_synced_at ? plainButton : primaryButton} disabled={busy || !server.is_enabled} onClick={sync}>
              {server.tools_synced_at ? 'Reload tools' : 'Load tools'}
            </button>
          )}
          {server.tools_synced_at && (
            <button className={plainButton} aria-expanded={showTools} onClick={() => setShowTools(!showTools)}>
              {showTools ? 'Hide tools' : 'Show tools'}
            </button>
          )}
          {server.my_status === 'connected' && (
            <button className={plainButton} disabled={busy} onClick={signOut}>
              Sign out
            </button>
          )}
        </div>
      </div>

      {isAdmin && server.alert_account && (
        <p className="text-sm text-gray-400 mt-3">
          Alerts use the sign-in of {server.alert_account}. Admins and engineers can read what it finds. Only read-only tools can run.
        </p>
      )}

      {appMissing && (
        <p className="text-sm text-amber-300 mt-3">
          {isAdmin ? 'Add app details before anyone can sign in.' : 'An admin must finish setup first.'}
        </p>
      )}

      <div className="space-y-2 mt-3">
        <Notice text={error} />
        <Notice text={info} kind="info" />
      </div>

      {isAdmin && (
        <div className="flex flex-wrap gap-4 mt-4 pt-3 border-t border-gray-700/50 text-sm">
          <button className="text-gray-300 hover:text-white" disabled={busy} onClick={toggle}>
            {server.is_enabled ? 'Turn off' : 'Turn on'}
          </button>
          {server.auth_type === 'oauth' && (
            <button className="text-gray-300 hover:text-white" aria-expanded={showApp} onClick={() => setShowApp(!showApp)}>
              App details
            </button>
          )}
          {(server.alert_account || ready) && (
            <button className="text-gray-300 hover:text-white" disabled={busy} onClick={() => setAlertAccount(!server.alert_account)}>
              {server.alert_account ? 'Stop using for alerts' : 'Use my sign-in for alerts'}
            </button>
          )}
          <button className="text-red-400 hover:text-red-300" disabled={busy} onClick={() => setConfirming('remove')}>
            Remove
          </button>
        </div>
      )}

      {confirming && (
        <div className="mt-3 p-4 rounded-lg border border-red-500/40 bg-red-900/20 text-sm text-gray-200">
          <p>
            {confirming === 'remove'
              ? `Remove ${server.name}? This signs everyone out and deletes its tool choices. History is kept.`
              : 'Remove the app details? Everyone who signed in with them is signed out.'}
          </p>
          <div className="flex gap-2 mt-3">
            <button
              className={primaryButton}
              disabled={busy}
              onClick={() =>
                run(async () => {
                  await api(confirming === 'remove' ? path : `${path}app/`, 'DELETE');
                })
              }
            >
              Yes, remove
            </button>
            <button className={plainButton} onClick={() => setConfirming(null)}>
              Cancel
            </button>
          </div>
        </div>
      )}

      {showApp && (
        <form onSubmit={saveApp} className="mt-4 p-4 bg-[#161722] rounded-lg border border-gray-700/50 space-y-3">
          <p className="text-sm text-gray-300">
            Create an OAuth app at the provider
            {server.setup_url && (
              <>
                {' ('}
                <a className="text-rose-400 hover:text-rose-300 underline" href={server.setup_url} target="_blank" rel="noopener noreferrer">
                  open its page
                </a>
                )
              </>
            )}
            . Use this redirect address:
          </p>
          <code className="block text-xs text-gray-200 bg-[#1e2030] p-2 rounded break-all select-all">{redirectUri}</code>
          <label className="block text-sm text-gray-300">
            Client ID
            <input className={`${input} mt-1`} required maxLength={500} autoComplete="off" value={clientId} onChange={(e) => setClientId(e.target.value)} />
          </label>
          <label className="block text-sm text-gray-300">
            Client secret (if the app has one)
            <input className={`${input} mt-1`} type="password" maxLength={2000} autoComplete="new-password" value={clientSecret} onChange={(e) => setClientSecret(e.target.value)} />
          </label>
          <div className="flex gap-2">
            <button className={primaryButton} disabled={busy}>
              {server.has_app ? 'Replace' : 'Save'}
            </button>
            {server.has_app && (
              <button type="button" className={plainButton} onClick={() => setConfirming('app')}>
                Remove app details
              </button>
            )}
          </div>
        </form>
      )}

      {showTools && <ToolList key={toolsVersion} server={server} isAdmin={isAdmin} canRun={ready && server.is_enabled} onChange={onChange} />}
    </li>
  );
}
