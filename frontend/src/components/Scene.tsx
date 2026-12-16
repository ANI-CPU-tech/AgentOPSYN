'use client';

import { useEffect, useRef } from 'react';

/**
 * The RunWISE backdrop: a pixel-art coast with a lighthouse and the keeper's cottage. Day in the
 * light theme (sun, clouds, gulls, a sailboat, a dolphin now and then); night in the dark theme
 * (moon, twinkling stars, shooting stars, a turning beam, fireflies, lit windows). Colors are the
 * --art-* tokens in globals.css.
 *
 * Speed comes first. The scene is a canvas a few hundred pixels wide, scaled up by a whole number
 * of device pixels. The still parts are drawn once per size or theme; the moving parts FPS times a
 * second, never while the tab is hidden, and once only for people who ask for less motion. The old
 * SVG with endless CSS animations made the browser redraw the whole page 60 times a second.
 */

const FPS = 12;
const TAU = Math.PI * 2;
/** Roughly this many art pixels across; the scene widens or narrows to fill the screen. */
const ART_WIDTH = 320;
/** Seconds into the loop for the still frame: the beam points out to sea. */
const STILL_T = 4;
const BEAM_TURN_S = 9;

const TOKENS = [
  'sky', 'horizon', 'sun', 'glow', 'cloud', 'cloud-shade', 'far', 'far-shade', 'sea', 'sea-deep', 'sea-light', 'foam',
  'cliff', 'cliff-shade', 'grass', 'grass-dark', 'tower', 'tower-shade', 'stripe', 'roof', 'lamp', 'beam', 'boat', 'sail', 'bird',
] as const;
type Token = (typeof TOKENS)[number];
type Px = readonly [x: number, y: number];

// Sprites are pixel offsets, drawn facing right and mirrored for left.
const GULL: Px[][] = [
  [[-2, -2], [2, -2], [-1, -1], [1, -1], [0, 0]], // wings up
  [[-2, -1], [-1, -1], [1, -1], [2, -1], [0, 0]], // level
  [[-1, -1], [1, -1], [-2, 0], [2, 0], [0, 0]], // down
];
const FLAP = [0, 1, 2, 1];
const DOLPHIN: Px[][] = [
  [[2, -2], [1, -1], [0, -1], [0, -2], [-1, 0], [-2, 0], [-3, 1]], // rising
  [[-3, -1], [-2, 0], [-1, 0], [0, 0], [1, 0], [2, 0], [3, 0], [-1, -1]], // top of the arc
  [[2, 2], [1, 1], [0, 1], [-1, 0], [-2, 0], [-1, -1], [-3, -1]], // diving
];
const SPLASH: Px[] = [[0, -1], [-1, -2], [1, -2], [-2, -1], [2, -1], [0, -3]];
const CROSS: Px[] = [[-1, 0], [1, 0], [0, -1], [0, 1]];
// Wave rows: depth below the horizon, speed (art px/s), spacing, dash length. Nearer rows move faster.
const WAVES = [
  [2, 1.2, 22, 3],
  [5, 1.8, 26, 4],
  [9, 2.6, 30, 5],
  [14, 3.4, 34, 6],
  [20, 4.2, 40, 7],
  [27, 5, 46, 8],
] as const;

/** Repeatable noise in [0, 1), so the scene is the same on every visit. */
function noise(n: number) {
  const v = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return v - Math.floor(v);
}

const wrap = (value: number, span: number) => ((value % span) + span) % span;

/** "H S% L%" token to [r, g, b], so bands can blend through RGB rather than round the hue wheel. */
function toRgb(triplet: string) {
  const [hue, sat, light] = triplet.trim().split(/\s+/).map(parseFloat);
  const a = (sat / 100) * Math.min(light / 100, 1 - light / 100);
  return [0, 8, 4].map((n) => {
    const k = (n + hue / 30) % 12;
    return 255 * (light / 100 - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)));
  });
}

const mix = (a: number[], b: number[], t: number) => `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * t)).join(' ')})`;

function canvas2d(width: number, height: number) {
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  return [canvas, canvas.getContext('2d') as CanvasRenderingContext2D] as const;
}

function disc(g: CanvasRenderingContext2D, cx: number, cy: number, r: number) {
  for (let y = -r; y <= r; y++) {
    const half = Math.floor(Math.sqrt(r * r - y * y));
    g.fillRect(cx - half, cy + y, half * 2 + 1, 1);
  }
}

