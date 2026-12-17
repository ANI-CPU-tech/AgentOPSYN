const BASE_URL = (process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api').replace(/\/+$/, '');

// The access token stays in memory only. The refresh token is in a cookie that
// page scripts cannot read.
let accessToken: string | null = null;
let refreshing: Promise<boolean> | null = null;


export class ApiError extends Error {
  status: number;
  code: string;

  constructor(message: string, status: number, code = '') {
    super(message);
    this.status = status;
    this.code = code;
  }
}

function send(endpoint: string, options: RequestInit): Promise<Response> {
  const headers = new Headers(options.headers);
  headers.set('Content-Type', 'application/json');
  headers.set('X-Requested-With', 'XMLHttpRequest');
  if (accessToken) headers.set('Authorization', `Bearer ${accessToken}`);
  return fetch(`${BASE_URL}${endpoint}`, { ...options, headers, credentials: 'include' });
}

async function requestNewToken(): Promise<boolean> {
  const response = await send('/auth/token/refresh/', { method: 'POST' });
  if (response.status === 401) {
    accessToken = null;
    return false;
  }
  if (!response.ok) throw new ApiError('Could not restore your session. Try again.', response.status);
  accessToken = (await response.json()).access;
  return true;
}

async function takeTurn(): Promise<boolean> {
  return navigator.locks ? navigator.locks.request('opsyn-refresh', requestNewToken) : requestNewToken();
}

function refresh(): Promise<boolean> {
  // Each refresh token works once, so tabs must take turns.
  refreshing ??= takeTurn().finally(() => {
    refreshing = null;
  });
  return refreshing;
}

export async function fetchWithAuth(endpoint: string, options: RequestInit = {}): Promise<Response> {
  if (!accessToken && !(await refresh())) return goToLogin();
  let response = await send(endpoint, options);
  if (response.status === 401) {
    if (!(await refresh())) return goToLogin();
    response = await send(endpoint, options);
  }
  return response;
}

function goToLogin(): never {
  // A full reload also clears everything the old session left in memory.
  // eslint-disable-next-line @next/next/no-location-assign-relative-destination
  window.location.assign('/login');
  throw new ApiError('Please log in again.', 401);
}

function firstMessage(data: unknown): string {
  if (typeof data === 'string') return data;
  if (Array.isArray(data)) return data.map(firstMessage).filter(Boolean).join(' ');
  if (data && typeof data === 'object') {
    if ('detail' in data) return firstMessage(data.detail);
    return Object.values(data).map(firstMessage).filter(Boolean).join(' ');
  }
  return '';
}

async function readReply<T>(response: Response): Promise<T> {
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    throw new ApiError(
      firstMessage(data) || 'Something went wrong. Try again.',
      response.status,
      data?.code ?? '',
    );
  }
  return data as T;
}

export async function api<T = unknown>(endpoint: string, method = 'GET', body?: unknown): Promise<T> {
  const response = await fetchWithAuth(endpoint, {
    method,
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  return readReply<T>(response);
}

/** For login and registration, which happen before there is a session. */
export async function startSession(endpoint: string, body: unknown): Promise<void> {
  accessToken = null;
  const response = await send(endpoint, { method: 'POST', body: JSON.stringify(body) });
  accessToken = (await readReply<{ access: string }>(response)).access;
}

/** For requests that need no session, such as a password reset link. */
export async function publicPost(endpoint: string, body: unknown): Promise<void> {
  const response = await send(endpoint, { method: 'POST', body: JSON.stringify(body) });
  if (!response.ok) await readReply(response);
}

/** 4.1: other devices sign out; this tab keeps a fresh session. */
export async function changePassword(body: { current_password: string; new_password: string }): Promise<void> {
  accessToken = (await api<{ access: string }>('/auth/password/', 'POST', body)).access;
}

export async function logout(): Promise<void> {
  const response = await send('/auth/logout/', { method: 'POST' });
  if (!response.ok) throw new ApiError('Could not sign out. Try again.', response.status);
  accessToken = null;
}

export function errorText(error: unknown): string {
  return error instanceof ApiError ? error.message : 'Could not reach RunWISE. Check that it is running.';
}
