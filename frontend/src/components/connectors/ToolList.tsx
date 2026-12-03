'use client';

import { useCallback, useEffect, useState } from 'react';
import { api, ApiError, errorText } from '@/utils/api';
import { input, Notice, plainButton, primaryButton, Server, Tool } from './shared';

const TIERS = ['0: Reads only', '1: Small change', '2: Bigger change', '3: Dangerous'];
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

  if (!tools) return <div className="mt-4">{error ? <Notice text={error} /> : <p className="text-sm text-gray-400">Loading tools...</p>}</div>;

  const words = search.trim().toLowerCase();
  const shown = tools.filter((t) => `${t.name} ${t.title} ${t.description}`.toLowerCase().includes(words));
  return (
    <div className="mt-4 space-y-3">
      <Notice text={error} />
      {isAdmin && (
        <p className="text-sm text-gray-400">
          All tools start off. Read what a tool does, choose its risk, then allow it. Only risk 0 can run now; the rest need approval, which is not built yet.
        </p>
      )}
      {tools.length > 5 && (
        <input type="search" className={input} aria-label={`Search ${server.name} tools`} placeholder="Search tools" value={search} onChange={(e) => setSearch(e.target.value)} />
      )}
      {shown.length === 0 && <p className="text-sm text-gray-400">{tools.length ? 'No tool matches.' : 'No tools are allowed yet.'}</p>}
      <ul className="space-y-3">
        {shown.map((tool) => (
          <ToolRow key={`${tool.id}-${tool.fingerprint}-${tool.allowed}-${tool.risk_tier}`} tool={tool} isAdmin={isAdmin} canRun={canRun} onChange={changed} />
        ))}
      </ul>
    </div>
  );
}

function ToolRow({ tool, isAdmin, canRun, onChange }: { tool: Tool; isAdmin: boolean; canRun: boolean; onChange: () => Promise<void> }) {
  const [tier, setTier] = useState(tool.risk_tier);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [trying, setTrying] = useState(false);
  const [inputs, setInputs] = useState('{}');
  const [result, setResult] = useState('');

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
    setResult('');
    let parsed: unknown;
    try {
      parsed = JSON.parse(inputs);
    } catch {
      setError('Inputs must be valid JSON.');
      return;
    }
    setBusy(true);
    try {
      const reply = await api<{ is_error: boolean }>(`/mcp/tools/${tool.id}/call/`, 'POST', { arguments: parsed });
      setResult(JSON.stringify(reply, null, 2));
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

  return (
    <li className="bg-[#161722] border border-gray-700/50 rounded-lg p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 className="font-mono text-sm text-white break-all">{tool.name}</h3>
        <span className={`text-xs ${tool.allowed ? 'text-green-400' : tool.status === 'reviewed' ? 'text-gray-400' : 'text-amber-300'}`}>
          {tool.allowed ? `Allowed · risk ${tool.risk_tier}` : tool.status === 'reviewed' ? 'Off' : STATUS[tool.status]}
        </span>
      </div>
      {/* This text comes from the server. It is shown as plain text only. */}
      <p className="text-sm text-gray-400 mt-2 whitespace-pre-wrap break-words max-h-60 overflow-y-auto">{tool.description || 'No description.'}</p>
      {hints.length > 0 && <p className="text-xs text-gray-400 mt-2">The server {hints.join(' and ')}.</p>}
      <details className="mt-2 text-xs text-gray-400">
        <summary className="cursor-pointer">Inputs</summary>
        <pre className="mt-2 p-3 bg-[#1e2030] rounded overflow-x-auto max-h-72">{JSON.stringify(tool.input_schema, null, 2)}</pre>
      </details>

      {isAdmin && tool.status !== 'missing' && (
        <div className="flex flex-wrap items-center gap-2 mt-3">
          <label className="text-sm text-gray-300">
            Risk{' '}
            <select className="bg-[#1e2030] text-white text-sm border border-gray-600 rounded px-2 py-1.5 ml-1" value={tier} onChange={(e) => setTier(Number(e.target.value))}>
              {TIERS.map((label, i) => (
                <option key={label} value={i}>{label}</option>
              ))}
            </select>
          </label>
          {(!tool.allowed || tier !== tool.risk_tier) && (
            <button className={primaryButton} disabled={busy} onClick={() => save(true)} aria-label={`${tool.allowed ? 'Save' : 'Allow'} ${tool.name}`}>
              {tool.allowed ? 'Save' : 'Allow'}
            </button>
          )}
          {(tool.allowed || tool.status !== 'reviewed') && (
            <button className={plainButton} disabled={busy} onClick={() => save(false)} aria-label={`${tool.allowed ? 'Turn off' : 'Keep off'} ${tool.name}`}>
              {tool.allowed ? 'Turn off' : 'Keep off'}
            </button>
          )}
        </div>
      )}

      {tool.allowed && tool.risk_tier === 0 && canRun && (
        <div className="mt-3">
          <button className="text-sm text-rose-400 hover:text-rose-300" aria-expanded={trying} onClick={() => setTrying(!trying)}>
            {trying ? 'Close' : 'Try it'}
          </button>
          {trying && (
            <form onSubmit={runTool} className="mt-2 space-y-2">
              <textarea className={`${input} font-mono`} rows={3} aria-label={`Inputs for ${tool.name}`} value={inputs} onChange={(e) => setInputs(e.target.value)} />
              <button className={primaryButton} disabled={busy}>{busy ? 'Running...' : 'Run'}</button>
            </form>
          )}
        </div>
      )}
      <div className="mt-2">
        <Notice text={error} />
      </div>
      {result && <pre className="mt-2 p-3 bg-[#1e2030] rounded text-xs text-gray-200 overflow-auto max-h-96 whitespace-pre-wrap break-words">{result}</pre>}
    </li>
  );
}
