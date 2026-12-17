'use client';

import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from 'react';
import { api, errorText } from '@/utils/api';

export type Role = 'admin' | 'engineer' | 'viewer';

export interface User {
  id: string;
  email: string;
  role: Role;
  org_id: string;
  org_name: string;
  team_id: string | null;
  team_name: string | null;
}

interface Session {
  user: User;
  reloadUser: () => Promise<void>;
  /** Changes waiting for approval; null for viewers, who cannot read them. */
  pending: number | null;
  /** The person's own questions waiting for them to allow a tool (3.6). */
  waiting: WaitingQuestion[];
  refreshPending: () => void;
}

export interface WaitingQuestion {
  query_id: string;
  question: string;
  tool: string;
  asked_at: string;
  ends_at: string;
}

const SessionContext = createContext<Session | null>(null);
const PENDING_REFRESH_MS = 30_000;

export const canDecide = (user: User) => user.role === 'admin' || user.role === 'engineer';

/**
 * Loads the signed-in person once for every page in the app shell. A missing session sends the
 * browser to /login (utils/api.ts), so children only render with a real user.
 */
export function SessionProvider({ children, loading, failed }: { children: ReactNode; loading: ReactNode; failed: (error: string, retry: () => void) => ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [error, setError] = useState('');
  const [pending, setPending] = useState<number | null>(null);
  const [waiting, setWaiting] = useState<WaitingQuestion[]>([]);

  const reloadUser = useCallback(async () => {
    try {
      setUser(await api<User>('/auth/me/'));
      setError('');
    } catch (err) {
      setError(errorText(err));
    }
  }, []);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- state is set after the request
    void reloadUser();
  }, [reloadUser]);

  const decides = user ? canDecide(user) : false;
  const signedIn = Boolean(user);
  const refreshPending = useCallback(() => {
    if (!signedIn) return;
    api<WaitingQuestion[]>('/query/waiting/')
      .then(setWaiting)
      .catch(() => setWaiting([])); // A hint only; the chat shows each request.
    if (!decides) return;
    api<unknown[]>('/actions/pending/')
      .then((list) => setPending(list.length))
      .catch(() => setPending(null)); // The badge is a hint; the Approvals page shows the error.
  }, [decides, signedIn]);

  useEffect(() => {
    if (!signedIn) return;
    refreshPending();
    const timer = setInterval(() => {
      if (document.visibilityState === 'visible') refreshPending();
    }, PENDING_REFRESH_MS);
    return () => clearInterval(timer);
  }, [signedIn, refreshPending]);

  if (!user) return error ? failed(error, () => void reloadUser()) : loading;
  return <SessionContext.Provider value={{ user, reloadUser, pending: decides ? pending : null, waiting, refreshPending }}>{children}</SessionContext.Provider>;
}

export function useSession(): Session {
  const value = useContext(SessionContext);
  if (!value) throw new Error('useSession must be used inside <SessionProvider>');
  return value;
}
