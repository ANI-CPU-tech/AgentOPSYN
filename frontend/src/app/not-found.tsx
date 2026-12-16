import Link from 'next/link';
import { LogoMark } from '@/components/icons';
import { buttonClass } from '@/lib/styles';

export default function NotFound() {
  return (
    <main className="grid min-h-screen place-items-center p-6 text-center">
      <div className="space-y-4">
        <LogoMark className="mx-auto text-5xl" />
        <h1 className="font-display text-3xl font-bold">Page not found</h1>
        <p className="text-muted-foreground">This address does not exist in RunWISE.</p>
        <Link href="/dashboard" className={buttonClass('primary')}>
          Go to Overview
        </Link>
      </div>
    </main>
  );
}
