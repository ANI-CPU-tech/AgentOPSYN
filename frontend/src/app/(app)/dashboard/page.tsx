'use client';

import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useEffect, useState, type ReactNode } from 'react';
import type { Server } from '@/components/connectors/shared';
import { AlertIcon, ApprovalIcon, ArrowRightIcon, BellIcon, BookIcon, ChatIcon, CheckIcon, PlugIcon, SendIcon } from '@/components/icons';
import type { Run, RunSummary } from '@/components/RunView';
import { Badge, buttonClass, Callout, EmptyState, LoadingState, Notice, Panel, PanelLink, StatusDot, TONE_TEXT } from '@/components/ui';
import { dateTime, relativeTime, RUN_STATUS, type Tone } from '@/lib/format';
import { canDecide, useSession } from '@/lib/session';
import { api, errorText } from '@/utils/api';

interface Question {
  id: string;
  query_text: string;
  created_at?: string;
  run: Run | null;
}
interface Runbook {
  id: string;
  status: 'draft' | 'published' | 'archived';
}

type Loaded<T> = { data: T } | { error: string } | null;
const data = <T,>(value: Loaded<T>): T | null => (value && 'data' in value ? value.data : null);

const SERVER_STATUS: Record<Server['my_status'], { label: string; tone: Tone }> = {
  connected: { label: 'Signed in', tone: 'success' },
  not_needed: { label: 'Ready', tone: 'success' },
  needs_sign_in: { label: 'Sign in again', tone: 'warning' },
  not_connected: { label: 'Not signed in', tone: 'neutral' },
};
const isReady = (s: Server) => s.is_enabled && (s.my_status === 'connected' || s.my_status === 'not_needed');

/** One headline number. Shows "—" until its source has loaded, never a made-up value. */
function Metric({ label, value, detail, href, icon, tone = 'neutral' }: { label: string; value: number | null; detail?: string; href: string; icon: ReactNode; tone?: Tone }) {
  return (
    <Link href={href} className="group flex items-center gap-3 rounded-lg border bg-card-glass p-4 shadow-card transition-[border-color,transform] duration-200 hover:border-primary/50 motion-safe:hover:-translate-y-0.5">
      <span className={`text-2xl ${tone === 'neutral' ? 'text-accent' : TONE_TEXT[tone]}`}>{icon}</span>
      <span className="min-w-0 flex-1">
        <span className={`block font-display text-2xl font-bold tabular-nums ${tone === 'neutral' ? '' : TONE_TEXT[tone]}`}>{value ?? '—'}</span>
        <span className="block text-xs text-muted-foreground">{label}</span>
        {detail && <span className="block truncate text-xs text-muted-foreground">{detail}</span>}
      </span>
      <ArrowRightIcon className="text-muted-foreground transition-transform motion-safe:group-hover:translate-x-0.5" />
    </Link>
  );
}

function Step({ done, href, children }: { done: boolean; href: string; children: ReactNode }) {
  return (
    <li>
      <Link href={href} className="flex items-center gap-3 rounded-md px-2 py-2 hover:bg-muted/60">
        <span className={`grid h-6 w-6 place-items-center rounded-full border text-xs ${done ? 'border-success bg-success text-success-foreground' : 'text-muted-foreground'}`}>
          {done ? <CheckIcon /> : ''}
        </span>
        <span className={done ? 'text-muted-foreground line-through' : ''}>{children}</span>
        <span className="sr-only">{done ? '(done)' : '(to do)'}</span>
      </Link>
    </li>
  );
}

