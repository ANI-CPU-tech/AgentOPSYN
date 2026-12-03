'use client';

import { useState } from 'react';
import { api, errorText } from '@/utils/api';
import { card, Catalog, input, Notice, plainButton, primaryButton, Server } from './shared';

interface Props {
  catalog: Catalog;
  servers: Server[];
  isAdmin: boolean;
  onAdded: (server: Server) => void;
}

export default function Catalogue({ catalog, servers, isAdmin, onAdded }: Props) {
  const [search, setSearch] = useState('');
  const [busy, setBusy] = useState('');
  const [error, setError] = useState('');
  const [name, setName] = useState('');
  const [url, setUrl] = useState('');

  const add = async (body: Record<string, string>, label: string) => {
    setBusy(label);
    setError('');
    try {
      onAdded(await api<Server>('/mcp/servers/', 'POST', body));
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy('');
    }
  };

  const words = search.trim().toLowerCase();
  const found = catalog.connectors.filter((c) =>
    `${c.name} ${c.category} ${c.description}`.toLowerCase().includes(words),
  );
  const categories = [...new Set(found.map((c) => c.category))];

  return (
    <div className="space-y-8">
      {!isAdmin && <p className="text-gray-400 text-sm">Only admins can add connectors.</p>}
      <input
        type="search"
        aria-label="Search connectors"
        placeholder="Search connectors"
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        className={input}
      />
      <Notice text={error} />
      {categories.length === 0 && <p className="text-gray-400 text-sm">No connector matches your search.</p>}

      {categories.map((category) => (
        <section key={category}>
          <h2 className="text-xs font-mono text-gray-400 uppercase tracking-widest mb-3">{category}</h2>
          <ul className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
            {found
              .filter((c) => c.category === category)
              .map((c) => {
                const added = servers.some((s) => s.url === c.url);
                return (
                  <li key={c.key} className={`${card} flex flex-col`}>
                    <div className="flex items-start justify-between gap-3">
                      <h3 className="font-bold text-white">{c.name}</h3>
                      {c.needs_app && (
                        <span className="text-[11px] text-amber-300 border border-amber-500/30 bg-amber-500/10 rounded px-2 py-0.5 shrink-0">
                          Needs setup
                        </span>
                      )}
                    </div>
                    <p className="text-sm text-gray-400 mt-1">{c.description}</p>
                    {c.note && <p className="text-xs text-gray-400 mt-2">{c.note}</p>}
                    <div className="mt-auto pt-4">
                      {added ? (
                        <span className="text-sm text-green-400">Added</span>
                      ) : (
                        isAdmin && (
                          <button
                            className={plainButton}
                            disabled={busy !== ''}
                            onClick={() => add({ catalog_key: c.key }, c.key)}
                            aria-label={`Add ${c.name}`}
                          >
                            {busy === c.key ? 'Checking...' : 'Add'}
                          </button>
                        )
                      )}
                    </div>
                  </li>
                );
              })}
          </ul>
        </section>
      ))}

      {isAdmin && (
        <section className={card}>
          <h2 className="font-bold text-white">Add another MCP server</h2>
          <p className="text-sm text-gray-400 mt-1 mb-4">
            Enter its public https address. Only add servers you trust: they see what you send to their tools.
          </p>
          <form
            className="flex flex-col md:flex-row gap-3"
            onSubmit={async (e) => {
              e.preventDefault();
              await add({ name, url }, 'custom');
            }}
          >
            <input className={input} aria-label="Server name" placeholder="Name" maxLength={100} required value={name} onChange={(e) => setName(e.target.value)} />
            <input className={input} aria-label="Server address" type="url" placeholder="https://example.com/mcp" maxLength={500} required value={url} onChange={(e) => setUrl(e.target.value)} />
            <button className={primaryButton} disabled={busy !== ''}>
              {busy === 'custom' ? 'Checking...' : 'Add'}
            </button>
          </form>
        </section>
      )}
    </div>
  );
}
