/* Lightweight SVG charts drawn from the JSON in #chart-data. No libraries. */
(() => {
  const node = document.getElementById("chart-data");
  if (!node) return;
  const data = JSON.parse(node.textContent);
  const NS = "http://www.w3.org/2000/svg";
  const W = 320, H = 160, L = 30, R = 10, T = 12, B = 26;
  const MOOD_FACES = { 5: "😊", 4: "🙂", 3: "😐", 2: "😟", 1: "😢" };

  const el = (tag, attrs, text) => {
    const e = document.createElementNS(NS, tag);
    Object.entries(attrs || {}).forEach(([k, v]) => e.setAttribute(k, v));
    if (text !== undefined) e.textContent = text;
    return e;
  };
  const svg = (label) => el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": label });
  const xAt = (i, n) => L + (n === 1 ? (W - L - R) / 2 : (i * (W - L - R)) / (n - 1));

  function empty(box, msg) { box.textContent = msg; box.classList.add("muted"); }

  function line(box, pts, { min, max, ticks, face, color = "#6554D9", label }) {
    const s = svg(label), n = pts.length, y = (v) => T + (1 - (v - min) / (max - min)) * (H - T - B);
    for (let t = min; t <= max; t += ticks) {
      s.appendChild(el("line", { x1: L, x2: W - R, y1: y(t), y2: y(t), stroke: "#E3EAF6" }));
      s.appendChild(el("text", { x: 0, y: y(t) + 5, "font-size": face ? 14 : 10 }, face ? MOOD_FACES[t] || "" : String(t)));
    }
    pts.forEach((p, i) => s.appendChild(el("text", { x: xAt(i, n), y: H - 8, "text-anchor": "middle" }, p.label)));
    const have = pts.map((p, i) => ({ ...p, i })).filter((p) => p.value !== null);
    if (have.length > 1) s.appendChild(el("polyline", { points: have.map((p) => `${xAt(p.i, n)},${y(p.value)}`).join(" "), fill: "none", stroke: color, "stroke-width": 3, "stroke-linejoin": "round", "stroke-linecap": "round" }));
    have.forEach((p) => s.appendChild(el("circle", { cx: xAt(p.i, n), cy: y(p.value), r: 5, fill: "#fff", stroke: color, "stroke-width": 3 })));
    box.replaceChildren(s);
  }

  function bars(box, pts, label) {
    const s = svg(label), n = pts.length, max = Math.max(1, ...pts.map((p) => p.value));
    const slot = (W - L - R) / n, bw = Math.min(28, slot * 0.6);
    pts.forEach((p, i) => {
      const h = (p.value / max) * (H - T - B), x = L + i * slot + (slot - bw) / 2;
      s.appendChild(el("rect", { x, y: H - B - h, width: bw, height: Math.max(h, p.value ? 2 : 0), rx: 6, fill: "#8272E9" }));
      if (p.value) s.appendChild(el("text", { x: x + bw / 2, y: H - B - h - 4, "text-anchor": "middle" }, String(p.value)));
      s.appendChild(el("text", { x: x + bw / 2, y: H - 8, "text-anchor": "middle" }, p.label));
    });
    box.replaceChildren(s);
  }

  document.querySelectorAll("[data-chart]").forEach((box) => {
    const name = box.dataset.chart;
    if (name === "mood" && data.mood) {
      if (!data.mood.some((d) => d.score !== null)) return empty(box, "No moods recorded this week. Save one in the Mood tab.");
      line(box, data.mood.map((d) => ({ label: d.label, value: d.score })), { min: 1, max: 5, ticks: 1, face: true, label: "Mood over the last 7 days" });
    } else if (name === "symptoms" && data.symptoms) {
      bars(box, data.symptoms.map((d) => ({ label: d.label, value: d.count })), "Symptom entries per day");
    } else if (name === "score" && data.score) {
      line(box, data.score.map(([l, v]) => ({ label: l.slice(0, 6), value: v })), { min: 0, max: 100, ticks: 25, color: "#2FA36B", label: "Wellness score history" });
    } else if (name === "trend" && data.trend) {
      bars(box, data.trend.map(([l, v]) => ({ label: l.slice(0, 6), value: v })), "Symptom entries over time");
    }
  });
})();
