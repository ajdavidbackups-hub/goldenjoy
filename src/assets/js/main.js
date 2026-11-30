(function () {
  "use strict";
  var root = document.documentElement;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var finePointer = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  root.classList.add("js");

  /* ---------- Theme ---------- */
  var darkMQ = window.matchMedia("(prefers-color-scheme: dark)");
  function currentTheme() { return root.getAttribute("data-theme") || (darkMQ.matches ? "dark" : "light"); }
  function emitTheme() { window.dispatchEvent(new Event("themechange")); }
  darkMQ.addEventListener && darkMQ.addEventListener("change", emitTheme);
  var themeBtn = document.querySelector("[data-theme-toggle]");
  if (themeBtn) {
    themeBtn.addEventListener("click", function (ev) {
      var next = currentTheme() === "dark" ? "light" : "dark";
      function apply() {
        root.setAttribute("data-theme", next);
        try { localStorage.setItem("gj-theme", next); } catch (e) {}
        emitTheme();
      }
      if (!document.startViewTransition || reduce) return apply();
      var x = ev.clientX || window.innerWidth - 60, y = ev.clientY || 38;
      var r = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
      var vt = document.startViewTransition(apply);
      vt.ready.then(function () {
        root.animate({ clipPath: ["circle(0px at " + x + "px " + y + "px)", "circle(" + r + "px at " + x + "px " + y + "px)"] },
          { duration: 700, easing: "cubic-bezier(.7,0,.2,1)", pseudoElement: "::view-transition-new(root)" });
      }).catch(function () {});
    });
  }

  /* ---------- Header + progress ---------- */
  var header = document.querySelector("[data-header]");
  var bar = document.querySelector(".progress"), wa = document.querySelector(".wa");
  var lastY = window.scrollY;
  var scrollHandlers = [];
  function onScroll() {
    var y = window.scrollY;
    if (header) {
      header.classList.toggle("solid", y > 20);
      if (!header.classList.contains("menu-open")) header.classList.toggle("hide", y > 300 && y > lastY + 2);
      if (y < lastY - 2) header.classList.remove("hide");
    }
    lastY = y;
    if (wa) wa.classList.toggle("show", y > innerHeight * 0.5);
    if (bar) { var h = document.documentElement.scrollHeight - innerHeight; bar.style.transform = "scaleX(" + (h > 0 ? y / h : 0) + ")"; }
    for (var i = 0; i < scrollHandlers.length; i++) scrollHandlers[i]();
  }
  var ticking = false;
  window.addEventListener("scroll", function () {
    if (!ticking) { ticking = true; requestAnimationFrame(function () { ticking = false; onScroll(); }); }
  }, { passive: true });

  /* ---------- Mobile menu ---------- */
  var burger = document.querySelector("[data-menu]"), nav = document.getElementById("nav");
  if (burger && nav) {
    var setMenu = function (open) {
      burger.setAttribute("aria-expanded", String(open));
      nav.classList.toggle("open", open);
      header.classList.toggle("menu-open", open);
      document.body.style.overflow = open ? "hidden" : "";
    };
    burger.addEventListener("click", function () { setMenu(burger.getAttribute("aria-expanded") !== "true"); });
    nav.addEventListener("click", function (e) { if (e.target.closest("a")) setMenu(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") setMenu(false); });
    window.addEventListener("resize", function () { if (innerWidth > 900) setMenu(false); });
  }

  /* ---------- Reveal ---------- */
  var revealEls = document.querySelectorAll(".reveal, .split, .img-reveal");
  if ("IntersectionObserver" in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add("in");
        io.unobserve(en.target);
        var c = en.target.querySelector && en.target.querySelector("[data-count]");
        if (en.target.hasAttribute("data-count")) c = en.target;
        if (c) countUp(c);
      });
    }, { rootMargin: "0px 0px -10% 0px", threshold: 0.05 });
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add("in"); });
  }

  function countUp(el) {
    var end = parseInt(el.getAttribute("data-count"), 10);
    if (!end || reduce) return;
    var t0 = null, dur = 1400;
    function step(t) {
      if (!t0) t0 = t;
      var p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 4);
      el.textContent = Math.round(end * e);
      if (p < 1) requestAnimationFrame(step);
    }
    el.textContent = "0";
    requestAnimationFrame(step);
  }

  /* ---------- Statement word highlight ---------- */
  document.querySelectorAll("[data-words]").forEach(function (el) {
    var spans = el.querySelectorAll("span");
    if (reduce) { spans.forEach(function (s) { s.classList.add("on"); }); return; }
    scrollHandlers.push(function () {
      var r = el.getBoundingClientRect();
      var start = innerHeight * 0.85, end = innerHeight * 0.35;
      var p = (start - r.top) / (r.height + start - end);
      p = Math.max(0, Math.min(1, p));
      var n = Math.round(p * spans.length);
      for (var i = 0; i < spans.length; i++) spans[i].classList.toggle("on", i < n);
    });
  });

  /* ---------- Process line ---------- */
  var steps = document.querySelector("[data-steps]");
  if (steps) {
    var line = steps.querySelector(".steps-line i"), items = steps.querySelectorAll(".step");
    scrollHandlers.push(function () {
      var r = steps.getBoundingClientRect();
      var p = reduce ? 1 : Math.max(0, Math.min(1, (innerHeight * 0.8 - r.top) / (r.height * 0.9)));
      if (line) line.style.setProperty("--p", p);
      items.forEach(function (it, i) { it.classList.toggle("lit", p >= i / items.length + 0.02 || p === 1); });
    });
  }

  /* ---------- Parallax bands ---------- */
  var bands = document.querySelectorAll(".band img");
  if (bands.length && !reduce) {
    scrollHandlers.push(function () {
      bands.forEach(function (img) {
        var r = img.parentElement.getBoundingClientRect();
        if (r.bottom < 0 || r.top > innerHeight) return;
        var p = (r.top + r.height / 2 - innerHeight / 2) / innerHeight;
        img.style.transform = "translate3d(0," + (p * -12) + "%,0)";
      });
    });
  }

  /* ---------- Service index: swap image on hover/focus ---------- */
  var idxList = document.querySelector("[data-idx]");
  if (idxList) {
    var lis = idxList.querySelectorAll("li"), mimgs = document.querySelectorAll(".idx-media img");
    var setActive = function (i) {
      lis.forEach(function (li, k) { li.classList.toggle("on", k === i); });
      mimgs.forEach(function (im, k) { im.classList.toggle("on", k === i); });
    };
    lis.forEach(function (li, i) {
      li.addEventListener("mouseenter", function () { setActive(i); });
      li.addEventListener("focusin", function () { setActive(i); });
    });
    idxList.addEventListener("mouseleave", function () { lis.forEach(function (li) { li.classList.remove("on"); }); });
  }

  /* ---------- Magnetic ---------- */
  if (finePointer && !reduce) {
    document.querySelectorAll("[data-magnetic]").forEach(function (el) {
      var target = el.closest(".cta-big") || el;
      target.addEventListener("mousemove", function (e) {
        var r = el.getBoundingClientRect();
        var dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2);
        el.style.transform = "translate(" + dx * 0.25 + "px," + dy * 0.25 + "px)";
      });
      target.addEventListener("mouseleave", function () { el.style.transform = ""; });
    });
  }

  /* ---------- Globe ---------- */
  var canvas = document.querySelector("[data-globe]");
  if (canvas && canvas.getContext) initGlobe(canvas);

  function initGlobe(cv) {
    var ctx = cv.getContext("2d");
    var places = [
      [1.35, 103.82, 1], [25.2, 55.27], [22.32, 114.17], [51.5, -0.12], [-33.87, 151.21],
      [-4.68, 55.49], [18.42, -64.62], [-20.35, 57.55], [35.9, 14.51], [35.68, 139.69], [50.11, 8.68]
    ];
    var D = Math.PI / 180;
    var pts = [], N = 1400, ga = Math.PI * (3 - Math.sqrt(5));
    for (var i = 0; i < N; i++) {
      var y = 1 - (i / (N - 1)) * 2, rr = Math.sqrt(1 - y * y), th = ga * i;
      pts.push([Math.asin(y), Math.atan2(Math.sin(th) * rr, Math.cos(th) * rr)]);
    }
    var lon0 = 95 * D, tilt = 22 * D, vel = reduce ? 0 : 0.0012, dragging = false, lastX = 0, size = 0, dpr = 1;
    var colors = {};
    function readColors() {
      var cs = getComputedStyle(root);
      colors.fg = cs.getPropertyValue("--fg").trim();
      colors.accent = cs.getPropertyValue("--accent").trim();
      colors.muted = cs.getPropertyValue("--muted").trim();
    }
    readColors();
    window.addEventListener("themechange", function () { setTimeout(function () { readColors(); draw(); }, 20); });

    function resize() {
      dpr = Math.min(2, window.devicePixelRatio || 1);
      var r = cv.getBoundingClientRect();
      size = Math.max(10, Math.min(r.width, r.height));
      cv.width = r.width * dpr; cv.height = r.height * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    function proj(lat, lon) {
      var cl = Math.cos(lat), dl = lon - lon0;
      var x = cl * Math.sin(dl);
      var yy = Math.cos(tilt) * Math.sin(lat) - Math.sin(tilt) * cl * Math.cos(dl);
      var z = Math.sin(tilt) * Math.sin(lat) + Math.cos(tilt) * cl * Math.cos(dl);
      return [x, -yy, z];
    }
    function toVec(lat, lon) { return [Math.cos(lat) * Math.cos(lon), Math.cos(lat) * Math.sin(lon), Math.sin(lat)]; }
    function toLL(v) { var l = Math.hypot(v[0], v[1], v[2]); return [Math.asin(v[2] / l), Math.atan2(v[1], v[0])]; }
    var t0 = performance.now();

    function draw(now) {
      var W = cv.width / dpr, H = cv.height / dpr, R = size * 0.42, cx = W / 2, cy = H / 2;
      ctx.clearRect(0, 0, W, H);
      // outline + atmosphere
      ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2);
      ctx.strokeStyle = colors.fg; ctx.globalAlpha = 0.18; ctx.lineWidth = 1; ctx.stroke();
      ctx.globalAlpha = 1;
      // meridians
      ctx.lineWidth = 0.6;
      for (var m = 0; m < 12; m++) {
        var lonM = m * 30 * D; ctx.beginPath(); var started = false;
        for (var la = -90; la <= 90; la += 4) {
          var p = proj(la * D, lonM);
          if (p[2] > 0) { var X = cx + p[0] * R, Y = cy + p[1] * R; if (!started) { ctx.moveTo(X, Y); started = true; } else ctx.lineTo(X, Y); } else started = false;
        }
        ctx.strokeStyle = colors.fg; ctx.globalAlpha = 0.07; ctx.stroke();
      }
      // dots
      ctx.fillStyle = colors.fg;
      for (var k = 0; k < pts.length; k++) {
        var q = proj(pts[k][0], pts[k][1]);
        if (q[2] <= 0) continue;
        ctx.globalAlpha = 0.12 + q[2] * 0.42;
        var s = 0.6 + q[2] * 0.9;
        ctx.fillRect(cx + q[0] * R - s / 2, cy + q[1] * R - s / 2, s, s);
      }
      // arcs from Singapore
      var t = ((now || t0) - t0) / 1000;
      var a = toVec(places[0][0] * D, places[0][1] * D);
      ctx.lineWidth = 1.2; ctx.strokeStyle = colors.accent;
      for (var j = 1; j < places.length; j++) {
        var b = toVec(places[j][0] * D, places[j][1] * D);
        var prog = reduce ? 1 : Math.min(1, Math.max(0, (t - j * 0.25) / 1.6));
        if (prog <= 0) continue;
        ctx.beginPath(); var st = false, steps = 48;
        for (var sIdx = 0; sIdx <= steps * prog; sIdx++) {
          var u = sIdx / steps;
          var v = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
          var ll = toLL(v), lift = 1 + 0.18 * Math.sin(Math.PI * u);
          var pp = proj(ll[0], ll[1]);
          if (pp[2] > 0.02) {
            var px = cx + pp[0] * R * lift, py = cy + pp[1] * R * lift;
            if (!st) { ctx.moveTo(px, py); st = true; } else ctx.lineTo(px, py);
          } else st = false;
        }
        ctx.globalAlpha = 0.75; ctx.stroke();
      }
      // places
      for (var n = 0; n < places.length; n++) {
        var pl = proj(places[n][0] * D, places[n][1] * D);
        if (pl[2] <= 0) continue;
        var X2 = cx + pl[0] * R, Y2 = cy + pl[1] * R;
        var pulse = reduce ? 0 : (t * 0.8 + n * 0.17) % 1;
        ctx.globalAlpha = (1 - pulse) * 0.6 * pl[2];
        ctx.beginPath(); ctx.arc(X2, Y2, 3 + pulse * (n === 0 ? 18 : 10), 0, Math.PI * 2); ctx.strokeStyle = colors.accent; ctx.lineWidth = 1; ctx.stroke();
        ctx.globalAlpha = 0.5 + pl[2] * 0.5;
        ctx.beginPath(); ctx.arc(X2, Y2, n === 0 ? 4 : 2.6, 0, Math.PI * 2); ctx.fillStyle = colors.accent; ctx.fill();
      }
      ctx.globalAlpha = 1;
    }

    var visible = true, running = false;
    function frame(now) {
      if (!visible) { running = false; return; }
      if (!dragging) lon0 -= vel;
      draw(now);
      requestAnimationFrame(frame);
    }
    function start() { if (!running && !reduce) { running = true; requestAnimationFrame(frame); } }
    resize(); draw(); start();
    window.addEventListener("resize", function () { resize(); draw(); });
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (en) { visible = en[0].isIntersecting; if (visible) start(); }).observe(cv);
    }
    cv.addEventListener("pointerdown", function (e) { dragging = true; lastX = e.clientX; cv.setPointerCapture(e.pointerId); });
    cv.addEventListener("pointermove", function (e) {
      if (!dragging) return;
      lon0 -= (e.clientX - lastX) * 0.006; lastX = e.clientX;
      if (reduce) draw();
    });
    ["pointerup", "pointercancel"].forEach(function (ev) { cv.addEventListener(ev, function () { dragging = false; }); });
  }

  /* ---------- Enquiry form -> WhatsApp / email ---------- */
  var form = document.querySelector("[data-enquiry]");
  if (form) {
    var cfg = JSON.parse(form.getAttribute("data-enquiry"));
    var err = form.querySelector(".form-error");
    var pre = new URLSearchParams(location.search).get("interest");
    if (pre) {
      var sel = form.elements.interest;
      for (var i = 0; i < sel.options.length; i++) if (sel.options[i].text === pre) sel.selectedIndex = i;
    }
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var via = (e.submitter && e.submitter.value) || "wa";
      var f = form.elements, name = f.name.value.trim(), msg = f.message.value.trim();
      if (!name || !msg) { err.textContent = cfg.required; err.hidden = false; (name ? f.message : f.name).focus(); return; }
      err.hidden = true;
      var L = cfg.labels;
      var text = cfg.intro + "\n\n" + L[0] + ": " + name + "\n" +
        (f.contact.value.trim() ? L[1] + ": " + f.contact.value.trim() + "\n" : "") +
        L[2] + ": " + f.interest.value + "\n" + L[3] + ": " + msg;
      if (via === "email") {
        location.href = "mailto:" + cfg.email + "?subject=" + encodeURIComponent("GOLDENJOY SOLUTIONS – " + f.interest.value) + "&body=" + encodeURIComponent(text);
      } else {
        window.open("https://wa.me/" + cfg.wa + "?text=" + encodeURIComponent(text), "_blank", "noopener");
      }
    });
  }

  onScroll();
})();
