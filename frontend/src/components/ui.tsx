'use client';

import Link from 'next/link';
import { cloneElement, isValidElement, useEffect, useId, useLayoutEffect, useRef, useState, type KeyboardEvent, type ReactNode } from 'react';
import type { Tone } from '@/lib/format';
import { buttonClass, labelClass } from '@/lib/styles';
import { AlertIcon, ArrowRightIcon, CheckIcon, CopyIcon, InfoIcon, RefreshIcon } from './icons';

export { buttonClass, inputClass, labelClass, type ButtonVariant } from '@/lib/styles';

/** Shared building blocks. Colors come only from the theme tokens in app/globals.css. */

export const TONE_TEXT: Record<Tone, string> = {
  neutral: 'text-muted-foreground',
  success: 'text-success',
  warning: 'text-warning',
  destructive: 'text-destructive',
  info: 'text-info',
};

const TONE_BOX: Record<Tone, string> = {
  neutral: 'border-border bg-muted text-muted-foreground',
  success: 'border-success/30 bg-success/10 text-success',
  warning: 'border-warning/30 bg-warning/10 text-warning',
  destructive: 'border-destructive/30 bg-destructive/10 text-destructive',
  info: 'border-info/30 bg-info/10 text-info',
};

const TONE_DOT: Record<Tone, string> = {
  neutral: 'bg-muted-foreground',
  success: 'bg-success',
  warning: 'bg-warning',
  destructive: 'bg-destructive',
  info: 'bg-info',
};

export function Badge({ tone = 'neutral', children, className = '' }: { tone?: Tone; children: ReactNode; className?: string }) {
  return (
    <span className={`inline-flex shrink-0 items-center gap-1 whitespace-nowrap rounded-md border px-1.5 py-0.5 text-xs font-medium ${TONE_BOX[tone]} ${className}`}>
      {children}
    </span>
  );
}

/** A colored dot; `live` adds a slow ping for work in progress. */
export function StatusDot({ tone, live = false }: { tone: Tone; live?: boolean }) {
  return (
    <span aria-hidden="true" className="relative inline-flex h-2 w-2 shrink-0">
      {live && <span className={`absolute inset-0 rounded-full opacity-60 motion-safe:animate-ping ${TONE_DOT[tone]}`} />}
      <span className={`relative inline-block h-2 w-2 rounded-full ${TONE_DOT[tone]}`} />
    </span>
  );
}

/**
 * A labelled form field. The label wraps the control, so it needs no id. The hint sits outside
 * the label, so it is not read as part of the name; a single input, select or textarea child is
 * linked to it with aria-describedby.
 */
export function Field({ label, hint, children, className = '' }: { label: ReactNode; hint?: ReactNode; children: ReactNode; className?: string }) {
  const hintId = useId();
  const control =
    hint && isValidElement<{ 'aria-describedby'?: string }>(children) && typeof children.type === 'string'
      ? cloneElement(children, { 'aria-describedby': hintId })
      : children;
  return (
    <div className={`space-y-1.5 ${className}`}>
      <label className="block space-y-1.5">
        <span className={labelClass}>{label}</span>
        {control}
      </label>
      {hint && (
        <p id={hintId} className="text-xs text-muted-foreground">
          {hint}
        </p>
      )}
    </div>
  );
}

export function PageHeader({ title, description, actions }: { title: string; description?: ReactNode; actions?: ReactNode }) {
  return (
    <header className="flex flex-wrap items-end justify-between gap-3">
      <div className="min-w-0">
        <h1 className="font-display text-2xl font-bold tracking-tight sm:text-3xl">{title}</h1>
        {description && <p className="mt-1 max-w-3xl text-sm text-muted-foreground">{description}</p>}
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2">{actions}</div>}
    </header>
  );
}

/** A titled surface. Pages use one level of these; never nest them. */
export function Panel({
  title,
  icon,
  action,
  children,
  className = '',
  bodyClassName = 'p-4',
  as: Tag = 'section',
}: {
  title?: ReactNode;
  icon?: ReactNode;
  action?: ReactNode;
  children: ReactNode;
  className?: string;
  bodyClassName?: string;
  as?: 'section' | 'li' | 'div';
}) {
  return (
    <Tag className={`min-w-0 rounded-lg border bg-card-glass text-card-foreground shadow-card ${className}`}>
      {title && (
        <header className="flex flex-wrap items-center justify-between gap-3 border-b px-4 py-3">
          <h2 className="flex min-w-0 items-center gap-2 font-display text-sm font-bold">
            {icon && <span className="text-accent">{icon}</span>}
            {title}
          </h2>
          {action}
        </header>
      )}
      <div className={bodyClassName}>{children}</div>
    </Tag>
  );
}

