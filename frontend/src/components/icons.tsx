import type { ReactNode, SVGProps } from 'react';

type IconProps = SVGProps<SVGSVGElement>;

/** 1em stroke icons that take the text color. Decorative unless given an aria-label. */
function icon(paths: ReactNode) {
  function Icon({ className = '', ...props }: IconProps) {
    return (
      <svg
        viewBox="0 0 24 24"
        width="1em"
        height="1em"
        fill="none"
        stroke="currentColor"
        strokeWidth={1.8}
        strokeLinecap="round"
        strokeLinejoin="round"
        aria-hidden={props['aria-label'] ? undefined : true}
        className={`shrink-0 ${className}`}
        {...props}
      >
        {paths}
      </svg>
    );
  }
  return Icon;
}

export const HomeIcon = icon(<path d="M3 10.5 12 3l9 7.5M5 9v11h5v-6h4v6h5V9" />);
export const ChatIcon = icon(<path d="M4 5h16v11H9l-5 4V5Zm4 5h8M8 13h5" />);
export const ApprovalIcon = icon(<path d="M12 3 4 6v6c0 4.5 3.4 8.2 8 9 4.6-.8 8-4.5 8-9V6l-8-3Zm-3.5 9 2.5 2.5 4.5-5" />);
export const BellIcon = icon(<path d="M6 16V11a6 6 0 1 1 12 0v5l2 2H4l2-2Zm4 4a2 2 0 0 0 4 0" />);
export const PlugIcon = icon(<path d="M9 3v5M15 3v5M6 8h12v3a6 6 0 0 1-12 0V8Zm6 9v4" />);
export const BookIcon = icon(<path d="M4 4.5A1.5 1.5 0 0 1 5.5 3H20v15H5.5A1.5 1.5 0 0 0 4 19.5v-15ZM4 19.5A1.5 1.5 0 0 0 5.5 21H20M8 7h8M8 11h6" />);
export const SettingsIcon = icon(
  <>
    <circle cx="12" cy="12" r="3" />
    <path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1" />
  </>,
);
export const SunIcon = icon(
  <>
    <circle cx="12" cy="12" r="4" />
    <path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" />
  </>,
);
export const MoonIcon = icon(<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5Z" />);
export const MonitorIcon = icon(<path d="M3 4h18v12H3zM8 20h8M12 16v4" />);
export const LogoutIcon = icon(<path d="M15 4h4v16h-4M10 8l-4 4 4 4M6 12h11" />);
export const ChevronDownIcon = icon(<path d="m6 9 6 6 6-6" />);
export const ArrowRightIcon = icon(<path d="M5 12h14M13 6l6 6-6 6" />);
export const ArrowLeftIcon = icon(<path d="M19 12H5M11 6l-6 6 6 6" />);
export const SendIcon = icon(<path d="M4 12 20 4l-6 16-3-7-7-1Z" />);
export const StopIcon = icon(<rect x="6" y="6" width="12" height="12" rx="1.5" />);
export const CopyIcon = icon(<path d="M8 8h12v12H8zM16 8V4H4v12h4" />);
export const CheckIcon = icon(<path d="m5 12.5 4.5 4.5L19 7" />);
export const ExternalIcon = icon(<path d="M14 4h6v6M20 4l-9 9M18 14v6H4V6h6" />);
export const SearchIcon = icon(
  <>
    <circle cx="11" cy="11" r="6.5" />
    <path d="m20 20-4.2-4.2" />
  </>,
);
export const PlusIcon = icon(<path d="M12 5v14M5 12h14" />);
export const RefreshIcon = icon(<path d="M20 11a8 8 0 0 0-14.6-4.5L4 8M4 4v4h4M4 13a8 8 0 0 0 14.6 4.5L20 16m0 4v-4h-4" />);
export const AlertIcon = icon(<path d="M12 3 2 20h20L12 3Zm0 6v5m0 3v.5" />);
export const InfoIcon = icon(
  <>
    <circle cx="12" cy="12" r="9" />
    <path d="M12 11v5m0-8v.5" />
  </>,
);
export const KeyIcon = icon(
  <>
    <circle cx="8" cy="15" r="4" />
    <path d="m11 12 9-9m-4 4 3 3m-6 0 2 2" />
  </>,
);
export const UsersIcon = icon(
  <>
    <circle cx="9" cy="8" r="3.5" />
    <path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.5a3.5 3.5 0 0 1 0 7M18 14a6.5 6.5 0 0 1 3.5 6" />
  </>,
);
export const WebhookIcon = icon(<path d="M10 7a3 3 0 1 1 4.5 2.6L17 14M7.5 11.5 5 16a3 3 0 1 0 5 2h7a3 3 0 1 0 2.5-4.5" />);
export const TrashIcon = icon(<path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13" />);
export const EyeIcon = icon(
  <>
    <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z" />
    <circle cx="12" cy="12" r="3" />
  </>,
);
export const EyeOffIcon = icon(<path d="M3 3l18 18M10.6 5.1A10 10 0 0 1 12 5c6.5 0 10 7 10 7a17 17 0 0 1-3.2 4.1M6.6 6.6C3.9 8.4 2 12 2 12s3.5 7 10 7a9.6 9.6 0 0 0 4.4-1.1M9.9 9.9a3 3 0 0 0 4.2 4.2" />);
export const XIcon = icon(<path d="M6 6l12 12M18 6 6 18" />);
export const SparkIcon = icon(<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6" />);
export const ToolIcon = icon(<path d="M14.5 6.5a4 4 0 0 0 5 5L12 19a2.1 2.1 0 0 1-3-3l7.5-7.5a4 4 0 0 0-2-2ZM4 20l3-3" />);
export const LinkIcon = icon(<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1" />);
export const ShieldIcon = icon(<path d="M12 3 4 6v6c0 4.5 3.4 8.2 8 9 4.6-.8 8-4.5 8-9V6l-8-3Z" />);
export const HistoryIcon = icon(<path d="M3 12a9 9 0 1 0 3-6.7L3 8M3 3v5h5M12 7v5l3 2" />);

/** The RunWISE mark: a pixel-art lighthouse with a lit lamp. Crisp at any size. */
export function LogoMark({ className = '' }: { className?: string }) {
  return (
    <svg viewBox="0 0 16 16" width="1em" height="1em" shapeRendering="crispEdges" aria-hidden="true" className={`shrink-0 ${className}`}>
      <path d="M6 1h4v1H6z" style={{ fill: 'hsl(var(--foreground))' }} />
      <path d="M5 2h6v1H5z" style={{ fill: 'hsl(var(--foreground))' }} />
      <path d="M6 3h4v2H6z" style={{ fill: 'hsl(var(--art-lamp))' }} />
      <path d="M5 3h1v2H5zM10 3h1v2h-1zM5 5h6v1H5z" style={{ fill: 'hsl(var(--foreground))' }} />
      <path d="M6 6h4v2H6zM5 10h6v2H5z" style={{ fill: 'hsl(var(--primary))' }} />
      <path d="M6 8h4v2H6zM5 12h6v2H5z" style={{ fill: 'hsl(var(--card))' }} />
      <path d="M5 6h1v4H5zM10 6h1v4h-1zM4 10h1v4H4zM11 10h1v4h-1zM3 14h10v1H3z" style={{ fill: 'hsl(var(--foreground))' }} />
      <path d="M1 3h3v1H1zM12 3h3v1h-3zM2 1h1v1H2zM13 1h1v1h-1zM2 5h1v1H2zM13 5h1v1h-1z" style={{ fill: 'hsl(var(--accent))' }} />
    </svg>
  );
}
