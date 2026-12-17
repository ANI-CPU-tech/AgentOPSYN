'use client';

import { useCallback, useEffect, useState } from 'react';
import { SearchIcon } from '@/components/icons';
import { Badge, buttonClass, inputClass, JsonBlock, LoadingState, Notice, Spinner } from '@/components/ui';
import { dateTime, RISK, riskOf } from '@/lib/format';
import { api, ApiError, errorText } from '@/utils/api';
import type { Server, Tool } from './shared';

const FILTERS = {
  all: 'All tools',
  review: 'Need review',
  reads: 'Server says read-only',
  allowed: 'Allowed',
  off: 'Off',
} as const;
type Filter = keyof typeof FILTERS;

const says = (tool: Tool) => tool.annotations.read_only_hint === true && tool.annotations.destructive_hint !== true;

const matches = (tool: Tool, filter: Filter) =>
  filter === 'all' ||
  (filter === 'review' && (tool.status === 'new' || tool.status === 'changed')) ||
  (filter === 'reads' && says(tool)) ||
  (filter === 'allowed' && tool.allowed) ||
  (filter === 'off' && !tool.allowed && tool.status === 'reviewed');

const STATUS = { new: 'New', reviewed: 'Reviewed', changed: 'Changed since review', missing: 'No longer offered' };

interface Props {
  server: Server;
  isAdmin: boolean;
  canRun: boolean;
  onChange: () => Promise<void>;
}

