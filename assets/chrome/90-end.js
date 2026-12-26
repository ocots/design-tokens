
  // --- separators around the switch, and GitHub (Quarto's tools) last
  if (toggle) {
    tools.insertBefore(separator(), toggle);
    // the switch is a navigation tool of Quarto too
    var links = tools.querySelectorAll("a.quarto-navigation-tool:not(.quarto-color-scheme-toggle)");
    if (links.length) tools.appendChild(separator());
    links.forEach(function (a) { tools.appendChild(a); });
    // the tools of Quarto have a tooltip too: their title, or their name
    [toggle].concat(Array.prototype.slice.call(links)).forEach(function (a) {
      var name = a.getAttribute("title") || a.getAttribute("aria-label");
      if (!name) return;
      if (!a.getAttribute("aria-label")) a.setAttribute("aria-label", name);
      tip(a, name);
    });
  }

  // --- the versions, from ../versions.js (gh-pages), when the page is in a version folder
  if (!/^https?:$/.test(location.protocol)) return;
  var parts = location.pathname.split("/").filter(Boolean);
  var script = document.createElement("script");
  script.src = "../versions.js";
  script.onload = function () {
    var versions = window.DOC_VERSIONS || [];
    var current = parts.filter(function (p) { return versions.indexOf(p) >= 0; }).pop();
    if (!current) return;
    var v = menu("ocots-versions", T.versions,
      '<span class="ocots-nav-label">' + current + "</span>" + chevron);
    versions.forEach(function (name) {
      var a = document.createElement("a");
      a.href = "../" + name + "/"; a.textContent = name;
      if (name === current) a.className = "active";
      v.panel.appendChild(a);
    });
    tools.insertBefore(v.wrap, tools.firstChild);
  };
  document.head.appendChild(script);
})();
