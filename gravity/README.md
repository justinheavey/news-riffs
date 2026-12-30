# Same drop, different gravity

Open [the demo](https://justinheavey.github.io/news-riffs/gravity/) and press **Drop both**. Save [index.html](index.html) on its own and it still works offline.

## Make a planet in a minute

In a text editor, open the saved file. Change the Moon’s acceleration from `1.62` to `3.71` and its label from `Moon` to `Mars`. Save and refresh. Predict the order of the three landing times before comparing them.

The two balls start at rest, with constant downward acceleration and no air resistance. After `t` seconds a ball has fallen `g × t² / 2` metres. The time to hit the floor is `sqrt(2 × height / g)`. At 10 metres the rounded times are 1.43 s on Earth and 3.51 s on the Moon. The animation uses a shared clock, and the displayed times stop at the calculated impact. With reduced motion enabled the final state appears immediately.

[PixelWorld](https://arxiv.org/abs/2612.47147) asked what happens when models write code to simulate and draw motion. This hand-built browser sketch borrows the idea of a visible rule. It uses ordinary HTML elements and makes no claim about model performance.
