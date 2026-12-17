"use client";

import { useState, useEffect, useRef, useCallback, KeyboardEvent } from "react";
import { api, errorText } from "@/utils/api";
import { RUN_STATUS } from "@/lib/format";
import RunView, { isActive, needsPolling, Run, waitsForDecision } from "./RunView";
import { BookIcon, LogoMark, SendIcon, SparkIcon, StopIcon } from "./icons";
import { Badge, buttonClass, CopyButton, Notice, Spinner } from "./ui";

interface Item {
  id: string;
  query_text: string;
  response_text: string;
  conversation_id: string | null; // Older questions have none.
  created_at: string;
  run: Run | null; // Older questions have none.
}

/** Questions that share a conversation id are one chat. Older ones stand alone. */
const chatOf = (item: Item) => item.conversation_id ?? item.id;

/** History can arrive after a question was sent from this page: keep both, by id (1.10). */
function merge(older: Item[], newer: Item[]) {
  const byId = new Map(older.map((i) => [i.id, i]));
  for (const item of newer) byId.set(item.id, item);
  return [...byId.values()].sort((a, b) => a.created_at.localeCompare(b.created_at));
}

const POLL_MS = 1500;
const DECISION_POLL_MS = 5000;
const MAX_LENGTH = 4000;
// 5.6: only questions the person's connected tools (or saved runbooks) can answer.
const EXAMPLES: { text: string; needs: string | null }[] = [
  { text: "Show me runbooks for database issues", needs: null },
  { text: "What GitHub account am I logged in as?", needs: "github" },
  { text: "Which pull requests were merged in the last day?", needs: "github" },
  { text: "Which Jira issues are open and high priority?", needs: "atlassian" },
  { text: "Find the Notion page about on-call", needs: "notion" },
  { text: "Which Sentry errors are new today?", needs: "sentry" },
  { text: "Which Datadog monitors are alerting?", needs: "datadog" },
  { text: "Which PagerDuty incidents are open?", needs: "pagerduty" },
];

interface ReadyServer {
  catalog_key: string;
  is_enabled: boolean;
  my_status: string;
  tool_count: { allowed: number };
}

