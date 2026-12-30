const { strict: assert } = require('node:assert');
const { score } = require('./green.js');

// Diamond rows have widths 1,3,...,29,...,3,1. The rectangle is 20 by 14.
const area = 2 * (14 ** 2) + 29;
const other = 20 * 14;
for (const mode of ['solo', 'match', 'dim']) {
  for (let threshold = 0; threshold <= 150; threshold++) {
    const hit = threshold < 130 ? area : 0;
    const extra = mode === 'solo' ? 0 : threshold < (mode === 'match' ? 130 : 60) ? other : 0;
    assert.deepEqual(score(mode, threshold), {
      hit, extra, missed: area - hit, overlap: hit / (area + extra)
    });
  }
}
console.log('All 453 combinations passed.');