/* Chat UI for the rules-based assistant. */
(() => {
  const log = document.getElementById("chat-log");
  const form = document.getElementById("chat-form");
  const input = document.getElementById("chat-input");
  const typing = document.getElementById("typing");
  if (!log || !form) return;

  const bubble = (text, who, urgent) => {
    const row = document.createElement("div");
    row.className = `msg ${who}`;
    if (who === "bot") { const a = document.createElement("span"); a.className = "avatar"; a.textContent = "🤖"; row.appendChild(a); }
    const b = document.createElement("div");
    b.className = "bubble" + (urgent ? " urgent" : "");
    b.textContent = text; // textContent keeps user text inert
    row.appendChild(b);
    log.insertBefore(row, typing);
    row.scrollIntoView({ behavior: "smooth", block: "end" });
  };

  async function send(text) {
    text = text.trim();
    if (!text) return;
    bubble(text, "me");
    input.value = "";
    typing.hidden = false;
    typing.scrollIntoView({ block: "end" });
    try {
      const out = await api("/chat/send", { method: "POST", body: JSON.stringify({ message: text }) });
      bubble(out.answer, "bot", out.urgent);
    } catch (err) {
      bubble("Sorry, I couldn't answer that: " + err.message, "bot");
    } finally { typing.hidden = true; }
  }

  form.addEventListener("submit", (e) => { e.preventDefault(); send(input.value); });
  document.querySelectorAll("[data-q]").forEach((b) => b.addEventListener("click", () => send(b.dataset.q)));
  log.lastElementChild && window.scrollTo(0, document.body.scrollHeight);
})();
