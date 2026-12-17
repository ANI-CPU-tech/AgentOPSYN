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
  tool_count: { total: number; allowed: number; to_review: number; needs_admin: number };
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
  differs_at?: string | null;
  differs_for?: string;
}
