// Self-check for src/lib/answer.ts (5.3). Run: node scripts/check-answer.mjs (Node 22.18+).
import assert from 'node:assert/strict';
import { blocks, inline, safeUrl } from '../src/lib/answer.ts';

assert.deepEqual(inline('Pods fail [S2] after **deploy** of `api`'), [
  { t: 'text', v: 'Pods fail ' },
  { t: 'cite', id: 'S2' },
  { t: 'text', v: ' after ' },
  { t: 'bold', v: 'deploy' },
  { t: 'text', v: ' of ' },
  { t: 'code', v: 'api' },
]);
// Outside text stays text: no tag is turned into markup.
assert.deepEqual(inline('<img src=x onerror=alert(1)>'), [{ t: 'text', v: '<img src=x onerror=alert(1)>' }]);
const b = blocks('## Cause\nThe disk is full [S1].\n\n- Free space\n2. Restart');
assert.deepEqual(b.map((x) => x.kind), ['h', 'p', 'li', 'li']);
assert.equal(safeUrl('javascript:alert(1)'), null);
assert.equal(safeUrl(' https://github.com/a '), 'https://github.com/a');
console.log('answer: ok');
