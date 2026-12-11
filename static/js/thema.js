// Licht of donker thema. Zonder keuze volgt de site de instelling van het apparaat.
// De keuze blijft alleen in deze browser bewaard (localStorage) en wordt nergens heen gestuurd.
(function () {
  var root = document.documentElement;
  var btn = document.querySelector(".theme-toggle");
  if (!btn) return;
  var query = window.matchMedia("(prefers-color-scheme: dark)");

  function isDark() {
    var t = root.dataset.theme;
    return t ? t === "donker" : query.matches;
  }
  function render() {
    var dark = isDark();
    // Het icoon en het label noemen de weergave waar je naartoe gaat.
    var label = dark ? btn.dataset.light : btn.dataset.dark;
    btn.dataset.state = dark ? "dark" : "light";
    btn.setAttribute("aria-label", label);
    btn.title = label;
  }
  btn.addEventListener("click", function () {
    var next = isDark() ? "licht" : "donker";
    root.dataset.theme = next;
    try { localStorage.setItem("thema", next); } catch (e) {}
    render();
  });
  if (query.addEventListener) query.addEventListener("change", render);
  render();
})();
