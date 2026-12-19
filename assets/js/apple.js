/* Home page: near the pointer, the letters of CABALADADÁ turn red (the apple after it is pure CSS :hover).
   Only for a mouse or trackpad; touch screens see the plain wordmark. */
(function () {
  if (!window.matchMedia("(hover: hover) and (pointer: fine)").matches) return;
  document.addEventListener("DOMContentLoaded", function () {
    var banner = document.querySelector(".banner");
    if (!banner) return;
    var NEAR = 80; // px around the wordmark where the lens switches on
    var pending = false, px = 0, py = 0;

    function update() {
      pending = false;
      var b = banner.getBoundingClientRect();
      var near = px > b.left - NEAR && px < b.right + NEAR && py > b.top - NEAR && py < b.bottom + NEAR;
      banner.classList.toggle("lit", near);
      if (!near) return;
      banner.style.setProperty("--lens", Math.max(80, b.height * 1.25) + "px");
      banner.style.setProperty("--x", (px - b.left) + "px");
      banner.style.setProperty("--y", (py - b.top) + "px");
    }

    document.addEventListener("pointermove", function (e) {
      px = e.clientX; py = e.clientY;
      if (!pending) { pending = true; requestAnimationFrame(update); }
    });
    document.addEventListener("pointerleave", function () { banner.classList.remove("lit"); });
  });
})();
