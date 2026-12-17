'use client';

import { useCallback, useEffect, useState } from 'react';
import { PlusIcon, UsersIcon, XIcon } from '@/components/icons';
import { Badge, buttonClass, Callout, EmptyState, Field, inputClass, LoadingState, Notice, Panel, SecretValue, Spinner } from '@/components/ui';
import { dateTime, relativeTime, ROLE_LABEL, type Tone } from '@/lib/format';
import { useSession, type Role } from '@/lib/session';
import { api, errorText } from '@/utils/api';

interface Invite {
  id: string;
  role: Role;
  expires_at: string;
  used_at: string | null;
  created_at: string;
}

interface Team {
  id: string;
  name: string;
  repo_full_name: string;
  created_at: string;
}

const ROLE_HELP: Record<Role, string> = {
  engineer: 'Engineer: asks questions and approves changes.',
  viewer: 'Viewer: asks questions and reads answers. Cannot approve changes.',
  admin: 'Admin: everything, plus connectors, people and settings.',
};

function inviteState(invite: Invite, now: number): { label: string; tone: Tone; open: boolean } {
  if (invite.used_at) return { label: 'Used', tone: 'success', open: false };
  if (new Date(invite.expires_at).getTime() <= now) return { label: 'Expired', tone: 'neutral', open: false };
  return { label: `Open, ends ${relativeTime(invite.expires_at, now)}`, tone: 'info', open: true };
}

export default function TeamSettingsPage() {
  const { user } = useSession();
  if (user.role !== 'admin') return <MyTeam />;
  return <TeamSettings />;
}