export default function AgentChat({ canDecide }: { canDecide: boolean }) {
  const asked = useRef(false);
  const [items, setItems] = useState<Item[]>([]);
  // The chat on screen. null: a new chat that has no question yet.
  const [chat, setChat] = useState<string | null>(null);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const [connected, setConnected] = useState<Set<string>>(new Set());
  useEffect(() => {
    api<ReadyServer[]>("/mcp/servers/")
      .then((list) =>
        setConnected(
          new Set(
            list
              .filter((s) => s.is_enabled && s.tool_count.allowed > 0 && (s.my_status === "connected" || s.my_status === "not_needed"))
              .map((s) => s.catalog_key),
          ),
        ),
      )
      .catch(() => setConnected(new Set())); // Examples are a hint only.
  }, []);
  const examples = EXAMPLES.filter((e) => e.needs === null || connected.has(e.needs)).slice(0, 4);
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
        // ?id= from the Overview page opens that question's chat; else the latest chat.
        const wanted = new URLSearchParams(window.location.search).get("id");
        const target = history.find((i) => i.id === wanted) ?? history[0];
        setItems((old) => merge(history, old));
        setChat((current) => current ?? (target ? chatOf(target) : null));
      } catch (err) {
        setError(errorText(err));
      }
    };
    void load();
  }, []);

  const shown = items.filter((i) => chat !== null && chatOf(i) === chat);
  const chats = [...new Map([...items].reverse().map((i) => [chatOf(i), i])).values()];


  // Follow unfinished questions, also after a page reload.
  // After Stop, keep checking until the worker has ended the run.
  const [stopping, setStopping] = useState<Set<string>>(new Set());
  const ending = (i: Item) => stopping.has(i.id) && !["cancelled", "done", "failed"].includes(i.run?.status ?? "done");
  const activeIds = items.filter((i) => needsPolling(i.run) || waitsForDecision(i.run) || ending(i)).map((i) => i.id).join(",");
  const busyNow = items.some((i) => needsPolling(i.run) || ending(i));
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
      if (!stopped) timer = setTimeout(poll, delay);
    };
    const delay = busyNow ? POLL_MS : DECISION_POLL_MS;
    timer = setTimeout(poll, delay);
    return () => {
      stopped = true;
      clearTimeout(timer);
    };
  }, [activeIds, busyNow, refresh]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [shown.length, activeIds]);

  const send = async (text: string = input) => {
    if (!text.trim() || sending) return;
    setSending(true);
    setError("");
    try {
      const body: Record<string, string> = { query: text, source: "dashboard" };
      if (chat) body.conversation = chat;
      const item = await api<Item>("/query/", "POST", body);
      setItems((old) => merge(old, [item]));
      setChat(chatOf(item));
      setInput("");
    } catch (err) {
      setError(errorText(err));
    } finally {
      setSending(false);
    }
  };

  // A question typed on the Overview page arrives as ?q=. Ask it once, then drop it from the
  // address so a reload does not ask again.
  useEffect(() => {
    if (asked.current) return;
    asked.current = true;
    const question = new URLSearchParams(window.location.search).get('q')?.trim();
    if (!question) return;
    window.history.replaceState(null, '', window.location.pathname);
    // eslint-disable-next-line react-hooks/set-state-in-effect -- state is set after the request
    void send(question.slice(0, MAX_LENGTH));
    // eslint-disable-next-line react-hooks/exhaustive-deps -- run once on arrival
  }, []);

  const stop = async (id: string) => {
    setStopping((old) => new Set(old).add(id));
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

  const answerText = (item: Item) => item.run?.answer || item.response_text;

  return (
    <div className="space-y-6">
      {items.length > 0 && (
        <div className="flex flex-wrap items-center gap-2">
          <button type="button" onClick={() => setChat(null)} disabled={chat === null} className={buttonClass("secondary", "sm")}>
            <SparkIcon /> New chat
          </button>
          <label htmlFor="chat-pick" className="sr-only">
            Earlier chats
          </label>
          <select
            id="chat-pick"
            value={chat ?? ""}
            onChange={(e) => setChat(e.target.value || null)}
            className="max-w-full min-w-0 flex-1 truncate rounded-md border bg-card px-2 py-1.5 text-sm sm:max-w-sm"
          >
            <option value="">New chat</option>
            {chats.map((i) => (
              <option key={chatOf(i)} value={chatOf(i)}>
                {i.query_text.slice(0, 80)}
              </option>
            ))}
          </select>
        </div>
      )}
      {shown.length === 0 ? (
        <div className="flex flex-col items-center rounded-lg border bg-card-glass px-4 py-12 text-center shadow-card">
          <LogoMark className="text-5xl" />
          <h2 className="mt-4 font-display text-xl font-bold">What do you want to know?</h2>
          <p className="mt-1 max-w-lg text-sm text-muted-foreground">
            RunWISE investigates with the tools you are signed in to, and names its sources. It never changes anything without a person&apos;s approval.
          </p>
          <ul className="mt-6 flex flex-wrap justify-center gap-2">
            {examples.map(({ text }) => (
              <li key={text}>
                <button type="button" onClick={() => send(text)} disabled={sending} className={`${buttonClass("secondary", "sm")} py-1.5`}>
                  <SparkIcon className="text-accent" /> {text}
                </button>
              </li>
            ))}
          </ul>
        </div>
      ) : (
        <ol className="space-y-6" aria-label="Conversation">
          {shown.map((item) => {
            const status = item.run ? RUN_STATUS[item.run.status] : null;
            const working = isActive(item.run);
            // 2.10: a run waiting for a change decision can be stopped too.
            const stoppable =
              working || (item.run?.status === "waiting_approval" && Boolean(item.run.actions?.some((a) => a.status === "pending")));
            return (
              <li key={item.id} className="space-y-3">
                <div className="flex justify-end">
                  <p className="max-w-[85%] rounded-lg rounded-br-sm bg-primary px-4 py-3 leading-relaxed break-words whitespace-pre-wrap text-primary-foreground shadow-card">
                    <span className="sr-only">You asked: </span>
                    {item.query_text}
                  </p>
                </div>
                <article className="max-w-[95%] min-w-0 rounded-lg rounded-bl-sm border bg-card-glass shadow-card" aria-busy={working}>
                  <header className="flex flex-wrap items-center gap-2 border-b px-4 py-2.5">
                    <LogoMark className="text-lg" />
                    <span className="font-display text-sm font-bold">RunWISE</span>
                    {status && (
                      <Badge tone={status.tone}>
                        {working && <Spinner />}
                        {status.label}
                      </Badge>
                    )}
                    <span className="ml-auto flex flex-wrap gap-2">
                      {stoppable && (
                        <button type="button" onClick={() => stop(item.id)} className={buttonClass("secondary", "sm")}>
                          <StopIcon /> Stop
                        </button>
                      )}
                      {(item.run?.status === "failed" || item.run?.status === "cancelled") && (
                        <button type="button" onClick={() => send(item.query_text)} disabled={sending} className={buttonClass("secondary", "sm")}>
                          Ask again
                        </button>
                      )}
                      {!working && answerText(item) && <CopyButton text={answerText(item)} label="Copy answer" />}
                      {!working && item.response_text && (
                        <button
                          type="button"
                          onClick={() => saveRunbook(item.id)}
                          disabled={["generating", "done"].includes(runbooks[item.id])}
                          title="Everyone in your company can read runbooks"
                          className={buttonClass("secondary", "sm")}
                        >
                          <BookIcon />
                          {{ generating: "Sending...", done: "Writing runbook", error: "Retry runbook" }[runbooks[item.id]] ?? "Save as runbook"}
                        </button>
                      )}
                    </span>
                  </header>
                  <div className="p-4">
                    {item.run ? (
                      <RunView run={item.run} canDecide={canDecide} onChange={() => refresh(item.id)} queryId={item.id} />
                    ) : (
                      <div className="leading-relaxed break-words whitespace-pre-wrap">{item.response_text || "No answer."}</div>
                    )}
                  </div>
                </article>
              </li>
            );
          })}
        </ol>
      )}
      <div ref={endRef} />

      <form
        onSubmit={(e) => {
          e.preventDefault();
          void send();
        }}
        className="sticky bottom-4 z-10 rounded-lg border bg-card shadow-card focus-within:border-primary"
      >
        <label htmlFor="ask-input" className="sr-only">
          Your question
        </label>
        <textarea
          id="ask-input"
          value={input}
          maxLength={MAX_LENGTH}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          rows={2}
          placeholder="Ask about an incident, a service, or a recent change..."
          className="block max-h-60 min-h-16 w-full resize-y rounded-t-lg bg-transparent px-4 pt-3 text-base outline-none placeholder:text-muted-foreground/80"
        />
        <div className="flex items-center gap-3 px-3 pb-3">
          <span className="hidden text-xs text-muted-foreground sm:inline">
            <kbd className="font-mono">Enter</kbd> to send · <kbd className="font-mono">Shift+Enter</kbd> for a new line
          </span>
          {input.length > MAX_LENGTH - 400 && (
            <span className="text-xs text-warning" aria-live="polite">
              {MAX_LENGTH - input.length} characters left
            </span>
          )}
          <button type="submit" disabled={sending || !input.trim()} className={`${buttonClass("primary")} ml-auto`}>
            {sending ? <Spinner /> : <SendIcon />}
            {sending ? "Sending..." : "Ask"}
          </button>
        </div>
      </form>
      <Notice text={error} />
    </div>
  );
}
