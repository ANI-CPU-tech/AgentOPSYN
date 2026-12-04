"use client";

import { useState, useEffect, useRef, useCallback, KeyboardEvent } from "react";
import { api, errorText } from "@/utils/api";
import RunView, { isActive, needsPolling, Run } from "./RunView";

interface Item {
  id: string;
  query_text: string;
  response_text: string;
  run: Run | null; // Older questions have none.
}

const POLL_MS = 1500;
const EXAMPLES = [
  "What caused the last critical incident?",
  "Show me runbooks for database issues",
  "Summarize today's GitHub activity",
];

export default function AgentChat({ canDecide }: { canDecide: boolean }) {
  const [items, setItems] = useState<Item[]>([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const [runbooks, setRunbooks] = useState<Record<string, "generating" | "done" | "error">>({});
  const endRef = useRef<HTMLDivElement>(null);

  const refresh = useCallback(async (id: string) => {
    const fresh = await api<Item>(`/query/${id}/`);
    setItems((old) => old.map((i) => (i.id === id ? fresh : i)));
  }, []);

  useEffect(() => {
    const load = async () => {
      try {
        const history = await api<Item[]>("/query/history/");
        setItems(history.reverse()); // The server sends the newest first.
      } catch (err) {
        setError(errorText(err));
      }
    };
    void load();
  }, []);

  // Follow unfinished questions, also after a page reload.
  const activeIds = items.filter((i) => needsPolling(i.run)).map((i) => i.id).join(",");
  useEffect(() => {
    if (!activeIds) return;
    let stopped = false;
    let timer: ReturnType<typeof setTimeout>;
    const poll = async () => {
      try {
        await Promise.all(activeIds.split(",").map(refresh));
        if (!stopped) setError("");
      } catch (err) {
        if (!stopped) setError(errorText(err));
      }
      if (!stopped) timer = setTimeout(poll, POLL_MS);
    };
    timer = setTimeout(poll, POLL_MS);
    return () => {
      stopped = true;
      clearTimeout(timer);
    };
  }, [activeIds, refresh]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [items.length, activeIds]);

  const send = async (text: string = input) => {
    if (!text.trim() || sending) return;
    setSending(true);
    setError("");
    try {
      const item = await api<Item>("/query/", "POST", { query: text, source: "dashboard" });
      setItems((old) => [...old, item]);
      setInput("");
    } catch (err) {
      setError(errorText(err));
    } finally {
      setSending(false);
    }
  };

  const stop = async (id: string) => {
    try {
      await api(`/query/${id}/cancel/`, "POST");
      await refresh(id);
    } catch (err) {
      setError(errorText(err));
    }
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      void send();
    }
  };

  const saveRunbook = async (id: string) => {
    setRunbooks((old) => ({ ...old, [id]: "generating" }));
    try {
      await api(`/query/${id}/generate-runbook/`, "POST", {});
      setRunbooks((old) => ({ ...old, [id]: "done" }));
    } catch (err) {
      setError(errorText(err));
      setRunbooks((old) => ({ ...old, [id]: "error" }));
    }
  };

  return (
    <div className="flex flex-col h-full max-w-4xl mx-auto w-full font-sans pb-10 px-4">
      <div className="text-center pt-10 pb-8">
        <h1 className="text-4xl md:text-5xl font-bold text-[#1e2030] tracking-tight mb-3">OPSYN Command Terminal</h1>
        <p className="text-gray-500 text-lg">Ask about your systems. Answers use the tools you are signed in to.</p>
      </div>

      {items.length > 0 && (
        <div className="flex-1 overflow-y-auto mb-8 space-y-6 px-2">
          {items.map((item) => (
            <div key={item.id} className="space-y-6">
              <div className="flex justify-end">
                <div className="max-w-[85%] rounded-xl p-5 shadow-sm border bg-[#1e2030] text-white border-[#1e2030] rounded-br-sm">
                  <div className="text-xs opacity-60 mb-2 font-mono uppercase tracking-widest font-semibold">{"// You"}</div>
                  <div className="whitespace-pre-wrap leading-relaxed break-words">{item.query_text}</div>
                </div>
              </div>

              <div className="flex justify-start">
                <div className="max-w-[85%] min-w-0 rounded-xl p-5 shadow-sm border bg-white text-[#1e2030] border-gray-200 rounded-bl-sm">
                  <div className="text-xs mb-2 font-mono uppercase tracking-widest flex items-center justify-between gap-4">
                    <span className="font-semibold text-gray-500">{"// OPSYN Core"}</span>
                    {isActive(item.run) && (
                      <button onClick={() => stop(item.id)} className="px-2 py-1 rounded border border-gray-200 text-gray-600 hover:text-red-700 hover:border-red-300">
                        Stop
                      </button>
                    )}
                    {!isActive(item.run) && item.response_text && (
                      <button
                        onClick={() => saveRunbook(item.id)}
                        disabled={["generating", "done"].includes(runbooks[item.id])}
                        title="Everyone in your company can read runbooks"
                        className="px-2 py-1 rounded text-[10px] font-semibold border border-gray-200 text-gray-600 hover:bg-[#e03a55] hover:text-white disabled:opacity-60"
                      >
                        {{ generating: "Sending...", done: "Writing runbook", error: "Retry runbook" }[runbooks[item.id]] ?? "Save runbook"}
                      </button>
                    )}
                  </div>
                  {item.run ? (
                    <RunView run={item.run} canDecide={canDecide} onChange={() => refresh(item.id)} />
                  ) : (
                    <div className="whitespace-pre-wrap leading-relaxed break-words">{item.response_text || "No answer."}</div>
                  )}
                </div>
              </div>
            </div>
          ))}
          <div ref={endRef} />
        </div>
      )}

      <div className="w-full">
        {error && <p role="alert" className="mb-3 text-sm text-red-700 bg-red-50 border border-red-200 rounded-lg p-3">{error}</p>}
        <div className="bg-[#1e2030] rounded-xl overflow-hidden shadow-2xl border border-gray-800">
          <div className="px-5 py-3 border-b border-gray-700">
            <span className="text-[11px] font-mono text-gray-300 tracking-widest uppercase">{"// Natural Language Query"}</span>
          </div>
          <div className="bg-white">
            <textarea
              aria-label="Your question"
              value={input}
              maxLength={4000}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="What caused the last critical incident?"
              className="w-full h-28 p-5 text-[#1e2030] text-lg placeholder-gray-400 focus:outline-none resize-none"
            />
            <div className="flex justify-between items-center px-5 py-3 border-t border-gray-100">
              <span className="text-xs text-gray-500 font-mono hidden sm:inline-block">Press Enter to submit &middot; Shift+Enter for new line</span>
              <button
                onClick={() => send()}
                disabled={sending || !input.trim()}
                className="bg-[#e03a55] hover:bg-[#c22e45] text-white px-6 py-2 rounded shadow-sm text-sm font-bold tracking-wide transition-colors disabled:opacity-50 disabled:cursor-not-allowed ml-auto"
              >
                {sending ? "SENDING..." : "SUBMIT →"}
              </button>
            </div>
          </div>
        </div>

        {items.length === 0 && (
          <div className="mt-6 flex flex-col items-start gap-3 pl-2">
            {EXAMPLES.map((text) => (
              <button
                key={text}
                onClick={() => send(text)}
                className="bg-white border border-gray-200 text-gray-600 hover:text-[#1e2030] hover:border-[#1e2030] px-4 py-2.5 rounded-md text-sm font-mono transition-colors shadow-sm text-left"
              >
                {text}
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
