import type { Metadata } from 'next';
import localFont from 'next/font/local';
import { THEME_SCRIPT } from '@/lib/theme-script';
import './globals.css';

// 6.4: fonts ship with the site, so a build needs no Google Fonts access. Both are OFL (see src/fonts).
const geistSans = localFont({ src: '../fonts/Geist-Variable.woff2', variable: '--font-geist-sans', weight: '100 900' });
const jetbrainsMono = localFont({ src: '../fonts/JetBrainsMono-Variable.woff2', variable: '--font-jetbrains-mono', weight: '100 800' });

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
