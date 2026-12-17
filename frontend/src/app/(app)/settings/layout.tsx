'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import type { ReactNode } from 'react';
import { BookIcon, KeyIcon, UsersIcon, WebhookIcon } from '@/components/icons';
import { PageHeader } from '@/components/ui';
import { useSession } from '@/lib/session';

const SECTIONS = [
  { href: '/settings/account', label: 'Your account', icon: KeyIcon, adminOnly: false },
  { href: '/settings/api-keys', label: 'API keys', icon: KeyIcon, adminOnly: false },
  { href: '/settings/documents', label: 'Documents', icon: BookIcon, adminOnly: false },
  { href: '/settings/members', label: 'Members', icon: UsersIcon, adminOnly: true },
  { href: '/settings/team', label: 'Team and invites', icon: UsersIcon, adminOnly: true },
  { href: '/settings/webhooks', label: 'Alerts and Slack', icon: WebhookIcon, adminOnly: true },
];

export default function SettingsLayout({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const { user } = useSession();
  const sections = SECTIONS.filter((s) => !s.adminOnly || user.role === 'admin');

  return (
    <>
      <PageHeader title="Settings" description="Your keys, your company's people, and where alerts come from." />
      <div className="flex flex-col gap-6 lg:flex-row">
        <nav aria-label="Settings sections" className="shrink-0 lg:w-52">
          <ul className="flex gap-1 overflow-x-auto lg:flex-col [scrollbar-width:none]">
            {sections.map(({ href, label, icon: Icon }) => {
              const current = pathname === href || pathname.startsWith(`${href}/`);
              return (
                <li key={href}>
                  <Link
                    href={href}
                    aria-current={current ? 'page' : undefined}
                    className={`flex items-center gap-2 rounded-md px-3 py-2 text-sm font-medium whitespace-nowrap transition-colors ${
                      current ? 'bg-primary/10 text-primary' : 'text-muted-foreground hover:bg-muted hover:text-foreground'
                    }`}
                  >
                    <Icon />
                    {label}
                  </Link>
                </li>
              );
            })}
          </ul>
        </nav>
        <div className="min-w-0 flex-1 space-y-6">{children}</div>
      </div>
    </>
  );
}