export default function ToolList({ server, isAdmin, canRun, onChange }: Props) {
  const [tools, setTools] = useState<Tool[] | null>(null);
  const [error, setError] = useState('');
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState<Filter>('all');
  const [picked, setPicked] = useState<Set<string>>(new Set());
  const [bulkTier, setBulkTier] = useState(1);
  const [bulkBusy, setBulkBusy] = useState(false);
  const [bulkNote, setBulkNote] = useState('');

  const load = useCallback(async () => {
    try {
      setTools(await api<Tool[]>(`/mcp/servers/${server.id}/tools/`));
      setError('');
    } catch (err) {
      setError(errorText(err));
    }
  }, [server.id]);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- state is set after the request
    void load();
  }, [load]);

  const changed = async () => {
    await Promise.all([load(), onChange()]);
  };

  if (!tools) return <div className="mt-4">{error ? <Notice text={error} /> : <LoadingState label="Loading tools…" />}</div>;

  const words = search.trim().toLowerCase();
  const shown = tools.filter((t) => matches(t, filter) && `${t.name} ${t.title} ${t.description}`.toLowerCase().includes(words));
  const reviewable = shown.filter((t) => t.status !== 'missing');
  const chosen = tools.filter((t) => picked.has(t.id) && t.status !== 'missing');
  const allPicked = reviewable.length > 0 && reviewable.every((t) => picked.has(t.id));
  const toggle = (id: string) =>
    setPicked((old) => {
      const next = new Set(old);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });

  // 3.2: one explicit decision for many tools; the server audits each one.
  const bulk = async (allowed: boolean, risk_tier: number) => {
    setBulkBusy(true);
    setBulkNote('');
    try {
      const reply = await api<{ reviewed: string[]; errors: { id: string; detail: string }[] }>(`/mcp/servers/${server.id}/tools/review/`, 'POST', {
        tools: chosen.map((t) => ({ id: t.id, fingerprint: t.fingerprint })),
        allowed,
        risk_tier,
      });
      const names = new Map(tools.map((t) => [t.id, t.name]));
      setBulkNote(
        [`${reply.reviewed.length} reviewed.`, ...reply.errors.map((e) => `${names.get(e.id) ?? e.id}: ${e.detail}`)].join('\n'),
      );
      setPicked(new Set());
      await changed();
    } catch (err) {
      setBulkNote(errorText(err));
    } finally {
      setBulkBusy(false);
    }
  };
  return (
    <div className="mt-4 space-y-3 border-t pt-4">
      <Notice text={error} />
      {isAdmin && (
        <p className="text-sm text-muted-foreground">
          You do not have to allow tools here. When the AI needs a read-only tool, it asks the person in the chat (Allow once, Always allow, or Don&apos;t allow). Allowing a tool here at risk 0 lets the AI use it for everyone without asking, including for alerts. Turning a reviewed tool off blocks it for everyone. Tools that change things always need a person&apos;s approval of the exact inputs.
        </p>
      )}
      {tools.length > 5 && (
        <div className="relative">
          <SearchIcon className="pointer-events-none absolute top-1/2 left-3 -translate-y-1/2 text-muted-foreground" />
          <input type="search" className={`${inputClass} pl-9`} aria-label={`Search ${server.name} tools`} placeholder="Search tools" value={search} onChange={(e) => setSearch(e.target.value)} />
        </div>
      )}
      {isAdmin && tools.length > 1 && (
        <div className="flex flex-wrap items-center gap-3 text-sm">
          <label className="flex items-center gap-2">
            Show
            <select className={`${inputClass} w-auto py-1.5`} value={filter} onChange={(e) => setFilter(e.target.value as Filter)}>
              {Object.entries(FILTERS).map(([key, label]) => (
                <option key={key} value={key}>
                  {label}
                </option>
              ))}
            </select>
          </label>
          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              checked={allPicked}
              onChange={() => setPicked(allPicked ? new Set() : new Set(reviewable.map((t) => t.id)))}
            />
            Select all shown ({reviewable.length})
          </label>
        </div>
      )}
      {isAdmin && chosen.length > 0 && (
        <div className="flex flex-wrap items-center gap-2 rounded-md border bg-muted p-3 text-sm" role="group" aria-label="Review selected tools">
          <span className="font-medium">{chosen.length} selected</span>
          {chosen.every(says) && (
            <button type="button" className={buttonClass('primary', 'sm')} disabled={bulkBusy} onClick={() => bulk(true, 0)}>
              Allow as reads (risk 0)
            </button>
          )}
          <label className="flex items-center gap-2">
            Risk
            <select className={`${inputClass} w-auto py-1.5`} value={bulkTier} onChange={(e) => setBulkTier(Number(e.target.value))}>
              {RISK.map((r, i) => (
                <option key={r.label} value={i}>
                  {i}: {r.label}
                </option>
              ))}
            </select>
          </label>
          <button type="button" className={buttonClass('secondary', 'sm')} disabled={bulkBusy} onClick={() => bulk(true, bulkTier)}>
            Allow at risk {bulkTier}
          </button>
          <button type="button" className={buttonClass('ghost', 'sm')} disabled={bulkBusy} onClick={() => bulk(false, bulkTier)}>
            Keep off
          </button>
          {bulkBusy && <Spinner />}
        </div>
      )}
      {bulkNote && <p role="status" className="text-sm whitespace-pre-wrap">{bulkNote}</p>}
      {shown.length === 0 && <p className="text-sm text-muted-foreground">{tools.length ? 'No tool matches.' : 'No tools are allowed yet.'}</p>}
      <ul className="space-y-3">
        {shown.map((tool) => (
          <ToolRow
            key={`${tool.id}-${tool.fingerprint}-${tool.allowed}-${tool.risk_tier}`}
            tool={tool}
            isAdmin={isAdmin}
            canRun={canRun}
            onChange={changed}
            picked={picked.has(tool.id)}
            onPick={() => toggle(tool.id)}
          />
        ))}
      </ul>
    </div>
  );
}

