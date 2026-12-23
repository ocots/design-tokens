// For the page of an activity, a page of its own beside the site (not made by Quarto):
//   <link rel="stylesheet" href="…/design-tokens/vitepress/ocots-tokens.css">
//   <script type="module" src="…/design-tokens/assets/ocots-activity.js"></script>
// It follows the light or dark theme chosen on the site (class `dark` on <html>, which the tokens
// read) and, opened over a page of the course by assets/activities.html, it has the class
// `ocots-embedded` on <html> (to hide its link back, and to leave room for the commands of the
// window at the top right) and Escape closes the window.

// The reader's choice on the site, otherwise the setting of the system.
export const isDark = (choice, system) => (choice ? choice === "dark" : system);

if (typeof document !== "undefined") {
  const root = document.documentElement;
  const system = window.matchMedia("(prefers-color-scheme: dark)");
  const follow = () => {
    let choice = null;
    try { choice = localStorage.getItem("ocots-color-scheme"); } catch { /* no storage */ }
    root.classList.toggle("dark", isDark(choice, system.matches));
  };
  follow();
  system.addEventListener("change", follow);
  window.addEventListener("storage", follow);

  if (window.parent !== window) {
    root.classList.add("ocots-embedded");
    // a key typed in the frame does not leave it: we pass the request on
    window.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && !e.defaultPrevented) window.parent.postMessage({ ocotsActivity: "close" }, "*");
    });
  }
}
