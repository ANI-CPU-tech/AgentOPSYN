'use client';

import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useState } from 'react';
import { ArrowRightIcon } from '@/components/icons';
import PasswordField from '@/components/PasswordField';
import { buttonClass, Field, inputClass, Notice, Panel, Spinner, Tabs } from '@/components/ui';
import { errorText, startSession } from '@/utils/api';

const MODES = [
  { id: 'create', label: 'Create a workspace' },
  { id: 'join', label: 'Join with an invite code' },
];

export default function RegisterPage() {
  const router = useRouter();
  const [mode, setMode] = useState('create');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [orgName, setOrgName] = useState('');
  const [inviteCode, setInviteCode] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const joining = mode === 'join';

  const register = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    const payload = joining ? { email, password, invite_code: inviteCode.trim() } : { email, password, org_name: orgName.trim() };
    try {
      await startSession('/auth/register/', payload);
      router.push('/dashboard');
    } catch (err) {
      setError(errorText(err));
      setLoading(false);
    }
  };

  return (
    <Panel bodyClassName="p-6 sm:p-8">
      <h1 className="font-display text-2xl font-bold tracking-tight">Create your RunWISE account</h1>
      <p className="mt-1 mb-5 text-sm text-muted-foreground">Start a new workspace for your company, or join one with a code from your admin.</p>

      <Tabs
        tabs={MODES}
        active={mode}
        onChange={(id) => {
          setMode(id);
          setError('');
        }}
        label="How to sign up"
      >
        <form onSubmit={register} className="space-y-4">
          {joining ? (
            <Field label="Invite code" hint="Ask an admin in your company for one. It works once.">
              <input
                type="text"
                value={inviteCode}
                onChange={(e) => setInviteCode(e.target.value)}
                required
                autoComplete="off"
                spellCheck={false}
                className={`${inputClass} font-mono`}
              />
            </Field>
          ) : (
            <Field label="Company or team name" hint="You become its admin.">
              <input type="text" value={orgName} onChange={(e) => setOrgName(e.target.value)} required maxLength={255} autoComplete="organization" className={inputClass} placeholder="Acme Engineering" />
            </Field>
          )}
          <Field label="Email">
            <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required autoComplete="email" className={inputClass} placeholder="name@company.com" />
          </Field>
          <PasswordField value={password} onChange={setPassword} autoComplete="new-password" hint="At least 8 characters. Not all numbers, not a common password, and not close to your email." />
          <Notice text={error} />
          <button type="submit" disabled={loading} className={`${buttonClass('primary')} w-full py-2.5`}>
            {loading ? <Spinner /> : null}
            {loading ? 'Creating account…' : joining ? 'Join workspace' : 'Create workspace'}
            {!loading && <ArrowRightIcon />}
          </button>
        </form>
      </Tabs>

      <p className="mt-6 text-center text-sm text-muted-foreground">
        Already have an account?{' '}
        <Link href="/login" className="rounded-sm font-medium text-primary hover:underline">
          Sign in
        </Link>
      </p>
    </Panel>
  );
}
