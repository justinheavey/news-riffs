// Each camera button starts its own five-second take.
const player = document.querySelector("#landing");
const shots = document.querySelectorAll(".shots button");
shots.forEach(button => button.onclick = () => {
  shots.forEach(other => other.setAttribute("aria-pressed", String(button === other)));
  const path = "apollo/" + button.dataset.shot;
  player.poster = path + ".jpg";
  player.src = path + ".mp4";
  player.setAttribute("aria-label", "Silent lunar landing, " + button.textContent.trim());
  player.play().catch(() => { /* Native controls remain available. */ });
});

const choices = document.querySelectorAll(".edits button");
function compare(loose) {
  choices.forEach((button, i) => button.setAttribute("aria-pressed", String(i === Number(loose))));
  const rows = runCheck(loose);
  const misses = rows.filter(row => row.expected !== row.actual);
  const items = rows.map(row => {
    const item = document.createElement("code");
    const ok = row.expected === row.actual;
    item.textContent = (ok ? "✓ " : "× ") + row.input;
    item.classList.toggle("miss", !ok);
    item.title = "Original " + row.expected + " / edit " + row.actual;
    return item;
  });
  document.querySelector("#cases").replaceChildren(...items);
  document.querySelector("#matches").textContent =
    (rows.length - misses.length) + " of " + rows.length + " match. " +
    (misses.length ? "Global isFinite converts values first. Even null becomes zero."
                   : "Number.isFinite already checks the type.");
}
choices.forEach((button, i) => button.onclick = () => compare(i === 1));
compare(false);
GreenRiff.mount(document.querySelector("#pixels"));
