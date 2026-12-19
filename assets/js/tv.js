/* Channel change: the tube tunes in when a page arrives and tunes out before following a link to another page here.
   Without JavaScript, or for visitors who prefer reduced motion, pages simply appear. */
(function () {
  var TUNE_IN = 520, TUNE_OUT = 200; // keep in step with the tune-in / tune-out animations in style.css
  var root = document.documentElement;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  if (!reduce.matches) root.classList.add("tv-pending"); // hide the picture until it starts tuning in
  var screen, canvas, ctx, raf = 0, timer = 0;

  function staticFor(ms) {
    cancelAnimationFrame(raf);
    var end = performance.now() + ms;
    (function frame(now) {
      var img = ctx.createImageData(canvas.width, canvas.height), d = img.data;
      for (var i = 0; i < d.length; i += 4) {
        var v = Math.random() * 255;
        d[i] = v * 0.25; d[i + 1] = v; d[i + 2] = v * 0.2; d[i + 3] = 255;
      }
      ctx.putImageData(img, 0, 0);
      if (now < end) raf = requestAnimationFrame(frame);
    })(performance.now());
  }

  function tune(phase) {
    var ms = phase === "in" ? TUNE_IN : TUNE_OUT;
    root.classList.remove("tv-pending");
    screen.classList.remove("tune-in", "tune-out");
    void screen.offsetWidth; // restart the animation
    screen.classList.add("tune-" + phase);
    staticFor(ms);
    clearTimeout(timer);
    if (phase === "in") timer = setTimeout(function () { screen.classList.remove("tune-in"); }, ms);
    return ms;
  }

  function isLocalLink(a) {
    if (!a || a.target || a.hasAttribute("download")) return false;
    var href = a.getAttribute("href");
    if (!href || href.charAt(0) === "#") return false;
    return a.origin === location.origin && !(a.pathname === location.pathname && a.hash);
  }

  document.addEventListener("DOMContentLoaded", function () {
    screen = document.querySelector(".screen");
    if (!screen || reduce.matches) { root.classList.remove("tv-pending"); return; }
    canvas = document.createElement("canvas");
    canvas.className = "snow";
    canvas.width = 160; canvas.height = 100;
    canvas.setAttribute("aria-hidden", "true");
    screen.appendChild(canvas);
    ctx = canvas.getContext("2d");
    tune("in");

    document.addEventListener("click", function (e) {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      var a = e.target.closest("a");
      if (!isLocalLink(a)) return;
      e.preventDefault();
      setTimeout(function () { location.href = a.href; }, tune("out"));
    });
  });

  // Back/forward can restore a page from cache, still showing static: tune in again.
  window.addEventListener("pageshow", function (e) {
    if (e.persisted && ctx) tune("in");
  });
})();
