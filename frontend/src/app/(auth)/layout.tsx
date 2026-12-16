import Link from 'next/link';
import { LogoMark } from '@/components/icons';
import Scene from '@/components/Scene';
import ThemeToggle from '@/components/ThemeToggle';

/** Sign-in and sign-up: one card over the coastline. */
export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="relative flex min-h-screen flex-col">
      <header className="flex items-center justify-between p-4">
        <Link href="/login" className="flex items-center gap-2 rounded-sm">
          <LogoMark className="text-3xl" />
          <span className="font-display text-xl font-bold tracking-tight">RunWISE</span>
        </Link>
        <ThemeToggle />
      </header>
      <main className="flex flex-1 items-start justify-center px-4 pt-6 pb-48 sm:pt-12">
        <div className="w-full max-w-md motion-safe:animate-[ui-rise_0.4s_ease-out]">{children}</div>
      </main>
      <div className="pointer-events-none fixed inset-0 -z-10 overflow-hidden bg-linear-to-b from-art-sky to-art-horizon">
        <Scene className="absolute bottom-0 left-0" />
      </div>
    </div>
  );
}
