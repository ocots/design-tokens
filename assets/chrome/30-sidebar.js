
  // --- the menu on the left: fold or unfold (the icon of a panel, with a chevron that shows
  // what a click does: to the left when the menu is open, to the right when it is folded)
  if (document.getElementById("quarto-sidebar")) {
    var fold = button("ocots-sidebar-button", T.sidebar, "");
    fold.setAttribute("aria-controls", "quarto-sidebar");
    var foldState = function () {
      var hidden = root.dataset.ocotsSidebar === "hidden";
      fold.innerHTML = icon('<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><path d="M9.5 4.5v15"/>'
        + '<path d="' + (hidden ? "M13 9l3 3-3 3" : "M16 9l-3 3 3 3") + '"/>');
      fold.setAttribute("aria-expanded", hidden ? "false" : "true");
    };
    fold.addEventListener("click", function () {
      set("ocotsSidebar", "ocots-sidebar", root.dataset.ocotsSidebar === "hidden" ? null : "hidden");
      foldState();
    });
    onSidebar(foldState);
    foldState();
    container.insertBefore(fold, container.firstChild);
  }

  // --- the brand at the top of the menu: the logo of the site or its monogram, then its
  // title; a click leads home, as in the bar
  var sidebar = document.getElementById("quarto-sidebar");
  var brand = container.querySelector(".navbar-brand");
  if (sidebar && brand) {
    var name = (brand.querySelector(".navbar-title") || brand).textContent.trim();
    var top = document.createElement("a");
    top.className = "ocots-brand"; top.href = brand.getAttribute("href") || "./index.html";
    var logo = brand.querySelector("img");
    if (logo) {
      var img = logo.cloneNode(false);
      img.className = "ocots-brand-logo"; img.alt = "";
      top.appendChild(img);
    } else if (name) {
      var mono = document.createElement("span");
      mono.className = "ocots-monogram"; mono.setAttribute("aria-hidden", "true");
      mono.textContent = ocotsMonogram(name);
      top.appendChild(mono);
    }
    var label = document.createElement("span");
    label.className = "ocots-brand-title"; label.textContent = name;
    top.appendChild(label);
    sidebar.insertBefore(top, sidebar.firstChild);
    root.classList.add("ocots-brand-in-menu");
  }

  // --- the brand of the bar (menu folded, or a phone): the same mark as in the menu, then
  // the title, or the form that fits (ocotsBrandState)
  var brandBox = container.querySelector(".navbar-brand-container");
  if (brand && brandBox) {
    // the title may be hidden (compact): the link keeps it as its name
    var brandName = (brand.querySelector(".navbar-title") || brand).textContent.trim();
    if (brandName) brand.setAttribute("aria-label", brandName);
    var mark = brand.querySelector("img");
    if (mark) mark.classList.add("ocots-brand-logo");
    else if (top && top.querySelector(".ocots-monogram")) {
      mark = top.querySelector(".ocots-monogram").cloneNode(true);
      brand.insertBefore(mark, brand.firstChild);
    }
    var fullWidth = function () {
      var shown = brandBox.dataset.ocotsBrandState;
      brandBox.dataset.ocotsBrandState = "full";
      root.classList.add("ocots-measuring-brand");
      var w = Math.ceil(brandBox.getBoundingClientRect().width);
      root.classList.remove("ocots-measuring-brand");
      if (shown) brandBox.dataset.ocotsBrandState = shown; else delete brandBox.dataset.ocotsBrandState;
      return w;
    };
    var fit = function () {
      var search = document.getElementById("quarto-search");
      var left = search ? search.getBoundingClientRect().right + 12 : 12;
      var right = tools ? tools.getBoundingClientRect().left - 12 : window.innerWidth - 12;
      brandBox.dataset.ocotsBrandState = ocotsBrandState(fullWidth(), left, right, Boolean(mark));
    };
    onSidebar(fit);
    window.addEventListener("resize", fit);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
    fit();
  }
