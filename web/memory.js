// Jarvis's notebook in the window:
//  - after each reply, ask the server if there is something to learn (shows "Learned: ..." when there is)
//  - a "Teach" button under each reply, to type the right answer yourself
//  - the Memory panel (button at the bottom of the sidebar): see, add and delete lessons and facts
import { toast } from "./toast.js";

const panel = document.getElementById("memory-panel");
const lists = { lessons: document.getElementById("mem-lessons"), about_me: document.getElementById("mem-facts") };

async function api(path, opts = {}) {
  const r = await fetch(path, { headers: { "Content-Type": "application/json" }, ...opts });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

// --- Learning on its own, after each reply ---
export async function afterReply(userText, before) {
  try {
    const { saved } = await api("/api/learn", {
      method: "POST", body: JSON.stringify({ user_text: userText, before }),
    });
    for (const item of saved) toast(`Learned: ${item.text}`, 5);
    if (saved.length && !panel.hidden) refresh();
  } catch { /* learning is a bonus: ignore problems */ }
}

// --- "Teach" under a reply: type what he should have said ---
export function addTeachButton(bubble, userText) {
  const btn = document.createElement("button");
  btn.className = "teach";
  btn.type = "button";
  btn.textContent = "Teach";
  btn.title = "Tell Jarvis what he should have said";
  btn.onclick = () => {
    btn.remove();
    const form = document.createElement("form");
    form.className = "teach-form";
    const box = document.createElement("input");
    box.placeholder = "What should he have said?";
    box.dir = "auto";
    const save = document.createElement("button");
    save.textContent = "Save";
    form.append(box, save);
    bubble.after(form);
    box.focus();
    form.onsubmit = async (e) => {
      e.preventDefault();
      const better = box.value.trim();
      if (!better) return form.remove();
      const text = `When the owner says something like "${userText.slice(0, 80)}", reply like: ${better}`;
      try {
        await api("/api/memory", { method: "POST", body: JSON.stringify({ kind: "lessons", text }) });
        toast("Learned. He'll use this from now on.");
      } catch (err) { toast(`Not saved: ${err.message}`); }
      form.remove();
    };
  };
  bubble.appendChild(btn);
}

// --- The Memory panel ---
document.getElementById("memory-btn").onclick = () => { panel.hidden = false; refresh(); };
document.getElementById("mem-close").onclick = () => { panel.hidden = true; };
panel.onclick = (e) => { if (e.target === panel) panel.hidden = true; };   // click outside closes it

document.getElementById("mem-add").onsubmit = async (e) => {
  e.preventDefault();
  const box = document.getElementById("mem-text");
  const kind = document.getElementById("mem-kind").value;
  if (!box.value.trim()) return;
  try {
    await api("/api/memory", { method: "POST", body: JSON.stringify({ kind, text: box.value }) });
    box.value = "";
    refresh();
  } catch (err) { toast(`Not saved: ${err.message}`); }
};

async function refresh() {
  const data = await api("/api/memory");
  for (const [kind, ul] of Object.entries(lists)) {
    ul.innerHTML = "";
    if (!data[kind].length) ul.innerHTML = '<li class="none">Nothing yet.</li>';
    for (const item of data[kind]) {
      const li = document.createElement("li");
      const span = document.createElement("span");
      span.textContent = item.text;
      span.dir = "auto";
      const del = document.createElement("button");
      del.textContent = "✕";
      del.title = "Forget this";
      del.onclick = async () => { await api(`/api/memory/${item.id}`, { method: "DELETE" }); refresh(); };
      li.append(span, del);
      ul.appendChild(li);
    }
  }
}