/** B18: any member picks their own team; only admins create teams. */
function MyTeam() {
  const { user, reloadUser } = useSession();
  const [teams, setTeams] = useState<Team[] | null>(null);
  const [joinId, setJoinId] = useState('');
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState('');

  useEffect(() => {
    api<Team[]>('/auth/teams/')
      .then(setTeams)
      .catch((err) => setMessage(errorText(err)));
  }, []);

  const pick = async (teamId: string | null) => {
    setBusy(true);
    setMessage('');
    try {
      await api(`/auth/users/${user.id}/team/`, 'POST', { team_id: teamId });
      await reloadUser();
      setJoinId('');
      setMessage(teamId ? 'You moved to the new team.' : 'You left your team.');
    } catch (err) {
      setMessage(errorText(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <Panel title="Your team" icon={<UsersIcon />}>
      <div className="space-y-3">
        <p className="text-sm">
          Your team: <span className="font-medium">{user.team_name ?? 'none'}</span>. Only an admin can create teams or invite people.
        </p>
        {!teams ? (
          !message && <LoadingState label="Loading teams…" />
        ) : teams.length === 0 ? (
          <p className="text-sm text-muted-foreground">No teams yet. Ask an admin to create one.</p>
        ) : (
          <div className="flex flex-col gap-3 sm:flex-row sm:items-end">
            <Field label="Move me to" className="flex-1">
              <select className={inputClass} value={joinId} onChange={(e) => setJoinId(e.target.value)}>
                <option value="">Choose a team</option>
                {teams
                  .filter((team) => team.id !== user.team_id)
                  .map((team) => (
                    <option key={team.id} value={team.id}>
                      {team.name}
                    </option>
                  ))}
              </select>
            </Field>
            <button type="button" disabled={busy || !joinId} className={buttonClass()} onClick={() => pick(joinId)}>
              {busy && <Spinner />}
              Move
            </button>
            {user.team_id && (
              <button type="button" disabled={busy} className={buttonClass('ghost')} onClick={() => pick(null)}>
                Leave team
              </button>
            )}
          </div>
        )}
        {message && <p role="status" className="text-sm">{message}</p>}
      </div>
    </Panel>
  );
}

function TeamSettings() {
  const { user, reloadUser } = useSession();
  const [invites, setInvites] = useState<Invite[] | null>(null);
  const [teams, setTeams] = useState<Team[] | null>(null);
  const [inviteRole, setInviteRole] = useState<Role>('engineer');
  const [code, setCode] = useState<{ role: Role; code: string } | null>(null);
  const [teamName, setTeamName] = useState('');
  const [repo, setRepo] = useState('');
  const [joinId, setJoinId] = useState('');
  const [busy, setBusy] = useState('');
  const [error, setError] = useState('');
  const [info, setInfo] = useState('');
  const [now, setNow] = useState(0);

  const load = useCallback(async () => {
    try {
      const [inviteList, teamList] = await Promise.all([api<Invite[]>('/auth/invites/'), api<Team[]>('/auth/teams/')]);
      setInvites(inviteList);
      setTeams(teamList);
      setNow(Date.now());
      setError('');
    } catch (err) {
      setError(errorText(err));
    }
  }, []);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- state is set after the request
    void load();
  }, [load]);

  const act = async (name: string, work: () => Promise<string | void>) => {
    setBusy(name);
    setError('');
    setInfo('');
    try {
      setInfo((await work()) || '');
      await load();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy('');
    }
  };

  const createInvite = (event: React.FormEvent) => {
    event.preventDefault();
    setCode(null);
    return act('invite', async () => {
      const reply = await api<Invite & { code: string }>('/auth/invites/', 'POST', { role: inviteRole });
      setCode({ role: reply.role, code: reply.code });
    });
  };

  const cancelInvite = (invite: Invite) =>
    act(`cancel-${invite.id}`, async () => {
      await api(`/auth/invites/${invite.id}/`, 'DELETE');
      return 'Invite code cancelled. It no longer works.';
    });

  const createTeam = (event: React.FormEvent) => {
    event.preventDefault();
    return act('team', async () => {
      const team = await api<Team>('/auth/teams/', 'POST', { name: teamName.trim(), repo_full_name: repo.trim() });
      setTeamName('');
      setRepo('');
      return `Team "${team.name}" created.`;
    });
  };

  const setMyTeam = (teamId: string | null) =>
    act('join', async () => {
      await api(`/auth/users/${user.id}/team/`, 'POST', { team_id: teamId });
      await reloadUser();
      setJoinId('');
      return teamId ? 'You moved to the new team.' : 'You left your team.';
    });

  return (
    <>
      <Notice text={error} />
      <Notice text={info} kind="success" />

      <Panel title="Invite someone" icon={<PlusIcon />}>
        <p className="mb-4 text-sm text-muted-foreground">
          Make a code and send it to the person. They choose &ldquo;Join with an invite code&rdquo; when they create their account. A code works once, for 7 days.
        </p>
        <form onSubmit={createInvite} className="flex flex-col gap-3 sm:flex-row sm:items-end">
          <Field label="Role" hint={ROLE_HELP[inviteRole]} className="flex-1">
            <select className={inputClass} value={inviteRole} onChange={(e) => setInviteRole(e.target.value as Role)}>
              <option value="engineer">Engineer</option>
              <option value="viewer">Viewer</option>
              <option value="admin">Admin</option>
            </select>
          </Field>
          <button type="submit" disabled={busy !== ''} className={`${buttonClass('primary')} sm:mb-5`}>
            {busy === 'invite' ? <Spinner /> : <PlusIcon />}
            Create code
          </button>
        </form>
      </Panel>

      {code && (
        <Callout tone="success" icon={<UsersIcon />} title={`${ROLE_LABEL[code.role]} invite code is ready`}>
          <p className="mb-2">Copy it now. It is not shown again.</p>
          <SecretValue value={code.code} label="Invite code" />
        </Callout>
      )}

      <Panel title="Invite codes" bodyClassName="">
        {!invites ? (
          !error && <LoadingState label="Loading invites…" />
        ) : invites.length === 0 ? (
          <EmptyState icon={<UsersIcon />} title="No invite codes yet." />
        ) : (
          <ul className="divide-y">
            {invites.map((invite) => {
              const state = inviteState(invite, now);
              return (
                <li key={invite.id} className="flex flex-wrap items-center justify-between gap-3 px-4 py-3">
                  <div className="min-w-0">
                    <p className="flex flex-wrap items-center gap-2 font-medium">
                      {ROLE_LABEL[invite.role] ?? invite.role}
                      <Badge tone={state.tone}>{state.label}</Badge>
                    </p>
                    <p className="text-xs text-muted-foreground">
                      Made <time dateTime={invite.created_at} title={dateTime(invite.created_at)}>{relativeTime(invite.created_at, now)}</time>
                      {invite.used_at && ` · used ${relativeTime(invite.used_at, now)}`}
                    </p>
                  </div>
                  {!invite.used_at && (
                    <button
                      type="button"
                      className={buttonClass('ghost', 'sm')}
                      disabled={busy !== ''}
                      onClick={() => cancelInvite(invite)}
                      aria-label={`${state.open ? 'Cancel' : 'Delete'} ${ROLE_LABEL[invite.role] ?? invite.role} invite made ${relativeTime(invite.created_at, now)}`}
                    >
                      {busy === `cancel-${invite.id}` ? <Spinner /> : <XIcon />}
                      {state.open ? 'Cancel' : 'Delete'}
                    </button>
                  )}
                </li>
              );
            })}
          </ul>
        )}
      </Panel>

      <Panel title="Teams" icon={<UsersIcon />}>
        <p className="mb-4 text-sm text-muted-foreground">
          A team is tied to one GitHub repository. When a team member asks a question, RunWISE tells the AI which repository they work on.
        </p>
        {!teams ? (
          !error && <LoadingState label="Loading teams…" />
        ) : (
          <div className="space-y-6">
            {teams.length === 0 ? (
              <p className="text-sm text-muted-foreground">No teams yet.</p>
            ) : (
              <ul className="grid gap-3 sm:grid-cols-2">
                {teams.map((team) => (
                  <li key={team.id} className="rounded-md border bg-card p-3">
                    <p className="flex flex-wrap items-center gap-2 font-medium">
                      {team.name}
                      {team.id === user.team_id && <Badge tone="info">Your team</Badge>}
                    </p>
                    <p className="font-mono text-xs break-all text-muted-foreground">{team.repo_full_name}</p>
                  </li>
                ))}
              </ul>
            )}

            <form onSubmit={createTeam} className="grid gap-3 border-t pt-4 md:grid-cols-[1fr_1fr_auto] md:items-end">
              <Field label="Team name">
                <input className={inputClass} required maxLength={255} value={teamName} onChange={(e) => setTeamName(e.target.value)} placeholder="Payments" autoComplete="off" />
              </Field>
              <Field label="GitHub repository">
                <input
                  className={`${inputClass} font-mono`}
                  required
                  maxLength={255}
                  pattern="[A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+"
                  title="owner/repository, for example acme/payments-api"
                  value={repo}
                  onChange={(e) => setRepo(e.target.value)}
                  placeholder="acme/payments-api"
                  autoComplete="off"
                  spellCheck={false}
                />
              </Field>
              <button type="submit" disabled={busy !== ''} className={buttonClass('primary')}>
                {busy === 'team' ? <Spinner /> : <PlusIcon />}
                Create team
              </button>
            </form>

            {teams.length > 0 && (
              <div className="space-y-3 border-t pt-4">
                <p className="text-sm">
                  Your team: <span className="font-medium">{user.team_name ?? 'none'}</span>
                </p>
                <div className="flex flex-col gap-3 sm:flex-row sm:items-end">
                  <Field label="Move me to" className="flex-1">
                    <select className={inputClass} value={joinId} onChange={(e) => setJoinId(e.target.value)}>
                      <option value="">Choose a team</option>
                      {teams
                        .filter((team) => team.id !== user.team_id)
                        .map((team) => (
                          <option key={team.id} value={team.id}>
                            {team.name}
                          </option>
                        ))}
                    </select>
                  </Field>
                  <button type="button" disabled={busy !== '' || !joinId} className={buttonClass()} onClick={() => setMyTeam(joinId)}>
                    {busy === 'join' && <Spinner />}
                    Move
                  </button>
                  {user.team_id && (
                    <button type="button" disabled={busy !== ''} className={buttonClass('ghost')} onClick={() => setMyTeam(null)}>
                      Leave team
                    </button>
                  )}
                </div>
              </div>
            )}
          </div>
        )}
      </Panel>
    </>
  );
}
