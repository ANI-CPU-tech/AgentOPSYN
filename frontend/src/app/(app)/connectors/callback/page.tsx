'use client';

import { useEffect, useRef, useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { ArrowLeftIcon } from '@/components/icons';
import { buttonClass, LoadingState, Notice, Panel } from '@/components/ui';
import { api, errorText } from '@/utils/api';

export default function ConnectorCallbackPage() {
  const router = useRouter();
  const started = useRef(false);
  const [error, setError] = useState('');

  useEffect(() => {
    // The code works once, and React runs effects twice in development.
    if (started.current) return;
    started.current = true;

    const params = new URLSearchParams(window.location.search);
    const body = Object.fromEntries(['state', 'code', 'iss', 'error'].map((k) => [k, params.get(k) ?? '']));
    // Keep the sign-in code out of the browser history.
    window.history.replaceState(null, '', window.location.pathname);

    const finish = async () => {
      try {
        await api('/mcp/oauth/callback/', 'POST', body);
        router.replace('/connectors');
      } catch (err) {
        setError(errorText(err));
      }
    };
    void finish();
  }, [router]);

  return (
    <div className="mx-auto w-full max-w-md pt-10">
      <Panel bodyClassName="space-y-4 p-8 text-center">
        {error ? (
          <>
            <h1 className="font-display text-xl font-bold">Sign-in did not work</h1>
            <Notice text={error} />
            <Link href="/connectors" className={buttonClass()}>
              <ArrowLeftIcon />
              Back to connectors
            </Link>
          </>
        ) : (
          <LoadingState label="Finishing sign-in…" />
        )}
      </Panel>
    </div>
  );
}
