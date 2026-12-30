# Can we drop the type check?

The original function accepts finite numbers. JavaScript’s `Number.isFinite` already rejects other types. Try replacing the whole function with the built-in, then see what happens when you drop `Number.` too.

## Run it

From the repository root, run this in a terminal with Node.js installed. No packages or network access are needed.

```sh
node one-line/check.js
```

The table compares both candidates with the original across 12 synthetic inputs. The shorter version matches all 12. Global `isFinite` converts inputs to numbers first, so it also accepts `"42"`, `""`, `null`, `false`, and `[1]`. The process exits with a failure code if either mismatch count changes.

In a browser, load `one-line/check.js` as a script. Call `window.runCheck()` for the shorter version or `window.runCheck(true)` for the loose version. Each row contains the input label, the original result (`expected`), and the candidate result (`actual`).

## Where the idea came from

[NVIDIA’s Nanolize](https://github.com/NVlabs/nanolize) got us interested in checking that a shorter program still behaves the same way. This example runs independently of Nanolize. Passing these examples gives evidence for these cases only.
