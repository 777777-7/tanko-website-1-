(function () {
  var el = document.getElementById("picker-data");
  if (!el) return;
  var data;
  try { data = JSON.parse(el.textContent); } catch (e) { return; }
  var base = data.base || "/";
  var axes = data.axes || [];
  var variants = data.variants || [];
  if (!variants.length) return;
  var bySku = {};
  variants.forEach(function (v) { if (!bySku[v.sku]) bySku[v.sku] = v; });  // first colour is the cover photo
  var current = bySku[data.defaultSku] || variants[0];
  var selection = Object.assign({}, current.values);
  var optContainer = document.getElementById("opt-container");
  var specList = document.getElementById("product-specs");
  var stageImg = document.getElementById("stage-img");
  var modelVal = document.getElementById("model-val");
  var quoteLink = document.getElementById("quote-link");           // legacy — may be null
  var detailsLink = document.getElementById("details-link");
  var addBtn = document.getElementById("add-to-basket");            // basket-flow replacement
  var thumbsWrap = document.getElementById("stage-thumbs");
  var priceBox = document.getElementById("price");
  var priceVal = document.getElementById("price-val");
  var waLink = document.getElementById("wa-product");
  var WORDS = {
    ms: { "Dimensions": "Ukuran", "Material / Top": "Bahan / permukaan", "Colour": "Warna", "Load capacity": "Kapasiti beban", "Price on request": "Harga atas permintaan" },
    zh: { "Dimensions": "尺寸", "Material / Top": "材质 / 台面", "Colour": "颜色", "Load capacity": "承重", "Price on request": "价格请询问" }
  }[(document.documentElement.lang || "").slice(0, 2)] || {};
  function say(s) { return WORDS[s] || s; }
  // Shown text only: "Wood(W)" reads "Wood", "Perforated board(H600)+Shelf" reads "Perforated board H600 + Shelf". The data keeps its codes.
  function pretty(s) {
    return String(s).replace(/\s*\((?:F|N|S|W)\)/g, "").replace(/\s*\((T[GH]|G|H\d+)\)/g, " $1 ").replace(/\s*\+\s*/g, " + ").replace(/\s+/g, " ").trim();
  }
  // Chinese pages: option words, longest phrase first
  var ZH = "Drawer Qty (Color)|抽屉数量（颜色）|Model No. (color)|型号（颜色）|Cabinet (slide system)|柜体（滑轨式）|Closed end hook|封口挂钩|Semicircle hook|半圆挂钩|Independent type|独立式|Combination lock|密码锁|Perforated board|洞洞板|standard drawer|标准抽屉|Hanging Cabinet|吊柜|Stainless steel|不锈钢|Top / Material|台面 / 材质|Doors / layout|门数 / 布局|Specification|规格|Pull-out Rack|抽拉式货架|Tool Holders|刀柄规格|Linkable type|可连接式|Cabinet legs|柜脚|Laminate top|美耐板桌面|Spring Clips|弹簧夹|Parts cabinet|零件柜|Parts drawer|零件抽屉|Storage unit|储物单元|Tanko-top|Tanko 桌面|anti-static|防静电|transparent|透明|Combination|组合|Shelf depth|层板深度|Wall cabinet|壁柜|Tool Cabinet|工具柜|Single hook|单钩|Double hook|双钩|Accessories|配件|Independent|独立式|Desktop top|桌面板|Stand-alone|独立式|Top / legs|台面 / 柜脚|Rubber top|橡胶桌面|Rubber mat|橡胶垫|Dimensions|尺寸|Shelf Qty|层板数量|Hoist Rail|吊轨|Drawer Qty|抽屉数量|Perforated|洞洞板|Side panel|侧板|Back panel|背板|Hooks Set|挂钩组|Steel Top|钢制台面|Panel set|背板组合|Top Cover|顶盖|Top chest|顶箱|Loop hook|环形钩|Steel drawer|钢制抽屉|Stainless|不锈钢|Wood top|木质桌面|Linkable|可连接式|Louvred|百叶板|T drawer|T 型抽屉|Laminate|美耐板|Key Lock|钥匙锁|Standard|标准型|PVC mat|PVC 垫|Cabinet|柜体|Drawers|抽屉|Drawer|抽屉|Layer|层|layers|层|Colour|颜色|Rubber|橡胶|Socket|插座|Mobile|移动式|U hook|U 型钩|L hook|L 型钩|V hook|V 型钩|Yellow|黄色|Orange|橙色|Model|型号|Panel|背板|Width|宽度|Shelf|层板|Light|照明|Black|黑色|White|白色|Green|绿色|doors|门|large|大|small|小|Bins|料盒|Type|类型|Lock|锁|Wood|木质|None|无|Gray|灰色|Blue|蓝色|Pink|粉色|legs|柜脚|type|型|pcs|件|Red|红色|Yes|有|No|无".split("|");
  var zh = {}, zhRx = null;
  if ((document.documentElement.lang || "").slice(0, 2) === "zh") {
    for (var z = 0; z < ZH.length; z += 2) zh[ZH[z].toLowerCase()] = ZH[z + 1];
    zhRx = new RegExp("(^|[^A-Za-z])(" + ZH.filter(function (_, i) { return i % 2 === 0; }).map(function (w) { return w.replace(/[.()\/]/g, "\\$&"); }).join("|") + ")(?![A-Za-z])", "gi");
  }
  function local(s) {
    s = pretty(s);
    return zhRx ? s.replace(zhRx, function (_, b, w) { return b + zh[w.toLowerCase()]; }) : s;
  }
  function shownModel(sep, words) {
    var s = String(current.sku || "").replace(/\s*\(([^()]*)\)\s*$/, sep + "$1");
    return s + extras().map(function (v) { return sep + (words || pretty)(v); }).join("");
  }
  function findExact(sel) {
    for (var i = 0; i < variants.length; i++) {
      var ok = true;
      for (var k in sel) {
        if (String(variants[i].values[k]) !== String(sel[k])) { ok = false; break; }
      }
      if (ok) return variants[i];
    }
    return null;
  }
  function isAvailable(axisKey, value) {
    for (var i = 0; i < variants.length; i++) {
      var v = variants[i];
      if (String(v.values[axisKey]) !== String(value)) continue;
      var ok = true;
      for (var a = 0; a < axes.length; a++) {
        var k = axes[a].key;
        if (k === axisKey) continue;
        if (String(v.values[k]) !== String(selection[k])) { ok = false; break; }
      }
      if (ok) return true;
    }
    return false;
  }
  function chooseValue(axisKey, value) {
    var trial = Object.assign({}, selection);
    trial[axisKey] = value;
    var match = findExact(trial);
    if (!match) {
      for (var i = 0; i < variants.length; i++) {
        if (String(variants[i].values[axisKey]) === String(value)) { match = variants[i]; break; }
      }
    }
    if (!match) return;
    current = match;
    selection = Object.assign({}, match.values);
    render();
  }
  function renderOptions() {
    optContainer.innerHTML = "";
    axes.forEach(function (axis) {
      var group = document.createElement("div");
      group.className = "opt-group";
      var head = document.createElement("div");
      head.className = "opt-head";
      head.innerHTML = '<span class="opt-label">' + local(axis.label) + '</span>' +
                       '<span class="opt-chosen">' + local(selection[axis.key] || "") + '</span>';
      group.appendChild(head);
      var choices = document.createElement("div");
      choices.className = "opt-choices";
      axis.values.forEach(function (val) {
        var b = document.createElement("button");
        b.type = "button";
        b.className = "opt-choice";
        b.textContent = local(val);
        b.setAttribute("aria-pressed", String(selection[axis.key]) === String(val) ? "true" : "false");
        b.setAttribute("data-available", isAvailable(axis.key, val) ? "true" : "false");
        b.addEventListener("click", function () { chooseValue(axis.key, val); });
        choices.appendChild(b);
      });
      group.appendChild(choices);
      optContainer.appendChild(group);
    });
  }
  function renderSpecs() {
    var rows = [];
    if (current.dims) rows.push([say("Dimensions"), String(current.dims).replace(/(\d)\s*[x×]\s*(?=[A-Z])/g, "$1 × ").replace(/(\d)mm\b/g, "$1 mm")]);
    if (current.material) rows.push([say("Material / Top"), local(current.material)]);
    if (current.color) rows.push([say("Colour"), local(current.color)]);
    if (current.load) rows.push([say("Load capacity"), current.load]);
    var covered = { "Top": 1, "Material": 1, "Color": 1, "Colour": 1, "__color__": 1, "__model__": 1 };
    axes.forEach(function (axis) {
      if (covered[axis.key]) return;
      var v = current.values[axis.key];
      if (v && String(v).toLowerCase() !== "none") rows.push([local(axis.label), local(v)]);
    });
    specList.innerHTML = rows.map(function (r) {
      return '<li><span class="k">' + r[0] + '</span><span class="v">' + r[1] + '</span></li>';
    }).join("");
  }
  function currentImages() {
    var ai = current.attr_images || {};
    var picked = [];
    Object.keys(selection).forEach(function (k) {
      var v = String(selection[k] || "").toLowerCase();
      // some photo keys lack the closing bracket: "egl-185m (red"
      var hit = v && (ai[v] || ai[v.replace(/\)$/, "")]);
      if (hit) picked = picked.concat(hit);
    });
    var seen = {}, out = [];
    picked.forEach(function (p) { if (!seen[p]) { seen[p] = 1; out.push(p); } });
    if (out.length) return out;
    if (current.thumbs && current.thumbs.length) return current.thumbs.slice();
    return current.image ? [current.image] : [];
  }
  function toWebp(path) {
    return path.replace(/\.jpg$/i, ".webp").replace(/\.png$/i, ".webp");
  }
  function toWebp800(path) {
    return path.replace(/\.jpg$/i, "-w800.webp").replace(/\.png$/i, "-w800.webp");
  }
  function setStageImage(imgPath) {
    var full = base + toWebp(imgPath);
    var w800 = base + toWebp800(imgPath);
    stageImg.src = full;
    stageImg.srcset = w800 + " 800w, " + full + " 1200w";
  }
  function renderMedia() {
    var imgs = currentImages();
    if (imgs.length) setStageImage(imgs[0]);
    stageImg.alt = data.family + " — " + current.sku;
    if (thumbsWrap) {
      thumbsWrap.innerHTML = "";
      var thumbs = imgs;
      thumbs.forEach(function (t, i) {
        var btn = document.createElement("button");
        btn.type = "button";
        if (i === 0) btn.className = "active";
        btn.setAttribute("data-src", base + t);
        btn.innerHTML = '<img src="' + base + toWebp800(t) + '" alt="' + current.sku + ' view ' + (i + 1) + '">';
        btn.addEventListener("click", function () {
          setStageImage(t);
          Array.prototype.forEach.call(thumbsWrap.children, function (c) { c.className = ""; });
          btn.className = "active";
        });
        thumbsWrap.appendChild(btn);
      });
      thumbsWrap.style.display = thumbs.length > 1 ? "flex" : "none";
    }
  }
  function extras() {
    var suffixKeys = ["Top", "Material", "Color", "Colour", "__color__"];
    var pieces = [];
    var skuLc = String(current.sku || "").toLowerCase();
    suffixKeys.forEach(function (k) {
      var v = selection[k];
      if (!v || String(v).toLowerCase() === "none") return;
      if (pieces.indexOf(v) >= 0) return;
      if (skuLc.indexOf("(" + String(v).toLowerCase()) >= 0) return; // already in SKU
      pieces.push(v);
    });
    return pieces;
  }
  function displaySku() {
    var pieces = extras();
    return pieces.length ? current.sku + "(" + pieces.join(", ") + ")" : current.sku;
  }
  function render() {
    var dsku = displaySku();
    if (modelVal) modelVal.textContent = shownModel(" · ", local);
    if (quoteLink) quoteLink.href = base + "enquiry/?sku=" + encodeURIComponent(dsku);
    if (addBtn) {
      addBtn.setAttribute("data-sku", dsku);
      var imgs = currentImages();
      var pickImg = imgs[0] || current.image;
      if (pickImg) addBtn.setAttribute("data-image", pickImg);
      if (current.url) addBtn.setAttribute("data-url", current.url);
      addBtn.setAttribute("data-name",
        (data.family || "") + " — " + dsku);
    }
    if (detailsLink) {
      if (current.url) { detailsLink.href = base + current.url; detailsLink.style.display = ""; }
      else { detailsLink.style.display = "none"; }
    }
    if (priceBox) { priceBox.hidden = false; priceVal.textContent = current.price || say("Price on request"); }
    if (waLink) waLink.setAttribute("data-wa", (data.family || "") + " " + shownModel(", "));
    renderOptions();
    renderSpecs();
    renderMedia();
  }
  render();
})();