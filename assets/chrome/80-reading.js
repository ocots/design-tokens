
  // --- the window Reading, behind the open book: what the page of a chapter shows. The style hides
  // (quarto/_reading.scss); here, the window, the sections left empty, the proofs, the reminder,
  // and the block that an address asks for.
  var chapter = document.querySelector('#quarto-document-content > h1[id^="chap:"]');
  if (chapter && typeof ocotsHidden === "function") {
    var page = chapter.parentElement;
    var reading = settingsWindow("ocots-reading", T.reading,
      path("M12 6.5C10 5 7 4.5 3.5 4.8v13.4c3.5-.3 6.5.2 8.5 1.7 2-1.5 5-2 8.5-1.7V4.8C17 4.5 14 5 12 6.5zM12 6.5v13.4"));
    var hiding = function () { return (root.dataset.ocotsHide || "").split(" ").filter(Boolean); };
    var note = document.createElement("div");
    note.className = "ocots-reading-note";
    note.setAttribute("role", "status");
    note.innerHTML = "<span></span>";
    var everything = document.createElement("button");
    everything.type = "button"; everything.textContent = T.all;
    note.appendChild(everything);
    document.body.appendChild(note);

    // the sections left without content, and their entries in the outline
    var state = function (el) {
      if (el.matches("h1, h2, h3, h4, h5, h6, script, style, link, template, dialog, .ocots-macros")) return "neutral";
      if (el.matches("section:not(.ocots-shown)")) return "holds";
      if (getComputedStyle(el).display === "none") return "hidden";
      return el.matches(".ocots-with-explorer, .ocots-with-explorer > div:not([class])") ? "holds" : "shown";
    };
    var outline = function () {
      var sections = Array.prototype.slice.call(page.querySelectorAll("section[id]"));
      page.querySelectorAll("[data-ocots-empty]").forEach(function (s) { s.removeAttribute("data-ocots-empty"); });
      var empty = sections.filter(function (s) {
        return !s.closest("#quarto-appendix, .ocots-shown") && ocotsEmptied(s, state);
      });
      empty.forEach(function (s) { s.setAttribute("data-ocots-empty", ""); });
      document.querySelectorAll('nav[role="doc-toc"] li').forEach(function (li) {
        var a = li.querySelector("a"), href = a && a.getAttribute("href") || "";
        var section = document.getElementById(decodeURIComponent(href.slice(href.indexOf("#") + 1)));
        li.toggleAttribute("data-ocots-empty", empty.indexOf(section) >= 0);
      });
    };

    // the proofs of the course, not the solutions, as the page has them or all open
    var proofs = Array.prototype.filter.call(
      page.querySelectorAll(".ocots-proof-wrap:not([data-solution-of]) > .ocots-proof:not(.ocots-solution)"),
      function (d) { return !d.closest(".ocots-explorer, dialog"); });
    var written = proofs.map(function (d) { return d.open; });
    var openProofs = function () {
      var open = root.dataset.ocotsProofs === "open";
      proofs.forEach(function (d, i) { d.open = open || written[i]; });
    };

    var show = function () {
      outline();
      updateFold();
      var text = ocotsReadingNote(T, root.dataset.ocotsReading, hiding(), root.dataset.ocotsProofs);
      note.firstChild.textContent = text;
      note.hidden = !text;
      reading.menu.wrap.classList.toggle("ocots-partial", !!text);
      var name = text ? T.reading + " (" + text.charAt(0).toLowerCase() + text.slice(1) + ")" : T.reading;
      reading.menu.button.setAttribute("aria-label", name);
      tip(reading.menu.button, name);
      window.dispatchEvent(new Event("resize"));  // the outline and the interactive figures measure again
    };
    // a change keeps in place the first title or box on the screen that stays
    var change = function (f) {
      var bar = document.querySelector("#quarto-header").getBoundingClientRect().bottom;
      var places = Array.prototype.filter.call(page.querySelectorAll("h1, h2, h3, .ocots-box"), function (el) {
        return el.getClientRects().length;
      }).map(function (el) { return [el, el.getBoundingClientRect().top]; });
      page.querySelectorAll(".ocots-shown").forEach(function (el) { el.classList.remove("ocots-shown"); });
      f();
      show();
      reading.refresh();
      if (window.pageYOffset < 8) return;  // at the top of the page, it stays there
      var stays = places.filter(function (p) { return p[1] >= bar && p[0].getClientRects().length; })[0];
      if (stays) window.scrollBy({ top: stays[0].getBoundingClientRect().top - stays[1], behavior: "instant" });
    };
    var hide = function (mode, kinds) {
      set("ocotsReading", "ocots-reading", mode);
      store("ocots-reading-hidden", mode === "custom" ? kinds.join(" ") : null);
      if (kinds.length) root.dataset.ocotsHide = kinds.join(" "); else delete root.dataset.ocotsHide;
    };
    var setProofs = function (value) { set("ocotsProofs", "ocots-proofs", value); openProofs(); };

    reading.group(T.mode, "ocotsReading", "ocots-reading", [
      ["", T.modeAll, T.modeAllHint], ["focus", T.modeFocus, T.modeFocusHint],
      ["results", T.modeResults, T.modeResultsHint], ["custom", T.modeCustom, T.modeCustomHint]], T.modeWhy,
      function (mode) {
        change(function () { hide(mode, mode === "custom" ? hiding() : ocotsHidden(mode)); });
      }).classList.add("ocots-modes");
    reading.group(T.proofs, "ocotsProofs", "ocots-proofs", [
      ["", T.proofsFolded, T.proofsFoldedHint], ["open", T.proofsOpen, T.proofsOpenHint],
      ["hidden", T.proofsHidden, T.proofsHiddenHint]], T.proofsWhy,
      function (value) { change(function () { setProofs(value); }); });

    // one box to tick per kind; ticking goes to the custom mode
    var content = document.createElement("div");
    content.className = "ocots-setting";
    var kinds = document.createElement("div");
    kinds.className = "ocots-kinds";
    kinds.setAttribute("role", "group");
    kinds.setAttribute("aria-label", T.content);
    var tick = function (text, kind) {
      var label = document.createElement("label"), box = document.createElement("input");
      box.type = "checkbox"; box.checked = true; box.disabled = !kind;
      label.append(box, text);
      kinds.appendChild(label);
      return box;
    };
    tick(T.always);
    OCOTS_KINDS.forEach(function (kind) {
      var name = T.kinds[kind][0], hint = T.kinds[kind][1], box = tick(name, kind);
      box.setAttribute("aria-description", hint);
      [[box.parentElement, "mouseenter", "mouseleave"], [box, "focus", "blur"]].forEach(function (e) {
        e[0].addEventListener(e[1], function () { reading.say(name, "", hint); });
        e[0].addEventListener(e[2], reading.rests[0]);
      });
      box.addEventListener("change", function () {
        change(function () {
          var before = hiding();
          hide("custom", OCOTS_KINDS.filter(function (k) {
            return k === kind ? !box.checked : before.indexOf(k) >= 0; }));
        });
      });
      reading.marks.push(function () { box.checked = hiding().indexOf(kind) < 0; });
    });
    content.append(reading.heading(T.content, T.modeWhy, reading.rests[0]), kinds);
    reading.settings.appendChild(content);
    var reset = function () { change(function () { hide("", []); setProofs(""); }); };
    reading.finish(reset);
    everything.addEventListener("click", function () {
      change(function () {
        hide("", []);
        if (root.dataset.ocotsProofs === "hidden") setProofs("");
      });
      reading.rests[0]();
      reading.menu.button.focus({ preventScroll: true });  // the reminder is gone
    });

    // an address (a reference, the outline, a search result) to a hidden block shows this block, as
    // long as the page is open: the hidden blocks around the target, or the emptied section
    var reveal = function (target) {
      if (!hiding().length && root.dataset.ocotsProofs !== "hidden") return false;
      if (!target || !page.contains(target) || target.closest("dialog") || !isHidden(target)) return false;
      if (target.matches("section")) target.classList.add("ocots-shown");
      for (var el = target; el !== page; el = el.parentElement) {
        if (el.matches("section") || getComputedStyle(el).display !== "none") continue;
        el.classList.add("ocots-shown");
        page.querySelectorAll('[data-solution-of="' + CSS.escape(el.id) + '"]').forEach(function (s) {
          s.classList.add("ocots-shown");  // a solution goes with its exercise
        });
      }
      show();
      return true;
    };
    var named = function (hash) {
      try { return document.getElementById(decodeURIComponent(hash.slice(1))); } catch (e) { return null; }
    };
    var go = function () {
      var target = named(location.hash);
      if (reveal(target)) requestAnimationFrame(function () { target.scrollIntoView({ behavior: "instant" }); });
    };
    // before the browser follows the link: the block is there when it looks for it
    document.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest("a[href]");
      if (a && a.hash && a.pathname === location.pathname && a.host === location.host) reveal(named(a.hash));
    }, true);
    window.addEventListener("hashchange", go);
    // a search result: Quarto marks the words found, then takes ?q= out of the address; the first
    // one, from the section it leads to
    var searched = /[?&]q=/.test(location.search);
    window.addEventListener("load", function () {
      go();
      var found = searched && Array.prototype.filter.call(
        (named(location.hash) || page).querySelectorAll("mark"), function (m) { return !m.closest("dialog"); })[0];
      if (!reveal(found)) return;
      for (var d = found; d; d = d.parentElement) if (d.matches("details")) d.open = true;
      found.scrollIntoView({ block: "center", behavior: "instant" });
    });
    openProofs();
    show();
    reading.refresh();
    go();
  }
