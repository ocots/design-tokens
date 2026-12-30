
  // --- the table of contents of the course, in a window over the page: a button beside the one
  // that folds the menu, when the menu has the page sommaire.html (doc-engine writes it). The
  // button is a true link to that page: Ctrl/Cmd + click, or a page that cannot be read from here
  // (a site opened from the disk), lead to it. The window shows its sections, read once.
  var contentsLink = Array.from(document.querySelectorAll("#quarto-sidebar a[href]")).find(function (a) {
    return ocotsPageName(a.href) === "sommaire.html";
  });
  if (contentsLink && window.HTMLDialogElement && !ocotsSamePage(contentsLink.href, location.href)) {
    var contentsButton = document.createElement("a");
    contentsButton.href = contentsLink.href;
    contentsButton.className = "ocots-nav-button ocots-contents-button";
    contentsButton.setAttribute("aria-label", T.contents);
    contentsButton.setAttribute("aria-haspopup", "dialog");
    contentsButton.innerHTML = path("M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01");
    tip(contentsButton, T.contents);
    container.insertBefore(contentsButton, container.firstChild);

    var contentsWindow = null, contentsLoading = false;
    var contentsDialog = function (sections) {
      var dialog = document.createElement("dialog");
      dialog.className = "ocots-window ocots-window-contents";
      dialog.setAttribute("aria-label", T.contents);
      var head = document.createElement("div");
      head.className = "ocots-window-head";
      var title = document.createElement("p");
      title.className = "ocots-window-title"; title.textContent = T.contents;
      var close = document.createElement("button");
      close.type = "button"; close.className = "ocots-window-close"; close.textContent = "✕";
      close.setAttribute("aria-label", T.close);
      close.addEventListener("click", function () { dialog.close(); });
      head.append(title, close);
      var body = document.createElement("div");
      body.className = "ocots-window-contents-body";
      sections.forEach(function (s) { body.appendChild(document.importNode(s, true)); });
      // the names of the sections are those of another page; its links are read from there
      body.querySelectorAll("[id]").forEach(function (e) { e.removeAttribute("id"); });
      body.querySelectorAll("a[href]").forEach(function (a) {
        a.href = new URL(a.getAttribute("href"), contentsLink.href).href;
        if (!ocotsSamePage(a.href, location.href)) return;
        // the chapter of the page: its title marked, its sections unfolded
        var heading = a.closest("h2, h3");
        if (heading) a.setAttribute("aria-current", "page");
        else if (a.closest("details")) a.closest("details").open = true;
      });
      dialog.append(head, body);
      dialog.addEventListener("click", function (e) {
        var a = e.target.closest("a[href]");
        // a link to the page itself moves it: the window has to go
        if (e.target === dialog || (a && ocotsSamePage(a.href, location.href))) dialog.close();
      });
      dialog.addEventListener("close", function () { root.classList.remove("ocots-window-open"); });
      document.body.appendChild(dialog);
      if (window.MathJax && MathJax.typesetPromise && body.querySelector(".math")) MathJax.typesetPromise([body]);
      return dialog;
    };
    var showContents = function () {
      if (contentsButton._tippy) contentsButton._tippy.hide();
      root.classList.add("ocots-window-open");
      contentsWindow.showModal();
      var current = contentsWindow.querySelector("[aria-current]");
      if (current) { current.scrollIntoView({ block: "start" }); current.focus({ preventScroll: true }); }
    };
    contentsButton.addEventListener("click", function (e) {
      if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      if (contentsWindow) { showContents(); return; }
      if (contentsLoading) return;
      contentsLoading = true;
      fetch(contentsLink.href).then(function (r) {
        if (!r.ok) throw new Error(r.status);
        return r.text();
      }).then(function (html) {
        var sections = new DOMParser().parseFromString(html, "text/html").querySelectorAll("main > section");
        if (!sections.length) throw new Error("empty");
        contentsWindow = contentsDialog(sections);
        showContents();
      }).catch(function () { location.href = contentsLink.href; })
        .then(function () { contentsLoading = false; });
    });
  }
