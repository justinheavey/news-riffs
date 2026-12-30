(() => {
  "use strict";
  const original = v => typeof v === "number" && Number.isFinite(v);
  const cases = [
    ["0", 0], ["-3.5", -3.5], ["42", 42],
    ["NaN", NaN], ["Infinity", Infinity], ["-Infinity", -Infinity],
    ["undefined", undefined], ['"42"', "42"], ['""', ""],
    ["null", null], ["false", false], ["[1]", [1]]
  ];

  function runCheck(useLoose = false) {
    const candidate = useLoose ? globalThis.isFinite : Number.isFinite;
    return cases.map(([input, value]) => ({
      input, expected: original(value), actual: candidate(value)
    }));
  }

  if (typeof window !== "undefined") window.runCheck = runCheck;
  if (typeof module !== "undefined" && module.exports) {
    module.exports = runCheck;
    if (require.main !== module) return;
    const strict = runCheck();
    const loose = runCheck(true);
    console.table(strict.map(({ input, expected, actual }, i) => ({
      input, original: expected, "Number.isFinite": actual, isFinite: loose[i].actual
    })));
    const mismatches = rows => rows.filter(r => r.actual !== r.expected).length;
    const good = mismatches(strict);
    const bad = mismatches(loose);
    console.log(`Number.isFinite matched ${strict.length - good}/${strict.length}. Global isFinite differed on ${bad}.`);
    if (good !== 0 || bad !== 5) process.exitCode = 1;
  }
})();
