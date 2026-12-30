// At each change of anchor, Quarto moves the page up by the height of the bar. The CSS already
// leaves that room (scroll-padding-top, ocots-site.scss), and going back would move the page the
// reader had left: the shift is undone, by a listener just before Quarto's and one just after.
// Quarto adds its own at DOMContentLoaded, from the head: "interactive" comes before, and our
// DOMContentLoaded, asked for later, comes after.
function ocotsKeepAnchor(win, doc) {
  var y = null;
  doc.addEventListener("readystatechange", function () {
    if (doc.readyState !== "interactive") return;
    win.addEventListener("hashchange", function () { y = win.pageYOffset; });
  });
  doc.addEventListener("DOMContentLoaded", function () {
    win.addEventListener("hashchange", function () {
      if (y !== null) win.scrollTo({ left: win.pageXOffset, top: y, behavior: "instant" });
      y = null;
    });
  });
}
if (typeof document !== "undefined") ocotsKeepAnchor(window, document);
// The monogram of a site without a logo: the initials of the first two words of its title
// longer than three letters (or of its first two words, when none is), in capitals.
// "Suites réelles" gives "SR", "Calcul différentiel et intégral" gives "CD".
function ocotsMonogram(title) {
  var letters = function (w) { return w.replace(/[^\p{L}]/gu, ""); };
  var words = (title || "").split(/\s+/).filter(function (w) { return letters(w).length > 0; });
  var long = words.filter(function (w) { return letters(w).length > 3; });
  return (long.length ? long : words).slice(0, 2).map(function (w) {
    return letters(w).charAt(0).toUpperCase();
  }).join("");
}
// The file of a page in an address, and whether two addresses are the same page (their anchors
// and their queries apart).
function ocotsPageName(href) {
  return new URL(href).pathname.split("/").pop();
}
function ocotsSamePage(a, b) {
  a = new URL(a); b = new URL(b);
  return a.origin === b.origin && a.pathname === b.pathname;
}
// The full title of the page that a link of previous or next leads to, from the titles of
// the page (page -> title, the pages beside it), or null. Links and pages are compared as
// addresses resolved from the page (base): Quarto makes the links absolute once the page is
// read, and "./tp-1.html", "tp-1.html#x" and "https://site/tp-1.html" are the same page.
// The form of the brand in the bar, from the width of its full form (mark and title), the
// room between the search field (left) and the tools (right), and whether it has a mark:
// "full" when it fits, else the mark alone ("compact"), else the title alone ("text").
function ocotsBrandState(width, left, right, hasMark) {
  if (!hasMark) return "text";
  return width <= Math.max(0, right - left) ? "full" : "compact";
}
function ocotsFullTitle(href, titles, base) {
  if (!href || !titles) return null;
  var path = function (u) {
    try { return new URL(u, base).pathname; } catch (e) { return null; }
  };
  var target = path(href);
  for (var page in titles) {
    if (Object.prototype.hasOwnProperty.call(titles, page) && path(page) === target) {
      return titles[page];
    }
  }
  return null;
}
// The line of the footer that states the license of the content, from the element
// <link rel="license" href="..." title="CC BY 4.0"> of the page, or null without one (or
// without its name). The words before the name are in the language of the page (label).
function ocotsLicense(link, label) {
  var name = link ? (link.getAttribute("title") || "").trim() : "";
  if (!name) return null;
  var p = document.createElement("p");
  p.className = "ocots-license";
  var a = document.createElement("a");
  a.href = link.getAttribute("href");
  a.rel = "license";
  a.textContent = name;
  p.append(label + " ", a, ".");
  return p;
}
// The window Reading. What it says when something is hidden: the mode, and the proofs.
function ocotsReadingNote(T, mode, hide, proofs) {
  var note = hide.length ? T.notes[mode] || "" : "";
  if (proofs !== "hidden") return note;
  return note ? note + ", " + T.notes.proofs.toLowerCase() : T.notes.proofs;
}
// Is a section left without content by the reading mode? `state` says of an element: "shown",
// "hidden", "neutral" (a title, a script) or "holds" (a section, a frame: look inside). A
// section written without content is not emptied: it keeps its title.
function ocotsEmptied(section, state) {
  var hidden = false;
  var shown = function (el) {
    return Array.prototype.some.call(el.children, function (child) {
      var s = state(child);
      if (s === "hidden") hidden = true;
      return s === "shown" || (s === "holds" && shown(child));
    });
  };
  return !shown(section) && hidden;
}