/** Every other pixel of a ring: a pixel-art halo. */
function ring(g: CanvasRenderingContext2D, cx: number, cy: number, inner: number, outer: number) {
  for (let y = -outer; y <= outer; y++)
    for (let x = -outer; x <= outer; x++) {
      const d = x * x + y * y;
      if (d > inner * inner && d <= outer * outer && (x + y) % 2 === 0) g.fillRect(cx + x, cy + y, 1, 1);
    }
}

/** A puffy cloud: three bumps on a flat, rounded underside with a shaded bottom. */
function cloudSprite(width: number, seed: number, body: string, shade: string) {
  const height = Math.round(width * 0.32) + 3;
  const base = height - 3;
  const bumps = [0.25, 0.5, 0.75].map((at, i) => ({
    x: width * at + (noise(seed * 7 + i) - 0.5) * width * 0.15,
    r: height * (i === 1 ? 0.75 : 0.5) * (0.85 + noise(seed * 3 + i + 0.5) * 0.3),
  }));
  const [canvas, g] = canvas2d(width, height);
  for (let y = 0; y < height; y++)
    for (let x = 0; x < width; x++) {
      const under = y - base;
      const inside = under >= 0 ? x > under && x < width - under - 1 : bumps.some((b) => (x - b.x) ** 2 + under ** 2 <= b.r ** 2);
      if (!inside) continue;
      g.fillStyle = y >= height - 2 ? shade : body;
      g.fillRect(x, y, 1, 1);
    }
  return canvas;
}