function ToolRow({
  tool,
  isAdmin,
  canRun,
  onChange,
  picked,
  onPick,
}: {
  tool: Tool;
  isAdmin: boolean;
  canRun: boolean;
  onChange: () => Promise<void>;
  picked: boolean;
  onPick: () => void;
}) {
  const [tier, setTier] = useState(tool.risk_tier);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [trying, setTrying] = useState(false);
  const [inputs, setInputs] = useState('{}');
  const [result, setResult] = useState<unknown>(null);

  const save = async (allowed: boolean) => {
    setBusy(true);
    setError('');
    try {
      await api(`/mcp/tools/${tool.id}/`, 'PATCH', { allowed, risk_tier: tier, fingerprint: tool.fingerprint });
      await onChange();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  };

  const runTool = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError('');
    setResult(null);
    let parsed: unknown;
    try {
      parsed = JSON.parse(inputs);
    } catch {
      setError('Inputs must be valid JSON.');
      return;
    }
    setBusy(true);
    try {
      setResult(await api<{ is_error: boolean }>(`/mcp/tools/${tool.id}/call/`, 'POST', { arguments: parsed }));
    } catch (err) {
      setError(errorText(err));
      if (err instanceof ApiError && ['tool_changed', 'needs_sign_in'].includes(err.code)) await onChange();
    } finally {
      setBusy(false);
    }
  };

  const hints = [
    tool.annotations.read_only_hint === true && 'says it only reads',
    tool.annotations.destructive_hint === true && 'says it can destroy data',
  ].filter(Boolean);
  const risk = riskOf(tool.risk_tier);

  return (
    <li className="rounded-md border bg-card p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 className="flex items-center gap-2 font-mono text-sm font-medium break-all">
          {isAdmin && tool.status !== 'missing' && <input type="checkbox" checked={picked} onChange={onPick} aria-label={`Select ${tool.name}`} />}
          {tool.name}
        </h3>
        {tool.allowed ? (
          <Badge tone={risk.tone}>Allowed · {risk.label}</Badge>
        ) : tool.status === 'reviewed' ? (
          <Badge>Off</Badge>
        ) : (
          <Badge tone="warning">{STATUS[tool.status]}</Badge>
        )}
      </div>
      {/* This text comes from the server. It is shown as plain text only. */}
      <p className="mt-2 max-h-60 overflow-y-auto text-sm whitespace-pre-wrap break-words text-muted-foreground">{tool.description || 'No description.'}</p>
      {hints.length > 0 && <p className="mt-2 text-xs text-muted-foreground">The server {hints.join(' and ')}.</p>}
      {isAdmin && tool.differs_at && (
        <p className="mt-2 text-xs text-warning">
          The server described this tool differently for {tool.differs_for || 'one person'} on {dateTime(tool.differs_at)}, so their call was refused. Load the tools again to
          review the new version.
        </p>
      )}
      <details className="mt-2 text-xs text-muted-foreground">
        <summary className="w-fit cursor-pointer rounded-sm hover:text-foreground">Inputs</summary>
        <div className="mt-2">
          <JsonBlock value={tool.input_schema} label={`Inputs of ${tool.name}`} />
        </div>
      </details>

      {isAdmin && tool.status !== 'missing' && (
        <div className="mt-3 flex flex-wrap items-center gap-2">
          <label className="flex items-center gap-2 text-sm">
            Risk
            <select className={`${inputClass} w-auto py-1.5`} value={tier} onChange={(e) => setTier(Number(e.target.value))}>
              {RISK.map((r, i) => (
                <option key={r.label} value={i}>
                  {i}: {r.label}
                </option>
              ))}
            </select>
          </label>
          {(!tool.allowed || tier !== tool.risk_tier) && (
            <button type="button" className={buttonClass('primary', 'sm')} disabled={busy} onClick={() => save(true)} aria-label={`${tool.allowed ? 'Save' : 'Allow'} ${tool.name}`}>
              {tool.allowed ? 'Save' : 'Allow'}
            </button>
          )}
          {(tool.allowed || tool.status !== 'reviewed') && (
            <button type="button" className={buttonClass('secondary', 'sm')} disabled={busy} onClick={() => save(false)} aria-label={`${tool.allowed ? 'Turn off' : 'Keep off'} ${tool.name}`}>
              {tool.allowed ? 'Turn off' : 'Keep off'}
            </button>
          )}
        </div>
      )}

      {tool.allowed && tool.risk_tier === 0 && canRun && (
        <div className="mt-3">
          <button type="button" className="rounded-sm text-sm font-medium text-primary hover:underline" aria-expanded={trying} onClick={() => setTrying(!trying)}>
            {trying ? 'Close' : 'Try it'}
          </button>
          {trying && (
            <form onSubmit={runTool} className="mt-2 space-y-2">
              <textarea className={`${inputClass} font-mono`} rows={3} aria-label={`Inputs for ${tool.name}`} value={inputs} onChange={(e) => setInputs(e.target.value)} />
              <button className={buttonClass('primary', 'sm')} disabled={busy}>
                {busy && <Spinner />}
                {busy ? 'Running…' : 'Run'}
              </button>
            </form>
          )}
        </div>
      )}
      {error && (
        <div className="mt-2">
          <Notice text={error} />
        </div>
      )}
      {result !== null && (
        <div className="mt-2">
          <JsonBlock value={result} label={`Result of ${tool.name}`} className="max-h-96" />
        </div>
      )}
    </li>
  );
}
