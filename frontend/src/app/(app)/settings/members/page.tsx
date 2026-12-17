'use client';

import { useCallback, useEffect, useState } from 'react';
import { UsersIcon } from '@/components/icons';
import { Badge, buttonClass, ConfirmBar, EmptyState, inputClass, LoadingState, Notice, Panel, SecretValue } from '@/components/ui';
import { relativeTime, ROLE_LABEL } from '@/lib/format';
import { useSession, type Role } from '@/lib/session';
import { api, errorText } from '@/utils/api';

interface Member {
  id: string;
  email: string;
  role: Role;
  is_active: boolean;
  last_login_at: string | null;
}

/** 4.1: admins list people, change roles, remove people and make reset links. */
export default function MembersPage() {
  const { user } = useSession();
  const [members, setMembers] = useState<Member[] | null>(null);
  const [error, setError] = useState('');
  const [removing, setRemoving] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [link, setLink] = useState<{ email: string; link: string; detail: string } | null>(null);

  const load = useCallback(() => {
    api<Member[]>('/auth/users/')
      .then(setMembers)
      .catch((err) => setError(errorText(err)));
  }, []);
  useEffect(load, [load]);

  if (user.role !== 'admin') return <Notice text="Only an admin can see the member list." />;

  const act = async (work: () => Promise<unknown>) => {
    setBusy(true);
    setError('');
    try {
      await work();
      load();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  };

  const changeRole = (m: Member, role: Role) => act(() => api(`/auth/users/${m.id}/`, 'PATCH', { role }));
  const remove = (m: Member) =>
    act(async () => {
      await api(`/auth/users/${m.id}/`, 'DELETE');
      setRemoving(null);
    });
  const resetLink = (m: Member) =>
    act(async () => {
      const reply = await api<{ link: string; detail: string }>(`/auth/users/${m.id}/reset-link/`, 'POST');
      setLink({ email: m.email, ...reply });
    });

  return (
    <Panel title="Members" icon={<UsersIcon />}>
      <div className="space-y-4">
        <p className="text-sm text-muted-foreground">
          Removing someone signs them out everywhere and turns off their API keys at once. Their past questions and approvals stay in the history.
        </p>
        <Notice text={error} />
        {link && (
          <div className="space-y-2 rounded-md border p-3 text-sm">
            <p>
              Reset link for <span className="font-medium">{link.email}</span>. {link.detail}
            </p>
            <SecretValue value={link.link} label={`Reset link for ${link.email}`} />
          </div>
        )}
        {!members ? (
          !error && <LoadingState label="Loading members…" />
        ) : members.length === 0 ? (
          <EmptyState title="No members yet" />
        ) : (
          <ul className="divide-y">
            {members.map((m) => (
              <li key={m.id} className="space-y-2 py-3">
                <div className="flex flex-wrap items-center gap-3">
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-sm font-medium">
                      {m.email} {m.id === user.id && <span className="text-muted-foreground">(you)</span>}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      {m.last_login_at ? `Last signed in ${relativeTime(m.last_login_at)}` : 'Has not signed in yet'}
                    </p>
                  </div>
                  {m.is_active ? (
                    <>
                      <label className="sr-only" htmlFor={`role-${m.id}`}>
                        Role for {m.email}
                      </label>
                      <select
                        id={`role-${m.id}`}
                        value={m.role}
                        disabled={busy}
                        onChange={(e) => changeRole(m, e.target.value as Role)}
                        className={`${inputClass} w-auto`}
                      >
                        {Object.entries(ROLE_LABEL).map(([value, label]) => (
                          <option key={value} value={value}>
                            {label}
                          </option>
                        ))}
                      </select>
                      <button type="button" className={buttonClass('secondary', 'sm')} disabled={busy} onClick={() => resetLink(m)}>
                        Reset link
                      </button>
                      <button type="button" className={buttonClass('danger', 'sm')} disabled={busy} onClick={() => setRemoving(m.id)}>
                        Remove
                      </button>
                    </>
                  ) : (
                    <Badge>Removed</Badge>
                  )}
                </div>
                {removing === m.id && (
                  <ConfirmBar
                    message={`Remove ${m.email}? They are signed out now and cannot sign in again.`}
                    confirmLabel="Remove"
                    busy={busy}
                    onConfirm={() => remove(m)}
                    onCancel={() => setRemoving(null)}
                  />
                )}
              </li>
            ))}
          </ul>
        )}
      </div>
    </Panel>
  );
}