/** Lays out and pre-draws the scene for one size and theme. Returns the per-frame painter. */
function buildScene(w: number, h: number, night: boolean, tone: Record<Token, string>) {
  const css = Object.fromEntries(TOKENS.map((token) => [token, `hsl(${tone[token]})`])) as Record<Token, string>;
  const rgb = (token: Token) => toRgb(tone[token]);
  const sea = h - 30;

  // Layout in art pixels. The headland, cottage and lighthouse keep to the right edge.
  const hillEnd = Math.max(Math.round(w * 0.45), w - 160);
  const taper = (x: number) => Math.min(1, Math.max(0, (hillEnd - x) / 40));
  const hill = (top: (x: number) => number) => (x: number) => Math.round(sea - (sea - top(x)) * taper(x));
  const nearHill = hill((x) => sea - 7 + 3 * Math.sin(x / 17 + 2));
  const cliffMid = w - 44;
  const cliffTop = (x: number) => sea - 22 + 0.011 * (x - cliffMid) ** 2 + 1.5 * Math.sin(x / 5);
  let shore = w - 1; // where the headland rises out of the sea
  for (let x = w - 130; x < w; x++)
    if (cliffTop(x) <= sea + 1) {
      shore = x;
      break;
    }
  /** The lowest ground under a footprint, so buildings stand on the grass instead of floating. */
  const ground = (from: number, to: number) => {
    let y = 0;
    for (let x = from; x <= to; x++) y = Math.max(y, Math.round(cliffTop(x)));
    return y + 1;
  };
  const orbX = Math.round(Math.min(w * 0.22, 76));
  const orbY = sea - (night ? 62 : 54);
  const houseX = w - 66;
  const houseBase = ground(houseX, houseX + 10);
  const towerX = w - 40;
  const towerBase = ground(towerX - 5, towerX + 4);
  const gallery = towerBase - 30;
  const lampY = gallery - 3;
  const boatLeft = Math.round(w * 0.1);
  const boatRight = Math.max(boatLeft + 40, Math.min(hillEnd + 30, shore - 40));

  // Sky: fine colour bands, then the sun or the moon.
  const [sky, s] = canvas2d(w, h);
  const top = rgb('sky');
  const bottom = rgb('horizon');
  const BANDS = 12;
  const edge = (i: number) => Math.round((i * sea) / BANDS);
  for (let i = 0; i < BANDS; i++) {
    s.fillStyle = mix(top, bottom, i / (BANDS - 1));
    s.fillRect(0, edge(i), w, (i === BANDS - 1 ? h : edge(i + 1)) - edge(i));
  }
  if (night) {
    s.fillStyle = css.glow;
    s.globalAlpha = 0.15;
    ring(s, orbX, orbY, 9, 13);
    s.globalAlpha = 1;
    s.fillStyle = css.sun;
    // A crescent: a disc minus a shifted disc.
    for (let y = -7; y <= 7; y++)
      for (let x = -7; x <= 7; x++) if (x * x + y * y <= 52 && (x - 4) ** 2 + (y + 2) ** 2 > 45) s.fillRect(orbX + x, orbY + y, 1, 1);
    s.fillStyle = css.glow;
    s.fillRect(orbX - 4, orbY + 1, 1, 1);
    s.fillRect(orbX - 2, orbY + 4, 2, 1);
  } else {
    s.fillStyle = css.glow;
    s.globalAlpha = 0.7;
    ring(s, orbX, orbY, 11, 15);
    s.globalAlpha = 1;
    disc(s, orbX, orbY, 11);
    s.fillStyle = css.sun;
    disc(s, orbX, orbY, 8);
  }

  // Back: three ranges of hills fading into the haze, a village, and the sea.
  const [back, b] = canvas2d(w, h);
  const ridge = (fill: string, topOf: (x: number) => number) => {
    b.fillStyle = fill;
    for (let x = 0; x < hillEnd; x++) {
      const y = topOf(x);
      if (y < sea) b.fillRect(x, y, 1, sea - y);
    }
  };
  ridge(mix(rgb('far'), bottom, 0.55), hill((x) => sea - 27 + 6 * Math.sin(x / 41) + 4 * Math.sin(x / 13 + 2)));
  ridge(css.far, hill((x) => sea - 15 + 5 * Math.sin(x / 23) + 3 * Math.sin(x / 9 + 1)));
  ridge(css['far-shade'], nearHill);
  const village = Array.from({ length: Math.max(3, Math.round(hillEnd / 28)) }, (_, i): Px => {
    const x = Math.round(6 + noise(i + 0.31) * Math.max(1, hillEnd - 50));
    return [x, nearHill(x + 1)];
  });
  if (!night)
    for (const [x, y] of village) {
      b.fillStyle = css.tower;
      b.fillRect(x, y - 2, 3, 2);
      b.fillStyle = css.stripe;
      b.fillRect(x, y - 3, 3, 1);
    }
  b.fillStyle = css.sea;
  b.fillRect(0, sea, w, h - sea);
  b.fillStyle = css['sea-deep'];
  b.fillRect(0, sea + 12, w, h - sea - 12);
  for (let y = sea + 10; y < sea + 12; y++) for (let x = y % 2; x < w; x += 2) b.fillRect(x, y, 1, 1);
  b.fillStyle = css['sea-light'];
  b.globalAlpha = 0.6;
  b.fillRect(0, sea, w, 1);

  // Front: the headland, the keeper's cottage and the lighthouse.
  const [front, f] = canvas2d(w, h);
  for (let x = shore; x < w; x++) {
    const y = Math.round(cliffTop(x));
    f.fillStyle = css.cliff;
    f.fillRect(x, y, 1, h - y);
    const shade = Math.max(y + 4, Math.round(sea - 9 + 0.011 * (x - cliffMid) ** 2 + Math.sin(x / 7)));
    f.fillStyle = css['cliff-shade'];
    f.fillRect(x, shade, 1, h - shade);
    if (y < sea - 3) {
      f.fillStyle = css.grass;
      f.fillRect(x, y, 1, 2);
      if (noise(x + 0.5) > 0.7) {
        f.fillStyle = css['grass-dark'];
        f.fillRect(x, y - 1, 1, 1);
      }
    }
  }
  f.fillStyle = css['cliff-shade'];
  for (let i = 0; i < 26; i++) {
    const x = Math.round(shore + 4 + noise(i + 0.57) * (w - shore - 8));
    f.fillRect(x, Math.round(cliffTop(x) + 5 + noise(i + 0.91) * 12), 2 + Math.round(noise(i + 0.23) * 3), 1);
  }

  f.fillStyle = css.tower;
  f.fillRect(houseX, houseBase - 6, 11, 6);
  f.fillStyle = css['tower-shade'];
  f.fillRect(houseX + 9, houseBase - 6, 2, 6);
  f.fillStyle = css.cliff;
  f.fillRect(houseX + 7, houseBase - 12, 2, 4); // chimney
  f.fillStyle = css.stripe;
  [13, 11, 9, 7].forEach((width, k) => f.fillRect(houseX - 1 + k, houseBase - 7 - k, width, 1));
  f.fillStyle = css.roof;
  f.fillRect(houseX + 2, houseBase - 4, 2, 4); // door
  f.fillRect(houseX + 6, houseBase - 4, 2, 2); // window; lit per frame at night

  const stripeShade = mix(rgb('stripe'), rgb('roof'), 0.35);
  for (let r = 0; r < 30; r++) {
    const y = towerBase - r;
    const half = Math.round(5 - r / 15); // the tower narrows from 10 to 6 pixels
    const striped = (r >= 7 && r < 11) || (r >= 18 && r < 22);
    f.fillStyle = striped ? css.stripe : css.tower;
    f.fillRect(towerX - half, y, half * 2, 1);
    f.fillStyle = striped ? stripeShade : css['tower-shade'];
    f.fillRect(towerX + half - 2, y, 2, 1);
  }
  f.fillStyle = css.roof;
  f.fillRect(towerX - 1, towerBase - 3, 2, 4); // door
  f.fillRect(towerX - 1, towerBase - 15, 1, 2); // windows
  f.fillRect(towerX, towerBase - 26, 1, 2);
  f.fillRect(towerX - 5, gallery, 10, 1); // gallery and rail posts
  f.fillRect(towerX - 5, gallery - 2, 1, 2);
  f.fillRect(towerX + 4, gallery - 2, 1, 2);
  f.fillStyle = css.lamp;
  f.fillRect(towerX - 3, gallery - 5, 6, 5); // lantern room
  f.fillStyle = css.roof;
  f.fillRect(towerX - 3, gallery - 5, 1, 5);
  f.fillRect(towerX + 2, gallery - 5, 1, 5);
  [8, 6, 4, 2].forEach((width, k) => f.fillRect(towerX - width / 2, gallery - 6 - k, width, 1));
  f.fillRect(towerX - 1, gallery - 11, 1, 2);

  // Moving parts, placed once.
  const clouds = Array.from({ length: night ? 3 : 3 + Math.round(w / 160) }, (_, i) => {
    const width = Math.round(16 + noise(i + 0.11) * 30);
    return {
      sprite: cloudSprite(width, i, css.cloud, css['cloud-shade']),
      width,
      x: noise(i + 0.23) * (w + width),
      y: Math.round(4 + noise(i + 0.37) * Math.max(8, sea - 80)),
      speed: 0.4 + noise(i + 0.41) * 1.1,
    };
  });
  const stars = night
    ? Array.from({ length: Math.round((w * sea) / 190) }, (_, i) => {
        const y = Math.floor(noise(i * 3 + 0.2) * (sea - 10));
        const r = noise(i * 3 + 0.3);
        return {
          x: Math.floor(noise(i * 3 + 0.1) * w),
          y,
          kind: r > 0.96 ? 2 : r > 0.8 ? 1 : 0,
          fade: Math.min(1, (sea - y) / 40), // fewer stars in the haze over the horizon
          phase: noise(i + 0.43) * TAU,
          speed: 0.5 + noise(i + 0.67) * 2.5,
        };
      }).filter((star) => (star.x - orbX) ** 2 + (star.y - orbY) ** 2 > 225)
    : [];
  const flockX = noise(0.83) * w;
  const flockY = Math.max(8, sea - 48);
  const gulls = [
    { x0: flockX, y: flockY, speed: 7, phase: 0 },
    { x0: flockX - 6, y: flockY + 3, speed: 7, phase: 1.3 },
    { x0: flockX - 11, y: flockY + 6, speed: 7, phase: 2.1 },
    { x0: noise(0.19) * w, y: Math.max(6, sea - 74), speed: 5, phase: 3.7 },
  ];
  const fireflies = Array.from({ length: 8 }, (_, i) => {
    const x = shore + 6 + noise(i + 0.71) * (w - shore - 10);
    return {
      x,
      y: cliffTop(x) - 3 - noise(i + 0.29) * 9,
      drift: 0.3 + noise(i + 0.47) * 0.5,
      blink: 0.8 + noise(i + 0.61) * 1.2,
      phase: noise(i + 0.13) * TAU,
    };
  });

  return (ctx: CanvasRenderingContext2D, t: number, still: boolean) => {
    const ink = (token: Token, alpha = 1) => {
      ctx.fillStyle = css[token];
      ctx.globalAlpha = alpha;
    };
    const px = (x: number, y: number, width = 1, height = 1) => ctx.fillRect(Math.round(x), Math.round(y), width, height);
    const sprite = (x: number, y: number, pixels: readonly Px[], flip = 1) => {
      for (const [dx, dy] of pixels) px(x + dx * flip, y + dy);
    };

    ctx.globalAlpha = 1;
    ctx.drawImage(sky, 0, 0);

    if (night) {
      for (const star of stars) {
        ink(star.kind ? 'lamp' : 'sun', star.fade * (star.kind ? 0.95 : 0.5) * (0.55 + 0.45 * Math.sin(t * star.speed + star.phase)));
        px(star.x, star.y);
        if (star.kind === 2) {
          ctx.globalAlpha *= 0.4;
          sprite(star.x, star.y, CROSS);
        }
      }
      // A shooting star in most 7-second windows.
      const slot = Math.floor(t / 7);
      const p = (t - slot * 7 - noise(slot + 0.17) * 5) / 1.2;
      if (!still && noise(slot + 0.71) < 0.6 && p >= 0 && p <= 1) {
        const x = w * (0.3 + 0.65 * noise(slot + 0.37)) - p * 80;
        const y = 4 + noise(slot + 0.53) * sea * 0.35 + p * 34;
        const fade = p > 0.75 ? (1 - p) / 0.25 : 1;
        for (let k = 0; k < 14; k++) {
          ink(k ? 'sun' : 'lamp', fade * (1 - k / 14));
          px(x + k, y - k * 0.42);
        }
      }
    }

    ctx.globalAlpha = night ? 0.8 : 1;
    for (const cloud of clouds) ctx.drawImage(cloud.sprite, Math.round(wrap(cloud.x + t * cloud.speed, w + cloud.width + 20) - cloud.width - 10), cloud.y);

    if (!night) {
      ink('bird');
      for (const gull of gulls) {
        const gliding = Math.sin(t * 0.4 + gull.phase) > 0.3;
        const frame = gliding ? 1 : FLAP[Math.floor(t * 6 + gull.phase) % 4];
        sprite(wrap(gull.x0 + t * gull.speed, w + 50) - 25, gull.y + 2.5 * Math.sin(t * 0.9 + gull.phase), GULL[frame]);
      }
    }

    ctx.globalAlpha = 1;
    ctx.drawImage(back, 0, 0);
    if (night)
      village.forEach(([x, y], i) => {
        ink('lamp', noise(Math.floor(t * 1.5) * 7 + i) > 0.1 ? 0.85 : 0.25);
        px(x + 1, y - 2);
      });

    WAVES.forEach(([depth, speed, gap, length], row) => {
      const y = sea + depth;
      if (y >= h) return;
      ink('sea-light', depth > 11 ? 0.55 : 0.9);
      const count = Math.ceil(w / gap) + 2;
      for (let i = 0; i < count; i++) {
        const x = wrap(i * gap + noise(row * 50 + i) * gap * 0.6 + t * speed, count * gap) - gap;
        px(x, y, Math.max(1, length + Math.round(1.5 * Math.sin(t * 1.7 + i * 2.1 + row))), 1);
      }
    });

    if (night) {
      // The moon's path on the water.
      for (let k = 0; k < 8; k++) {
        const width = Math.round((7 - k * 0.6) * (0.55 + 0.45 * Math.sin(t * 1.9 + k * 1.7)));
        ink('sun', 0.5 - k * 0.04);
        if (width > 0) px(orbX - width / 2 + Math.sin(t * 0.8 + k) * 1.5, sea + 2 + k * 2, width, 1);
      }
    } else {
      // Sun glints, reshuffled three times a second.
      const slot = Math.floor(t * 3);
      ink('foam', 0.95);
      for (let k = 0; k < 9; k++) {
        const n = slot * 9 + k;
        if (noise(n + 0.5) < 0.4) continue;
        const depth = noise(n + 0.7);
        px(orbX + (noise(n + 0.1) - 0.5) * (10 + depth * 30), sea + 1 + depth * 15, noise(n + 0.9) > 0.6 ? 2 : 1, 1);
      }
    }

    // The sailboat tacks back and forth, with a wake that grows with its speed.
    const voyage = (t / 90) * TAU;
    const boatX = Math.round(boatLeft + (boatRight - boatLeft) * (0.5 - 0.5 * Math.cos(voyage)));
    const heading = Math.sin(voyage) >= 0 ? 1 : -1;
    const boatY = sea + (Math.floor(t * 1.6) % 2);
    for (let k = 1; k <= 1 + Math.round(Math.abs(Math.sin(voyage)) * 5); k++) {
      ink('foam', 0.8 * (1 - k / 7));
      px(boatX - heading * (6 + k * 2), boatY - 1 + (k % 2), 2, 1);
    }
    ink('boat');
    px(boatX - 7, boatY - 2, 15, 1);
    px(boatX - 6, boatY - 1, 13, 1);
    px(boatX - 4, boatY, 9, 1);
    px(boatX, boatY - 15, 1, 13);
    ink('sail');
    for (let k = 0; k < 11; k++) {
      const width = 1 + Math.floor(k * 0.55);
      px(heading > 0 ? boatX - width : boatX + 1, boatY - 14 + k, width, 1);
    }
    for (let k = 2; k < 8; k++) {
      const width = Math.floor(k * 0.6);
      px(heading > 0 ? boatX + 1 : boatX - width, boatY - 11 + k, width, 1);
    }
    ink('stripe');
    px(heading > 0 ? boatX - 2 : boatX + 1, boatY - 15, 2, 1);
    if (night) {
      ink('lamp');
      px(boatX, boatY - 16);
      ink('lamp', 0.3 + 0.15 * Math.sin(t * 5));
      px(boatX, sea + 3 + (Math.floor(t * 3) % 2), 1, 2);
    }

    const buoyX = shore - 18;
    const buoyY = sea + 5 + (Math.sin(t * 2.4) > 0 ? 0 : 1);
    ink('sea-light', 0.8);
    px(buoyX - 3, buoyY + 1, 7, 1);
    ink('stripe');
    px(buoyX - 1, buoyY - 3, 3, 4);
    ink('tower');
    px(buoyX - 1, buoyY - 2, 3, 1);
    ink('roof');
    px(buoyX, buoyY - 5, 1, 2);
    if (night && t % 2.5 < 0.4) {
      ink('lamp', 0.3);
      px(buoyX - 1, buoyY - 7, 3, 3);
      ink('lamp');
      px(buoyX, buoyY - 6);
    }

    // A dolphin leaps in most 13-second windows. Pixels under the waterline stay hidden.
    const leap = Math.floor(t / 13);
    const arc = (t - leap * 13 - noise(leap + 0.13) * 10) / 1.6;
    if (!still && noise(leap + 0.77) < 0.7 && arc >= 0 && arc <= 1) {
      const dir = noise(leap + 0.29) > 0.5 ? 1 : -1;
      const x0 = boatLeft + noise(leap + 0.53) * (boatRight - boatLeft);
      const x = x0 + dir * (16 * arc - 8);
      const y = sea + 2 - 40 * arc * (1 - arc);
      ink(night ? 'sea-light' : 'cliff');
      for (const [dx, dy] of DOLPHIN[arc < 0.4 ? 0 : arc < 0.6 ? 1 : 2]) if (Math.round(y + dy) < sea) px(x + dx * dir, y + dy);
      const splash = arc < 0.25 ? 1 - arc / 0.25 : arc > 0.8 ? (arc - 0.8) / 0.2 : 0;
      if (splash) {
        ink('foam', splash);
        sprite(x0 + (arc < 0.5 ? -8 : 8) * dir, sea, SPLASH);
      }
    }

    ctx.globalAlpha = 1;
    ctx.drawImage(front, 0, 0);

    const surge = 0.5 + 0.5 * Math.sin(t * 1.3);
    ink('foam', 0.9);
    px(shore - 3 - surge * 5, sea, 4 + Math.round(surge * 5), 1);
    ink('foam', 0.5);
    px(shore - 2 - (1 - surge) * 4, sea + 2, 3 + Math.round((1 - surge) * 4), 1);

    for (let k = 0; k < 6; k++) {
      const age = (t * 0.3 + k / 6) % 1;
      const size = age > 0.5 ? 2 : 1;
      ink(night ? 'sail' : 'far-shade', (1 - age) * (night ? 0.35 : 0.6));
      px(houseX + 7 + age * 10 + Math.sin(age * 7 + k) * 1.2, houseBase - 13 - age * 16, size, size);
    }

    // The lamp turns: a bright lens crosses the glass, and at night a beam sweeps the sea.
    const turn = (t / BEAM_TURN_S) * TAU;
    const facing = Math.sin(turn); // 1 when the light points at the viewer
    const side = Math.cos(turn); // -1 left, 1 right
    if (night) {
      ink('lamp', 0.18);
      px(houseX + 5, houseBase - 5, 4, 4);
      ink('lamp', 0.85 + 0.15 * Math.sin(t * 6 + 3 * Math.sin(t * 2.3)));
      px(houseX + 6, houseBase - 4, 2, 2);

      for (const fly of fireflies) {
        const glow = Math.sin(t * fly.blink + fly.phase);
        if (glow <= 0) continue;
        const x = fly.x + 5 * Math.sin(t * fly.drift + fly.phase);
        const y = fly.y + 2.5 * Math.sin(t * fly.drift * 1.7 + fly.phase * 2);
        ink('lamp', glow * 0.22);
        px(x - 1, y - 1, 3, 3);
        ink('lamp', glow);
        px(x, y);
      }

      const reach = Math.abs(side) * Math.max(towerX, w - towerX) * 1.1;
      const end = towerX + Math.sign(side) * reach;
      const drop = 5 * Math.abs(side);
      for (const spread of [2 + 15 * Math.abs(side), 1 + 6 * Math.abs(side)]) {
        ink('beam', 0.08 + 0.1 * Math.max(0, facing));
        ctx.beginPath();
        ctx.moveTo(towerX, lampY - 1);
        ctx.lineTo(end, lampY + drop - spread);
        ctx.lineTo(end, lampY + drop + spread);
        ctx.lineTo(towerX, lampY + 1);
        ctx.fill();
      }
      ink('lamp', 0.12);
      ctx.beginPath();
      ctx.arc(towerX, lampY, 6, 0, TAU);
      ctx.fill();
      if (facing > 0.75) {
        ink('beam', (facing - 0.75) * 2.4);
        ctx.beginPath();
        ctx.arc(towerX, lampY, 2 + (facing - 0.75) * 14, 0, TAU);
        ctx.fill();
      }
    }
    if (facing > -0.2) {
      ink(night ? 'beam' : 'foam', night ? 1 : 0.8);
      px(towerX - 0.5 + side * 1.6, gallery - 5, 1, 5);
    }
    ctx.globalAlpha = 1;
  };
}

