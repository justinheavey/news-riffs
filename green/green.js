/* A tiny graphics experiment. No images, downloads or libraries. */
(function () {
  'use strict';
  const W = 80, H = 44;
  const dark = [27, 34, 45], mint = [55, 226, 96], moss = [55, 156, 96];

  // The selector only sees RGB. Geometry is reserved for drawing and scoring.
  function select([r, g, b], cutoff) {
    return g - Math.max(r, b) > cutoff;
  }

  function score(mode, cutoff, plot) {
    let hit = 0, extra = 0, missed = 0;
    for (let y = 0; y < H; y++) {
      for (let x = 0; x < W; x++) {
        const target = Math.abs(x - 22) + Math.abs(y - 21) <= 14;
        const decoy = mode !== 'solo' && x >= 49 && x < 69 && y >= 15 && y < 29;
        const pixel = target ? mint : decoy ? (mode === 'match' ? mint : moss) : dark;
        const picked = select(pixel, cutoff);
        if (picked && target) hit++;
        if (picked && !target) extra++;
        if (!picked && target) missed++;
        if (plot) plot(x, y, pixel, target, picked);
      }
    }
    return { hit, extra, missed, overlap: hit / (hit + extra + missed) };
  }

  function mount(element) {
    const root = element.shadowRoot || element.attachShadow({ mode: 'open' });
    root.innerHTML = `
      <style>
        :host {display:block}
        * {box-sizing:border-box}
        section {color:#fffdf5;background:#191b1c;padding:clamp(12px, 3%, 22px);border-radius:14px;
                 font:15px/1.35 system-ui,sans-serif;color-scheme:dark;container-type:inline-size}
        h2,p,figure,fieldset {margin:0}
        h2 {font-size:clamp(18px,4.4cqi,26px);line-height:1.15;letter-spacing:-.03em}
        fieldset {display:flex;gap:4px;padding:0;border:none;min-width:0;margin-top:14px}
        button {flex:1;border:1px solid #455469;color:inherit;background:transparent;
                font:600 13px/1.2 system-ui;border-radius:6px;padding:9px 2px;cursor:pointer}
        button[aria-pressed=true] {background:#c7f89a;border-color:#c7f89a;color:#172210}
        :focus-visible {outline:3px solid #ffd26b;outline-offset:2px}
        .pair {display:grid;grid-template-columns:1fr 1fr;gap:9px;margin:13px 0}
        figcaption {font-size:12px;color:#c4cbd5;font-weight:600;margin-bottom:5px}
        canvas {display:block;width:100%;aspect-ratio:80/44;image-rendering:pixelated;border-radius:5px}
        label,.stats {display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:14px}
        input {margin:4px 0 9px;width:100%;accent-color:#c7f89a;cursor:pointer;height:22px}
        b,output {font-variant-numeric:tabular-nums;color:#c7f89a}
        .stats {border-top:1px solid #384251;padding-top:10px;flex-wrap:wrap}
        .stats b {font-size:18px}
        p {margin-top:7px;font-size:14px;color:#d0d7e1}
        @container (max-width:380px) {button,figcaption {font-size:12px}.stats {font-size:12px;gap:4px}.stats b {font-size:15px}}
      </style>
      <section aria-label="Pixel color experiment">
        <h2>Can color alone find the diamond?</h2>
        <fieldset aria-label="Select a scene">
          <button type="button" data-mode="solo">Diamond only</button>
          <button type="button" data-mode="match">Same green</button>
          <button type="button" data-mode="dim">Darker decoy</button>
        </fieldset>
        <div class="pair">
          <figure><figcaption>Input pixels</figcaption><canvas aria-label="Synthetic scene"></canvas></figure>
          <figure><figcaption>Selected pixels</figcaption><canvas aria-label="Mask from color alone"></canvas></figure>
        </div>
        <label for="cutoff">Minimum green advantage <output id="value"></output></label>
        <input id="cutoff" type="range" min="0" max="150" value="35" aria-describedby="value">
        <div aria-live="polite" aria-atomic="true">
          <div class="stats"><span><b id="overlap"></b> overlap</span><span><b id="extra"></b> extra</span><span><b id="miss"></b> missed</span></div>
          <p></p>
        </div>
      </section>`;

    const get = selector => root.querySelector(selector);
    const buttons = [...root.querySelectorAll('button')];
    const [scene, mask] = [...root.querySelectorAll('canvas')].map(canvas => {
      canvas.width = W;
      canvas.height = H;
      return canvas.getContext('2d');
    });
    const slider = get('input');
    let mode = 'match';

    function draw() {
      const cutoff = Number(slider.value);
      get('#value').textContent = '> ' + cutoff;
      buttons.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.mode === mode)));
      const result = score(mode, cutoff, (x, y, pixel, target, picked) => {
        scene.fillStyle = 'rgb(' + pixel.join(',') + ')';
        scene.fillRect(x, y, 1, 1);
        const stripes = (x + y) % 5 < 2;
        mask.fillStyle = !picked ? '#1b222d' : target ? '#c7f89a' : stripes ? '#ff9c69' : '#a44021';
        mask.fillRect(x, y, 1, 1);
      });
      get('#overlap').textContent = (100 * result.overlap).toFixed(1) + '%';
      get('#extra').textContent = result.extra;
      get('#miss').textContent = result.missed;
      get('p').textContent = result.missed
        ? 'The cutoff excluded the entire diamond. Move it below 130.'
        : mode === 'solo' ? 'Perfect on one shape. Now try adding a rectangle of the same green.'
        : mode === 'match' ? 'The striped rectangle fools the rule. Both shapes have identical color, so no cutoff separates them.'
        : result.extra ? 'The rectangle is darker. Try moving the cutoff up to 60.'
        : 'The darker rectangle drops out. Green must beat both red and blue by more than the cutoff.';
    }

    buttons.forEach(b => b.onclick = () => { mode = b.dataset.mode; draw(); });
    slider.oninput = draw;
    draw();
  }

  if (typeof module !== 'undefined' && module.exports) module.exports = { select, score };
  else window.GreenRiff = { mount, score };
})();