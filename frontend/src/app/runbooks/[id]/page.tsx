"use client";

import { useCallback, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { api, errorText } from "@/utils/api";

interface Runbook {
  id: string;
  title: string;
  content: string;
  version: number;
  status: "draft" | "published" | "archived";
  success_count: number;
  failure_count: number;
  success_score: number;
  created_by_email?: string | null;
  reviewed_by_email?: string | null;
  reviewed_at?: string | null;
  updated_at: string;
}

interface Version {
  id: string;
  version: number;
  title: string;
  content: string;
  changed_by_email?: string | null;
  change_note: string;
  created_at: string;
}

interface Me {
  role: "admin" | "engineer" | "viewer";
}

export default function RunbookPage() {
  const params = useParams<{ id: string }>();
  const [runbook, setRunbook] = useState<Runbook | null>(null);
  const [versions, setVersions] = useState<Version[]>([]);
  const [role, setRole] = useState<Me["role"]>("viewer");
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    try {
      const [book, history, me] = await Promise.all([
        api<Runbook>(`/runbooks/${params.id}/`),
        api<Version[]>(`/runbooks/${params.id}/versions/`),
        api<Me>("/auth/me/"),
      ]);
      setRunbook(book);
      setDraft(book.content);
      setVersions(history);
      setRole(me.role);
    } catch (err) {
      setError(errorText(err));
    }
  }, [params.id]);

  useEffect(() => {
    const timer = setTimeout(load, 0);
    return () => clearTimeout(timer);
  }, [load]);

  const save = async () => {
    setBusy(true);
    setError("");
    try {
      const updated = await api<Runbook>(`/runbooks/${params.id}/`, "PUT", {
        content: draft,
        note: "Edited on the website",
      });
      setRunbook(updated);
      setEditing(false);
      await load();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  };

  const publish = async () => {
    setBusy(true);
    setError("");
    try {
      const updated = await api<Runbook>(`/runbooks/${params.id}/publish/`, "POST", {});
      setRunbook(updated);
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  };

  if (!runbook) {
    return (
      <div className="min-h-screen bg-[#161722] text-gray-200 p-8">
        {error ? <p role="alert" className="text-red-400">{error}</p> : <p>Loading runbook...</p>}
      </div>
    );
  }

  const canEdit = role === "admin" || role === "engineer";

  return (
    <div className="min-h-screen bg-[#161722] text-gray-200 p-6 md:p-8 font-sans">
      <div className="max-w-4xl mx-auto">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-8">
          <Link href="/runbooks" className="text-sm text-gray-400 hover:text-white">
            &larr; All runbooks
          </Link>
          <div className="flex flex-wrap gap-2">
            {canEdit && !editing && (
              <button onClick={() => setEditing(true)} className="px-4 py-2 bg-[#1e2030] border border-gray-700 rounded-lg text-sm font-semibold hover:bg-gray-800">
                Edit
              </button>
            )}
            {role === "admin" && runbook.status === "draft" && (
              <button onClick={publish} disabled={busy} className="px-4 py-2 bg-rose-600 hover:bg-rose-500 rounded-lg text-sm font-semibold disabled:opacity-50">
                {busy ? "Publishing..." : "Publish"}
              </button>
            )}
          </div>
        </div>

        <div className="bg-[#1e2030] border border-gray-700/50 rounded-xl p-6 md:p-8">
          <div className="flex flex-wrap items-center gap-3 mb-4">
            <span className={`text-[10px] uppercase tracking-widest px-2 py-1 rounded border font-bold ${
              runbook.status === "published"
                ? "bg-green-500/10 text-green-400 border-green-500/20"
                : "bg-amber-500/10 text-amber-400 border-amber-500/20"
            }`}>
              {runbook.status}
            </span>
            <span className="text-[10px] uppercase tracking-widest text-gray-500 font-mono">v{runbook.version}</span>
            <span className="text-[10px] uppercase tracking-widest text-gray-500 font-mono">
              Success {Math.round(runbook.success_score * 100)}% ({runbook.success_count}/{runbook.success_count + runbook.failure_count})
            </span>
          </div>

          <h1 className="text-3xl font-bold text-white break-words">{runbook.title}</h1>
          <p className="text-xs text-gray-500 mt-2">
            Updated {new Date(runbook.updated_at).toLocaleString()}
            {runbook.reviewed_by_email ? ` · reviewed by ${runbook.reviewed_by_email}` : ""}
          </p>

          {editing ? (
            <div className="mt-6">
              <label htmlFor="runbook-content" className="text-xs font-bold text-gray-400 uppercase tracking-widest">
                Runbook text
              </label>
              <textarea
                id="runbook-content"
                value={draft}
                onChange={(event) => setDraft(event.target.value)}
                rows={20}
                className="mt-2 w-full bg-[#161722] border border-gray-700 rounded-lg p-3 font-mono text-sm text-gray-200"
              />
              <div className="mt-3 flex gap-2">
                <button onClick={save} disabled={busy} className="px-4 py-2 bg-rose-600 hover:bg-rose-500 rounded-lg text-sm font-semibold disabled:opacity-50">
                  {busy ? "Saving..." : "Save new version"}
                </button>
                <button onClick={() => { setEditing(false); setDraft(runbook.content); }} disabled={busy} className="px-4 py-2 bg-[#161722] border border-gray-700 rounded-lg text-sm font-semibold">
                  Cancel
                </button>
              </div>
              <p className="mt-2 text-xs text-gray-500">Saving keeps the old text as a permanent version.</p>
            </div>
          ) : (
            <pre className="mt-6 whitespace-pre-wrap break-words leading-relaxed text-sm text-gray-300 font-sans">{runbook.content}</pre>
          )}

          {error && <p role="alert" className="mt-4 text-sm text-red-400">{error}</p>}
        </div>

        <div className="mt-6 bg-[#1e2030] border border-gray-700/50 rounded-xl p-6">
          <h2 className="text-sm font-bold text-white uppercase tracking-widest">Version history</h2>
          {versions.length === 0 ? (
            <p className="mt-3 text-sm text-gray-500 italic">No older versions yet.</p>
          ) : (
            <ul className="mt-3 divide-y divide-gray-800">
              {versions.map((version) => (
                <li key={version.id} className="py-3">
                  <details>
                    <summary className="cursor-pointer text-sm text-gray-300">
                      v{version.version} · {new Date(version.created_at).toLocaleString()}
                      {version.changed_by_email ? ` · ${version.changed_by_email}` : ""}
                      {version.change_note ? ` · ${version.change_note}` : ""}
                    </summary>
                    <pre className="mt-2 whitespace-pre-wrap break-words text-xs text-gray-400 font-sans">{version.content}</pre>
                  </details>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  );
}
