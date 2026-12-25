(function () {
  var d = document.documentElement;
  var saved = null;
  try { saved = localStorage.getItem("dh-theme"); } catch (e) {}
  d.setAttribute("data-theme", saved || d.getAttribute("data-default") || "light");
  document.addEventListener("DOMContentLoaded", function () {
    var b = document.createElement("button");
    b.type = "button";
    b.className = "theme-btn";
    function paint() {
      var dark = d.getAttribute("data-theme") === "dark";
      b.innerHTML = dark ? "&#9728;" : "&#127769;";
      b.title = dark ? "Day mode" : "Night mode";
    }
    b.onclick = function () {
      var next = d.getAttribute("data-theme") === "dark" ? "light" : "dark";
      d.setAttribute("data-theme", next);
      try { localStorage.setItem("dh-theme", next); } catch (e) {}
      paint();
    };
    var host = document.querySelector("header.nav nav") || document.querySelector(".top-actions") || document.querySelector(".top-right");
    if (host) { host.appendChild(b); } else { b.className = "theme-btn theme-fixed"; document.body.appendChild(b); }
    paint();
  });
})();
