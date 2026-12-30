# Can color alone find the diamond?

Open `index.html` directly in your browser. No build, network connection or dependencies are needed.

1. Select **Diamond only**. At the starting cutoff of 35, all 421 diamond pixels are selected.
2. Select **Same green**. A rectangle adds 280 unwanted pixels. Try every cutoff. The colors match exactly, so the rule either selects both shapes or misses both.
3. Select **Darker decoy**. A cutoff from 60 through 129 isolates the diamond. At 130 the diamond disappears too.

## How it works

The program draws its own 80 × 44 pixel scene. The selector keeps a pixel only when green exceeds the larger of red and blue by more than the slider value. The diamond’s green advantage is 130. The darker rectangle’s is 60.

Overlap is the intersection divided by the union of selected and target pixels. The same-green example scores 421 / (421 + 280) = 60.1%. Stripes mark false positives after scoring. The selector never sees shape labels.

Run `node check.js` with Node.js to check all 453 scene and cutoff combinations against independent area counts. To embed the demo, load `green.js` as a classic script and call `GreenRiff.mount(element)` on an empty div.

## Inspiration and limits

[Kanaley et al., Plant Methods (2025)](https://doi.org/10.1186/s13007-025-01376-7) inspired a question about how well a familiar rule holds up when the scene changes. This is an original toy graphics experiment with invented colors and shapes. It uses no paper data, figures, models or code. The score describes only these drawn pixels.