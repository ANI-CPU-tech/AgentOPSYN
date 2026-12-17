'use client';

import { useState } from 'react';
import { KeyIcon } from '@/components/icons';
import PasswordField from '@/components/PasswordField';
import { buttonClass, Notice, Panel, Spinner } from '@/components/ui';
import { ROLE_LABEL } from '@/lib/format';
import { useSession } from '@/lib/session';
import { changePassword, errorText } from '@/utils/api';

/** 4.1: everyone sees their account and can change their password. */
export default function AccountPage() {
  const { user } = useSession();
  const [current, setCurrent] = useState('');
  const [next, setNext] = useState('');
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<{ text: string; kind: 'error' | 'success' } | null>(null);

  const save = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setBusy(true);
    setMessage(null);
    try {
      await changePassword({ current_password: current, new_password: next });
      setCurrent('');
      setNext('');
      setMessage({ text: 'Password changed. Your other devices are signed out.', kind: 'success' });
    } catch (err) {
      setMessage({ text: errorText(err), kind: 'error' });
    } finally {
      setBusy(false);
    }
  };

  return (
    <Panel title="Your account" icon={<KeyIcon />}>
      <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-sm">
        <dt className="text-muted-foreground">Email</dt>
        <dd className="min-w-0 truncate">{user.email}</dd>
        <dt className="text-muted-foreground">Role</dt>
        <dd>{ROLE_LABEL[user.role] ?? user.role}</dd>
      </dl>
      <form onSubmit={save} className="mt-6 max-w-sm space-y-4">
        <h3 className="font-display text-sm font-bold">Change password</h3>
        <PasswordField label="Current password" value={current} onChange={setCurrent} autoComplete="current-password" />
        <PasswordField label="New password" value={next} onChange={setNext} autoComplete="new-password" hint="At least 8 characters. Not all numbers, not a common password, and not close to your email." />
        {message && <Notice text={message.text} kind={message.kind} />}
        <button type="submit" disabled={busy || !current || !next} className={buttonClass('primary')}>
          {busy && <Spinner />}
          Change password
        </button>
      </form>
    </Panel>
  );
}
