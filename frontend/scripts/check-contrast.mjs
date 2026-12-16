// Checks that every text color pair in src/app/globals.css meets WCAG 2.2 AA in both themes.
// No dependencies: run with `npm run check:contrast`. Exits 1 and lists the pairs that fail.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const css = readFileSync(fileURLToPath(new URL('../src/app/globals.css', import.meta.url)), 'utf8');

/** The tokens of one theme block, as { name: [h, s, l] }. */
function theme(name) {
  const start = css.indexOf(`[data-theme="${name}"] {`);
  if (start < 0) throw new Error(`No [data-theme="${name}"] block in globals.css`);
  const block = css.slice(start, css.indexOf('}', start));
  const tokens = {};
  for (const [, key, h, s, l, a] of block.matchAll(/--([\w-]+):\s*([\d.]+) ([\d.]+)% ([\d.]+)%;/g)) {
    tokens[key] = [Number(h), Number(s), Number(l), a];
  }
  tokens.surfaceAlpha = Number(block.match(/--surface-alpha:\s*([\d.]+)/)[1]);
  return tokens;
}

function rgb([h, s, l]) {
  s /= 100;
  l /= 100;
  const k = (n) => (n + h / 30) % 12;
  const f = (n) => l - s * Math.min(l, 1 - l) * Math.max(-1, Math.min(k(n) - 3, 9 - k(n), 1));
  return [f(0), f(8), f(4)];
}

const mix = (top, bottom, alpha) => top.map((c, i) => c * alpha + bottom[i] * (1 - alpha));
const luminance = (c) => {
  const [r, g, b] = c.map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};
const ratio = (a, b) => {
  const [x, y] = [luminance(a), luminance(b)].sort((p, q) => q - p);
  return (x + 0.05) / (y + 0.05);
};

const failures = [];
for (const name of ['light', 'dark']) {
  const t = theme(name);
  const c = (key) => {
    if (!t[key]) throw new Error(`${name}: missing --${key}`);
    return rgb(t[key]);
  };
  const check = (label, fg, bg, min = 4.5) => {
    const value = ratio(fg, bg);
    if (value < min) failures.push(`${name}: ${label} is ${value.toFixed(2)}:1, needs ${min}:1`);
  };

  const surfaces = { background: c('background'), card: c('card'), muted: c('muted'), sidebar: c('sidebar') };
  // Cards over the scene: check the card blended over every art color.
  const art = Object.keys(t).filter((key) => key.startsWith('art-'));

  for (const [surface, color] of Object.entries(surfaces)) {
    check(`foreground on ${surface}`, c('foreground'), color);
    check(`muted-foreground on ${surface}`, c('muted-foreground'), color);
    check(`primary on ${surface}`, c('primary'), color);
  }
  for (const key of art) {
    const glass = mix(c('card'), c(key), t.surfaceAlpha);
    check(`foreground on glass over --${key}`, c('foreground'), glass);
    check(`muted-foreground on glass over --${key}`, c('muted-foreground'), glass);
    check(`primary on glass over --${key}`, c('primary'), glass);
  }
  check('sidebar-foreground on sidebar', c('sidebar-foreground'), c('sidebar'));
  check('card-foreground on card', c('card-foreground'), c('card'));
  check('accent (icons) on card', c('accent'), c('card'), 3);
  check('input border on card', c('input'), c('card'), 3);
  check('ring on background', c('ring'), c('background'), 3);

  for (const tone of ['primary', 'destructive', 'warning', 'success', 'info']) {
    check(`${tone}-foreground on ${tone}`, c(`${tone}-foreground`), c(tone));
    if (tone === 'primary') continue;
    // Tone text on the page and on a tinted badge or notice (tone at 10% over the card).
    check(`${tone} on card`, c(tone), c('card'));
    check(`${tone} on background`, c(tone), c('background'));
    check(`${tone} on ${tone}/10 tint`, c(tone), mix(c(tone), c('card'), 0.1));
  }
  for (const key of ['terminal-foreground', 'terminal-muted', 'terminal-accent']) {
    check(`${key} on terminal`, c(key), c('terminal'));
  }
}

if (failures.length) {
  console.error(`Contrast check failed:\n  ${failures.join('\n  ')}`);
  process.exit(1);
}
console.log('Contrast check passed: every text pair meets WCAG AA in both themes.');
