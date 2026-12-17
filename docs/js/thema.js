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

// Voetnoten: een klik op het cijfer opent een vakje met de noot, direct in de
// tekst (zoals bij De Correspondent). Zonder JavaScript springt de link naar
// de notenlijst onderaan.
(function () {
  function closeAll(except) {
    document.querySelectorAll(".fn-pop").forEach(function (p) {
      if (p === except) return;
      var a = document.querySelector('[aria-controls="' + p.id + '"]');
      if (a) a.setAttribute("aria-expanded", "false");
      p.remove();
    });
  }
  function toggle(a) {
    var n = a.getAttribute("href").slice(4);          // "#fn-4" -> "4"
    var id = "fn-pop-" + n;
    var open = document.getElementById(id);
    closeAll(open);
    if (open) { open.remove(); a.setAttribute("aria-expanded", "false"); return; }
    var src = document.getElementById("fn-" + n);
    if (!src) return;
    var pop = document.createElement("span");
    pop.className = "fn-pop"; pop.id = id; pop.setAttribute("role", "note");
    var num = document.createElement("span");
    num.className = "fn-pop-num"; num.textContent = n;
    pop.appendChild(num);
    var body = document.createElement("span");
    body.className = "fn-pop-body";
    src.childNodes.forEach(function (c) {
      if (!(c.classList && c.classList.contains("fn-back"))) body.appendChild(c.cloneNode(true));
    });
    pop.appendChild(body);
    var close = document.createElement("button");
    close.type = "button"; close.className = "fn-pop-close";
    close.setAttribute("aria-label", document.documentElement.lang === "en" ? "Close note" : "Noot sluiten");
    close.textContent = "×";
    close.addEventListener("click", function () { toggle(a); a.focus(); });
    pop.appendChild(close);
    var host = a.closest(".essay") || a.parentNode;
    host.appendChild(pop);
    var h = host.getBoundingClientRect(), r = a.getBoundingClientRect();
    pop.style.top = (r.bottom - h.top + 8) + "px";
    a.setAttribute("aria-controls", id);
    a.setAttribute("aria-expanded", "true");
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest(".fn-ref a");
    if (a) { e.preventDefault(); toggle(a); }
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var p = document.querySelector(".fn-pop");
    if (!p) return;
    var a = document.querySelector('[aria-controls="' + p.id + '"]');
    closeAll(); if (a) a.focus();
  });
  // Wie via een link naar een noot onderaan komt, krijgt het vakje open.
  function openFor(hash) {
    if (!hash || hash.length < 2) return;
    var el = document.getElementById(decodeURIComponent(hash.slice(1)));
    var box = el && el.closest && el.closest("details");
    if (box && !box.open) { box.open = true; el.scrollIntoView(); }
  }
  window.addEventListener("resize", function () { closeAll(); });
  window.addEventListener("hashchange", function () { openFor(location.hash); });
  if (document.readyState !== "loading") openFor(location.hash);
  else document.addEventListener("DOMContentLoaded", function () { openFor(location.hash); });
})();
