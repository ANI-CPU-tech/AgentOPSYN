'use client';

import { useEffect, useRef, useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { api, errorText } from '@/utils/api';
import { Notice, plainButton } from '@/components/connectors/shared';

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
    <div className="min-h-screen bg-[#161722] text-gray-200 flex items-center justify-center p-4 font-sans">
      <div className="w-full max-w-md bg-[#1e2030] rounded-xl border border-gray-700/50 p-8 text-center space-y-4">
        {error ? (
          <>
            <h1 className="text-xl font-bold text-white">Sign-in did not work</h1>
            <Notice text={error} />
            <Link href="/connectors" className={`${plainButton} inline-block`}>Back to connectors</Link>
          </>
        ) : (
          <p role="status">Finishing sign-in...</p>
        )}
      </div>
    </div>
  );
}
