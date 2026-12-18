// The controls and colours of the interactive figures (Observable JS), in the style of the
// course sites (ocourses/ocots-site): a slider coupled with a text field and step buttons,
// play/pause, reset; numbers written with a fixed number of significant digits and a true
// minus sign. Colours are the tokens of the theme, read again when the reader switches
// between light and dark.
//
//   import { range, format, colours, scheme } from "./design-tokens/assets/ocots-interactive.js"
//   viewof u = range([0, 1], { step: 0.05, value: 0.5, label: tex`u`, play: true })
//   theme = scheme()                        // "light" or "dark", and at each change
//   c = (theme, colours("series-1", "series-ink"))

// A number for the reader: `digits` significant digits, "−" for minus.
export function format(value, digits = 3) {
  const v = Number(Number(value).toPrecision(digits));
  return String(Object.is(v, -0) ? 0 : v).replace("-", "−");
}

function parse(text) {
  return Number(String(text).trim().replace(",", ".").replace("−", "-"));
}

function el(tag, attrs = {}, children = []) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") e.className = v; else e.setAttribute(k, v);
  }
  for (const c of [].concat(children)) e.append(c);
  return e;
}

// A slider, a field and its step buttons, and optionally play/pause; reset always.
export function range([min, max], { step = (max - min) / 100, value = min, label = "",
  digits = 3, unit = "", play = false, interval = 150 } = {}) {
  const snap = (v) => {
    const k = Math.round((Math.min(max, Math.max(min, v)) - min) / step);
    return Number((min + k * step).toPrecision(12));
  };
  const initial = snap(value);
  const slider = el("input", { type: "range", min, max, step, "aria-label": "value" });
  const field = el("input", { type: "text", inputmode: "decimal", class: "ocots-control-field",
    "aria-label": "value" });
  const up = el("button", { type: "button", "aria-label": "increase" }, "▴");
  const down = el("button", { type: "button", "aria-label": "decrease" }, "▾");
  const number = el("span", { class: "ocots-control-number" },
    [field, el("span", { class: "ocots-control-steps" }, [up, down])]);
  const buttons = [];
  const player = play ? el("button", { type: "button", class: "ocots-control-button" }) : null;
  if (player) buttons.push(player);
  const reset = el("button", { type: "button", class: "ocots-control-button",
    title: "Reset", "aria-label": "Reset" }, "↺");
  buttons.push(reset);
  const form = el("form", { class: "ocots-control" }, [
    el("label", { class: "ocots-control-label" }, label),
    slider, number,
    ...(unit ? [el("span", { class: "ocots-control-unit" }, unit)] : []),
    el("span", { class: "ocots-control-buttons" }, buttons),
  ]);

  let current = initial;
  let timer = null;
  let direction = 1;
  const show = () => { slider.value = current; field.value = format(current, digits); };
  const set = (v, notify = true) => {
    current = snap(v);
    show();
    if (notify) form.dispatchEvent(new Event("input", { bubbles: true }));
  };
  const showPlayer = () => {
    if (!player) return;
    player.textContent = timer ? "⏸" : "▶";
    player.setAttribute("aria-label", timer ? "Pause" : "Play");
    player.title = timer ? "Pause" : "Play";
  };
  const stop = () => { clearInterval(timer); timer = null; showPlayer(); };
  const start = () => {
    timer = setInterval(() => {
      if (current + direction * step > max + 1e-12 || current + direction * step < min - 1e-12) {
        direction = -direction;
      }
      set(current + direction * step);
    }, interval);
    showPlayer();
  };

  slider.addEventListener("input", (e) => { e.stopPropagation(); stop(); set(Number(slider.value)); });
  field.addEventListener("change", () => {
    const v = parse(field.value);
    if (Number.isFinite(v)) set(v); else show();
  });
  field.addEventListener("keydown", (e) => {
    if (e.key === "Enter") { e.preventDefault(); field.blur(); }
    if (e.key === "ArrowUp" || e.key === "ArrowDown") {
      e.preventDefault(); stop(); set(current + (e.key === "ArrowUp" ? step : -step));
    }
  });
  field.addEventListener("input", (e) => e.stopPropagation());
  up.addEventListener("click", () => { stop(); set(current + step); });
  down.addEventListener("click", () => { stop(); set(current - step); });
  reset.addEventListener("click", () => { stop(); direction = 1; set(initial); });
  if (player) player.addEventListener("click", () => (timer ? stop() : start()));
  form.addEventListener("submit", (e) => e.preventDefault());

  Object.defineProperty(form, "value", { get: () => current, set: (v) => set(v, false) });
  show();
  showPlayer();
  return form;
}

// The colours of roles of the tokens (--ocots-c-<name>), as the page shows them now.
export function colours(...names) {
  const style = getComputedStyle(document.documentElement);
  return Object.fromEntries(names.map((n) => [n, style.getPropertyValue(`--ocots-c-${n}`).trim()]));
}

const isDark = () => document.body.classList.contains("quarto-dark")
  || document.documentElement.classList.contains("ocots-dark");

// "light" or "dark", now and at each switch (site: body.quarto-dark; slides: html.ocots-dark).
export async function* scheme() {
  let last = isDark();
  yield last ? "dark" : "light";
  while (true) {
    await new Promise((resolve) => {
      const observer = new MutationObserver(() => {
        if (isDark() !== last) { observer.disconnect(); resolve(); }
      });
      observer.observe(document.body, { attributes: true, attributeFilter: ["class"] });
      observer.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });
    });
    // let the stylesheets of the new theme apply before the colours are read
    await new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    last = isDark();
    yield last ? "dark" : "light";
  }
}
