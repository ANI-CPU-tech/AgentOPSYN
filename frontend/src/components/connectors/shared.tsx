export interface Connector {
  key: string;
  name: string;
  category: string;
  description: string;
  url: string;
  needs_app: boolean;
  setup_url: string;
  note: string;
}

export interface Catalog {
  connectors: Connector[];
  redirect_uri: string;
}

export interface Server {
  id: string;
  catalog_key: string;
  name: string;
  url: string;
  auth_type: 'oauth' | 'none';
  is_enabled: boolean;
  tools_synced_at: string | null;
  my_status: 'connected' | 'needs_sign_in' | 'not_connected' | 'not_needed';
  tool_count: { total: number; allowed: number; to_review: number };
  has_app: boolean;
  needs_app: boolean;
  setup_url: string;
  alert_account: string | null;
}

export interface Tool {
  id: string;
  name: string;
  title: string;
  description: string;
  input_schema: Record<string, unknown>;
  annotations: Record<string, unknown>;
  fingerprint: string;
  status: 'new' | 'reviewed' | 'changed' | 'missing';
  allowed: boolean;
  risk_tier: number;
}

export const card = 'bg-[#1e2030] border border-gray-700/50 rounded-xl p-5';
export const input =
  'w-full bg-[#161722] text-white text-sm border border-gray-600 rounded-lg py-2 px-3 focus:outline-none focus:border-rose-500 focus:ring-1 focus:ring-rose-500 placeholder-gray-500';
export const primaryButton =
  'bg-[#e03a55] hover:bg-[#c22e45] text-white text-sm font-semibold px-4 py-2 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed';
export const plainButton =
  'bg-gray-800 hover:bg-gray-700 text-gray-200 text-sm font-medium px-4 py-2 rounded-lg border border-gray-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed';

export function Notice({ text, kind = 'error' }: { text: string; kind?: 'error' | 'info' }) {
  if (!text) return null;
  const colors =
    kind === 'error'
      ? 'bg-red-900/30 border-red-500/50 text-red-300'
      : 'bg-green-900/20 border-green-500/40 text-green-300';
  return (
    <p role={kind === 'error' ? 'alert' : 'status'} className={`border rounded-lg p-3 text-sm break-words ${colors}`}>
      {text}
    </p>
  );
}
