// The chat: sending messages, showing answers as they stream in, and the past-chats list.
import { setMood, pulse } from "./sphere.js";

const $ = (id) => document.getElementById(id);
const list = $("chat-list"), messages = $("messages"), input = $("input"), send = $("send");

let currentId = null;   // null = a fresh chat that isn't saved until the first message
let busy = false;

async function api(path, opts = {}) {
  const r = await fetch(path, { headers: { "Content-Type": "application/json" }, ...opts });
  if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
  return r;
}

function addBubble(role, text) {
  messages.querySelector(".empty-hint")?.remove();
  const div = document.createElement("div");
  div.className = `msg ${role}`;
  div.dir = "auto";              // Arabic text flows right-to-left automatically
  div.textContent = text;
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
  return div;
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
  for (const m of chat.messages) addBubble(m.role, m.content);
  if (!chat.messages.length) showEmpty();
  refreshList();
  input.focus();
}

async function sendMessage(text) {
  busy = true;
  send.disabled = true;
  try {
    if (!currentId) currentId = (await (await api("/api/chats", { method: "POST" })).json()).id;
    addBubble("user", text);
    const bubble = addBubble("assistant", "");
    bubble.classList.add("pending");
    setMood("thinking");

    const r = await api(`/api/chats/${currentId}/message`, {
      method: "POST", body: JSON.stringify({ text }),
    });
    const reader = r.body.getReader();
    const decoder = new TextDecoder();
    let first = true;
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      const piece = decoder.decode(value, { stream: true });
      if (first) { setMood("talking"); first = false; }
      bubble.textContent += piece;
      pulse(piece.length);
      messages.scrollTop = messages.scrollHeight;
    }
    bubble.classList.remove("pending");
  } catch (e) {
    addBubble("assistant", `[Jarvis problem: ${e.message}]`);
  } finally {
    setMood("idle");
    busy = false;
    send.disabled = false;
    refreshList();
    input.focus();
  }
}

$("composer").onsubmit = (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!text || busy) return;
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
