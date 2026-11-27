/* Dashboard: notification bell panel. */
(() => {
  const bell = document.querySelector("[data-bell]");
  if (!bell) return;
  const panel = bell.parentElement.querySelector(".bell-panel");
  const set = (open) => { panel.hidden = !open; bell.setAttribute("aria-expanded", String(open)); };
  bell.addEventListener("click", (e) => { e.stopPropagation(); set(panel.hidden); });
  document.addEventListener("click", (e) => { if (!panel.contains(e.target)) set(false); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") set(false); });
})();
