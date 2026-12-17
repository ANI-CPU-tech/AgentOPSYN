// 5.3: a small, safe reader for AI answers. It makes data, never HTML, so
// outside text stays escaped by React.

export type Inline = { t: 'text'; v: string } | { t: 'bold'; v: string } | { t: 'code'; v: string } | { t: 'cite'; id: string };
export type Block = { kind: 'p' | 'li' | 'h'; parts: Inline[] };

const INLINE = /(\*\*[^*\n]+\*\*|`[^`\n]+`|\[S\d{1,3}\])/g;

export function inline(text: string): Inline[] {
  const parts: Inline[] = [];
  for (const piece of text.split(INLINE)) {
    if (!piece) continue;
    if (/^\[S\d{1,3}\]$/.test(piece)) parts.push({ t: 'cite', id: piece.slice(1, -1) });
    else if (piece.startsWith('**') && piece.endsWith('**') && piece.length > 4) parts.push({ t: 'bold', v: piece.slice(2, -2) });
    else if (piece.startsWith('`') && piece.endsWith('`') && piece.length > 2) parts.push({ t: 'code', v: piece.slice(1, -1) });
    else parts.push({ t: 'text', v: piece });
  }
  return parts;
}

export function blocks(answer: string): Block[] {
  const out: Block[] = [];
  let paragraph: string[] = [];
  const flush = () => {
    if (paragraph.length) out.push({ kind: 'p', parts: inline(paragraph.join('\n')) });
    paragraph = [];
  };
  for (const line of answer.replace(/\r\n?/g, '\n').split('\n')) {
    const item = /^\s*(?:[-*•]|\d+[.)])\s+(.*)$/.exec(line);
    const heading = /^\s*#{1,6}\s+(.*)$/.exec(line);
    if (item) {
      flush();
      out.push({ kind: 'li', parts: inline(item[1]) });
    } else if (heading) {
      flush();
      out.push({ kind: 'h', parts: inline(heading[1]) });
    } else if (!line.trim()) {
      flush();
    } else {
      paragraph.push(line);
    }
  }
  flush();
  return out;
}

/** Only web links open; anything else (javascript:, data:) is dropped. */
export const safeUrl = (url: string | null | undefined) => (url && /^https?:\/\//i.test(url.trim()) ? url.trim() : null);
