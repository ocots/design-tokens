
  // --- the footer, as in VitePress: how the site is made, then the copyright (the year of the
  // page, else the current one; the author of the page, when it has one), then the license of the
  // content when the page states one (<link rel="license" href="..." title="CC BY 4.0">). Quarto's own footer
  // (page-footer) is left alone: this one is added only when there is none.
  var content = document.getElementById("quarto-content");
  if (content && !document.querySelector("footer.footer")) {
    var meta = function (name) {
      var m = document.querySelector('meta[name="' + name + '"]');
      return m ? m.content.trim() : "";
    };
    var year = (meta("dcterms.date").match(/^\d{4}/) || [String(new Date().getFullYear())])[0];
    var author = meta("author");
    var footer = document.createElement("footer");
    footer.className = "ocots-footer";
    footer.innerHTML = '<p>' + T.madeWith + ' <a href="https://quarto.org">Quarto</a> ' + T.and +
      ' <a href="https://github.com/ocots/design-tokens">ocots-style</a></p>';
    var copy = document.createElement("p");
    copy.textContent = "\u00a9 " + year + (author ? " " + author : "") + ".";
    footer.appendChild(copy);
    var license = ocotsLicense(document.querySelector('link[rel~="license"]'), T.licensed);
    if (license) footer.appendChild(license);
    content.after(footer);
  }

  // --- the search field: its placeholder, and the formulas of the results typeset. Quarto
  // creates the field once the page has loaded: both are done when the page changes.
  var typesetting = null;
  new MutationObserver(function () {
    var input = document.querySelector("#quarto-search input.aa-Input");
    if (input && input.placeholder !== T.search) input.placeholder = T.search;
    var panel = document.querySelector(".aa-Panel");
    if (!panel || !window.MathJax || !MathJax.typesetPromise || typesetting) return;
    typesetting = setTimeout(function () {
      typesetting = null;
      MathJax.typesetPromise([panel]).catch(function () {});
    }, 150);
  }).observe(document.body, { childList: true, subtree: true });

  // --- previous and next: the full title of the page, instead of the text of the menu.
  // Quarto writes them after this script: once the page is read.
  var fullTitles = function () {
    var data = document.getElementById("ocots-page-titles");
    if (!data) return;
    var titles = null;
    try { titles = JSON.parse(data.textContent); } catch (e) {}
    document.querySelectorAll("nav.page-navigation a.pagination-link").forEach(function (a) {
      var full = ocotsFullTitle(a.getAttribute("href"), titles, location.href);
      var text = a.querySelector(".nav-page-text");
      if (full && text) { text.textContent = full; a.setAttribute("aria-label", full); }
    });
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", fullTitles);
  else fullTitles();
