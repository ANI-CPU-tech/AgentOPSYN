'use client';

import { useCallback, useEffect, useSyncExternalStore } from 'react';
import { flushSync } from 'react-dom';
import { THEME_STORAGE_KEY } from './theme-script';

export type ThemePreference = 'light' | 'dark' | 'system';
export type Theme = 'light' | 'dark';

const DARK_QUERY = '(prefers-color-scheme: dark)';
const listeners = new Set<() => void>();

function readPreference(): ThemePreference {
  try {
    const value = window.localStorage.getItem(THEME_STORAGE_KEY);
    return value === 'light' || value === 'dark' ? value : 'system';
  } catch {
    // Storage can be blocked (private mode, site data off). The OS setting still applies.
    return 'system';
  }
}

const resolve = (preference: ThemePreference): Theme =>
  preference === 'system' ? (window.matchMedia(DARK_QUERY).matches ? 'dark' : 'light') : preference;

function subscribe(onChange: () => void) {
  listeners.add(onChange);
  const query = window.matchMedia(DARK_QUERY);
  const onStorage = (event: StorageEvent) => {
    if (event.key === THEME_STORAGE_KEY) onChange();
  };
  query.addEventListener('change', onChange);
  window.addEventListener('storage', onStorage);
  return () => {
    listeners.delete(onChange);
    query.removeEventListener('change', onChange);
    window.removeEventListener('storage', onStorage);
  };
}

// One string, so React compares a primitive: "<preference>:<theme on screen>".
const snapshot = () => {
  const preference = readPreference();
  return `${preference}:${resolve(preference)}`;
};

/**
 * The theme preference (light, dark, or system) and the theme on screen. The server renders
 * "system", and the inline script in the root layout has already set the real theme before paint.
 */
export function useTheme() {
  const [preference, theme] = useSyncExternalStore(subscribe, snapshot, () => 'system:light').split(':') as [
    ThemePreference,
    Theme,
  ];

  // Follows OS changes and other tabs. The inline script covers the first paint.
  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
  }, [theme]);

  const setPreference = useCallback((next: ThemePreference) => {
    try {
      if (next === 'system') window.localStorage.removeItem(THEME_STORAGE_KEY);
      else window.localStorage.setItem(THEME_STORAGE_KEY, next);
    } catch {
      // Not saved, but it still applies to this page.
    }
    const apply = () =>
      flushSync(() => {
        document.documentElement.setAttribute('data-theme', resolve(next));
        listeners.forEach((listener) => listener());
      });
    const calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!calm && typeof document.startViewTransition === 'function') document.startViewTransition(apply);
    else apply();
  }, []);

  return { preference, theme, setPreference };
}
