// The controls and colours of the interactive figures (Observable JS), in the style of the
// course sites (ocourses/site-kit): a slider coupled with a text field and step buttons,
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

// The marks of several curves of one figure (Observable Plot), told apart without their colours:
// each has its colour, its line type and its name, in ink, at its end.
//
//   Plot.plot({ marginRight: 60, marks: curves(Plot, [{ name: "u_n", data: u }, { name: "v_n", data: v }],
//     { x: "n", y: "value" }) })
//
// Leave room for the names on the right (marginRight). A reference (a limit, an index N) is not
// a curve: a thinner line in ink. Colours are read now: draw again when scheme() changes.
export function curves(Plot, list, { x = "x", y = "y" } = {}) {
  if (list.length > 4) throw new Error("curves: at most 4 curves in a figure");
  const style = getComputedStyle(document.documentElement);
  const token = (name) => style.getPropertyValue(`--ocots-${name}`).trim();
  return list.flatMap(({ name, data }, i) => [
    Plot.line(data, { x, y, stroke: token(`c-series-${i + 1}`), strokeWidth: Number(token("series-width")),
      strokeDasharray: token(`series-dash-${i + 1}`) }),
    ...(name ? [Plot.text([data.at(-1)], { x, y, text: [name], fill: token("c-series-ink"),
      fontWeight: 600, textAnchor: "start", dx: 6 })] : []),
  ]);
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

const ANIMATION_WORDS = {
  fr: { play: "Lancer l’animation", pause: "Mettre en pause" },
  en: { play: "Play the animation", pause: "Pause" },
};

// An animated figure: it starts by itself, loops, and the reader can always stop it.
//
//   animation({ duration: 12, draw: (t) => Plot.plot({ ... }), label: "What it shows" })
//
// `draw(t)` gives the picture at t seconds, 0 <= t <= duration (an element, or null when
// nothing has changed since the last call). `still` is the time of the picture shown to a
// reader who asked for less motion (by default the last one), who may still start it.
// The button in the corner pauses and plays, as does a click on the figure. The clock stops
// out of the screen and on a hidden slide, and goes on when the figure comes back, unless the
// reader paused it. Its time is `figure.time`; a change of theme draws the same time again.
export function animation({ duration, draw, still = duration, label = "", rate = 30 }) {
  if (!(duration > 0)) throw new Error("animation: duration must be a positive number of seconds");
  const words = ANIMATION_WORDS[(document.documentElement.lang || "en").slice(0, 2)]
    ?? ANIMATION_WORDS.en;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const picture = el("div", { class: "ocots-animation-picture",
    ...(label ? { role: "img", "aria-label": label } : {}) });
  const button = el("button", { type: "button", class: "ocots-animation-button" });
  const figure = el("div", { class: "ocots-animation" }, [picture, button]);

  let time = reduced ? still : 0;
  let wanted = !reduced;  // what the reader wants; it runs only while it is on the screen
  let visible = false;
  let frame = null;
  let last = null;
  const show = () => { const p = draw(time); if (p) picture.replaceChildren(p); };
  const step = (now) => {
    // a frame late (a tab in the background) does not make the figure jump
    const elapsed = last === null ? 0 : Math.min((now - last) / 1000, 0.25);
    if (last === null || elapsed >= 1 / rate - 0.002) {
      last = now;
      time = (time + elapsed) % duration;
      show();
    }
    frame = requestAnimationFrame(step);
  };
  const update = () => {
    const runs = wanted && visible;
    if (runs && frame === null) { last = null; frame = requestAnimationFrame(step); }
    if (!runs && frame !== null) { cancelAnimationFrame(frame); frame = null; }
    button.textContent = wanted ? "⏸" : "▶";
    const text = wanted ? words.pause : words.play;
    button.setAttribute("aria-label", text);
    button.title = text;
  };
  const toggle = () => {
    wanted = !wanted;
    if (wanted && time >= duration) time = 0;  // from the last picture, start again
    update();
  };
  button.addEventListener("click", (e) => { e.stopPropagation(); toggle(); });
  // the space bar on the button must not also turn the slide (reveal.js)
  button.addEventListener("keydown", (e) => {
    if (e.key === " " || e.key === "Enter") e.stopPropagation();
  });
  picture.addEventListener("click", toggle);
  new IntersectionObserver((entries) => {
    visible = entries[entries.length - 1].isIntersecting;
    update();
  }, { threshold: 0.2 }).observe(figure);
  (async () => {
    const themes = scheme();
    await themes.next();
    while (true) { await themes.next(); show(); }
  })();

  Object.defineProperty(figure, "time", { get: () => time });
  show();
  update();
  return figure;
}
