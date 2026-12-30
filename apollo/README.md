# One lunar landing, two camera angles

[![A warm view of the lander](a.jpg)](a.mp4) [![A cool side view of the same lander](b.jpg)](b.mp4)

[Play A](a.mp4) · [Play B](b.mp4)

How much of a shot can you change without rebuilding the set? Watch the shadow under the lander. In A the camera moves in under warm light. In B it tracks from the side as the light switches direction. Both shots use the same 65 meshes and landing animation.

## Try it

Run this in a terminal from the repository root with Blender on your PATH. Tested with Blender 5.3.1.

```sh
blender --background --factory-startup --python-exit-code 1 --python apollo/build_stage.py -- --out lunar-demo
```

Open `lunar-demo/a.png` and `b.png` to compare frame 25. Open either generated `.blend` file to edit the model, lights or camera. The script requires a fresh background session and refuses an existing output folder.

- **Go wider.** Replace `--out lunar-demo` with `--out lunar-wide --lens 32`. Only camera A changes.
- **Make movies.** With FFmpeg and its libx264 encoder on your PATH, use `--out lunar-films --movies` for both MP4s and their PNG sequences.

## What this tests

Each silent clip runs five seconds at 480 × 270 and 10 fps. The script compares mesh geometry and local transforms between passes and saves `summary.json`. A fresh CPU build reproduced the original frame 25 pixels for both shots.

[NVlabs’ Nanolize](https://github.com/NVlabs/nanolize) inspired this small experiment. The script generates its own models and textures locally. It uses keyframed motion, with no paid API or external assets. This stylized study makes no claim about historical accuracy, production quality or equivalent costs.