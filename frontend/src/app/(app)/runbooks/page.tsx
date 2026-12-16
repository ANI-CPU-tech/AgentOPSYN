'use client';

import Link from 'next/link';
import { useCallback, useEffect, useState } from 'react';
import { BookIcon, SearchIcon, XIcon } from '@/components/icons';
import { Badge, buttonClass, EmptyState, inputClass, Notice, PageHeader, Panel, Skeleton, Spinner, Tabs } from '@/components/ui';
import { relativeTime, RUNBOOK_STATUS } from '@/lib/format';
import { api, errorText } from '@/utils/api';

interface Runbook {
  id: string;
  title: string;
  content: string;
  version: number;
  status: 'draft' | 'published' | 'archived';
  success_score: number;
  success_count: number;
  failure_count: number;
  updated_at: string;
}

interface SearchResult {
  runbook_id: string;
  title: string;
  content: string;
  similarity: number | null;
  rrf: number;
}

const FILTERS = [
  { id: 'all', label: 'All' },
  { id: 'published', label: 'Published' },
  { id: 'draft', label: 'Drafts' },
];

const cardLink =
  'group block h-full rounded-lg border bg-card-glass p-5 shadow-card transition-[border-color,transform] duration-200 hover:border-primary/60 motion-safe:hover:-translate-y-0.5';

export default function RunbooksPage() {
  const [runbooks, setRunbooks] = useState<Runbook[] | null>(null);
  const [loadError, setLoadError] = useState('');
  const [filter, setFilter] = useState('all');
  const [query, setQuery] = useState('');
  const [searched, setSearched] = useState('');
  const [results, setResults] = useState<SearchResult[] | null>(null);
  const [searching, setSearching] = useState(false);
  const [searchError, setSearchError] = useState('');

  const load = useCallback(async () => {
    try {
      setRunbooks(await api<Runbook[]>('/runbooks/'));
      setLoadError('');
    } catch (err) {
      setLoadError(errorText(err));
    }
  }, []);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- state is set after the request
    void load();
  }, [load]);

  const search = async (event: React.FormEvent) => {
    event.preventDefault();
    const text = query.trim();
    if (!text) {
      setResults(null);
      return;
    }
    setSearching(true);
    setSearchError('');
    try {
      const reply = await api<{ results: SearchResult[] }>('/runbooks/search/', 'POST', { query: text });
      setResults(reply.results);
      setSearched(text);
    } catch (err) {
      setSearchError(errorText(err));
    } finally {
      setSearching(false);
    }
  };

  const clear = () => {
    setResults(null);
    setQuery('');
    setSearchError('');
  };

  const shown = runbooks?.filter((rb) => filter === 'all' || rb.status === filter) ?? [];

  return (
    <>
      <PageHeader title="Runbooks" description="Step-by-step fix guides that RunWISE writes from solved problems. A person reviews each one before it is published." />

      <form onSubmit={search} role="search" className="flex flex-col gap-2 sm:flex-row">
        <div className="relative flex-1">
          <SearchIcon className="pointer-events-none absolute top-1/2 left-3 -translate-y-1/2 text-muted-foreground" />
          <input
            type="search"
            aria-label="Search published runbooks"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search published runbooks by symptom or tool"
            maxLength={500}
            className={`${inputClass} py-2.5 pl-9`}
          />
        </div>
        <button type="submit" disabled={searching || !query.trim()} className={buttonClass('primary')}>
          {searching && <Spinner />}
          {searching ? 'Searching…' : 'Search'}
        </button>
        {results !== null && (
          <button type="button" onClick={clear} className={buttonClass()}>
            <XIcon />
            Clear
          </button>
        )}
      </form>
      <Notice text={searchError} />

      {results !== null ? (
        <section aria-label="Search results" className="space-y-3">
          <p role="status" className="text-sm text-muted-foreground">
            {results.length} match{results.length === 1 ? '' : 'es'} for &ldquo;{searched}&rdquo;
          </p>
          {results.length === 0 ? (
            <Panel>
              <EmptyState icon={<SearchIcon />} title="No published runbook matches that yet." />
            </Panel>
          ) : (
            <ul className="space-y-3">
              {results.map((result, index) => (
                <li key={`${result.runbook_id}-${index}`}>
                  <Link href={`/runbooks/${result.runbook_id}`} className={cardLink}>
                    <h2 className="font-display font-bold group-hover:text-primary">{result.title || 'Untitled runbook'}</h2>
                    <p className="mt-2 line-clamp-4 text-sm whitespace-pre-wrap break-words text-muted-foreground">{result.content}</p>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </section>
      ) : loadError ? (
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex-1">
            <Notice text={loadError} />
          </div>
          <button type="button" className={buttonClass()} onClick={load}>
            Try again
          </button>
        </div>
      ) : !runbooks ? (
        <div role="status" aria-label="Loading runbooks" className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {[1, 2, 3, 4].map((i) => (
            <Skeleton key={i} className="h-44" />
          ))}
        </div>
      ) : runbooks.length === 0 ? (
        <Panel>
          <EmptyState
            icon={<BookIcon />}
            title="No runbooks yet."
            action={
              <Link href="/ask" className={buttonClass('primary')}>
                Ask RunWISE
              </Link>
            }
          >
            When RunWISE solves a problem, choose &ldquo;Save as runbook&rdquo; to keep the steps for next time.
          </EmptyState>
        </Panel>
      ) : (
        <Tabs tabs={FILTERS} active={filter} onChange={setFilter} label="Filter runbooks">
          {shown.length === 0 ? (
            <Panel>
              <EmptyState icon={<BookIcon />} title={filter === 'draft' ? 'No drafts waiting for review.' : 'Nothing published yet.'} />
            </Panel>
          ) : (
            <ul className="grid grid-cols-1 gap-4 md:grid-cols-2">
              {shown.map((rb) => {
                const status = RUNBOOK_STATUS[rb.status];
                const tries = rb.success_count + rb.failure_count;
                return (
                  <li key={rb.id}>
                    <Link href={`/runbooks/${rb.id}`} className={`${cardLink} flex flex-col`}>
                      <div className="flex items-start justify-between gap-3">
                        <h2 className="line-clamp-2 font-display text-lg font-bold group-hover:text-primary">{rb.title}</h2>
                        <div className="flex shrink-0 gap-1">
                          <Badge>v{rb.version}</Badge>
                          <Badge tone={status.tone}>{status.label}</Badge>
                        </div>
                      </div>
                      <p className="mt-3 mb-5 line-clamp-3 text-sm leading-relaxed text-muted-foreground">{rb.content.replace(/[#*`]/g, '')}</p>
                      <p className="mt-auto flex flex-wrap gap-x-3 gap-y-1 border-t pt-3 text-xs text-muted-foreground">
                        <span>Updated {relativeTime(rb.updated_at)}</span>
                        <span>{tries ? `Worked ${rb.success_count} of ${tries} times` : 'Not used yet'}</span>
                      </p>
                    </Link>
                  </li>
                );
              })}
            </ul>
          )}
        </Tabs>
      )}
    </>
  );
}
