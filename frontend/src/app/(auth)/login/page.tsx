'use client';

import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useState } from 'react';
import { ArrowRightIcon } from '@/components/icons';
import PasswordField from '@/components/PasswordField';
import { buttonClass, Field, inputClass, Notice, Panel, Spinner } from '@/components/ui';
import { errorText, startSession } from '@/utils/api';

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const login = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await startSession('/auth/login/', { email, password });
      router.push('/dashboard');
    } catch (err) {
      setError(errorText(err));
      setLoading(false);
    }
  };

  return (
    <Panel bodyClassName="p-6 sm:p-8">
      <h1 className="font-display text-2xl font-bold tracking-tight">Sign in to RunWISE</h1>
      <p className="mt-1 text-sm text-muted-foreground">Find out why something broke, and fix it safely.</p>

      <form onSubmit={login} className="mt-6 space-y-4">
        <Field label="Email">
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required autoComplete="email" autoFocus className={inputClass} placeholder="name@company.com" />
        </Field>
        <PasswordField value={password} onChange={setPassword} autoComplete="current-password" />
        <Notice text={error} />
        <button type="submit" disabled={loading} className={`${buttonClass('primary')} w-full py-2.5`}>
          {loading ? <Spinner /> : null}
          {loading ? 'Signing in…' : 'Sign in'}
          {!loading && <ArrowRightIcon />}
        </button>
      </form>

      <p className="mt-6 text-center text-sm text-muted-foreground">
        New here?{' '}
        <Link href="/register" className="rounded-sm font-medium text-primary hover:underline">
          Create an account
        </Link>
      </p>
    </Panel>
  );
}
