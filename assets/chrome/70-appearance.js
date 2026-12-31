
  // --- the window Appearance, behind the palette
  var appearance = settingsWindow("ocots-appearance", T.appearance, icon(
    '<path d="M12 3.5a8.5 8.5 0 1 0 0 17c1.2 0 1.8-.9 1.8-1.8 0-1.3-1-1.6-1-2.7 0-1 .8-1.6 ' +
    '1.8-1.6h2.1a3.8 3.8 0 0 0 3.8-3.8C20.5 6.8 16.7 3.5 12 3.5z"/>' +
    '<circle cx="7.5" cy="11" r="1.1"/><circle cx="10" cy="7.3" r="1.1"/>' +
    '<circle cx="14.5" cy="7.3" r="1.1"/>'));
  var settings = appearance.settings, marks = appearance.marks, rests = appearance.rests;
  var group = appearance.group, heading = appearance.heading, explain = appearance.explain, say = appearance.say;
  // the model (quarto/_models.scss): one preview per model of the project, read from the
  // style (--model-names, --model-author: the author's); choosing the author's stores nothing
  var style = getComputedStyle(root);
  var models = style.getPropertyValue("--model-names").replace(/["']/g, "").trim();
  var authors = style.getPropertyValue("--model-author").replace(/["']/g, "").trim();
  var NAMES = { poly: [T.modelPoly, T.modelPolyHint], docs: [T.modelDocs, T.modelDocsHint],
                sobre: [T.modelSobre, T.modelSobreHint] };
  if (models) {
    var mg = document.createElement("div");
    mg.className = "ocots-setting";
    var cards = document.createElement("div");
    cards.className = "ocots-models";
    cards.setAttribute("role", "group");
    cards.setAttribute("aria-label", T.model);
    var restModel = function () {
      var name = root.dataset.ocotsModel || authors, n = NAMES[name] || [name, ""];
      say(T.model, n[0], n[1]);
    };
    models.split(/[\s,]+/).forEach(function (name) {
      var b = document.createElement("button");
      var label = (NAMES[name] || [name])[0];
      b.type = "button"; b.dataset.value = name;
      b.className = "ocots-model-card ocots-model-" + name;
      explain(b, T.model, label, (NAMES[name] || [name, ""])[1], restModel);
      b.innerHTML = '<span class="ocots-model-sample" aria-hidden="true">Aa</span>' +
        '<span class="ocots-model-box" aria-hidden="true"></span>' +
        '<span class="ocots-model-name"></span>';
      b.querySelector(".ocots-model-name").textContent = label;
      b.addEventListener("click", function () {
        set("ocotsModel", "ocots-model", name === authors ? null : name);
        markModel(); restModel();
      });
      cards.appendChild(b);
    });
    var markModel = function () {
      var current = root.dataset.ocotsModel || authors;
      cards.querySelectorAll("button").forEach(function (b) {
        var on = b.dataset.value === current;
        b.classList.toggle("active", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
    };
    marks.push(markModel); rests.push(restModel);
    markModel();
    mg.append(heading(T.model, T.modelWhy, restModel), cards);
    settings.appendChild(mg);
  }
  group(T.font, "ocotsFont", "ocots-font", [
    ["", T.fontModel, T.fontModelHint], ["serif", T.fontSerif, T.fontSerifHint],
    ["base", T.fontBase, T.fontBaseHint], ["legible", T.fontLegible, T.fontLegibleHint]], T.fontWhy);
  group(T.size, "ocotsSize", "ocots-size", [
    ["small", T.sizeSmall, T.sizeSmallHint], ["", T.sizeNormal, T.sizeNormalHint],
    ["large", T.sizeLarge, T.sizeLargeHint]], T.sizeWhy);
  group(T.width, "ocotsLayout", "ocots-layout", [
    ["", T.widthNormal, T.widthNormalHint], ["wide", T.widthWide, T.widthWideHint],
    ["full", T.widthFull, T.widthFullHint]], T.widthWhy);
  group(T.navbar, "ocotsNavbar", "ocots-navbar", [
    ["", T.navbarAuto, T.navbarAutoHint], ["pinned", T.navbarPinned, T.navbarPinnedHint]], T.navbarWhy);
  if (sidebar) group(T.menu, "ocotsMenu", "ocots-menu", [
    ["narrow", T.menuNarrow, T.menuNarrowHint], ["", T.menuNormal, T.menuNormalHint],
    ["wide", T.menuWide, T.menuWideHint]], T.menuWhy);
  group(T.boxes, "ocotsBoxes", "ocots-boxes", [
    ["", T.boxesDefault, T.boxesDefaultHint], ["bracket", T.boxesBracket, T.boxesBracketHint],
    ["shaded", T.boxesShaded, T.boxesShadedHint], ["plain", T.boxesPlain, T.boxesPlainHint]], T.boxesWhy);
  // the other colours of the boxes, when the project declares some (tokens [box-colours],
  // quarto/_box-colours.scss: --box-colour-names, and a label and a hint for each)
  var cssText = function (name) { return style.getPropertyValue(name).trim().replace(/^["']|["']$/g, ""); };
  var colours = cssText("--box-colour-names").split(/[\s,]+/).filter(Boolean);
  if (colours.length) {
    // a choice that the project no longer has: its own colours
    if (colours.indexOf(root.dataset.ocotsBoxColours) < 0) delete root.dataset.ocotsBoxColours;
    var row = group(T.colours, "ocotsBoxColours", "ocots-box-colours",
      [["", cssText("--box-colour-label-default") || T.coloursDefault,
        cssText("--box-colour-hint-default") || T.coloursDefaultHint]].concat(colours.map(function (n) {
        return [n, cssText("--box-colour-label-" + n), cssText("--box-colour-hint-" + n)];
      })), T.coloursWhy);
    row.querySelectorAll("button").forEach(function (b) {
      var s = document.createElement("span");
      s.className = "ocots-swatches ocots-swatch-" + (b.dataset.value || "default");
      s.setAttribute("aria-hidden", "true");
      s.innerHTML = "<i></i><i></i><i></i><i></i>";
      b.prepend(s);
    });
  }
  group(T.links, "ocotsLinks", "ocots-links", [
    ["", T.linksColour, T.linksColourHint], ["underlined", T.linksUnderlined, T.linksUnderlinedHint]], T.linksWhy);
  appearance.finish(function () { KEYS.forEach(function (k) { set(k[0], k[1], null); }); });
