// The chat: sending messages, showing answers as they stream in, and the past-chats list.
import { setMood } from "./sphere.js";
import * as voice from "./voice.js";
import { hasFiles, takeFiles } from "./files.js";
import "./mic.js";   // the microphone buttons (they say "coming next" for now)
import * as memory from "./memory.js";   // learning: "Learned" toasts, Teach button, Memory panel

const $ = (id) => document.getElementById(id);
const list = $("chat-list"), messages = $("messages"), input = $("input"), send = $("send");

let currentId = null;   // null = a fresh chat that isn't saved until the first message
let busy = false;

async function api(path, opts = {}) {
  const r = await fetch(path, { headers: { "Content-Type": "application/json" }, ...opts });
  if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
  return r;
}

// A small "Copy" button in the corner of a message (shows when you hover over it).
function addCopyButton(bubble) {
  if (bubble.querySelector(".copy")) return;
  const btn = document.createElement("button");
  btn.className = "copy";
  btn.type = "button";
  btn.textContent = "Copy";
  btn.title = "Copy this message";
  btn.onclick = async () => {
    // only the message's own words (not the buttons)
    const text = [...bubble.childNodes].filter((n) => n.nodeType === 3).map((n) => n.data).join("").trim();
    try { await navigator.clipboard.writeText(text); } catch {
      const t = document.createElement("textarea");   // fallback if the clipboard is blocked
      t.value = text; document.body.appendChild(t); t.select(); document.execCommand("copy"); t.remove();
    }
    btn.textContent = "Copied";
    setTimeout(() => (btn.textContent = "Copy"), 1200);
  };
  bubble.appendChild(btn);
}

function addBubble(role, text) {
  messages.querySelector(".empty-hint")?.remove();
  const div = document.createElement("div");
  div.className = `msg ${role}`;
  div.dir = "auto";              // Arabic text flows right-to-left automatically
  div.textContent = text;
  if (role === "user" || text) addCopyButton(div);   // a reply still being written gets its button when done
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
  return div;
}

// --- Tool use: the server sends "\x1e{json}\x1f" inside the reply; we show a chip instead ---
const TOOL_START = "\x1e", TOOL_END = "\x1f";
const ICONS = { calculator: "🛠", clock: "🕒", units: "📏", "saved file": "💾", "file search": "🔎", pronunciation: "🗣" };

function chipRow(bubble) {   // the row of chips just above a reply
  let row = bubble.previousElementSibling;
  if (!row?.classList.contains("tool-chips")) {
    row = document.createElement("div");
    row.className = "tool-chips";
    bubble.before(row);
  }
  return row;
}

function addChip(bubble, ev) {
  const chip = document.createElement("span");
  chip.className = "tool-chip" + (ev.ok === false ? " failed" : "");
  const icon = ev.path || ev.tool === "save_file" ? "💾" : ICONS[ev.label] || "🛠";
  chip.textContent = ev.path ? `${icon} saved ${ev.path}` : `${icon} ${ev.label}${ev.ok === false ? " (failed)" : ""}`;
  if (ev.path) {
    const open = document.createElement("button");
    open.textContent = "Open folder";
    open.onclick = () => api("/api/open-outputs", { method: "POST" }).catch((e) => alert(e.message));
    chip.append(" ", open);
  }
  chipRow(bubble).appendChild(chip);
}

// Splits streamed text into normal words and tool markers (a marker may arrive in two pieces).
function makeSplitter(onTool) {
  let held = "";
  return (piece) => {
    let text = "", s = held + piece;
    held = "";
    while (s) {
      const a = s.indexOf(TOOL_START);
      if (a < 0) { text += s; break; }
      text += s.slice(0, a);
      const b = s.indexOf(TOOL_END, a);
      if (b < 0) { held = s.slice(a); break; }   // wait for the rest of the marker
      try { onTool(JSON.parse(s.slice(a + 1, b))); } catch { /* broken marker: skip it */ }
      s = s.slice(b + 1);
    }
    return text;
  };
}

