
  // the drawings: a page of 46 x 27, in the colour of the text of its button
  var draw = function (body) {
    return '<svg class="ocots-drawing" viewBox="0 0 46 27" aria-hidden="true">' + body + "</svg>";
  };
  var bar = function (x, y, w, h, o) {
    return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h +
      '" rx="1" fill="currentColor" opacity="' + o + '"/>';
  };
  var text = function (x, y, w, n) {  // n lines, the last one shorter
    var out = "";
    for (var i = 0; i < n; i++) out += bar(x, y + 4 * i, i === n - 1 ? .65 * w : w, 1.6, .65);
    return out;
  };
  var stroke = function (shape, more) {
    return "<" + shape + ' fill="none" stroke="currentColor" ' + (more || "") + "/>";
  };
  var sheet = stroke('rect x=".6" y=".6" width="44.8" height="25.8" rx="2.5"', 'opacity=".45"');
  var column = function (w) { return draw(sheet + bar(1, 1, w, 25, .45) + text(w + 5, 6, 36 - w, 4)); };
  var letter = function (size) {
    return '<span class="ocots-size-' + size + '" aria-hidden="true">A</span>';
  };
  var sample = function (font) {  // two letters in the font (quarto/_models.scss)
    return '<span class="ocots-font-sample ocots-font-' + font + '" aria-hidden="true">Aa</span>';
  };
  var DRAWINGS = {
    "ocots-font": { "": sample("model"), serif: sample("serif"), base: sample("base"),
                    legible: sample("legible") },
    "ocots-size": { small: letter("small"), "": letter("normal"), large: letter("large") },
    "ocots-layout": { "": draw(sheet + text(15, 6, 16, 4)), wide: draw(sheet + text(10, 6, 26, 4)),
                      full: draw(sheet + text(4, 6, 38, 4)) },
    "ocots-navbar": {
      "": draw(sheet + stroke('rect x="1.5" y="1.5" width="43" height="5" rx="1.5"',
                              'stroke-dasharray="2.5 2"') + text(12, 11, 22, 3)),
      pinned: draw(sheet + bar(1, 1, 44, 6, .5) + text(12, 11, 22, 3)) },
    "ocots-menu": { narrow: column(6), "": column(11), wide: column(17) },
    "ocots-boxes": {
      "": draw(stroke('path d="M5 5v16h36"', 'stroke-width="1.5" stroke-dasharray="3 2"') + text(10, 8, 28, 3)),
      bracket: draw(stroke('path d="M5 5v16h36"', 'stroke-width="2"') + text(10, 8, 28, 3)),
      shaded: draw(bar(4, 4, 38, 19, .2) + text(9, 8, 28, 3)), plain: draw(text(6, 8, 34, 3)) },
    "ocots-links": {
      "": draw(bar(6, 8, 34, 1.6, .35) + bar(6, 14, 8, 1.6, .35) + bar(16, 13.6, 14, 2.4, 1) + bar(32, 14, 8, 1.6, .35)),
      underlined: draw(bar(6, 8, 34, 1.6, .35) + bar(6, 14, 8, 1.6, .35) + bar(16, 13.6, 14, 2.4, 1) +
        bar(32, 14, 8, 1.6, .35) + stroke('path d="M16 19h14"', 'stroke-width="1.5"')) }
  };
  // --- a window of settings (Appearance, Reading): a title and a close button, the settings, the
  // line that explains, then a note and Reset
  var settingsWindow = function (cls, title, svg) {
    var m = menu("ocots-settings " + cls, title, svg);
    var head = document.createElement("div");
    head.className = "ocots-window-head";
    head.innerHTML = "<span>" + title + "</span>";
    var close = button("ocots-window-close", T.close, path("M6 6l12 12M18 6L6 18"));
    close.addEventListener("click", function () { m.show(false); });
    head.appendChild(close);
    var settings = document.createElement("div");
    settings.className = "ocots-window-settings";
    // the line that explains: the choice under the mouse or the focus, else the last one made
    var line = document.createElement("div");
    line.className = "ocots-setting-line";
    line.innerHTML = "<b></b><span></span>";
    var say = function (title, name, hint) {
      line.children[0].textContent = title + (name ? (lang === "fr" ? "\u00a0: " : ": ") + name : "");
      line.children[1].textContent = hint;
    };
    var explain = function (el, title, name, hint, rest) {
      if (hint) el.setAttribute("aria-description", hint);  // for a screen reader
      ["mouseenter", "focus"].forEach(function (t) {
        el.addEventListener(t, function () { say(title, name, hint); });
      });
      ["mouseleave", "blur"].forEach(function (t) { el.addEventListener(t, rest); });
    };
    var marks = [], rests = [];
    // a setting: its title, explained by `why`, and one button per choice [value, name, hint];
    // a click stores the choice, or gives it to `choose`
    var group = function (title, attr, key, choices, why, choose) {
      var g = document.createElement("div");
      g.className = "ocots-setting";
      var row = document.createElement("div");
      row.className = "ocots-segmented";
      row.setAttribute("role", "group");
      row.setAttribute("aria-label", title);
      var rest = function () {
        var c = choices.filter(function (c) { return c[0] === (root.dataset[attr] || ""); })[0];
        if (c) say(title, c[1], c[2]);
      };
      choices.forEach(function (c) {
        var b = document.createElement("button");
        b.type = "button"; b.dataset.value = c[0];
        b.innerHTML = (DRAWINGS[key] ? DRAWINGS[key][c[0]] : "") + (key === "ocots-size" ? "" : "<span>" + c[1] + "</span>");
        if (key === "ocots-size") b.setAttribute("aria-label", c[1]);  // one letter for the three
        explain(b, title, c[1], c[2], rest);
        b.addEventListener("click", function () {
          if (choose) choose(c[0]); else set(attr, key, c[0]);
          mark(); rest();
        });
        row.appendChild(b);
      });
      var mark = function () {
        var current = root.dataset[attr] || "";
        row.querySelectorAll("button").forEach(function (b) {
          var on = b.dataset.value === current;
          b.classList.toggle("active", on);
          b.setAttribute("aria-pressed", on ? "true" : "false");  // for a screen reader
        });
      };
      marks.push(mark); rests.push(rest);
      mark();
      g.appendChild(heading(title, why, rest));
      g.appendChild(row);
      settings.appendChild(g);
      return row;
    };
    var heading = function (title, why, rest) {
      var h = document.createElement("div");
      h.className = "ocots-setting-title"; h.textContent = title;
      explain(h, title, "", why, rest);
      return h;
    };
    var finish = function (reset) {
      var foot = document.createElement("div");
      foot.className = "ocots-window-foot";
      foot.innerHTML = "<span>" + T.kept + "</span>";
      var b = document.createElement("button");
      b.type = "button"; b.textContent = T.reset;
      b.addEventListener("click", function () { reset(); refresh(); rests[0](); });
      foot.appendChild(b);
      rests[0]();
      m.panel.append(head, settings, line, foot);
      place(m.wrap);
    };
    var refresh = function () { marks.forEach(function (f) { f(); }); };
    return { menu: m, settings: settings, marks: marks, rests: rests, group: group, heading: heading,
             explain: explain, say: say, refresh: refresh, finish: finish };
  };