export default function OverviewPage() {
  const { user, pending, waiting } = useSession();
  const router = useRouter();
  const decides = canDecide(user);
  const [questions, setQuestions] = useState<Loaded<Question[]>>(null);
  const [servers, setServers] = useState<Loaded<Server[]>>(null);
  const [runbooks, setRunbooks] = useState<Loaded<Runbook[]>>(null);
  const [alerts, setAlerts] = useState<Loaded<RunSummary[]>>(null);
  const [usage, setUsage] = useState<Loaded<{ tokens: number; limit_tokens: number; my_tokens: number }>>(null);
  const [draft, setDraft] = useState('');

  useEffect(() => {
    // Each source loads on its own, so one failure does not hide the rest.
    const load = <T,>(path: string, set: (value: Loaded<T>) => void) =>
      api<T>(path).then(
        (value) => set({ data: value }),
        (err) => set({ error: errorText(err) }),
      );
    void load('/query/history/', setQuestions);
    void load('/mcp/servers/', setServers);
    void load('/runbooks/', setRunbooks);
    void load('/usage/', setUsage);
    if (decides) void load('/alerts/', setAlerts);
  }, [decides]);

  const serverList = data(servers);
  const books = data(runbooks);
  const alertList = data(alerts);
  const history = data(questions);
  const ready = serverList?.filter(isReady) ?? [];
  const resign = serverList?.filter((s) => s.is_enabled && s.my_status === 'needs_sign_in') ?? [];
  const activeAlerts = alertList?.filter((a) => a.status === 'queued' || a.status === 'running' || a.status === 'waiting_approval') ?? [];
  const drafts = books?.filter((b) => b.status === 'draft').length ?? 0;
  const firstName = user.email.split('@')[0];

  const ask = (event: React.FormEvent) => {
    event.preventDefault();
    if (draft.trim()) router.push(`/ask?q=${encodeURIComponent(draft.trim())}`);
  };

  // 5.1: each step is ticked from real data, not from a saved checklist.
  const toolsReady = serverList?.some((s) => s.is_enabled && s.tool_count.allowed > 0) ?? false;
  const setup = serverList && history ? [ready.length > 0, toolsReady, history.length > 0] : null;

  return (
    <>
      <header>
        <h1 className="font-display text-2xl font-bold tracking-tight sm:text-3xl">Welcome back, {firstName}</h1>
        <p className="mt-1 text-sm text-muted-foreground">What needs your attention in {user.org_name}.</p>
      </header>

      {decides && pending ? (
        <Callout
          tone="warning"
          icon={<ApprovalIcon />}
          title={pending === 1 ? '1 change is waiting for approval' : `${pending} changes are waiting for approval`}
          action={
            <Link href="/approvals" className={buttonClass('primary')}>
              Review now <ArrowRightIcon />
            </Link>
          }
        >
          Nothing runs until a person approves the exact inputs.
        </Callout>
      ) : null}
      {waiting.length > 0 && (
        <Callout
          tone="warning"
          icon={<ChatIcon />}
          title={waiting.length === 1 ? '1 question is waiting for your answer' : `${waiting.length} questions are waiting for your answer`}
        >
          <ul className="mt-1 space-y-1">
            {waiting.map((w) => (
              <li key={w.query_id}>
                <Link href={`/ask?id=${w.query_id}`} className="font-medium text-primary hover:underline">
                  {w.question || 'Your question'}
                </Link>{' '}
                wants to use {w.tool}. It ends {dateTime(w.ends_at)} if nobody answers.
              </li>
            ))}
          </ul>
        </Callout>
      )}
      {resign.length > 0 && (
        <Callout
          tone="info"
          icon={<PlugIcon />}
          title={`Sign in again to ${resign.map((s) => s.name).join(', ')}`}
          action={
            <Link href="/connectors" className={buttonClass('secondary')}>
              Open connectors
            </Link>
          }
        >
          Your sign-in expired, so the AI cannot use these tools for you.
        </Callout>
      )}

      <form onSubmit={ask} className="flex flex-col gap-2 rounded-lg border bg-card-glass p-3 shadow-card focus-within:border-primary sm:flex-row sm:items-center">
        <label htmlFor="quick-ask" className="flex items-center gap-2 px-1 font-display text-sm font-bold whitespace-nowrap">
          <ChatIcon className="text-accent" /> Ask RunWISE
        </label>
        <input
          id="quick-ask"
          value={draft}
          maxLength={4000}
          onChange={(e) => setDraft(e.target.value)}
          placeholder="Why is checkout slow since this morning?"
          className="min-w-0 flex-1 bg-transparent px-1 py-2 text-base outline-none placeholder:text-muted-foreground/80"
        />
        <button type="submit" disabled={!draft.trim()} className={buttonClass('primary')}>
          <SendIcon /> Ask
        </button>
      </form>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 sm:gap-4 xl:grid-cols-4">
        {decides && <Metric label="Waiting for approval" value={pending} href="/approvals" icon={<ApprovalIcon />} tone={pending ? 'warning' : 'neutral'} />}
        {decides && <Metric label="Alerts being investigated" value={alertList ? activeAlerts.length : null} href="/alerts" icon={<BellIcon />} tone={activeAlerts.length ? 'info' : 'neutral'} />}
        <Metric label="Connectors ready for you" value={serverList ? ready.length : null} detail={serverList ? `of ${serverList.length} added` : undefined} href="/connectors" icon={<PlugIcon />} />
        <Metric label="Published runbooks" value={books ? books.length - drafts : null} detail={books && drafts ? `${drafts} draft${drafts === 1 ? '' : 's'} to review` : undefined} href="/runbooks" icon={<BookIcon />} />
        <Metric
          label="AI use, last 24 hours"
          value={data(usage) ? data(usage)!.tokens : null}
          detail={data(usage) ? `of ${data(usage)!.limit_tokens.toLocaleString()} tokens for the company; ${data(usage)!.my_tokens.toLocaleString()} yours` : undefined}
          href="/ask"
          icon={<ChatIcon />}
        />
        {!decides && <Metric label="Questions asked" value={history ? history.length : null} href="/ask" icon={<ChatIcon />} />}
      </div>

      {setup && setup.includes(false) && (
        <Panel title="Get started" icon={<CheckIcon />}>
          <ol className="space-y-1 text-sm">
            <Step done={setup[0]} href="/connectors">
              Connect a tool and sign in with your own account
            </Step>
            <Step done={setup[1]} href="/connectors">
              {user.role === 'admin' ? 'Load its tools and allow the ones the AI may use' : 'An admin loads its tools and allows the ones the AI may use'}
            </Step>
            <Step done={setup[2]} href="/ask">
              Ask your first question
            </Step>
          </ol>
        </Panel>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
        <Panel title="Your recent questions" icon={<ChatIcon />} action={<PanelLink href="/ask">Open chat</PanelLink>} bodyClassName="">
          {!questions && <LoadingState label="Loading questions..." />}
          {questions && 'error' in questions && (
            <div className="p-4">
              <Notice text={questions.error} />
            </div>
          )}
          {history?.length === 0 && <EmptyState icon={<ChatIcon />} title="No questions yet">Ask above, or open the chat.</EmptyState>}
          {history && history.length > 0 && (
            <ul className="divide-y">
              {history.slice(0, 6).map((q) => {
                const status = q.run ? RUN_STATUS[q.run.status] : RUN_STATUS.done;
                return (
                  <li key={q.id}>
                    <Link href={`/ask?id=${q.id}`} className="flex items-start gap-3 px-4 py-3 transition-colors hover:bg-muted/50">
                      <span className="mt-1.5">
                        <StatusDot tone={status.tone} live={q.run?.status === 'running'} />
                      </span>
                      <span className="min-w-0 flex-1">
                        <span className="block truncate text-sm font-medium">{q.query_text}</span>
                        <span className="block text-xs text-muted-foreground">
                          {status.label}
                          {q.run?.created_at && (
                            <time dateTime={q.run.created_at} title={dateTime(q.run.created_at)}>
                              {' '}
                              · {relativeTime(q.run.created_at)}
                            </time>
                          )}
                        </span>
                      </span>
                    </Link>
                  </li>
                );
              })}
            </ul>
          )}
        </Panel>

        <Panel title="Connectors" icon={<PlugIcon />} action={<PanelLink href="/connectors">Manage</PanelLink>} bodyClassName="">
          {!servers && <LoadingState label="Loading connectors..." />}
          {servers && 'error' in servers && (
            <div className="p-4">
              <Notice text={servers.error} />
            </div>
          )}
          {serverList?.length === 0 && (
            <EmptyState icon={<PlugIcon />} title="No connectors yet" action={<Link href="/connectors" className={buttonClass('primary', 'sm')}>Browse connectors</Link>}>
              {user.role === 'admin' ? 'Add the tools your team uses.' : 'Ask an admin to add the tools your team uses.'}
            </EmptyState>
          )}
          {serverList && serverList.length > 0 && (
            <ul className="divide-y">
              {serverList.slice(0, 6).map((s) => {
                const state = s.is_enabled ? SERVER_STATUS[s.my_status] : { label: 'Turned off', tone: 'neutral' as Tone };
                return (
                  <li key={s.id} className="flex items-center gap-3 px-4 py-3">
                    <span className="min-w-0 flex-1">
                      <span className="block truncate text-sm font-medium">{s.name}</span>
                      <span className="block text-xs text-muted-foreground">{s.tools_synced_at ? `${s.tool_count.allowed} tools allowed` : 'Tools not loaded yet'}</span>
                    </span>
                    <Badge tone={state.tone}>{state.label}</Badge>
                  </li>
                );
              })}
            </ul>
          )}
        </Panel>
      </div>

      {decides && (
        <Panel title="Recent alerts" icon={<BellIcon />} action={<PanelLink href="/alerts">All alerts</PanelLink>} bodyClassName="">
          {!alerts && <LoadingState label="Loading alerts..." />}
          {alerts && 'error' in alerts && (
            <div className="p-4">
              <Notice text={alerts.error} />
            </div>
          )}
          {alertList?.length === 0 && (
            <EmptyState icon={<AlertIcon />} title="No alerts yet">
              Signed Datadog alerts start an investigation here.
            </EmptyState>
          )}
          {alertList && alertList.length > 0 && (
            <ul className="divide-y">
              {alertList.slice(0, 5).map((a) => (
                <li key={a.id}>
                  <Link href="/alerts" className="flex flex-wrap items-center gap-3 px-4 py-3 transition-colors hover:bg-muted/50">
                    <span className="min-w-0 flex-1 truncate text-sm font-medium">{a.input_text.split('\n')[0] || 'Alert'}</span>
                    <Badge tone={RUN_STATUS[a.status].tone}>{RUN_STATUS[a.status].label}</Badge>
                    <time dateTime={a.created_at} title={dateTime(a.created_at)} className="text-xs text-muted-foreground">
                      {relativeTime(a.created_at)}
                    </time>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </Panel>
      )}
    </>
  );
}
