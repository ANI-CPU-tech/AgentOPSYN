'use client';

import { buttonClass, Notice } from '@/components/ui';

/** Keeps the shell when a page crashes, and offers a retry. */
export default function PageError({ reset }: { error: Error; reset: () => void }) {
  return (
    <div className="space-y-3">
      <Notice text="This page hit an unexpected problem. Your data is safe." />
      <button type="button" className={buttonClass('primary')} onClick={reset}>
        Try again
      </button>
    </div>
  );
}
