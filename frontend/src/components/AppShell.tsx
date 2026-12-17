'use client';

import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react';
import { ROLE_LABEL } from '@/lib/format';
import { canDecide, SessionProvider, useSession, type User } from '@/lib/session';
import { errorText, logout } from '@/utils/api';
import {
  ApprovalIcon,
  BellIcon,
  BookIcon,
  ChatIcon,
  ChevronDownIcon,
  HomeIcon,
  LogoMark,
  LogoutIcon,
  PlugIcon,
  SettingsIcon,
} from './icons';
import Scene from './Scene';
import ThemeToggle from './ThemeToggle';
import { buttonClass, LoadingState, Notice } from './ui';

interface NavItem {
  href: string;
  label: string;
  icon: ReactNode;
  show?: (user: User) => boolean;
}

const NAV: NavItem[] = [
  { href: '/dashboard', label: 'Overview', icon: <HomeIcon /> },
  { href: '/ask', label: 'Ask', icon: <ChatIcon /> },
  { href: '/approvals', label: 'Approvals', icon: <ApprovalIcon />, show: canDecide },
  { href: '/alerts', label: 'Alerts', icon: <BellIcon />, show: canDecide },
  { href: '/connectors', label: 'Connectors', icon: <PlugIcon /> },
  { href: '/runbooks', label: 'Runbooks', icon: <BookIcon /> },
  { href: '/settings', label: 'Settings', icon: <SettingsIcon /> },
];

const isCurrent = (pathname: string, href: string) => pathname === href || pathname.startsWith(`${href}/`);

function PendingCount() {
  const { pending } = useSession();
  if (!pending) return null;
  return (
    <span
      key={pending}
      aria-label={`${pending} waiting`}
      className="ml-auto rounded-md bg-warning px-1.5 font-mono text-xs text-warning-foreground motion-safe:animate-[nav-pop_0.4s_ease-out]"
    >
      {pending}
    </span>
  );
}

function WaitingCount() {
  const { waiting } = useSession();
  if (!waiting.length) return null;
  return (
    <span aria-label={`${waiting.length} waiting for your answer`} className="ml-auto rounded-md bg-warning px-1.5 font-mono text-xs text-warning-foreground">
      {waiting.length}
    </span>
  );
}

/** The section links. One highlight slides behind the active link, measured from the DOM. */
function NavLinks({ layout }: { layout: 'sidebar' | 'strip' }) {
  const pathname = usePathname();
  const { user } = useSession();
  const items = NAV.filter((item) => !item.show || item.show(user));
  const wrapper = useRef<HTMLDivElement>(null);
  const [box, setBox] = useState<{ x: number; y: number; width: number; height: number } | null>(null);

  useLayoutEffect(() => {
    const root = wrapper.current;
    if (!root) return;
    const measure = () => {
      const link = root.querySelector<HTMLElement>('[aria-current="page"]');
      setBox(link ? { x: link.offsetLeft, y: link.offsetTop, width: link.offsetWidth, height: link.offsetHeight } : null);
    };
    measure();
    if (layout === 'strip') root.querySelector('[aria-current="page"]')?.scrollIntoView({ block: 'nearest', inline: 'center' });
    const observer = new ResizeObserver(measure);
    observer.observe(root);
    return () => observer.disconnect();
  }, [pathname, layout, items.length]);

  return (
    <div ref={wrapper} className="relative">
      {box && (
        <span
          aria-hidden="true"
          className="pointer-events-none absolute top-0 left-0 rounded-md bg-primary shadow-card transition-[transform,width,height] duration-300 ease-out"
          style={{ transform: `translate(${box.x}px, ${box.y}px)`, width: box.width, height: box.height }}
        />
      )}
      <ul className={layout === 'sidebar' ? 'space-y-1' : 'flex gap-1'}>
        {items.map((item) => {
          const active = isCurrent(pathname, item.href);
          return (
            <li key={item.href}>
              <Link
                href={item.href}
                aria-current={active ? 'page' : undefined}
                className={`group relative flex items-center gap-2.5 rounded-md px-3 py-2 text-sm font-medium whitespace-nowrap transition-colors duration-200 motion-safe:active:scale-[0.97] ${
                  active ? `text-primary-foreground ${box ? '' : 'bg-primary'}` : 'text-sidebar-foreground hover:bg-muted'
                }`}
              >
                <span
                  key={active ? 'on' : 'off'}
                  className={`text-base transition-transform duration-200 ${active ? 'motion-safe:animate-[nav-pop_0.4s_ease-out]' : 'text-muted-foreground group-hover:text-foreground motion-safe:group-hover:scale-110'}`}
                >
                  {item.icon}
                </span>
                {item.label}
                {item.href === '/approvals' && <PendingCount />}
                {item.href === '/ask' && <WaitingCount />}
              </Link>
            </li>
          );
        })}
      </ul>
    </div>
  );
}

