
  if (!tools) return;
  var toggle = tools.querySelector(".quarto-color-scheme-toggle");
  var place = function (el) { tools.insertBefore(el, toggle || null); };
  var separator = function () {
    var s = document.createElement("span");
    s.className = "ocots-nav-sep"; s.setAttribute("aria-hidden", "true");
    return s;
  };

  // --- a menu of the bar: a button and its panel, closed by a click elsewhere or Escape
  var menus = [];
  var menu = function (cls, title, label) {
    var wrap = document.createElement("div");
    wrap.className = "ocots-nav-menu " + cls;
    var b = button("", title, label);
    var panel = document.createElement("div");
    panel.className = "ocots-nav-panel"; panel.hidden = true;
    b.setAttribute("aria-expanded", "false");
    var show = function (open) {
      var inside = !open && panel.contains(document.activeElement);
      panel.hidden = !open;
      if (inside) b.focus({ preventScroll: true });  // the keyboard goes on from the button
      if (open && b._tippy) b._tippy.hide();
      b.setAttribute("aria-expanded", String(open));
    };
    b.addEventListener("click", function (e) {
      e.stopPropagation();
      var open = panel.hidden;
      menus.forEach(function (m) { m.show(false); });
      show(open);
    });
    document.addEventListener("click", function (e) { if (!wrap.contains(e.target)) show(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") show(false); });
    wrap.append(b, panel);
    var m = { wrap: wrap, panel: panel, button: b, show: show };
    menus.push(m);
    return m;
  };
  var chevron = path("M7 10l5 5 5-5");

  // --- the languages of the page
  var langs = document.querySelector("p.ocots-lang");
  if (langs) {
    var l = menu("ocots-languages", T.language,
      path("M4 5h8M8 3v2M6 5c0 4 2.5 7 6 8.5M10 5c0 3-2.5 6.5-6 8M13 21l4-9 4 9M14.5 18h5") +
      '<span class="ocots-nav-label">' + lang.toUpperCase() + "</span>" + chevron);
    var current = document.createElement("a");
    current.className = "active"; current.href = "#";
    current.textContent = T.names[lang] || lang;
    current.addEventListener("click", function (e) { e.preventDefault(); l.show(false); });
    l.panel.appendChild(current);
    langs.querySelectorAll("a").forEach(function (a) { l.panel.appendChild(a); });
    langs.remove();
    place(l.wrap);
  }

  // hidden by the window Reading: the block, or one around it, is not displayed
  var isHidden = function (el) {
    for (; el && el !== document.body; el = el.parentElement)
      if (getComputedStyle(el).display === "none") return true;
    return false;
  };

  // --- expand or collapse every foldable block: one button, which says what it will do
  var foldables = document.querySelectorAll("details.ocots-fold");
  var updateFold = function () {};
  if (foldables.length) {
    var all = button("ocots-fold-all", T.expand, "");
    var update = function () {
      // the blocks that the window Reading hides do not count
      var closed = Array.prototype.some.call(foldables, function (d) { return !d.open && !isHidden(d); });
      all.dataset.ocotsFold = closed ? "open" : "close";
      all.setAttribute("aria-label", closed ? T.expand : T.collapse);
      tip(all, closed ? T.expand : T.collapse);
      all.innerHTML = closed ? path("M7 9l5-5 5 5M7 15l5 5 5-5") : path("M7 4l5 5 5-5M7 20l5-5 5 5");
    };
    foldables.forEach(function (d) { d.addEventListener("toggle", update); });
    update();
    updateFold = update;
    place(all);  // fold.html opens or closes them (data-ocots-fold)
  }