export default function Scene({ className = '' }: { className?: string }) {
  const ref = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = ref.current;
    const ctx = canvas?.getContext('2d');
    const box = canvas?.parentElement;
    if (!canvas || !ctx || !box) return;
    const calm = window.matchMedia('(prefers-reduced-motion: reduce)');
    let paint: ReturnType<typeof buildScene> | null = null;
    let timer = 0;

    // Wall-clock time, so the boat and clouds carry on where they were after a reload.
    const frame = () => paint?.(ctx, calm.matches ? STILL_T : (Date.now() / 1000) % 86_400, calm.matches);
    const rebuild = () => {
      const dpr = window.devicePixelRatio || 1;
      const width = box.clientWidth * dpr;
      const height = box.clientHeight * dpr;
      if (!width || !height) return;
      // A whole number of device pixels per art pixel keeps every edge crisp.
      const scale = Math.max(2, Math.round(Math.min(width / ART_WIDTH, 5 * dpr)));
      canvas.width = Math.ceil(width / scale);
      canvas.height = Math.ceil(height / scale);
      canvas.style.width = `${(canvas.width * scale) / dpr}px`;
      canvas.style.height = `${(canvas.height * scale) / dpr}px`;
      const style = getComputedStyle(document.documentElement);
      const tone = Object.fromEntries(TOKENS.map((token) => [token, style.getPropertyValue(`--art-${token}`)])) as Record<Token, string>;
      paint = buildScene(canvas.width, canvas.height, document.documentElement.dataset.theme === 'dark', tone);
      frame();
    };
    const tick = () => {
      timer = window.setTimeout(tick, 1000 / FPS);
      if (!document.hidden) frame();
    };
    const restart = () => {
      window.clearTimeout(timer);
      if (calm.matches) frame();
      else tick();
    };

    // The first resize callback comes before the first paint, so the scene never shows up late.
    const resize = new ResizeObserver(rebuild);
    resize.observe(box);
    const theme = new MutationObserver(rebuild);
    theme.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    calm.addEventListener('change', restart);
    restart();
    return () => {
      window.clearTimeout(timer);
      resize.disconnect();
      theme.disconnect();
      calm.removeEventListener('change', restart);
    };
  }, []);

  return <canvas ref={ref} aria-hidden="true" className={className} style={{ imageRendering: 'pixelated' }} />;
}
