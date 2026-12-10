// Mobile menu and share links.
(function () {
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  var url = window.location.href.split("#")[0];
  document.querySelectorAll(".share").forEach(function (box) {
    var title = box.getAttribute("data-title") || document.title;
    var u = encodeURIComponent(url);
    var t = encodeURIComponent(title);
    var targets = {
      linkedin: "https://www.linkedin.com/sharing/share-offsite/?url=" + u,
      x: "https://twitter.com/intent/tweet?url=" + u + "&text=" + t,
      whatsapp: "https://wa.me/?text=" + t + "%20" + u
    };
    box.querySelectorAll("a[data-share]").forEach(function (a) {
      a.href = targets[a.getAttribute("data-share")];
      a.target = "_blank";
    });
    var copy = box.querySelector('[data-share="copy"]');
    if (copy) {
      copy.addEventListener("click", function () {
        try {
          navigator.clipboard.writeText(url).then(function () {
            copy.textContent = "Link copied";
            setTimeout(function () { copy.textContent = "Copy link"; }, 2000);
          });
        } catch (e) {
          window.prompt("Copy this link:", url);
        }
      });
    }
  });
})();
