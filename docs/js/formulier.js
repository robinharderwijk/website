// Het contactformulier laadt de scripts van Web3Forms en hCaptcha pas wanneer iemand het formulier gebruikt.
(function () {
  var form = document.querySelector("form.contact");
  if (!form) return;
  var loaded = false;
  function load() {
    if (loaded) return;
    loaded = true;
    var s = document.createElement("script");
    s.src = "https://web3forms.com/client/script.js";
    s.async = true;
    document.head.appendChild(s);
  }
  ["focusin", "pointerdown", "keydown"].forEach(function (ev) {
    form.addEventListener(ev, load, { once: true });
  });
})();
