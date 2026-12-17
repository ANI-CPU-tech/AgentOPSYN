'use client';

import Link from 'next/link';
import { useCallback, useEffect, useState } from 'react';
import { ChatIcon, LinkIcon, PlusIcon, TrashIcon, WebhookIcon } from '@/components/icons';
import { Badge, buttonClass, Callout, CodeBlock, ConfirmBar, EmptyState, Field, inputClass, LoadingState, Notice, Panel, SecretValue, Spinner } from '@/components/ui';
import { relativeTime } from '@/lib/format';
import { useSession } from '@/lib/session';
import { api, errorText } from '@/utils/api';

type Source = 'github' | 'jira' | 'slack' | 'datadog';

interface Endpoint {
  id: string;
  source: Source | string;
  is_active: boolean;
  created_at: string;
}

interface SlackLink {
  id: string;
  slack_user_id: string;
  email: string;
}

const API_BASE = (process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api').replace(/\/+$/, '');
const addressOf = (id: string) => `${API_BASE}/webhooks/in/${id}/`;

const SOURCES: Record<Source, { label: string; setup: string }> = {
  github: { label: 'GitHub', setup: 'In the repository, open Settings › Webhooks. Paste the address as the Payload URL, choose application/json, and paste the secret.' },
  jira: { label: 'Jira', setup: 'In Jira, open System › WebHooks. Paste the address as the URL and the secret as the Secret.' },
  slack: { label: 'Slack', setup: 'In your Slack app, paste the address as the Request URL for both the /opsyn slash command and Event Subscriptions. The signing secret is under Basic Information.' },
  datadog: {
    label: 'Datadog',
    setup: 'In Datadog, open Integrations › Webhooks and add a webhook. Paste the address as the URL, paste the payload below, and under Custom Headers add {"X-AgentOPSYN-Token": "<the secret>"}. Then mention @webhook-<name> in a monitor.',
  },
};

// 4.5: the fields our Datadog reader uses, as Datadog template variables.
const DATADOG_PAYLOAD = `{
  "id": "$ID",
  "title": "$EVENT_TITLE",
  "body": "$EVENT_MSG",
  "alert_transition": "$ALERT_TRANSITION",
  "priority": "$PRIORITY",
  "tags": "$TAGS",
  "url": "$LINK",
  "last_updated": "$LAST_UPDATED"
}`;

function DatadogPayload() {
  return (
    <div className="mt-2 space-y-1">
      <p className="text-xs font-medium">Datadog payload</p>
      <CodeBlock label="Datadog payload">{DATADOG_PAYLOAD}</CodeBlock>
    </div>
  );
}

const sourceLabel = (source: string) => SOURCES[source as Source]?.label ?? source;

export default function WebhooksPage() {
  const { user } = useSession();
  if (user.role !== 'admin') return <Notice kind="info" text="Only an admin can manage alert addresses and Slack accounts." />;
  return <Webhooks />;
}

function Webhooks() {
  const [endpoints, setEndpoints] = useState<Endpoint[] | null>(null);
  const [links, setLinks] = useState<SlackLink[] | null>(null);
  const [source, setSource] = useState<Source>('github');
  const [secret, setSecret] = useState('');
  const [created, setCreated] = useState<{ id: string; secret?: string; source: Source } | null>(null);
  const [slackUser, setSlackUser] = useState('');
  const [email, setEmail] = useState('');
  const [confirming, setConfirming] = useState<string | null>(null);
  const [error, setError] = useState('');
  const [info, setInfo] = useState('');
  const [busy, setBusy] = useState('');
  const [testRun, setTestRun] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      const [endpointList, slackLinks] = await Promise.all([api<Endpoint[]>('/webhook-endpoints/'), api<SlackLink[]>('/slack-users/')]);
      setEndpoints(endpointList);
      setLinks(slackLinks);
      setError('');
    } catch (err) {
      setError(errorText(err));
    }
  }, []);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- state is set after the request
    void load();
  }, [load]);

  const act = async (name: string, work: () => Promise<string | void>) => {
    setBusy(name);
    setError('');
    setInfo('');
    try {
      setInfo((await work()) || '');
      await load();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy('');
      setConfirming(null);
    }
  };

  const existing = endpoints?.find((e) => e.source === source);

  const createEndpoint = (event: React.FormEvent) => {
    event.preventDefault();
    setCreated(null);
    return act('endpoint', async () => {
      const reply = await api<{ id: string; secret?: string }>('/webhook-endpoints/', 'POST', { source, ...(source === 'slack' ? { secret } : {}) });
      setCreated({ id: reply.id, secret: reply.secret, source });
      setSecret('');
    });
  };

  const sendTestAlert = (endpoint: Endpoint) =>
    act(`test-${endpoint.id}`, async () => {
      const reply = await api<{ detail: string; run_id: string | null }>(`/webhook-endpoints/${endpoint.id}/test/`, 'POST');
      setTestRun(reply.run_id);
      return reply.detail;
    });

  const removeEndpoint = (endpoint: Endpoint) =>
    act(`remove-${endpoint.id}`, async () => {
      await api(`/webhook-endpoints/${endpoint.id}/`, 'DELETE');
      if (created?.id === endpoint.id) setCreated(null);
      return `${sourceLabel(endpoint.source)} address removed.`;
    });

  const linkSlack = (event: React.FormEvent) => {
    event.preventDefault();
    return act('link', async () => {
      await api('/slack-users/', 'POST', { slack_user_id: slackUser.trim(), email: email.trim() });
      setSlackUser('');
      setEmail('');
      return 'Slack account linked.';
    });
  };

  const removeLink = (link: SlackLink) =>
    act(`unlink-${link.id}`, async () => {
      await api(`/slack-users/${link.id}/`, 'DELETE');
      return `${link.slack_user_id} is no longer linked.`;
    });

  return (
    <>
      <Notice text={error} />
      <Notice text={info} kind="success" />
      {testRun && (
        <p className="text-sm">
          <Link href="/alerts" className="font-medium text-primary hover:underline">
            See it on the Alerts page
          </Link>
        </p>
      )}

      <Panel title="Alert addresses" icon={<WebhookIcon />}>
        <p className="mb-4 text-sm text-muted-foreground">
          Each provider sends to its own address, signed with a secret. Datadog alerts start an investigation once an admin chooses an alert account on the Connectors page. GitHub and Jira events are saved and can be searched, but they do not start one. Slack questions use the linked person&apos;s own role.
        </p>
        <form onSubmit={createEndpoint} className="flex flex-col gap-3 sm:flex-row sm:items-end">
          <Field label="Provider" className="sm:w-44">
            <select value={source} onChange={(e) => setSource(e.target.value as Source)} className={inputClass}>
              {Object.entries(SOURCES).map(([key, { label }]) => (
                <option key={key} value={key}>
                  {label}
                </option>
              ))}
            </select>
          </Field>
          {source === 'slack' && (
            <Field label="Slack signing secret" className="flex-1">
              <input type="password" value={secret} onChange={(e) => setSecret(e.target.value)} required minLength={16} autoComplete="off" className={inputClass} />
            </Field>
          )}
          <button type="submit" disabled={busy !== ''} className={buttonClass('primary')}>
            {busy === 'endpoint' ? <Spinner /> : <PlusIcon />}
            {existing ? 'Replace secret' : 'Add address'}
          </button>
        </form>
        {existing && <p className="mt-2 text-xs text-warning">{sourceLabel(source)} already has an address. Replacing makes a new secret; the old one stops working at once.</p>}

        {created && (
          <div className="mt-4">
            <Callout tone="success" icon={<LinkIcon />} title={`${SOURCES[created.source].label} address is ready`}>
              <p className="mb-3">{SOURCES[created.source].setup}</p>
              {created.source === 'datadog' && <DatadogPayload />}
              <div className="space-y-2">
                <SecretValue value={addressOf(created.id)} label="Address" />
                {created.secret && (
                  <>
                    <p className="font-medium">Secret, shown only now:</p>
                    <SecretValue value={created.secret} label="Signing secret" />
                  </>
                )}
              </div>
            </Callout>
          </div>
        )}

        <div className="mt-4 border-t pt-2">
          {!endpoints ? (
            !error && <LoadingState label="Loading addresses…" />
          ) : endpoints.length === 0 ? (
            <EmptyState icon={<WebhookIcon />} title="No addresses yet.">
              Add one so alerts reach RunWISE.
            </EmptyState>
          ) : (
            <ul className="divide-y">
              {endpoints.map((endpoint) => (
                <li key={endpoint.id} className="py-3">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <div className="min-w-0 flex-1 space-y-1.5">
                      <p className="flex flex-wrap items-center gap-2 text-sm font-medium">
                        {sourceLabel(endpoint.source)}
                        {endpoint.is_active ? <Badge tone="success">Listening</Badge> : <Badge>Off</Badge>}
                        <span className="text-xs font-normal text-muted-foreground">since {relativeTime(endpoint.created_at)}</span>
                      </p>
                      <SecretValue value={addressOf(endpoint.id)} label={`${sourceLabel(endpoint.source)} address`} />
                      {endpoint.source === 'datadog' && (
                        <details className="text-sm">
                          <summary className="cursor-pointer text-muted-foreground">Setup and payload</summary>
                          <p className="mt-2">{SOURCES.datadog.setup}</p>
                          <DatadogPayload />
                        </details>
                      )}
                    </div>
                    {endpoint.source === 'datadog' && endpoint.is_active && (
                      <button type="button" onClick={() => sendTestAlert(endpoint)} disabled={busy !== ''} className={buttonClass('secondary', 'sm')}>
                        {busy === `test-${endpoint.id}` && <Spinner />}
                        Send test alert
                      </button>
                    )}
                    {confirming !== endpoint.id && (
                      <button type="button" onClick={() => setConfirming(endpoint.id)} disabled={busy !== ''} className={buttonClass('ghost', 'sm')} aria-label={`Remove ${sourceLabel(endpoint.source)} address`}>
                        <TrashIcon />
                        Remove
                      </button>
                    )}
                  </div>
                  {confirming === endpoint.id && (
                    <div className="mt-3">
                      <ConfirmBar
                        message={`Remove the ${sourceLabel(endpoint.source)} address? Alerts sent to it will be refused.`}
                        confirmLabel="Remove address"
                        busy={busy === `remove-${endpoint.id}`}
                        onConfirm={() => removeEndpoint(endpoint)}
                        onCancel={() => setConfirming(null)}
                      />
                    </div>
                  )}
                </li>
              ))}
            </ul>
          )}
        </div>
      </Panel>

      <Panel title="Slack accounts" icon={<ChatIcon />}>
        <p className="mb-4 text-sm text-muted-foreground">
          Link a Slack member ID to a person in RunWISE. They keep their own role: a viewer cannot approve changes just because they asked in Slack.
        </p>
        <form onSubmit={linkSlack} className="grid gap-3 md:grid-cols-[1fr_1fr_auto] md:items-end">
          <Field label="Slack member ID">
            <input value={slackUser} onChange={(e) => setSlackUser(e.target.value)} required placeholder="U012ABCDEF" autoComplete="off" spellCheck={false} className={`${inputClass} font-mono`} />
          </Field>
          <Field label="Their email in RunWISE">
            <input value={email} onChange={(e) => setEmail(e.target.value)} required type="email" placeholder="name@company.com" autoComplete="off" className={inputClass} />
          </Field>
          <button type="submit" disabled={busy !== ''} className={buttonClass()}>
            {busy === 'link' ? <Spinner /> : <LinkIcon />}
            Link
          </button>
        </form>
        <div className="mt-4 border-t pt-2">
          {!links ? (
            !error && <LoadingState label="Loading Slack accounts…" />
          ) : links.length === 0 ? (
            <p className="py-3 text-sm text-muted-foreground">No Slack accounts linked.</p>
          ) : (
            <ul className="divide-y">
              {links.map((link) => (
                <li key={link.id} className="flex flex-wrap items-center justify-between gap-2 py-3">
                  <span className="min-w-0 text-sm break-all">
                    <code className="font-mono">{link.slack_user_id}</code> <span className="text-muted-foreground">is</span> {link.email}
                  </span>
                  <button type="button" onClick={() => removeLink(link)} disabled={busy !== ''} className={buttonClass('ghost', 'sm')} aria-label={`Unlink ${link.slack_user_id}`}>
                    {busy === `unlink-${link.id}` ? <Spinner /> : <TrashIcon />}
                    Unlink
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      </Panel>
    </>
  );
}