/** "View all →" style link for panel headers. */
export function PanelLink({ href, children }: { href: string; children: ReactNode }) {
  return (
    <Link href={href} className="group inline-flex shrink-0 items-center gap-1 rounded-sm text-xs font-medium text-primary hover:underline">
      {children}
      <span className="transition-transform duration-200 motion-safe:group-hover:translate-x-0.5">
        <ArrowRightIcon />
      </span>
    </Link>
  );
}

const NOTICE_TONE = { error: 'destructive', info: 'info', success: 'success', warning: 'warning' } as const;

/** A one-line message. Errors are announced at once; the rest politely. Renders nothing when empty. */
export function Notice({ text, kind = 'error' }: { text: string; kind?: keyof typeof NOTICE_TONE }) {
  if (!text) return null;
  const tone = NOTICE_TONE[kind];
  return (
    <p role={kind === 'error' ? 'alert' : 'status'} className={`flex items-start gap-2 rounded-md border p-3 text-sm break-words ${TONE_BOX[tone]}`}>
      <span className="mt-0.5">{kind === 'error' || kind === 'warning' ? <AlertIcon /> : kind === 'success' ? <CheckIcon /> : <InfoIcon />}</span>
      <span className="min-w-0 flex-1 text-foreground">{text}</span>
    </p>
  );
}

/** A banner that asks for attention, with an optional action on the right. */
export function Callout({ tone, icon, title, children, action }: { tone: Tone; icon?: ReactNode; title: ReactNode; children?: ReactNode; action?: ReactNode }) {
  return (
    <div className={`flex flex-wrap items-center gap-3 rounded-lg border p-4 ${TONE_BOX[tone]}`}>
      {icon && <span className="text-2xl">{icon}</span>}
      <div className="min-w-0 flex-1 basis-56">
        <p className="font-semibold">{title}</p>
        {children && <div className="mt-0.5 text-sm text-foreground">{children}</div>}
      </div>
      {action}
    </div>
  );
}

export function Spinner({ className = '' }: { className?: string }) {
  return <RefreshIcon aria-hidden="true" className={`motion-safe:animate-spin ${className}`} />;
}

export function LoadingState({ label }: { label: string }) {
  return (
    <p role="status" className="flex items-center justify-center gap-2 py-8 text-sm text-muted-foreground">
      <Spinner className="text-primary" />
      {label}
    </p>
  );
}

/** Placeholder blocks while a list loads. */
export function Skeleton({ className = '' }: { className?: string }) {
  return <div aria-hidden="true" className={`rounded-lg border bg-card-glass motion-safe:animate-pulse ${className}`} />;
}

export function EmptyState({ icon, title, children, action }: { icon?: ReactNode; title: string; children?: ReactNode; action?: ReactNode }) {
  return (
    <div className="flex flex-col items-center px-4 py-10 text-center">
      {icon && <span className="mb-3 grid h-12 w-12 place-items-center rounded-full bg-muted text-2xl text-accent">{icon}</span>}
      <p className="font-medium">{title}</p>
      {children && <div className="mt-1 max-w-md text-sm text-muted-foreground">{children}</div>}
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}

/** Dark panel for JSON, commands and other raw text. Text only: never rendered as HTML. */
export function CodeBlock({ children, label, className = 'max-h-72' }: { children: ReactNode; label?: string; className?: string }) {
  return (
    <pre
      tabIndex={0}
      aria-label={label}
      className={`overflow-auto rounded-md bg-terminal p-3 font-mono text-xs leading-relaxed whitespace-pre-wrap break-all text-terminal-foreground ${className}`}
    >
      {children}
    </pre>
  );
}

/** JSON with keys highlighted. */
export function JsonBlock({ value, label, className }: { value: unknown; label?: string; className?: string }) {
  const parts = JSON.stringify(value, null, 2).split(/("(?:[^"\\]|\\.)*")(\s*:)/g);
  return (
    <CodeBlock label={label} className={className}>
      {parts.map((part, i) =>
        i % 3 === 1 ? (
          <span key={i} className="text-terminal-accent">
            {part}
          </span>
        ) : (
          part
        ),
      )}
    </CodeBlock>
  );
}

/** Copies text; says so for two seconds. */
export function CopyButton({ text, label = 'Copy', size = 'sm' }: { text: string; label?: string; size?: 'sm' | 'md' }) {
  const [state, setState] = useState<'idle' | 'copied' | 'failed'>('idle');
  useEffect(() => {
    if (state === 'idle') return;
    const timer = setTimeout(() => setState('idle'), 2000);
    return () => clearTimeout(timer);
  }, [state]);
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(text);
      setState('copied');
    } catch {
      setState('failed');
    }
  };
  return (
    <button type="button" onClick={copy} className={buttonClass('secondary', size)} aria-live="polite">
      {state === 'copied' ? <CheckIcon className="text-success" /> : <CopyIcon />}
      {state === 'copied' ? 'Copied' : state === 'failed' ? 'Copy failed' : label}
    </button>
  );
}

