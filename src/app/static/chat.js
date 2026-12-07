const messagesEl = document.getElementById("messages");
const form = document.getElementById("form");
const input = document.getElementById("input");
const sendBtn = document.getElementById("send");
const newChatBtn = document.getElementById("new-chat");

let sessionId = null;
let finished = false;

function addMessage(text, role) {
  const el = document.createElement("div");
  el.className = `msg ${role}`;
  el.textContent = text;
  messagesEl.appendChild(el);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return el;
}

function setBusy(busy) {
  input.disabled = busy || finished;
  sendBtn.disabled = busy || finished;
  if (!busy && !finished) input.focus();
}

async function send(text) {
  addMessage(text, "user");
  setBusy(true);
  const typing = addMessage("Agent is typing...", "agent typing");
  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, session_id: sessionId }),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Request failed (${res.status})`);
    }
    const data = await res.json();
    sessionId = data.session_id;
    typing.remove();
    addMessage(data.reply, "agent");
    if (!data.conversation) {
      finished = true;
      addMessage("Conversation finished. Click \"New chat\" to start again.", "system");
    }
  } catch (e) {
    typing.remove();
    addMessage(e.message, "error");
  } finally {
    setBusy(false);
  }
}

async function startChat() {
  sessionId = null;
  finished = false;
  messagesEl.innerHTML = "";
  setBusy(true);
  try {
    const res = await fetch("/api/session", { method: "POST" });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Request failed (${res.status})`);
    }
    const data = await res.json();
    sessionId = data.session_id;
    addMessage(data.reply, "agent");
  } catch (e) {
    addMessage(e.message, "error");
  } finally {
    setBusy(false);
  }
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!text) return;
  input.value = "";
  send(text);
});
newChatBtn.addEventListener("click", startChat);

startChat();
