"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { api, errorText } from "@/utils/api";

interface Endpoint {
  id: string;
  source: "github" | "jira" | "slack" | "datadog";
  is_active: boolean;
  created_at: string;
}

interface SlackLink {
  id: string;
  slack_user_id: string;
  email: string;
}

interface Me {
  role: "admin" | "engineer" | "viewer";
}

const API_BASE = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api").replace(/\/+$/, "");

export default function WebhooksPage() {
  const [role, setRole] = useState<Me["role"] | null>(null);
  const [endpoints, setEndpoints] = useState<Endpoint[]>([]);
  const [links, setLinks] = useState<SlackLink[]>([]);
  const [source, setSource] = useState<Endpoint["source"]>("github");
  const [secret, setSecret] = useState("");
  const [created, setCreated] = useState<{ id: string; secret?: string; source: string } | null>(null);
  const [slackUser, setSlackUser] = useState("");
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    try {
      const me = await api<Me>("/auth/me/");
      setRole(me.role);
      if (me.role !== "admin") return;
      const [endpointList, slackLinks] = await Promise.all([
        api<Endpoint[]>("/webhook-endpoints/"),
        api<SlackLink[]>("/slack-users/"),
      ]);
      setEndpoints(endpointList);
      setLinks(slackLinks);
    } catch (err) {
      setError(errorText(err));
    }
  }, []);

  useEffect(() => {
    const timer = setTimeout(load, 0);
    return () => clearTimeout(timer);
  }, [load]);

  const createEndpoint = async (event: React.FormEvent) => {
    event.preventDefault();
    setBusy(true);
    setError("");
    setCreated(null);
    try {
      const reply = await api<{ id: string; secret?: string }>("/webhook-endpoints/", "POST", {
        source,
        ...(source === "slack" ? { secret } : {}),
      });
      setCreated({ id: reply.id, secret: reply.secret, source });
      setSecret("");
      await load();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  };

  const removeEndpoint = async (id: string) => {
    if (!window.confirm("Remove this alert address? Providers sending to it will get 404.")) return;
    setBusy(true);
    try {
      await api(`/webhook-endpoints/${id}/`, "DELETE");
      await load();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  };

  const linkSlack = async (event: React.FormEvent) => {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      await api("/slack-users/", "POST", { slack_user_id: slackUser, email });
      setSlackUser("");
      setEmail("");
      await load();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  };

  const removeLink = async (id: string) => {
    setBusy(true);
    try {
      await api(`/slack-users/${id}/`, "DELETE");
      await load();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  };

  if (role === null) {
    return <div className="min-h-screen bg-[#161722] text-gray-300 p-8">Loading...</div>;
  }
  if (role !== "admin") {
    return (
      <div className="min-h-screen bg-[#161722] text-gray-300 p-8">
        <p>Only an admin can manage alert addresses.</p>
        <Link href="/dashboard" className="text-rose-400 underline">Back to the dashboard</Link>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#161722] text-gray-200 p-6 md:p-8 font-sans">
      <div className="max-w-4xl mx-auto space-y-8">
        <div>
          <Link href="/dashboard" className="text-sm text-gray-400 hover:text-white">&larr; Dashboard</Link>
          <h1 className="text-3xl font-bold text-white mt-2">Alert addresses and Slack</h1>
          <p className="text-sm text-gray-400 mt-2 max-w-2xl">
            These addresses use a signature, not an old API key. GitHub, Jira, and
            Datadog alerts can start an AI investigation. Slack questions use the
            linked person&apos;s own role and permissions.
          </p>
        </div>

        {error && <p role="alert" className="text-sm text-red-400 bg-red-950/30 border border-red-900 rounded-lg p-3">{error}</p>}

        <section className="bg-[#1e2030] border border-gray-700/50 rounded-xl p-6">
          <h2 className="text-sm font-bold uppercase tracking-widest text-white">Alert addresses</h2>
          <form onSubmit={createEndpoint} className="mt-4 flex flex-col sm:flex-row gap-2">
            <select value={source} onChange={(e) => setSource(e.target.value as Endpoint["source"])} className="bg-[#161722] border border-gray-700 rounded-lg px-3 py-2 text-sm">
              <option value="github">GitHub</option>
              <option value="jira">Jira</option>
              <option value="slack">Slack</option>
              <option value="datadog">Datadog</option>
            </select>
            {source === "slack" && (
              <input value={secret} onChange={(e) => setSecret(e.target.value)} required placeholder="Slack signing secret" className="flex-1 bg-[#161722] border border-gray-700 rounded-lg px-3 py-2 text-sm" />
            )}
            <button type="submit" disabled={busy} className="px-4 py-2 bg-rose-600 hover:bg-rose-500 rounded-lg text-sm font-semibold disabled:opacity-50">
              {busy ? "Saving..." : "Add address"}
            </button>
          </form>

          {created && (
            <div className="mt-4 text-sm bg-green-950/30 border border-green-900 rounded-lg p-3 break-all">
              <p className="text-green-300 font-semibold">Send events to:</p>
              <code>{API_BASE}/webhooks/in/{created.id}/</code>
              {created.secret && (
                <p className="mt-2 text-amber-300">GitHub/Jira signing secret (shown once): <code>{created.secret}</code></p>
              )}
            </div>
          )}

          <ul className="mt-4 divide-y divide-gray-800">
            {endpoints.map((endpoint) => (
              <li key={endpoint.id} className="py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div className="min-w-0">
                  <p className="text-sm font-semibold">{endpoint.source}</p>
                  <code className="text-xs text-gray-500 break-all">{API_BASE}/webhooks/in/{endpoint.id}/</code>
                </div>
                <button onClick={() => removeEndpoint(endpoint.id)} disabled={busy} className="text-xs text-red-400 hover:text-red-300 self-start sm:self-auto">
                  Remove
                </button>
              </li>
            ))}
            {endpoints.length === 0 && <li className="py-3 text-sm text-gray-500 italic">No addresses yet.</li>}
          </ul>
        </section>

        <section className="bg-[#1e2030] border border-gray-700/50 rounded-xl p-6">
          <h2 className="text-sm font-bold uppercase tracking-widest text-white">Slack accounts</h2>
          <p className="text-sm text-gray-400 mt-2">
            Map a Slack member ID to a person here. The person keeps their own
            role; a viewer cannot approve changes just because they asked in Slack.
          </p>
          <form onSubmit={linkSlack} className="mt-4 flex flex-col sm:flex-row gap-2">
            <input value={slackUser} onChange={(e) => setSlackUser(e.target.value)} required placeholder="Slack member ID (U...)" className="flex-1 bg-[#161722] border border-gray-700 rounded-lg px-3 py-2 text-sm" />
            <input value={email} onChange={(e) => setEmail(e.target.value)} required type="email" placeholder="Person's email" className="flex-1 bg-[#161722] border border-gray-700 rounded-lg px-3 py-2 text-sm" />
            <button type="submit" disabled={busy} className="px-4 py-2 bg-[#161722] border border-gray-700 rounded-lg text-sm font-semibold disabled:opacity-50">
              Link
            </button>
          </form>
          <ul className="mt-4 divide-y divide-gray-800">
            {links.map((link) => (
              <li key={link.id} className="py-3 flex items-center justify-between gap-2">
                <span className="text-sm"><code>{link.slack_user_id}</code> &rarr; {link.email}</span>
                <button onClick={() => removeLink(link.id)} disabled={busy} className="text-xs text-red-400 hover:text-red-300">Remove</button>
              </li>
            ))}
            {links.length === 0 && <li className="py-3 text-sm text-gray-500 italic">No Slack accounts linked.</li>}
          </ul>
        </section>
      </div>
    </div>
  );
}
