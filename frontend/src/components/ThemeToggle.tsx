'use client';

import { useTheme, type ThemePreference } from '@/lib/theme';
import { MonitorIcon, MoonIcon, SunIcon } from './icons';

const CHOICES: { id: ThemePreference; label: string; icon: typeof SunIcon }[] = [
  { id: 'light', label: 'Light theme', icon: SunIcon },
  { id: 'dark', label: 'Dark theme', icon: MoonIcon },
  { id: 'system', label: 'Match system theme', icon: MonitorIcon },
];

/** Light, dark, or the OS setting. A radio group, so arrow keys work as expected. */
export default function ThemeToggle() {
  const { preference, setPreference } = useTheme();
  return (
    <div role="radiogroup" aria-label="Theme" className="inline-flex rounded-md border bg-card p-0.5">
      {CHOICES.map(({ id, label, icon: Icon }) => {
        const checked = preference === id;
        return (
          <button
            key={id}
            type="button"
            role="radio"
            aria-checked={checked}
            aria-label={label}
            title={label}
            tabIndex={checked ? 0 : -1}
            onClick={() => setPreference(id)}
            onKeyDown={(event) => {
              const step = event.key === 'ArrowRight' || event.key === 'ArrowDown' ? 1 : event.key === 'ArrowLeft' || event.key === 'ArrowUp' ? -1 : 0;
              if (!step) return;
              event.preventDefault();
              const next = CHOICES[(CHOICES.findIndex((c) => c.id === preference) + step + CHOICES.length) % CHOICES.length];
              setPreference(next.id);
              (event.currentTarget.parentElement?.querySelector(`[aria-label="${next.label}"]`) as HTMLElement | null)?.focus();
            }}
            className={`grid h-7 w-7 place-items-center rounded text-sm transition-colors ${checked ? 'bg-primary text-primary-foreground' : 'text-muted-foreground hover:bg-muted hover:text-foreground'}`}
          >
            <Icon />
          </button>
        );
      })}
    </div>
  );
}
