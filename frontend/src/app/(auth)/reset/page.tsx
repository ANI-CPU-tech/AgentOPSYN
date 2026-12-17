'use client';

import Link from 'next/link';
import { useSearchParams } from 'next/navigation';
import { Suspense, useState } from 'react';
import PasswordField from '@/components/PasswordField';
import { buttonClass, Notice, Panel, Spinner } from '@/components/ui';
import { errorText, publicPost } from '@/utils/api';

/** 4.1: a one-time link from an admin sets a new password. */
function ResetForm() {
  const params = useSearchParams();
  const [password, setPassword] = useState('');
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState(false);
  const [error, setError] = useState('');

  const submit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setBusy(true);
    setError('');
    try {
      await publicPost('/auth/password/reset/', { uid: params.get('uid'), token: params.get('token'), new_password: password });
      setDone(true);
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  };

  if (done) {
    return (
      <p className="mt-4 text-sm">
        Your password is set.{' '}
        <Link href="/login" className="font-medium text-primary hover:underline">
          Sign in
        </Link>
      </p>
    );
  }
  return (
    <form onSubmit={submit} className="mt-6 space-y-4">
      <PasswordField label="New password" value={password} onChange={setPassword} autoComplete="new-password" hint="At least 8 characters. Not all numbers, not a common password, and not close to your email." />
      <Notice text={error} />
      <button type="submit" disabled={busy || !password} className={`${buttonClass('primary')} w-full py-2.5`}>
        {busy && <Spinner />}
        Set password
      </button>
    </form>
  );
}

export default function ResetPage() {
  return (
    <Panel bodyClassName="p-6 sm:p-8">
      <h1 className="font-display text-2xl font-bold tracking-tight">Set a new password</h1>
      <Suspense>
        <ResetForm />
      </Suspense>
    </Panel>
  );
}
