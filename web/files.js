// The "+" button: attach files to your next message.
// Each file is sent to the server (/api/extract), which reads its text. The file shows as a
// small "chip" above the typing box; its text goes to Jarvis with your next message.
import { toast } from "./toast.js";

const plus = document.getElementById("plus");
const menu = document.getElementById("plus-menu");
const picker = document.getElementById("file-picker");
const chips = document.getElementById("chips");

let attached = [];   // [{ name, text }] waiting to be sent with the next message

// --- The dropdown ---
plus.onclick = (e) => { e.stopPropagation(); menu.hidden = !menu.hidden; };
document.addEventListener("click", () => { menu.hidden = true; });
document.getElementById("add-files").onclick = () => { menu.hidden = true; picker.click(); };
document.addEventListener("keydown", (e) => {   // Ctrl+U opens the file picker
  if (e.ctrlKey && e.key.toLowerCase() === "u") { e.preventDefault(); picker.click(); }
});

picker.onchange = async () => {
  for (const file of picker.files) await addFile(file);
  picker.value = "";   // so picking the same file again still works
};

async function addFile(file) {
  const chip = makeChip(file.name);
  try {
    const r = await fetch("/api/extract", {
      method: "POST",
      headers: { "X-Filename": encodeURIComponent(file.name) },
      body: file,
    });
    if (!r.ok) throw new Error(await r.text());
    const info = await r.json();
    if (info.kind === "text") {
      const item = { name: info.name, text: info.text };
      attached.push(item);
      chip.querySelector("button").onclick = () => { attached = attached.filter((a) => a !== item); chip.remove(); };
      if (info.cut) toast(`${info.name}: ${info.note}`);
    } else {
      chip.classList.add("warn");   // shown, but Jarvis can't read it yet
      toast(`${info.name}: ${info.note}`, 5);
    }
  } catch (e) {
    chip.remove();
    toast(`Could not attach ${file.name}: ${e.message}`, 5);
  }
}

function makeChip(name) {
  const chip = document.createElement("div");
  chip.className = "chip";
  const label = document.createElement("span");
  label.textContent = "📄 " + name;
  label.title = name;
  const x = document.createElement("button");
  x.type = "button";
  x.textContent = "✕";
  x.title = "Remove";
  x.onclick = () => chip.remove();
  chip.append(label, x);
  chips.appendChild(chip);
  return chip;
}

// --- Used by chat.js ---
export function hasFiles() { return attached.length > 0; }

// Hand over the attached files for this message, and empty the list.
export function takeFiles() {
  const out = attached;
  attached = [];
  chips.innerHTML = "";
  return out;
}
