
(function () {
  var root = document.documentElement;
  var lang = (root.lang || "en").slice(0, 2).toLowerCase();
  var T = OCOTS_STRINGS[lang] || OCOTS_STRINGS.en;
  var KEYS = [["ocotsModel", "ocots-model"], ["ocotsSize", "ocots-size"],
              ["ocotsLayout", "ocots-layout"], ["ocotsNavbar", "ocots-navbar"],
              ["ocotsMenu", "ocots-menu"], ["ocotsBoxes", "ocots-boxes"],
              ["ocotsLinks", "ocots-links"], ["ocotsFont", "ocots-font"],
              ["ocotsBoxColours", "ocots-box-colours"]];
  // the settings of the window Appearance
  var store = function (key, value) {
    try { value ? localStorage.setItem(key, value) : localStorage.removeItem(key); } catch (e) {}
  };
  var set = function (attr, key, value) {
    if (value) root.dataset[attr] = value; else delete root.dataset[attr];
    store(key, value);
  };
  var icon = function (body) {
    return '<svg viewBox="0 0 24 24" aria-hidden="true">' + body + "</svg>";
  };
  var path = function (d) { return icon('<path d="' + d + '"/>'); };
  // the name of a button, in a tooltip in the style of the previews of references. Without tippy
  // (a page that does not load it), the title of the browser. Not over an open window, nor
  // when a click gives the focus back; Escape hides it.
  var tip = function (el, text) {
    if (!window.tippy) { el.title = text; return; }
    el.removeAttribute("title");
    if (el._tippy) { el._tippy.setContent(text); return; }
    window.tippy(el, {
      theme: "ocots ocots-name", content: text, placement: "bottom", delay: [250, 0], touch: false,
      aria: { content: null, expanded: false },  // the button has its own name and state
      onShow: function () {
        if (el.parentNode.querySelector(".ocots-nav-panel:not([hidden])")) return false;
        if (!el.matches(":hover") && !el.matches(":focus-visible")) return false;
      }
    });
    el.addEventListener("keydown", function (e) { if (e.key === "Escape") el._tippy.hide(); });
  };
  var button = function (cls, title, svg) {
    var b = document.createElement("button");
    b.type = "button"; b.className = "ocots-nav-button " + cls;
    b.setAttribute("aria-label", title); b.innerHTML = svg;
    tip(b, title);
    return b;
  };
  var container = document.querySelector("#quarto-header .navbar-container");
  var tools = document.querySelector("#quarto-header .quarto-navbar-tools");
  if (!container) return;
  // Quarto marks the bar dark when its background is the brand colour; here it is the page's
  container.closest(".navbar").removeAttribute("data-bs-theme");

  // the state of the menu on the left (data-ocots-sidebar) is watched by the fold button and
  // the brand of the bar
  var onSidebar = function (f) {
    new MutationObserver(f).observe(root, { attributes: true, attributeFilter: ["data-ocots-sidebar"] });
  };
