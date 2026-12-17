// A small message that pops up at the bottom for a few seconds.
const box = document.getElementById("toast");
let timer = null;

export function toast(text, seconds = 3.5) {
  box.textContent = text;
  box.hidden = false;
  clearTimeout(timer);
  timer = setTimeout(() => { box.hidden = true; }, seconds * 1000);
}
