'use client';

import { useId, useState } from 'react';
import { EyeIcon, EyeOffIcon } from './icons';
import { inputClass, labelClass } from './ui';

/** A password input with a show/hide button. The button sits outside the label, so it is not part of the field's name. */
export default function PasswordField({
  value,
  onChange,
  autoComplete,
  hint,
  label = 'Password',
}: {
  value: string;
  onChange: (value: string) => void;
  autoComplete: 'current-password' | 'new-password';
  hint?: string;
  label?: string;
}) {
  const [shown, setShown] = useState(false);
  const id = useId();
  return (
    <div className="space-y-1.5">
      <label htmlFor={`${id}-input`} className={labelClass}>
        {label}
      </label>
      <div className="relative">
        <input
          id={`${id}-input`}
          type={shown ? 'text' : 'password'}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          required
          minLength={autoComplete === 'new-password' ? 8 : undefined}
          maxLength={128}
          autoComplete={autoComplete}
          aria-describedby={hint ? `${id}-hint` : undefined}
          className={`${inputClass} pr-10`}
        />
        <button
          type="button"
          onClick={() => setShown(!shown)}
          aria-label={shown ? 'Hide password' : 'Show password'}
          aria-pressed={shown}
          className="absolute inset-y-0 right-1 my-auto grid h-7 w-7 place-items-center rounded-sm text-muted-foreground hover:text-foreground"
        >
          {shown ? <EyeOffIcon /> : <EyeIcon />}
        </button>
      </div>
      {hint && (
        <p id={`${id}-hint`} className="text-xs text-muted-foreground">
          {hint}
        </p>
      )}
    </div>
  );
}