function UserMenu() {
  const { user } = useSession();
  const router = useRouter();
  const [open, setOpen] = useState(false);
  const [error, setError] = useState('');
  const root = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    const close = (event: MouseEvent | KeyboardEvent) => {
      if (event instanceof KeyboardEvent ? event.key === 'Escape' : !root.current?.contains(event.target as Node)) setOpen(false);
    };
    document.addEventListener('mousedown', close);
    document.addEventListener('keydown', close);
    return () => {
      document.removeEventListener('mousedown', close);
      document.removeEventListener('keydown', close);
    };
  }, [open]);

  const signOut = async () => {
    try {
      await logout();
      router.push('/login');
    } catch (err) {
      setError(errorText(err));
    }
  };

  return (
    <div ref={root} className="relative">
      <button type="button" aria-expanded={open} aria-haspopup="true" onClick={() => setOpen(!open)} className={`${buttonClass('ghost', 'sm')} gap-2 px-1.5 text-foreground`}>
        <span className="grid h-7 w-7 place-items-center rounded-md bg-primary font-display text-sm font-bold text-primary-foreground" aria-hidden="true">
          {user.email.charAt(0).toUpperCase()}
        </span>
        <span className="hidden max-w-40 truncate text-sm lg:inline">{user.email}</span>
        <ChevronDownIcon className={`transition-transform ${open ? 'rotate-180' : ''}`} />
      </button>
      {open && (
        <div className="absolute right-0 z-30 mt-2 w-72 rounded-lg border bg-card p-2 shadow-card motion-safe:animate-[ui-pop_0.15s_ease-out]">
          <div className="border-b px-2 pt-1 pb-3">
            <p className="truncate text-sm font-medium">{user.email}</p>
            <p className="mt-0.5 text-xs text-muted-foreground">
              {ROLE_LABEL[user.role] ?? user.role} · {user.org_name}
              {user.team_name ? ` · ${user.team_name}` : ''}
            </p>
          </div>
          <Link href="/settings" onClick={() => setOpen(false)} className="mt-1 flex items-center gap-2 rounded-md px-2 py-2 text-sm hover:bg-muted">
            <SettingsIcon className="text-muted-foreground" /> Settings
          </Link>
          <button type="button" onClick={signOut} className="flex w-full items-center gap-2 rounded-md px-2 py-2 text-left text-sm text-destructive hover:bg-destructive/10">
            <LogoutIcon /> Sign out
          </button>
          <div className="px-1">
            <Notice text={error} />
          </div>
        </div>
      )}
    </div>
  );
}

function Shell({ children }: { children: ReactNode }) {
  const { user } = useSession();
  return (
    <div className="flex min-h-screen flex-col">
      <a href="#main" className="sr-only rounded-md bg-primary px-3 py-2 text-primary-foreground focus:not-sr-only focus:absolute focus:top-2 focus:left-2 focus:z-50">
        Skip to content
      </a>
      <header className="sticky top-0 z-20 border-b bg-card/85 backdrop-blur">
        <div className="flex h-14 items-center gap-3 px-4">
          <Link href="/dashboard" className="flex items-center gap-2 rounded-sm">
            <LogoMark className="text-2xl" />
            <span className="font-display text-lg font-bold tracking-tight">RunWISE</span>
          </Link>
          <span className="hidden truncate border-l pl-3 font-mono text-xs tracking-widest text-muted-foreground uppercase sm:inline">{user.org_name}</span>
          <div className="ml-auto flex items-center gap-2">
            <ThemeToggle />
            <UserMenu />
          </div>
        </div>
        <nav aria-label="Sections" className="overflow-x-auto border-t px-2 py-1.5 [scrollbar-width:none] md:hidden">
          <NavLinks layout="strip" />
        </nav>
      </header>

      <div className="flex flex-1">
        <aside className="hidden w-60 shrink-0 border-r bg-sidebar md:block">
          <nav aria-label="Sections" className="sticky top-14 p-3">
            <NavLinks layout="sidebar" />
          </nav>
        </aside>
        <main id="main" tabIndex={-1} className="min-w-0 flex-1 px-4 pt-6 pb-40 outline-none sm:px-6 lg:px-8">
          <div className="page-stagger mx-auto max-w-6xl space-y-6">{children}</div>
        </main>
      </div>
      {/* Backdrop behind the content column. Fixed, so content scrolls over it; the gradient shows until the scene draws. */}
      <div className="pointer-events-none fixed inset-0 top-14 -z-10 overflow-hidden bg-linear-to-b from-art-sky to-art-horizon md:left-60">
        <Scene className="absolute bottom-0 left-0" />
      </div>
    </div>
  );
}

/** Every signed-in page: session, header, sidebar and backdrop. */
export default function AppShell({ children }: { children: ReactNode }) {
  return (
    <SessionProvider
      loading={
        <div className="grid min-h-screen place-items-center">
          <LoadingState label="Opening RunWISE..." />
        </div>
      }
      failed={(error, retry) => (
        <div className="grid min-h-screen place-items-center p-4">
          <div className="w-full max-w-md space-y-3 rounded-lg border bg-card p-6 shadow-card">
            <Notice text={error} />
            <button type="button" className={buttonClass('primary')} onClick={retry}>
              Try again
            </button>
          </div>
        </div>
      )}
    >
      <Shell>{children}</Shell>
    </SessionProvider>
  );
}