// A saved reply may start with "[used: calculator, outputs\x.txt]": show it as chips again.
function addSavedReply(content) {
  const m = content.match(/^\[used: ([^\]\n]*)\]\n?/);
  const bubble = addBubble("assistant", m ? content.slice(m[0].length) : content);
  for (const item of m ? m[1].split(", ") : []) {
    const isPath = /[\\/]/.test(item);
    addChip(bubble, isPath ? { tool: "save_file", path: item } : { label: item });
  }
  return bubble;
}

function showEmpty() {
  messages.innerHTML = '<div class="empty-hint">Ask me anything. English, عربي, or Arabizi.</div>';
}

async function refreshList() {
  const chats = await (await api("/api/chats")).json();
  list.innerHTML = "";
  for (const c of chats) {
    const li = document.createElement("li");
    li.className = c.id === currentId ? "active" : "";
    li.title = c.title;
    const name = document.createElement("span");
    name.textContent = c.title;
    name.dir = "auto";
    const del = document.createElement("button");
    del.textContent = "✕";
    del.title = "Delete chat";
    del.onclick = async (e) => {
      e.stopPropagation();
      if (!confirm(`Delete "${c.title}"?`)) return;
      await api(`/api/chats/${c.id}`, { method: "DELETE" });
      if (c.id === currentId) newChat();
      refreshList();
    };
    li.append(name, del);
    li.onclick = () => openChat(c.id);
    list.appendChild(li);
  }
}

function newChat() {
  if (busy) return;
  voice.stop();
  currentId = null;
  showEmpty();
  refreshList();
  input.focus();
}

async function openChat(id) {
  if (busy) return;
  const chat = await (await api(`/api/chats/${id}`)).json();
  currentId = id;
  messages.innerHTML = "";
  for (const m of chat.messages) {
    if (m.role === "assistant") addSavedReply(m.content); else addBubble(m.role, m.content);
  }
  if (!chat.messages.length) showEmpty();
  refreshList();
  input.focus();
}

// His voice doesn't read the reply back: the server makes a short spoken version
// (an explanation for math, a summary for long answers, short replies as they are).
async function speakAbout(chatId) {
  try {
    const r = await api(`/api/chats/${chatId}/spoken`, { method: "POST", signal: controller?.signal });
    const reader = r.body.getReader();
    const decoder = new TextDecoder();
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      voice.feed(decoder.decode(value, { stream: true }));
    }
  } catch { /* no voice this time; the text is still on screen */ }
}

