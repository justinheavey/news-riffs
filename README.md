# News Riffs

**[Play all four experiments →](https://justinheavey.github.io/news-riffs/)**

We read a story and ask, “Could we build that?” Here are the small experiments that came out of those conversations. Each one links back to the people who sparked it and includes the code to make it your own.

[![The lunar landing from the warm approach camera](apollo/a.jpg)](https://justinheavey.github.io/news-riffs/#apollo)

## Start with one change

| Try it in the browser | What to change | Code and notes | What sparked it |
| --- | --- | --- | --- |
| [One Moon, two takes](https://justinheavey.github.io/news-riffs/#apollo) | Switch cameras. Look where the lander’s shadow falls. | [Blender set](apollo/) | [NVlabs’ Apollo 11 example](https://github.com/NVlabs/nanolize) |
| [Race the Moon](https://justinheavey.github.io/news-riffs/#gravity) | Double the height and predict the time to land. | [One HTML file](gravity/) | [PixelWorld](https://arxiv.org/abs/2612.47147) |
| [Green is tricky](https://justinheavey.github.io/news-riffs/#green) | Give two shapes the same green. Can a color rule tell them apart? | [Pixel selector](green/) | [Kanaley et al. on drone imagery](https://doi.org/10.1186/s13007-025-01376-7) |
| [One cut too far](https://justinheavey.github.io/news-riffs/#one-line) | Drop `Number.` and see which answers change. | [12 test cases](one-line/) | [Nanolize](https://github.com/NVlabs/nanolize) |

**First time editing code?** On [the gravity demo](https://justinheavey.github.io/news-riffs/#gravity), choose **Save the demo**. Open the saved HTML file in a text editor. Change `1.62` to `3.71` and the label `Moon` to `Mars`. Save it and open it in a browser. You just made your own version.

## Run everything locally

Choose **Code → Download ZIP** above, extract it, and open `index.html` in your browser. The demos work offline. There’s no sign-up, install, build step or API key. Rebuilding the 3D scene from scratch takes Blender. The [Apollo notes](apollo/) cover that optional step.

To check the color and JavaScript examples in a terminal, run `node green/check.js` and `node one-line/check.js` from the repository root. Both work with Node.js alone.

## Add a riff

Give it a folder and a short README. Link the original work, ask one question, show a small change people can try, and describe the result and its limits. Failures count. Add a row above and an article with a matching anchor in [index.html](index.html). Keep the inputs shareable and the example easy to run.

The original code, text and previews here are available under the [MIT license](LICENSE). You can use, change and share them with the license notice. Linked work belongs to its respective authors.
