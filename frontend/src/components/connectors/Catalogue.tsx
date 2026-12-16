'use client';

import { useState } from 'react';
import { CheckIcon, PlusIcon, SearchIcon } from '@/components/icons';
import { Badge, buttonClass, EmptyState, Field, inputClass, Notice, Panel, Spinner } from '@/components/ui';
import { api, errorText } from '@/utils/api';
import type { Catalog, Server } from './shared';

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
  const found = catalog.connectors.filter((c) => `${c.name} ${c.category} ${c.description}`.toLowerCase().includes(words));
  const categories = [...new Set(found.map((c) => c.category))];

  return (
    <div className="space-y-8">
      {!isAdmin && <Notice kind="info" text="Only admins can add connectors." />}
      <div className="relative">
        <SearchIcon aria-hidden="true" className="pointer-events-none absolute top-1/2 left-3 -translate-y-1/2 text-muted-foreground" />
        <input
          type="search"
          aria-label="Search connectors"
          placeholder="Search connectors"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className={`${inputClass} pl-9`}
        />
      </div>
      <Notice text={error} />
      {categories.length === 0 && (
        <EmptyState icon={<SearchIcon />} title="No connector matches your search.">
          Try another word, or add the server by its address below.
        </EmptyState>
      )}

      {categories.map((category) => (
        <section key={category}>
          <h2 className="mb-3 font-mono text-xs font-medium tracking-widest text-muted-foreground uppercase">{category}</h2>
          <ul className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
            {found
              .filter((c) => c.category === category)
              .map((c) => {
                const added = servers.some((s) => s.url === c.url);
                return (
                  <Panel as="li" key={c.key} className="flex flex-col" bodyClassName="flex flex-1 flex-col p-5">
                    <div className="flex items-start justify-between gap-3">
                      <h3 className="font-display font-bold">{c.name}</h3>
                      {c.needs_app && <Badge tone="warning">Needs setup</Badge>}
                    </div>
                    <p className="mt-1 text-sm text-muted-foreground">{c.description}</p>
                    {c.note && <p className="mt-2 text-xs text-muted-foreground">{c.note}</p>}
                    <div className="mt-auto pt-4">
                      {added ? (
                        <Badge tone="success">
                          <CheckIcon aria-hidden="true" />
                          Added
                        </Badge>
                      ) : (
                        isAdmin && (
                          <button
                            type="button"
                            className={buttonClass('secondary', 'sm')}
                            disabled={busy !== ''}
                            onClick={() => add({ catalog_key: c.key }, c.key)}
                            aria-label={`Add ${c.name}`}
                          >
                            {busy === c.key ? <Spinner /> : <PlusIcon aria-hidden="true" />}
                            {busy === c.key ? 'Checking…' : 'Add'}
                          </button>
                        )
                      )}
                    </div>
                  </Panel>
                );
              })}
          </ul>
        </section>
      ))}

      {isAdmin && (
        <Panel title="Add another MCP server" icon={<PlusIcon />}>
          <p className="mb-4 text-sm text-muted-foreground">
            Enter its public https address. Only add servers you trust: they see what you send to their tools.
          </p>
          <form
            className="grid gap-3 md:grid-cols-[1fr_2fr_auto] md:items-end"
            onSubmit={async (e) => {
              e.preventDefault();
              await add({ name, url }, 'custom');
            }}
          >
            <Field label="Name">
              <input className={inputClass} placeholder="Name" maxLength={100} required value={name} onChange={(e) => setName(e.target.value)} />
            </Field>
            <Field label="Address">
              <input className={inputClass} type="url" placeholder="https://example.com/mcp" maxLength={500} required value={url} onChange={(e) => setUrl(e.target.value)} />
            </Field>
            <button className={buttonClass('primary')} disabled={busy !== ''}>
              {busy === 'custom' && <Spinner />}
              {busy === 'custom' ? 'Checking…' : 'Add'}
            </button>
          </form>
        </Panel>
      )}
    </div>
  );
}
