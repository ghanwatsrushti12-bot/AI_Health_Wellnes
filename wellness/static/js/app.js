/* Shared behaviour: API helper, toasts, confirm dialog, tabs, WhatsApp share, PWA install, suggestion toggles. */
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const csrf = () => ($('meta[name="csrf-token"]') || {}).content || "";

  window.api = async (url, options = {}) => {
    const res = await fetch(url, {
      credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf() },
      ...options,
    });
    let data = null;
    try { data = await res.json(); } catch (_) { /* non-JSON response */ }
    if (!res.ok) throw new Error((data && data.error) || "Something went wrong. Please try again.");
    return data;
  };

  window.toast = (msg, type = "info") => {
    const box = $(".flashes");
    const el = document.createElement("div");
    el.className = `toast toast-${type}`;
    el.textContent = msg;
    box.appendChild(el);
    if (type !== "error") setTimeout(() => el.remove(), 5500);
    el.addEventListener("click", () => el.remove());
  };
  $$(".toast").forEach((t) => t.addEventListener("click", () => t.remove()));

  const dialog = $("#confirm-dialog");
  window.askConfirm = (message) => new Promise((resolve) => {
    if (!dialog || typeof dialog.showModal !== "function") return resolve(window.confirm(message));
    $("#confirm-text").textContent = message;
    dialog.returnValue = "";
    dialog.addEventListener("close", () => resolve(dialog.returnValue === "ok"), { once: true });
    dialog.showModal();
  });

  // Forms with data-confirm ask first, then submit for real.
  document.addEventListener("submit", async (e) => {
    const form = e.target;
    if (form.dataset.confirm && !form.dataset.confirmed) {
      e.preventDefault();
      if (await askConfirm(form.dataset.confirm)) { form.dataset.confirmed = "1"; form.submit(); }
      return;
    }
    const btn = $('button[type="submit"]', form);
    if (btn && !e.defaultPrevented) setTimeout(() => { btn.disabled = true; }, 0); // block double submits
  });
  window.addEventListener("pageshow", () => $$('button[type="submit"][disabled]').forEach((b) => (b.disabled = false)));

  // Tabs (client-side panels)
  $$("[data-tab]").forEach((tab) => tab.addEventListener("click", () => {
    $$("[data-tab]").forEach((t) => t.classList.toggle("active", t === tab));
    $$("[data-panel]").forEach((p) => { p.hidden = p.dataset.panel !== tab.dataset.tab; });
  }));

  // WhatsApp share: native share sheet when available, otherwise the wa.me link in href.
  $$("[data-share]").forEach((a) => a.addEventListener("click", (e) => {
    if (!navigator.share) return;
    e.preventDefault();
    const d = document.body.dataset;
    navigator.share({ title: document.title, text: d.shareText, url: d.shareUrl }).catch(() => {});
  }));

  // PWA install
  let deferred = null;
  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault(); deferred = e;
    $$("[data-install]").forEach((b) => (b.hidden = false));
    $$("[data-install-help]").forEach((p) => (p.hidden = true));
  });
  $$("[data-install]").forEach((b) => b.addEventListener("click", async () => {
    if (!deferred) return;
    deferred.prompt(); await deferred.userChoice; deferred = null; b.hidden = true;
  }));
  if ("serviceWorker" in navigator && document.body.dataset.sw) {
    navigator.serviceWorker.register(document.body.dataset.sw).catch(() => {});
  }

  // Wellness suggestion Done/Save toggles
  $$("[data-sug]").forEach((btn) => btn.addEventListener("click", async () => {
    const on = btn.getAttribute("aria-pressed") !== "true";
    btn.disabled = true;
    try {
      const out = await api(`/api/suggestions/${btn.dataset.sug}`, { method: "PATCH", body: JSON.stringify({ [btn.dataset.field]: on }) });
      const isOn = btn.dataset.field === "done" ? out.done : out.saved;
      btn.setAttribute("aria-pressed", String(isOn));
      btn.classList.toggle("btn-primary", isOn); btn.classList.toggle("btn-ghost", !isOn);
      btn.textContent = btn.dataset.field === "done" ? (isOn ? "✓ Done today" : "Mark done") : (isOn ? "★ Saved" : "☆ Save");
    } catch (err) { toast(err.message, "error"); } finally { btn.disabled = false; }
  }));

  $$("[data-print]").forEach((b) => b.addEventListener("click", () => window.print()));
})();
