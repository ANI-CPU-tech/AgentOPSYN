import type { Metadata } from 'next';
import { Geist, JetBrains_Mono } from 'next/font/google';
import { THEME_SCRIPT } from '@/lib/theme-script';
import './globals.css';

const geistSans = Geist({ variable: '--font-geist-sans', subsets: ['latin'] });
const jetbrainsMono = JetBrains_Mono({ variable: '--font-jetbrains-mono', subsets: ['latin'] });

export const metadata: Metadata = {
  title: { default: 'RunWISE', template: '%s · RunWISE' },
  description: 'Find out why something broke and fix it safely',
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    // The inline script sets the real theme before paint, so <html> may differ from the server.
    <html lang="en" data-theme="light" suppressHydrationWarning className={`${geistSans.variable} ${jetbrainsMono.variable} h-full`}>
      <head>
        <script dangerouslySetInnerHTML={{ __html: THEME_SCRIPT }} />
      </head>
      <body className="min-h-full">{children}</body>
    </html>
  );
}