// Types the reply out at reading speed instead of dropping it all in at once.
// If a long reply is far ahead, it types faster so it never lags more than a few seconds.
const TYPE_SPEED = 30;   // letters per second
function makeTyper(bubble) {
  // One text node that only grows, so selecting and copying words works even while he types.
  const node = document.createTextNode("");
  bubble.appendChild(node);
  let target = "", shown = 0, done = false, last = performance.now(), finish;
  const finished = new Promise((r) => (finish = r));
  function tick(now) {
    const behind = target.length - shown;
    const rate = Math.max(TYPE_SPEED, behind / 4);
    const n = Math.floor(((now - last) / 1000) * rate);
    if (n > 0) {
      shown = Math.min(target.length, shown + n);
      node.data = target.slice(0, shown);
      messages.scrollTop = messages.scrollHeight;
      last = now;
    } else if (behind === 0) {
      last = now;
    }
    if (done && shown >= target.length) return finish();
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
  return {
    add(piece) { target += piece; },
    end() { done = true; return finished; },
    stop() { target = target.slice(0, shown); done = true; finish(); },   // keep only what is on screen
  };
}

// --- Stop button: the send arrow turns into a square while Jarvis is writing or talking ---
let controller = null, typer = null, stopped = false, bubble0 = null;

function showStop(on) {
  send.classList.toggle("stop", on);
  send.title = on ? "Stop (Esc)" : "Send (Enter)";
  send.innerHTML = on
    ? '<svg viewBox="0 0 24 24"><rect x="7" y="7" width="10" height="10" rx="2" fill="currentColor" stroke="none"/></svg>'
    : '<svg viewBox="0 0 24 24"><path d="M12 19V5M6 11l6-6 6 6" fill="none"/></svg>';
}

function setBusy(on) {
  busy = on;
  showStop(on || voice.isSpeaking());
  if (!on) watchVoice();
}

// After the writing is done he may still be talking: the stop square stays until he is quiet.
let watching = false;
function watchVoice() {
  if (watching || busy) return;
  watching = true;
  const timer = setInterval(() => {
    if (busy || !voice.isSpeaking()) {
      clearInterval(timer);
      watching = false;
      if (!busy) showStop(false);
    }
  }, 200);
}

function stopEverything() {
  if (!busy && !voice.isSpeaking()) return;
  stopped = true;
  controller?.abort();   // stops the writing (and the spoken-summary request)
  typer?.stop();         // the typing stops where it is
  voice.stop();          // the voice stops at once
  if (!busy) showStop(false);
}
send.addEventListener("click", (e) => {
  if (busy || voice.isSpeaking()) { e.preventDefault(); stopEverything(); }
});
document.addEventListener("keydown", (e) => { if (e.key === "Escape") stopEverything(); });

async function sendMessage(text) {
  setBusy(true);
  stopped = false;
  controller = new AbortController();
  voice.begin();   // stops any speech still playing; gets ready to speak the new reply
  const attachments = takeFiles();   // files added with "+", sent along with this message
  const before = [...messages.querySelectorAll(".msg.assistant")].pop()?.firstChild?.textContent || "";
  try {
    if (!currentId) currentId = (await (await api("/api/chats", { method: "POST" })).json()).id;
    const names = attachments.map((a) => a.name).join(", ");
    addBubble("user", text + (names ? `${text ? "\n" : ""}[attached: ${names}]` : ""));
    const bubble = addBubble("assistant", "");
    bubble0 = bubble;
    bubble.classList.add("pending");
    setMood("thinking");

    const r = await api(`/api/chats/${currentId}/message`, {
      method: "POST", body: JSON.stringify({ text, attachments }), signal: controller.signal,
    });
    const reader = r.body.getReader();
    const decoder = new TextDecoder();
    typer = makeTyper(bubble);
    const split = makeSplitter((ev) => addChip(bubble, ev));   // tool chips never reach the voice
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      const piece = split(decoder.decode(value, { stream: true }));
      if (piece) typer.add(piece);   // (the sphere stays still while he writes)
    }
    // The whole reply has arrived: he starts talking while the text is still typing out.
    const talking = voice.isOn() ? speakAbout(currentId) : null;
    await typer.end();
    bubble.classList.remove("pending");
    addCopyButton(bubble);
    memory.addTeachButton(bubble, text);   // "Teach" under the reply
    memory.afterReply(text, before);       // learns in the background if you corrected him
    await talking;
  } catch (e) {
    if (stopped) {
      typer?.stop();
      bubble0?.classList.remove("pending");
    } else {
      addBubble("assistant", `[Jarvis problem: ${e.message}]`);
    }
  } finally {
    if (!stopped) voice.finish();            // speak whatever is left of the reply
    if (!voice.isSpeaking()) setMood("idle"); // if he is still talking, voice.js sets idle later
    typer = null;
    setBusy(false);
    refreshList();
    input.focus();
  }
}

$("composer").onsubmit = (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if ((!text && !hasFiles()) || busy) return;   // a message can be just a file
  input.value = "";
  input.style.height = "auto";
  sendMessage(text);
};
input.addEventListener("keydown", (e) => {   // Enter sends, Shift+Enter makes a new line
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); $("composer").requestSubmit(); }
});
input.addEventListener("input", () => {
  input.style.height = "auto";
  input.style.height = Math.min(input.scrollHeight, 160) + "px";
});
$("new-chat").onclick = newChat;

newChat();   // every time Jarvis opens, it starts a new chat