/** A secret or address shown once, with a copy button. */
export function SecretValue({ value, label }: { value: string; label: string }) {
  return (
    <div className="flex flex-wrap items-center gap-2">
      <code aria-label={label} className="min-w-0 flex-1 basis-64 rounded-md border bg-muted px-3 py-2 font-mono text-xs break-all select-all">
        {value}
      </code>
      <CopyButton text={value} />
    </div>
  );
}

/** Asks "are you sure?" in place, instead of a browser dialog. */
export function ConfirmBar({
  message,
  confirmLabel,
  busy,
  onConfirm,
  onCancel,
}: {
  message: ReactNode;
  confirmLabel: string;
  busy?: boolean;
  onConfirm: () => void;
  onCancel: () => void;
}) {
  const cancel = useRef<HTMLButtonElement>(null);
  // Focus the safe choice first.
  useEffect(() => cancel.current?.focus(), []);
  return (
    <div role="alertdialog" aria-label="Confirm" className="rounded-md border border-destructive/40 bg-destructive/10 p-3 text-sm motion-safe:animate-[ui-pop_0.15s_ease-out]">
      <p className="text-foreground">{message}</p>
      <div className="mt-3 flex flex-wrap gap-2">
        <button type="button" className={buttonClass('danger', 'sm')} disabled={busy} onClick={onConfirm}>
          {busy && <Spinner />}
          {confirmLabel}
        </button>
        <button type="button" ref={cancel} className={buttonClass('secondary', 'sm')} disabled={busy} onClick={onCancel}>
          Cancel
        </button>
      </div>
    </div>
  );
}

export interface TabSpec {
  id: string;
  label: ReactNode;
}

/**
 * WAI-ARIA tabs, controlled by the page. Arrow keys, Home and End move between tabs; one
 * underline slides to the selected tab.
 */
export function Tabs({ tabs, active, onChange, label, children }: { tabs: TabSpec[]; active: string; onChange: (id: string) => void; label: string; children: ReactNode }) {
  const base = useId();
  const refs = useRef<Array<HTMLButtonElement | null>>([]);
  const list = useRef<HTMLDivElement>(null);
  const selectedIndex = Math.max(0, tabs.findIndex((tab) => tab.id === active));
  const [underline, setUnderline] = useState<{ left: number; width: number } | null>(null);

  useLayoutEffect(() => {
    const root = list.current;
    if (!root) return;
    const measure = () => {
      const tab = refs.current[selectedIndex];
      setUnderline(tab ? { left: tab.offsetLeft, width: tab.offsetWidth } : null);
    };
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(root);
    return () => observer.disconnect();
  }, [selectedIndex, tabs.length]);

  const onKeyDown = (event: KeyboardEvent, index: number) => {
    const last = tabs.length - 1;
    const next =
      event.key === 'ArrowRight' ? (index === last ? 0 : index + 1)
      : event.key === 'ArrowLeft' ? (index === 0 ? last : index - 1)
      : event.key === 'Home' ? 0
      : event.key === 'End' ? last
      : null;
    if (next === null) return;
    event.preventDefault();
    onChange(tabs[next].id);
    refs.current[next]?.focus();
  };

  const current = tabs[selectedIndex];
  return (
    <div>
      <div ref={list} role="tablist" aria-label={label} className="relative flex gap-1 overflow-x-auto border-b [scrollbar-width:none]">
        {underline && (
          <span
            aria-hidden="true"
            className="pointer-events-none absolute bottom-0 left-0 h-0.5 rounded-full bg-primary transition-[transform,width] duration-300 ease-out"
            style={{ transform: `translateX(${underline.left}px)`, width: underline.width }}
          />
        )}
        {tabs.map((tab, i) => {
          const selected = i === selectedIndex;
          return (
            <button
              key={tab.id}
              ref={(el) => {
                refs.current[i] = el;
              }}
              type="button"
              role="tab"
              id={`${base}-tab-${tab.id}`}
              aria-selected={selected}
              aria-controls={`${base}-panel`}
              tabIndex={selected ? 0 : -1}
              onClick={() => onChange(tab.id)}
              onKeyDown={(event) => onKeyDown(event, i)}
              className={`-mb-px inline-flex items-center gap-1.5 border-b-2 px-3 py-2 text-sm font-medium whitespace-nowrap transition-colors ${
                selected ? `text-primary ${underline ? 'border-transparent' : 'border-primary'}` : 'border-transparent text-muted-foreground hover:text-foreground'
              }`}
            >
              {tab.label}
            </button>
          );
        })}
      </div>
      <div
        key={current?.id}
        role="tabpanel"
        id={`${base}-panel`}
        aria-labelledby={current ? `${base}-tab-${current.id}` : undefined}
        className="pt-5 motion-safe:animate-[ui-fade_0.25s_ease-out]"
      >
        {children}
      </div>
    </div>
  );
}
