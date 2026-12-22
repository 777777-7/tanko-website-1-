/* Small behaviours shared by every page: WhatsApp links that name the product, the sideways product row,
   menu pictures that load only when the menu is about to open, and the language choice inside the phone menu. */
(function () {
  var lang = (document.documentElement.lang || "en").slice(0, 2);
  var NUMBER = "601158419886";

  function message(name) {
    if (lang === "zh") return "你好 Primaxs，我想了解 " + (name || "Tanko 储存产品") + "，可以报价吗？";
    if (lang === "ms") return "Hai Primaxs, saya berminat dengan " + (name || "produk Tanko") + ". Boleh beri sebut harga?";
    return "Hi Primaxs, I'm interested in " + (name || "Tanko storage products") + ". Could you send me a quotation?";
  }
  function url(name) { return "https://wa.me/" + NUMBER + "?text=" + encodeURIComponent(message(name) + (name ? "\n" + location.origin + location.pathname : "")); }
  // the product this page is about, so the header and floating buttons can name it too
  function pageProduct() {
    var el = document.querySelector("main [data-wa]");
    return el ? el.getAttribute("data-wa") : "";
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest("a[data-wa]");
    if (a) a.href = url(a.getAttribute("data-wa") || pageProduct());
  }, true);
  window.PrimaxsSite = { waUrl: url, pageProduct: pageProduct, lang: lang };

  var shelf = document.querySelector(".shelf");
  if (shelf) {
    var btns = document.querySelectorAll("[data-shelf]");
    var sync = function () {
      var end = shelf.scrollWidth - shelf.clientWidth - 4;
      btns.forEach(function (b) { b.disabled = b.getAttribute("data-shelf") === "-1" ? shelf.scrollLeft < 4 : shelf.scrollLeft > end; });
    };
    btns.forEach(function (b) {
      b.addEventListener("click", function () { shelf.scrollBy({ left: +b.getAttribute("data-shelf") * shelf.clientWidth * .75, behavior: "smooth" }); });
    });
    shelf.addEventListener("scroll", sync, { passive: true });
    window.addEventListener("resize", sync);
    sync();
  }

  var head = document.querySelector(".site-header");
  if (head) {
    var warm = function () { head.querySelectorAll(".mega img").forEach(function (i) { i.loading = "eager"; }); };
    head.addEventListener("pointerenter", warm, { once: true });
    head.addEventListener("focusin", warm, { once: true });
    var links = head.querySelectorAll(".lang-pick .dropdown a"), list = head.querySelector(".mobnav-panel > ul");
    if (links.length && list) {
      var li = document.createElement("li");
      li.className = "mob-lang";
      links.forEach(function (a) { li.appendChild(a.cloneNode(true)); });
      list.insertBefore(li, list.firstChild);
    }
  }
})();
