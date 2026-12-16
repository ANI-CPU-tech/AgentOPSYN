/** Class-name helpers. Plain functions with no React, so server components can use them too. */

const BUTTON = {
  primary: 'border-primary bg-primary text-primary-foreground hover:bg-primary/90',
  secondary: 'border-input/60 bg-card text-foreground hover:bg-muted',
  danger: 'border-destructive bg-destructive text-destructive-foreground hover:bg-destructive/90',
  ghost: 'border-transparent text-muted-foreground hover:bg-muted hover:text-foreground',
} as const;

export type ButtonVariant = keyof typeof BUTTON;

/** Buttons lift a pixel on hover and give a little on press; disabled ones stay put. */
export const buttonClass = (variant: ButtonVariant = 'secondary', size: 'sm' | 'md' = 'md'): string =>
  `inline-flex items-center justify-center gap-2 rounded-md border font-medium whitespace-nowrap transition-[color,background-color,border-color,box-shadow,transform] duration-150 ease-out hover:shadow-card motion-safe:hover:-translate-y-px motion-safe:active:translate-y-0 motion-safe:active:scale-[0.97] disabled:pointer-events-none disabled:opacity-50 ${
    size === 'sm' ? 'px-2.5 py-1 text-xs' : 'px-4 py-2 text-sm'
  } ${BUTTON[variant]}`;

export const inputClass =
  'w-full rounded-md border border-input bg-card px-3 py-2 text-sm text-foreground placeholder:text-muted-foreground/80 transition-colors focus-visible:border-primary disabled:opacity-60';

export const labelClass = 'block text-sm font-medium text-foreground';
