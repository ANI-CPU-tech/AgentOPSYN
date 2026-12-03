'use client';

import { useState } from 'react';
import { api, errorText } from '@/utils/api';

export default function InviteForm() {
  const [role, setRole] = useState('engineer');
  const [code, setCode] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const create = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setBusy(true);
    setError('');
    setCode('');
    try {
      setCode((await api<{ code: string }>('/auth/invites/', 'POST', { role })).code);
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <form onSubmit={create} className="bg-[#161722] p-3 rounded-lg border border-gray-800/50 mb-4">
      <label htmlFor="invite-role" className="block text-xs font-semibold text-gray-400 mb-2">
        Invite someone
      </label>
      <select
        id="invite-role"
        value={role}
        onChange={(e) => setRole(e.target.value)}
        className="w-full bg-[#1e2030] text-white text-xs border border-gray-700 rounded px-2 py-1.5 mb-2 focus:border-rose-500 focus:outline-none"
      >
        <option value="engineer">Engineer</option>
        <option value="viewer">Viewer</option>
        <option value="admin">Admin</option>
      </select>
      <button
        type="submit"
        disabled={busy}
        className="w-full bg-gray-800 hover:bg-gray-700 text-gray-300 text-[11px] font-bold py-1.5 rounded uppercase tracking-wider transition-colors disabled:opacity-50"
      >
        {busy ? 'Creating...' : 'Create code'}
      </button>
      <div aria-live="polite">
        {code && (
          <p className="text-xs text-gray-300 mt-2">
            Works once, for 7 days. Copy it now; it is not shown again.
            <code className="block mt-1 p-2 bg-[#1e2030] rounded break-all select-all">{code}</code>
          </p>
        )}
        {error && <p className="text-xs text-red-400 mt-2">{error}</p>}
      </div>
    </form>
  );
}
