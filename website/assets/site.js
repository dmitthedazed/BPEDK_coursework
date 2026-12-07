// Курсова · сайт-архів. Мова, тема, меню, малювання графіків, «перевір себе», цитування.
(function () {
  "use strict";
  var root = document.documentElement;
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  };

  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)");
  var reduced = function () { return !!(reduce && reduce.matches); };

  // ---- мова ----
  function setLang(l, animate) {
    root.setAttribute("data-lang", l);
    root.setAttribute("lang", l);
    store.set("bpedk-lang", l);
    var t = document.querySelector('meta[name="title-' + l + '"]');
    if (t) document.title = t.content;
    document.querySelectorAll("[data-aria-uk]").forEach(function (el) {
      el.setAttribute("aria-label", el.getAttribute("data-aria-" + l));
    });
    if (animate && !reduced()) {
      root.classList.remove("lang-fade");
      void root.offsetWidth;
      root.classList.add("lang-fade");
    }
  }
  setLang(root.getAttribute("data-lang") || "uk", false);
  document.querySelectorAll(".lang-btn").forEach(function (b) {
    b.addEventListener("click", function () {
      setLang(root.getAttribute("data-lang") === "uk" ? "en" : "uk", true);
    });
  });

  // ---- тема ----
  function isDark() {
    var t = root.getAttribute("data-theme");
    if (t) return t === "dark";
    return window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches;
  }
  document.querySelectorAll(".theme-btn").forEach(function (b) {
    b.addEventListener("click", function () {
      var next = isDark() ? "light" : "dark";
      var apply = function () {
        root.setAttribute("data-theme", next);
        store.set("bpedk-theme", next);
      };
      if (!document.startViewTransition || reduced()) {
        apply();
        return;
      }
      var rect = b.getBoundingClientRect();
      var x = rect.left + rect.width / 2;
      var y = rect.top + rect.height / 2;
      var maxR = Math.hypot(Math.max(x, window.innerWidth - x), Math.max(y, window.innerHeight - y));
      root.style.setProperty("--vt-x", x + "px");
      root.style.setProperty("--vt-y", y + "px");
      root.style.setProperty("--vt-r", Math.ceil(maxR) + "px");
      root.classList.add("theme-vt");
      var vt = document.startViewTransition(apply);
      vt.finished.finally(function () { root.classList.remove("theme-vt"); });
    });
  });

  // ---- меню на телефоні ----
  var menu = document.querySelector(".menu-btn");
  var nav = document.querySelector(".nav");
  if (menu && nav) {
    menu.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      menu.setAttribute("aria-expanded", open ? "true" : "false");
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) { nav.classList.remove("open"); menu.setAttribute("aria-expanded", "false"); }
    });
  }

  // ---- графіки та секції «малюються» чорнилом при вході в екран ----
  var targets = document.querySelectorAll(".draw, .finding, .screen-sec");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("on"); io.unobserve(e.target); }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -8% 0px" });
    targets.forEach(function (el) { io.observe(el); });
  } else {
    targets.forEach(function (el) { el.classList.add("on"); });
  }

  // ---- підказка скролу на обкладинці зникає, щойно сторінку прокручено ----
  if (document.querySelector(".scroll-cue")) {
    var syncCue = function () { root.classList.toggle("scrolled", window.scrollY > 36); };
    syncCue();
    window.addEventListener("scroll", syncCue, { passive: true });
  }

  // ---- повноекранні секції головної: плавне ковзання, глибина між екранами ----
  var stopHomeSpring = function () {};
  var isHomeFull = function () { return false; };
  var secs = Array.prototype.slice.call(document.querySelectorAll("body.home .screen-sec[id]"));
  if (secs.length) {
    var activeIdx = 0;
    var isFull = function () {
      return window.innerWidth >= 861 && window.innerHeight >= 680 && !reduced();
    };
    isHomeFull = isFull;

    var setActiveSec = function (id) {
      var idx = secs.findIndex(function (s) { return s.id === id; });
      if (idx >= 0) activeIdx = idx;
      document.querySelectorAll('.nav a[href*="#"]').forEach(function (a) {
        if (a.hash === "#" + id) a.setAttribute("aria-current", "page");
        else a.removeAttribute("aria-current");
      });
    };
    if ("IntersectionObserver" in window) {
      var activeIo = new IntersectionObserver(function (entries) {
        if (springRaf) return;
        entries.forEach(function (e) {
          if (e.isIntersecting) setActiveSec(e.target.id);
        });
      }, { rootMargin: "-42% 0px -42% 0px", threshold: 0 });
      secs.forEach(function (s) { activeIo.observe(s); });
    }

    var headerH = function () {
      var hdr = document.querySelector(".top");
      return hdr ? hdr.offsetHeight : 0;
    };
    var maxScroll = function () {
      return Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
    };
    var sectionY = function (el) {
      if (el === secs[0]) return 0;
      return Math.max(0, Math.min(el.getBoundingClientRect().top + window.scrollY - headerH(), maxScroll()));
    };
    // миттєвий scrollTo: інакше html { scroll-behavior: smooth } розмазує кожен кадр анімації
    var jump = function (y) { window.scrollTo({ top: y, left: 0, behavior: "instant" }); };

    // Критично згасаюча пружина: старт зі спокою (м'який розгін), без перельоту,
    // а при зміні цілі на ходу швидкість зберігається — рух не обривається.
    var springRaf = 0;
    var springPos = window.scrollY;
    var springVel = 0;
    var springTarget = window.scrollY;
    var settledAt = 0;
    var OMEGA = 7.4; // ≈ 0.9 с до повної зупинки
    var stopSpring = function () {
      if (springRaf) {
        cancelAnimationFrame(springRaf);
        springRaf = 0;
        springVel = 0;
        settledAt = performance.now();
        root.classList.remove("is-gliding");
      }
    };
    stopHomeSpring = stopSpring;
    window.addEventListener("touchstart", stopSpring, { passive: true });
    window.addEventListener("mousedown", function (e) {
      // клік по скролбару перериває анімацію
      if (e.clientX > document.documentElement.clientWidth) stopSpring();
    }, { passive: true });

    var springToY = function (targetY) {
      targetY = Math.max(0, Math.min(targetY, maxScroll()));
      if (reduced()) {
        stopSpring();
        jump(targetY);
        return;
      }
      springTarget = targetY;
      if (springRaf) return; // уже летимо — просто перенаправляємось
      springPos = window.scrollY;
      springVel = 0;
      root.classList.add("is-gliding");
      var k = OMEGA * OMEGA;
      var c = 2 * OMEGA;
      var last = performance.now();
      var step = function (now) {
        var dt = Math.min((now - last) / 1000, 1 / 30);
        last = now;
        // напівнеявний Ейлер у 4 підкроки — стабільно навіть на 30 fps
        for (var i = 0; i < 4; i++) {
          var h = dt / 4;
          springVel += (k * (springTarget - springPos) - c * springVel) * h;
          springPos += springVel * h;
        }
        if (Math.abs(springTarget - springPos) < 0.4 && Math.abs(springVel) < 6) {
          jump(springTarget);
          springRaf = 0;
          springVel = 0;
          settledAt = now;
          root.classList.remove("is-gliding");
          return;
        }
        jump(Math.max(0, Math.min(springPos, maxScroll())));
        springRaf = requestAnimationFrame(step);
      };
      springRaf = requestAnimationFrame(step);
    };

    var goToIdx = function (idx) {
      idx = Math.max(0, Math.min(secs.length - 1, idx));
      activeIdx = idx;
      var el = secs[idx];
      setActiveSec(el.id);
      springToY(sectionY(el));
      history.replaceState(null, "", idx === 0 ? location.pathname : "#" + el.id);
    };

    // ---- глибина: сусідні екрани тихо відступають назад, активний — у фокусі ----
    // p = 0 рівно тоді, коли секція стоїть на своєму місці; довгу секцію не гасимо, поки вона заповнює екран.
    var depthOn = false;
    var depthRaf = 0;
    var paintDepth = function () {
      depthRaf = 0;
      var full = isFull();
      if (!full) {
        if (depthOn) {
          secs.forEach(function (s) { s.style.removeProperty("--p"); s.style.removeProperty("--d"); });
          root.classList.remove("depth");
          depthOn = false;
        }
        return;
      }
      if (!depthOn) { root.classList.add("depth"); depthOn = true; }
      var vh = window.innerHeight;
      var y = window.scrollY;
      var hh = headerH();
      secs.forEach(function (s) {
        var top = sectionY(s);
        var extra = Math.max(0, s.offsetHeight - (vh - hh)); // наскільки секція вища за екран
        var p;
        if (y < top) p = (top - y) / vh;               // секція ще нижче
        else if (y > top + extra) p = -(y - top - extra) / vh; // уже пройшла вгору
        else p = 0;
        p = Math.max(-1, Math.min(1, p));
        s.style.setProperty("--p", p.toFixed(4));
        s.style.setProperty("--d", Math.abs(p).toFixed(4));
      });
    };
    var queueDepth = function () { if (!depthRaf) depthRaf = requestAnimationFrame(paintDepth); };
    window.addEventListener("scroll", queueDepth, { passive: true });
    window.addEventListener("resize", queueDepth);
    if (reduce && reduce.addEventListener) reduce.addEventListener("change", queueDepth);
    paintDepth();

    // Колесо миші / трекпад: один жест — один екран
    var lastWheelTime = 0;
    var lastWheelDir = 0;
    var prevAbsDelta = 0;
    window.addEventListener("wheel", function (e) {
      if (!isFull() || document.body.classList.contains("locked") || e.ctrlKey || Math.abs(e.deltaY) < 4) return;
      var dir = e.deltaY > 0 ? 1 : -1;
      var absDelta = Math.abs(e.deltaY);
      var now = performance.now();

      // якщо анімація НЕ біжить і поточна секція вища за екран, даємо докрутити її до краю
      if (!springRaf) {
        var rect = secs[activeIdx].getBoundingClientRect();
        if (dir > 0 && rect.bottom > window.innerHeight + 16) return;
        if (dir < 0 && rect.top < headerH() - 16) return;
      }

      var maxY = maxScroll();
      if (dir > 0 && activeIdx === secs.length - 1) {
        if (window.scrollY < maxY - 2) {
          e.preventDefault();
          springToY(maxY);
        }
        return;
      }
      if (dir < 0 && activeIdx === 0 && window.scrollY <= 2 && !springRaf) return;

      e.preventDefault();

      // Дискретне колесо миші спрацьовує на кожен клік. Для трекпада новий екран дає лише новий ривок:
      // поки триває ковзання (і ще трохи після нього) інерційний хвіст жесту ігнорується.
      var isMouseWheel = e.deltaMode !== 0 || (absDelta >= 80 && Math.abs(absDelta - prevAbsDelta) < 25 && now - lastWheelTime > 35);
      var gap = now - lastWheelTime;
      var isNewBurst = dir !== lastWheelDir || gap > 140 || (absDelta > prevAbsDelta * 1.6 + 12 && gap > 24);
      lastWheelTime = now;
      prevAbsDelta = absDelta;

      if (!isMouseWheel) {
        var busy = springRaf || now - settledAt < 180;
        if (busy && !isNewBurst) return;
      }
      lastWheelDir = dir;

      if (dir < 0 && activeIdx === secs.length - 1 && !springRaf && window.scrollY > sectionY(secs[activeIdx]) + 24) {
        goToIdx(secs.length - 1);
      } else {
        goToIdx(activeIdx + dir);
      }
    }, { passive: false });

    // Клавіатура: стрілки, PageUp/PageDown, Space, Home/End
    document.addEventListener("keydown", function (e) {
      if (!isFull() || document.body.classList.contains("locked") || (e.target.closest && e.target.closest("input, textarea, select, [contenteditable]"))) return;
      var k = e.key;
      if (k === "PageDown" || k === "ArrowDown" || (k === " " && !e.shiftKey)) {
        if (activeIdx < secs.length - 1) { e.preventDefault(); goToIdx(activeIdx + 1); }
      } else if (k === "PageUp" || k === "ArrowUp" || (k === " " && e.shiftKey)) {
        if (activeIdx > 0) { e.preventDefault(); goToIdx(activeIdx - 1); }
      } else if (k === "Home") {
        e.preventDefault(); goToIdx(0);
      } else if (k === "End") {
        e.preventDefault(); goToIdx(secs.length - 1);
      }
    });

    // Якорні посилання
    document.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest('a[href*="#"]');
      if (!a || a.classList.contains("ruler-word-hit")) return;
      var url = new URL(a.href, location.href);
      if (url.pathname !== location.pathname || !url.hash) return;
      var idx = secs.findIndex(function (s) { return s.id === url.hash.slice(1); });
      if (idx < 0) return;
      e.preventDefault();
      goToIdx(idx);
    });
  }

  // ---- модальна шторка матеріалу на /m/ (FLIP-морф із картки, як на occaecat.tech) ----
  var matSheet = document.getElementById("mat-sheet");
  var corpusDataEl = document.getElementById("corpus-data");
  if (matSheet && corpusDataEl && matSheet.showModal) {
    var corpusMap = {};
    try { corpusMap = JSON.parse(corpusDataEl.textContent); } catch (e) {}
    var activeCard = null;
    var morphAnims = [];
    var isClosing = false;
    var OPEN_MS = 460;
    var FOLD_MS = 320;
    var EASE_OPEN = "cubic-bezier(0.22, 1.08, 0.36, 1)";
    var EASE_FOLD = "cubic-bezier(0.4, 0, 0.2, 1)";

    var escHtml = function (s) {
      return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
    };

    var fillSheet = function (item) {
      var l = root.getAttribute("data-lang") === "en" ? "en" : "uk";
      var iconEl = matSheet.querySelector(".sheet-icon");
      var titleEl = matSheet.querySelector("#sheet-title");
      var subEl = matSheet.querySelector("#sheet-sub");
      var bodyEl = matSheet.querySelector(".sheet-body");
      var footEl = matSheet.querySelector(".sheet-foot");

      iconEl.className = "sheet-icon code" + (item.o === "ai" ? " ai" : item.o === "hy" ? " hy" : "");
      iconEl.textContent = item.n;
      titleEl.textContent = l === "en" ? item.en : item.uk;
      var srcStr = l === "en" ? item.src_en : item.src_uk;
      var scStr = l === "en" ? item.score_en : item.score_uk;
      // назва YouTube-каналу — посилання на канал
      var srcHtml = escHtml(srcStr);
      var cut = srcStr.indexOf(" (YouTube)");
      if (item.ch && cut > 0) {
        srcHtml = '<a class="ch-link" href="' + escHtml(item.ch) + '" target="_blank" rel="noopener">' +
          escHtml(srcStr.slice(0, cut)) + '</a>' + escHtml(srcStr.slice(cut));
      }
      subEl.innerHTML = (item.ico || "") + srcHtml + ' · <span class="hub-score ' + (item.score_hi ? "hi" : "lo") + ' mono">' + escHtml(scStr) + '</span>';

      var bodyParts = [];
      if (item.kind === "video") {
        var lenStr = l === "en" ? item.len_en : item.len_uk;
        var whatStr = l === "en" ? item.what_en : item.what_uk;
        var ytUrl = "https://youtu.be/" + item.yt;
        var outIco = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 13 14 6M8 6h6v6"/></svg>';
        bodyParts.push(
          '<div class="player" data-yt="' + escHtml(item.yt) + '">' +
            '<a class="player-poster" href="' + escHtml(ytUrl) + '" target="_blank" rel="noopener" aria-label="' +
              escHtml((l === "en" ? "Watch " : "Дивитися ") + (l === "en" ? item.en : item.uk)) + '">' +
              '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M7 5.5v9l7-4.5-7-4.5Z"/></svg>' +
              '<span class="mono">' + escHtml(item.n) + ' · ' + escHtml(lenStr) + '</span>' +
            '</a>' +
          '</div>' +
          '<p class="video-links mono"><span>' + escHtml(whatStr) + '</span>' +
            '<a href="' + escHtml(ytUrl) + '" target="_blank" rel="noopener">YouTube' + outIco + '</a>' +
            '<a href="' + escHtml(item.drive) + '" target="_blank" rel="noopener">' + (l === "en" ? "copy on Google Drive" : "копія на Google Drive") + outIco + '</a>' +
          '</p>'
        );
      } else {
        var text = (l === "en" ? item.text_en : item.text_uk) || "";
        var paras = text.split(/\n+/).filter(Boolean).map(function (p) { return "<p>" + escHtml(p) + "</p>"; }).join("");
        bodyParts.push('<div class="sheet-tale">' + paras + '</div>');
      }
      bodyEl.innerHTML = bodyParts.join("");
      bodyEl.scrollTop = 0;

      var catStr = l === "en" ? item.cat_en : item.cat_uk;
      var mBase = matSheet.getAttribute("data-mbase") || "";
      footEl.innerHTML =
        '<span class="mono">' + escHtml(catStr) + '</span>' +
        '<a class="btn" href="' + escHtml(mBase + item.slug) + '/">' +
          (l === "en" ? "Open full page" : "Окрема сторінка") +
          '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 10h12M11 5l5 5-5 5"/></svg>' +
        '</a>';
    };

    var runMorph = function (from, opening, done) {
      morphAnims.forEach(function (a) { a.cancel(); });
      morphAnims = [];
      var oldGhost = matSheet.querySelector(".ghost");
      if (oldGhost) oldGhost.remove();

      if (reduced() || !from || !matSheet.animate) {
        if (!opening && from) from.style.visibility = "";
        if (done) done();
        return;
      }

      var card = from.getBoundingClientRect();
      var sheetBox = matSheet.getBoundingClientRect();
      var dx = card.left - sheetBox.left;
      var dy = card.top - sheetBox.top;
      var right = Math.max(0, sheetBox.width - card.width);
      var bottom = Math.max(0, sheetBox.height - card.height);
      // Картка і шторка мають corner-shape: squircle, а inset(... round R)
      // малює звичайну дугу — кути «стрибали» на старті й наприкінці.
      // Тому кліп будуємо path() з кутами тієї ж форми, що й у CSS.
      var cornerOf = function (el) {
        var cs = getComputedStyle(el);
        var shape = cs.getPropertyValue("corner-top-left-shape") || "round";
        var kk = 1;
        var m = shape.match(/superellipse\(\s*([-\d.]+)/);
        if (m) kk = parseFloat(m[1]);
        else if (shape.indexOf("squircle") >= 0) kk = 2;
        else if (shape.indexOf("bevel") >= 0) kk = 0;
        if (!(kk >= 0)) kk = 1;
        var mid = 1 - Math.pow(2, -1 / Math.pow(2, kk)); // точка кута на 45°
        var k = Math.min(1.3, Math.max(0, 1 - (8 * mid - 1) / 3)); // ручка кубічної кривої
        return { r: parseFloat(cs.borderTopLeftRadius) || 0, k: k };
      };
      var roundRect = function (w, h, c) {
        var r = Math.min(c.r, w / 2, h / 2), q = r * (1 - c.k);
        var n = function (v) { return v.toFixed(1); };
        return 'path("M ' + n(r) + ' 0 L ' + n(w - r) + ' 0 C ' + n(w - q) + ' 0 ' + n(w) + ' ' + n(q) + ' ' + n(w) + ' ' + n(r) +
          ' L ' + n(w) + ' ' + n(h - r) + ' C ' + n(w) + ' ' + n(h - q) + ' ' + n(w - q) + ' ' + n(h) + ' ' + n(w - r) + ' ' + n(h) +
          ' L ' + n(r) + ' ' + n(h) + ' C ' + n(q) + ' ' + n(h) + ' 0 ' + n(h - q) + ' 0 ' + n(h - r) +
          ' L 0 ' + n(r) + ' C 0 ' + n(q) + ' ' + n(q) + ' 0 ' + n(r) + ' 0 Z")';
      };

      var small = {
        transform: "translate(" + dx.toFixed(1) + "px, " + dy.toFixed(1) + "px)",
        clipPath: roundRect(sheetBox.width - right, sheetBox.height - bottom, cornerOf(from))
      };
      var full = {
        transform: "none",
        clipPath: roundRect(sheetBox.width, sheetBox.height, cornerOf(matSheet))
      };
      var dur = opening ? OPEN_MS : FOLD_MS;
      var timing = { duration: dur, easing: opening ? EASE_OPEN : EASE_FOLD, fill: "both" };

      // Копія картки живе всередині <dialog>, тож селектори на кшталт
      // `.compact .item a` чи `.item a.hub-card` до неї не дотягуються.
      // Відтворюємо ланцюжок класів предків «порожніми» обгортками.
      var ghost = document.createElement("div");
      ghost.className = "ghost";
      ghost.setAttribute("aria-hidden", "true");
      ghost.style.width = from.offsetWidth + "px";
      ghost.style.height = from.offsetHeight + "px";
      ghost.style.left = (-matSheet.clientLeft) + "px";
      ghost.style.top = (-matSheet.clientTop) + "px";
      ghost.style.borderRadius = getComputedStyle(from).borderRadius;
      var shell = ghost;
      var chain = [];
      for (var anc = from.parentElement; anc && anc !== document.body && anc.tagName !== "MAIN"; anc = anc.parentElement) {
        if (anc.classList.length) chain.unshift(anc.className);
      }
      chain.forEach(function (cls) {
        var w = document.createElement("div");
        w.className = cls + " ghost-shell";
        shell.appendChild(w);
        shell = w;
      });
      var ghostCard = from.cloneNode(true);
      ghostCard.style.visibility = "visible";
      ghostCard.removeAttribute("href");
      ghostCard.setAttribute("tabindex", "-1");
      shell.appendChild(ghostCard);
      matSheet.appendChild(ghost);

      var handover = {
        duration: dur * (opening ? 0.36 : 0.4),
        delay: opening ? 35 : dur * 0.55,
        easing: "ease-out",
        fill: "both"
      };

      // спільні елементи: кільце коду і заголовок летять між карткою та шторкою
      var pairs = [
        [from.querySelector(".code"), matSheet.querySelector(".sheet-icon"), false],
        [from.querySelector(".t"), matSheet.querySelector("#sheet-title"), true]
      ];
      var ghostCode = ghost.querySelector(".code");
      var ghostTitle = ghost.querySelector(".t");
      var ghostPairs = [ghostCode, ghostTitle];

      pairs.forEach(function (pair, pi) {
        var src = pair[0], tgt = pair[1], isText = pair[2];
        var gCopy = ghostPairs[pi];
        if (!src || !tgt) return;
        var a = src.getBoundingClientRect();
        var b = tgt.getBoundingClientRect();
        if (!a.width || !b.width) return;
        var sc = isText
          ? (parseFloat(getComputedStyle(src).fontSize) / parseFloat(getComputedStyle(tgt).fontSize))
          : (a.width / b.width);
        var x = a.left - b.left - dx;
        var y = a.top - b.top - dy;
        tgt.style.transformOrigin = "0 0";
        var away = { transform: "translate(" + x.toFixed(1) + "px, " + y.toFixed(1) + "px) scale(" + sc.toFixed(4) + ")" };
        var home = { transform: "none" };
        morphAnims.push(
          tgt.animate(opening ? [away, home] : [home, away], timing),
          tgt.animate(opening ? [{ opacity: 0 }, { opacity: 1 }] : [{ opacity: 1 }, { opacity: 0 }], handover)
        );
        if (gCopy) {
          gCopy.style.transformOrigin = "0 0";
          var there = { transform: "translate(" + (-x).toFixed(1) + "px, " + (-y).toFixed(1) + "px) scale(" + (1 / sc).toFixed(4) + ")" };
          morphAnims.push(gCopy.animate(opening ? [home, there] : [there, home], timing));
        }
      });

      morphAnims.push(
        matSheet.animate(opening ? [small, full] : [full, small], timing),
        ghost.animate(opening ? [{ opacity: 1 }, { opacity: 0 }] : [{ opacity: 0 }, { opacity: 1 }], handover)
      );
      // затемнення/блюр фону теж проявляється, а не вмикається стрибком
      try {
        morphAnims.push(matSheet.animate(
          opening ? [{ opacity: 0 }, { opacity: 1 }] : [{ opacity: 1 }, { opacity: 0 }],
          { duration: opening ? dur * 0.6 : dur, easing: "ease-out", fill: "both", pseudoElement: "::backdrop" }
        ));
      } catch (e) {}

      var fadeParts = [matSheet.querySelector("#sheet-sub"), matSheet.querySelector(".sheet-body"), matSheet.querySelector(".sheet-foot"), matSheet.querySelector(".sheet-close")];
      fadeParts.forEach(function (part) {
        if (!part) return;
        if (opening) {
          morphAnims.push(part.animate(
            [{ opacity: 0, transform: "translateY(8px)" }, { opacity: 1, transform: "none" }],
            { duration: 280, delay: 110, easing: "cubic-bezier(0.16, 1, 0.3, 1)", fill: "both" }
          ));
        } else {
          morphAnims.push(part.animate(
            [{ opacity: 1 }, { opacity: 0 }],
            { duration: 120, easing: "ease-out", fill: "forwards" }
          ));
        }
      });

      from.style.visibility = "hidden";
      if (!opening) {
        setTimeout(function () { if (from) from.style.visibility = ""; }, dur * 0.78);
      }

      var settled = false;
      var finish = function () {
        if (settled) return;
        settled = true;
        if (done) done();
        ghost.remove();
        morphAnims.forEach(function (a) { a.cancel(); });
        morphAnims = [];
      };
      Promise.all(morphAnims.map(function (a) { return a.finished; })).then(finish, finish);
      setTimeout(finish, dur + 120);
    };

    var openMatSheet = function (card, slug) {
      var item = corpusMap[slug];
      if (!item) return;
      isClosing = false;
      activeCard = card;
      fillSheet(item);
      document.body.classList.add("locked");
      matSheet.showModal();
      runMorph(card, true);
    };

    var closeMatSheet = function () {
      if (!matSheet.open || isClosing) return;
      isClosing = true;
      var card = activeCard;
      runMorph(card, false, function () {
        matSheet.close();
        // зупиняємо відео: прихований діалог інакше продовжує грати звук
        var bodyEl = matSheet.querySelector(".sheet-body");
        if (bodyEl && bodyEl.querySelector("iframe")) bodyEl.innerHTML = "";
        document.body.classList.remove("locked");
        if (card) card.style.visibility = "";
        activeCard = null;
        isClosing = false;
      });
    };

    document.addEventListener("click", function (e) {
      var card = e.target.closest && e.target.closest(".hub-card, .compact .item a");
      if (!card || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
      var m = (card.getAttribute("href") || "").match(/(?:^|\/)m\/([^/]+)\/?$/);
      if (!m || !corpusMap[m[1]]) return;
      e.preventDefault();
      openMatSheet(card, m[1]);
    });

    matSheet.querySelector(".sheet-close").addEventListener("click", closeMatSheet);
    matSheet.addEventListener("click", function (e) {
      if (e.target === matSheet) closeMatSheet();
    });
    matSheet.addEventListener("cancel", function (e) {
      e.preventDefault();
      closeMatSheet();
    });
  }

  // ---- відео: до натискання — наша заглушка-посилання (жодного запиту до Google),
  //      після — вбудований плеєр youtube-nocookie з автозапуском ----
  document.addEventListener("click", function (e) {
    var poster = e.target.closest && e.target.closest(".player-poster");
    if (!poster || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
    var player = poster.parentElement;
    var id = player && player.getAttribute("data-yt");
    if (!id || !/^[\w-]{11}$/.test(id)) return;
    e.preventDefault();
    var frame = document.createElement("iframe");
    frame.src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1&mute=1&rel=0&playsinline=1";
    frame.title = poster.getAttribute("aria-label") || "YouTube";
    frame.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
    frame.setAttribute("allowfullscreen", "");
    frame.referrerPolicy = "strict-origin-when-cross-origin";
    player.classList.add("on");
    player.replaceChildren(frame);
    frame.focus();
  });

  // ---- фільтр корпусу та копіювання промптів на /m/ ----
  var hubChips = document.querySelectorAll("[data-hub-filter]");
  if (hubChips.length) {
    var hubGroups = document.querySelectorAll(".hub-group");
    hubChips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        var f = chip.getAttribute("data-hub-filter");
        hubChips.forEach(function (c) { c.classList.toggle("on", c === chip); });
        hubGroups.forEach(function (g) {
          var vis = 0;
          g.querySelectorAll(".item").forEach(function (li) {
            var show = f === "all" || li.getAttribute("data-kind") === f || li.getAttribute("data-o") === f;
            li.hidden = !show;
            if (show) vis++;
          });
          g.hidden = vis === 0;
        });
      });
    });
  }
  var CHECK_SVG = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 10.5 8.2 14.2 15.5 6.5"/></svg>';
  document.querySelectorAll("[data-copy-prompt]").forEach(function (btn) {
    var timer = null;
    var origHtml = btn.innerHTML;
    btn.addEventListener("click", function () {
      var card = btn.closest(".prompt-card");
      var l = root.getAttribute("data-lang") === "en" ? "en" : "uk";
      var pre = card && card.querySelector('.prompt-pre [data-l="' + l + '"]');
      if (!pre || !navigator.clipboard) return;
      navigator.clipboard.writeText(pre.textContent).then(function () {
        clearTimeout(timer);
        btn.setAttribute("data-copied", "true");
        btn.innerHTML = CHECK_SVG;
        timer = setTimeout(function () {
          btn.removeAttribute("data-copied");
          btn.innerHTML = origHtml;
        }, 1600);
      });
    });
  });

  // ---- фільтр джерел на /literature/ ----
  var refChips = document.querySelectorAll("[data-ref-filter]");
  if (refChips.length) {
    var refRows = document.querySelectorAll(".ref-row");
    refChips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        var cat = chip.getAttribute("data-ref-filter");
        refChips.forEach(function (c) { c.classList.toggle("on", c === chip); });
        refRows.forEach(function (row) {
          row.hidden = cat !== "all" && row.getAttribute("data-cat") !== cat;
        });
      });
    });
  }

  // ---- плавне розкриття <details class="ds-details"> ----
  document.querySelectorAll(".ds-details").forEach(function (det) {
    var sum = det.querySelector("summary");
    var body = det.querySelector(".cols-list");
    if (!sum || !body || !det.animate) return;
    var anim = null;
    sum.addEventListener("click", function (e) {
      if (reduced()) return;
      e.preventDefault();
      if (anim) anim.cancel();
      var startH = det.offsetHeight;
      if (det.open) {
        var endH = sum.offsetHeight;
        body.style.transition = "opacity 0.18s ease";
        body.style.opacity = "0";
        anim = det.animate(
          [{ height: startH + "px" }, { height: endH + "px" }],
          { duration: 280, easing: "cubic-bezier(0.16, 1, 0.3, 1)" }
        );
        anim.onfinish = function () {
          det.open = false;
          det.style.height = "";
          body.style.opacity = "";
          body.style.transition = "";
          anim = null;
        };
      } else {
        det.open = true;
        var fullH = det.offsetHeight;
        body.style.opacity = "0";
        body.style.transition = "opacity 0.28s ease 0.06s";
        requestAnimationFrame(function () { body.style.opacity = "1"; });
        anim = det.animate(
          [{ height: startH + "px" }, { height: fullH + "px" }],
          { duration: 340, easing: "cubic-bezier(0.16, 1, 0.3, 1)" }
        );
        anim.onfinish = function () {
          det.style.height = "";
          body.style.opacity = "";
          body.style.transition = "";
          anim = null;
        };
      }
    });
  });

  // ---- цитування ----
  document.querySelectorAll(".cite").forEach(function (box) {
    var tablist = box.querySelector(".cite-tabs");
    var tabs = box.querySelectorAll("[role=tab]");
    var panels = box.querySelectorAll("[role=tabpanel]");
    var bar = null;
    if (tablist && tabs.length) {
      bar = document.createElement("span");
      bar.className = "cite-bar";
      bar.setAttribute("aria-hidden", "true");
      tablist.appendChild(bar);
      tablist.classList.add("has-bar");
    }
    var moveBar = function (tab) {
      if (!bar || !tab) return;
      bar.style.transform = "translateX(" + tab.offsetLeft + "px) scaleX(" + tab.offsetWidth + ")";
    };
    var activeTab = box.querySelector('[role=tab][aria-selected="true"]') || tabs[0];
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(function () { moveBar(box.querySelector('[role=tab][aria-selected="true"]') || tabs[0]); });
    }
    moveBar(activeTab);
    window.addEventListener("resize", function () {
      moveBar(box.querySelector('[role=tab][aria-selected="true"]') || tabs[0]);
    });
    tabs.forEach(function (tab, i) {
      tab.addEventListener("click", function () {
        tabs.forEach(function (t, j) {
          t.setAttribute("aria-selected", i === j ? "true" : "false");
          t.tabIndex = i === j ? 0 : -1;
          panels[j].hidden = i !== j;
        });
        moveBar(tab);
      });
      tab.addEventListener("keydown", function (e) {
        var d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
        if (!d) return;
        var n = tabs[(i + d + tabs.length) % tabs.length];
        n.focus();
        n.click();
      });
    });
    var copy = box.querySelector(".copy-btn");
    if (copy) {
      var copyTimer = null;
      var origHtml = copy.innerHTML;
      copy.addEventListener("click", function () {
        var open = box.querySelector("[role=tabpanel]:not([hidden]) pre");
        if (!open || !navigator.clipboard) return;
        navigator.clipboard.writeText(open.textContent).then(function () {
          var l = root.getAttribute("data-lang");
          clearTimeout(copyTimer);
          copy.setAttribute("data-copied", "true");
          copy.textContent = l === "en" ? "copied" : "скопійовано";
          copyTimer = setTimeout(function () {
            copy.removeAttribute("data-copied");
            copy.innerHTML = origHtml;
          }, 1600);
        });
      });
    }
  });

  // ---- скрол-лінійка на червоному полі зошита (порт з occaecat.tech) ----
  (function () {
    if (!window.matchMedia || !window.ResizeObserver) return;
    var LAYOUT = { edgePad: 12, railW: 56, minorPct: 1, labelPct: 5, thresholdPct: 14, headingPx: 28, ridingPx: 18, queuePx: 14, topPad: 28, currentGap: 24, queueSlot: 20, queuePad: 34, textPad: 4 };
    var MOTION = { jumpDur: 1.15, introAt: 0.45, introDur: 0.9, introStagger: 0.009, velRadius: 180, velMax: 0.6, zoomInDelay: 150, zoomOutDelay: 150, zoomLerp: 10, dragLerp: 0.18, flipZone: 200, detachZone: 240, stagger: 0.16, arc: 22, snapDelay: 400, snapDur: 0.7 };
    var LOOK = { minorAlpha: 0.3, majorAlpha: 0.72, labelAlpha: 0.55, minorLen: 9, majorLen: 18, ghostAlpha: 0.95, ghostThick: 2, needleFadePct: 2, bracketAlpha: 0.1, frostSolid: 42, frostGamma: 2.2, queueAlpha: 0.4, yieldPad: 24, mapAlpha: 0.85, poolAlpha: 1, poolPad: 28 };
    var clamp01 = function (x) { return Math.max(0, Math.min(1, x)); };
    var easeOutExpo = function (t) { return t >= 1 ? 1 : 1 - Math.pow(2, -10 * t); };
    var easeInOutCubic = function (t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
    var power3Out = function (t) { return 1 - Math.pow(1 - clamp01(t), 3); };
    var getMarginX = function (vw) { return Math.max(24, vw / 2 - 576); };
    var docTop = function (node) {
      var y = 0;
      for (var n = node; n; n = n.offsetParent) y += n.offsetTop;
      return y;
    };

    var mobileUa = /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent);
    var fineMq = matchMedia("(pointer: fine) and (hover: hover) and (min-width: 1280px)");
    var motionMq = matchMedia("(prefers-reduced-motion: no-preference)");
    var main = document.querySelector("main");
    if (main && !main.id) main.id = "main";
    var secNodes = Array.prototype.slice.call(document.querySelectorAll("[data-ruler-uk]"));
    var bornAt = performance.now();

    var frostMask = function (solid, gamma) {
      var stops = ["black " + solid.toFixed(0) + "%"];
      for (var k = 1; k < 8; k++) {
        var x = k / 8;
        stops.push("rgba(0,0,0," + Math.pow(1 - x, gamma).toFixed(3) + ") " + (solid + x * (100 - solid)).toFixed(1) + "%");
      }
      stops.push("transparent 100%");
      return "linear-gradient(to left, " + stops.join(", ") + ")";
    };
    var poolMask = function (cornerY) {
      return "radial-gradient(100% 100% at 85% " + cornerY + ", black 38%, rgba(0,0,0,0.82) 56%, rgba(0,0,0,0.48) 72%, rgba(0,0,0,0.2) 86%, rgba(0,0,0,0.05) 94%, transparent 97%)";
    };
    var el = function (tag, cls, parent) {
      var node = document.createElement(tag);
      if (cls) node.className = cls;
      if (parent) parent.appendChild(node);
      return node;
    };
    var shown = new WeakMap();
    var put = function (node, prop, value) {
      var last = shown.get(node);
      if (!last) shown.set(node, last = {});
      if (last[prop] !== value) node.style[prop] = last[prop] = value;
    };
    var measureLabels = function (labels) {
      var probe = el("div", "ruler-letter");
      probe.style.cssText = "position:absolute;left:-9999px;top:0;visibility:hidden;white-space:pre;font-size:100px;line-height:1;";
      document.body.appendChild(probe);
      var out = {};
      for (var li = 0; li < labels.length; li++) {
        var label = labels[li];
        probe.textContent = "";
        var chars = Array.from(label);
        var spans = chars.map(function (ch) { var s = el("span", "", probe); s.textContent = ch; return s; });
        var adv = spans.map(function (sp) { return sp.getBoundingClientRect().width / 100; });
        var cum = [];
        var total = 0;
        for (var ai = 0; ai < adv.length; ai++) { cum.push(total); total += adv[ai]; }
        out[label] = { adv: adv, cum: cum, total: total };
      }
      probe.remove();
      return out;
    };

    var ui = null;
    var unmount = function () {
      if (!ui) return;
      ui.dispose();
      ui = null;
      delete root.dataset.ruler;
    };

    var mount = function (mode) {
      var full = mode === "full";
      var lang = function () { return root.getAttribute("data-lang") === "en" ? "en" : "uk"; };
      var st = {
        docH: 0, vh: 0, vw: 0, navH: 64, scrollable: false, vel: 0, lastY: window.scrollY, lastT: 0,
        prevPct: -1, prevDigits: [-1, -1, -1], readoutAbove: false,
        zoomIntent: false, zoomTimer: 0, zoomWrote: false, z: 0, dragging: false,
        ghostActive: false, ghostY: 0, dragStartY: 0, dragMoved: 0, chase: null, jump: null,
        introStart: full && performance.now() - bornAt < 2500 ? performance.now() + MOTION.introAt * 1000 : -1,
        introDone: false,
        sections: [], metrics: null, words: [], spans: [], hoverWi: -1,
        snapSince: null, snapping: false, armed: true, jumping: false, hp: LAYOUT.headingPx, showWords: false
      };

      var rail = el("div", "ruler");
      rail.setAttribute("role", "scrollbar");
      rail.setAttribute("aria-controls", "main");
      rail.setAttribute("aria-orientation", "vertical");
      rail.setAttribute("aria-valuemin", "0");
      rail.setAttribute("aria-valuemax", "100");
      rail.setAttribute("aria-valuenow", "0");
      rail.setAttribute("aria-label", lang() === "en" ? "Page position" : "Позиція на сторінці");
      rail.style.width = LAYOUT.railW + "px";

      var frost = el("div", "ruler-frost", rail);
      frost.style.maskImage = frost.style.webkitMaskImage = frostMask(LOOK.frostSolid, LOOK.frostGamma);
      var track = el("div", "ruler-track", rail);
      var ticks = [];
      for (var p = 0; p <= 100 + 1e-6; p += LAYOUT.minorPct) {
        var pct = Math.round(p * 100) / 100;
        var major = Math.abs(pct % LAYOUT.labelPct) < 1e-6;
        var row = el("div", "ruler-row", track);
        var line = el("span", "ruler-line", row);
        line.style.width = (major ? LOOK.majorLen : LOOK.minorLen) + "px";
        var alpha = major ? LOOK.majorAlpha : LOOK.minorAlpha;
        line.style.opacity = st.introStart >= 0 ? "0" : String(alpha);
        if (st.introStart >= 0) line.style.transform = "scaleX(0)";
        var label = null;
        if (major) {
          label = el("span", "ruler-label", row);
          label.style.right = (LOOK.majorLen + 4) + "px";
          label.style.opacity = String(LOOK.labelAlpha);
          label.textContent = pct;
        }
        ticks.push({ pct: pct, major: major, alpha: alpha, row: row, line: line, label: label, docY: 0, shownT: "", shownO: "", shownL: "" });
      }
      var bracket = null;
      if (full) {
        bracket = el("div", "ruler-bracket", rail);
        el("div", "ruler-bracket-fill", bracket).style.opacity = String(LOOK.bracketAlpha);
      }
      var needle = el("div", "ruler-needle", rail);
      el("span", "ruler-needle-line", needle);
      var readout = el("span", "ruler-readout", needle);
      var digits = el("span", "ruler-digits", readout);
      var cols = [0, 1, 2].map(function () {
        var col = el("span", "ruler-digit-col", digits);
        col.innerHTML = "0123456789".split("").map(function (d) { return "<span>" + d + "</span>"; }).join("");
        return col;
      });
      el("span", "ruler-pct", readout).textContent = "%";

      var ghost = null, ghostLine = null;
      if (full) {
        ghost = el("div", "ruler-ghost");
        ghost.style.width = (LAYOUT.railW - 2) + "px";
        ghostLine = el("div", "ruler-ghost-line", ghost);
        ghostLine.style.top = (-LOOK.ghostThick / 2) + "px";
        ghostLine.style.height = LOOK.ghostThick + "px";
        ghostLine.style.opacity = String(LOOK.ghostAlpha);
      }

      var pools = el("div", "ruler-pools");
      var topPool = el("div", "ruler-pool", pools);
      var bottomPool = el("div", "ruler-pool", pools);
      topPool.style.cssText = "top:0;opacity:0;mask-image:" + poolMask("0%") + ";-webkit-mask-image:" + poolMask("0%");
      bottomPool.style.cssText = "bottom:0;opacity:0;mask-image:" + poolMask("100%") + ";-webkit-mask-image:" + poolMask("100%");
      var wordsLayer = el("div", "ruler-words");
      var staticNav = null;

      document.body.appendChild(pools);
      document.body.appendChild(rail);
      document.body.appendChild(wordsLayer);
      if (ghost) document.body.appendChild(ghost);

      var map = function () {
        var base = st.navH + LAYOUT.edgePad;
        return {
          base: base,
          span: Math.max(1, st.vh - st.navH - 2 * LAYOUT.edgePad),
          drift: function (pr) { return base - pr * (st.navH + 2 * LAYOUT.edgePad); }
        };
      };

      var setScroll = function (y) { window.scrollTo({ top: y, left: 0, behavior: "instant" }); };
      var animateTo = function (to, dur, ease, done) {
        stopHomeSpring();
        st.chase = null;
        var now = (document.timeline && document.timeline.currentTime) || performance.now();
        st.jump = { from: window.scrollY, to: to, t0: now, dur: dur * 1000, ease: ease, done: done };
        wake();
      };
      var stopAuto = function () {
        if (st.jump && st.jump.done) st.jump.done();
        st.jump = null;
        if (!st.dragging) st.chase = null;
      };
      var jumpTo = function (clientY) {
        var m = map();
        var pr = clamp01((clientY - m.base) / m.span);
        var target = pr * Math.max(1, st.docH - st.vh);
        if (!full) { stopHomeSpring(); setScroll(target); return; }
        var dist = Math.abs(target - window.scrollY);
        animateTo(target, MOTION.jumpDur * (0.4 + 0.6 * Math.min(1, dist / (st.vh * 2.5))), easeOutExpo);
      };
      var scheduleZoom = function (on) {
        clearTimeout(st.zoomTimer);
        st.zoomTimer = setTimeout(function () { st.zoomIntent = on; wake(); }, on ? MOTION.zoomInDelay : MOTION.zoomOutDelay);
      };

      var jumpToSection = function (s, wi) {
        return function (e) {
          e.preventDefault();
          e.stopPropagation();
          if (st.words[wi]) st.words[wi].pressUntil = performance.now() + 350;
          wake();
          st.armed = false;
          st.jumping = true;
          var target = s.el === secNodes[0] ? 0 : Math.max(0, (s.el ? docTop(s.el) : s.anchor) - st.navH);
          if (full) animateTo(target, MOTION.jumpDur, easeOutExpo, function () { st.jumping = false; });
          else { stopHomeSpring(); setScroll(target); st.jumping = false; }
        };
      };

      var restoreHeadings = function () {
        st.sections.forEach(function (s) {
          if (s.hideEl) s.hideEl.style.opacity = "";
          if (s.ownedEl) s.ownedEl.classList.remove("ruler-heading-owned");
        });
      };

      var extractHeading = function (node, l) {
        var hEl = node.querySelector("h1, h2");
        if (!hEl) return null;
        var langSpan = hEl.querySelector('[data-l="' + l + '"]') || hEl;
        var fullText = (langSpan.textContent || "").trim();
        if (!fullText) return null;
        var label = fullText;
        var hideEl = hEl;
        var textEl = langSpan;
        if (hEl.tagName === "H1") {
          var m2 = fullText.match(/^\S+\s+\S+/);
          label = m2 ? m2[0] : fullText.split(/\s+/)[0];
          var headSpan = langSpan.querySelector(".ruler-morph-head");
          if (!headSpan) {
            var firstNode = langSpan.firstChild;
            if (firstNode && firstNode.nodeType === 3) {
              var raw = firstNode.nodeValue;
              var idx = raw.indexOf(label);
              if (idx >= 0) {
                var end = idx + label.length;
                var before = raw.slice(0, idx);
                var after = raw.slice(end);
                headSpan = document.createElement("span");
                headSpan.className = "ruler-morph-head";
                headSpan.textContent = label;
                if (before) langSpan.insertBefore(document.createTextNode(before), firstNode);
                langSpan.insertBefore(headSpan, firstNode);
                if (after) langSpan.insertBefore(document.createTextNode(after), firstNode);
                langSpan.removeChild(firstNode);
              }
            }
          }
          if (headSpan) {
            hideEl = headSpan;
            textEl = headSpan;
          }
        }
        var ownedEl = hEl.tagName === "H2" ? (hEl.closest(".sp-item") || hEl) : null;
        return { hEl: hEl, hideEl: hideEl, textEl: textEl, ownedEl: ownedEl, label: label };
      };

      var measureHeadingChars = function (s) {
        if (!s.hEl || !s.textEl) return;
        var hRect = s.hEl.getBoundingClientRect();
        var ow = s.hEl.offsetWidth || hRect.width || 1;
        var oh = s.hEl.offsetHeight || hRect.height || 1;
        var sx = hRect.width ? hRect.width / ow : 1;
        var sy = hRect.height ? hRect.height / oh : 1;
        var hFontPx = parseFloat(getComputedStyle(s.hEl).fontSize) || 34;
        var tn = s.textEl.firstChild;
        while (tn && tn.nodeType !== 3) tn = tn.firstChild;
        var chars = [];
        var len = s.label.length;
        if (tn && tn.nodeValue) {
          var range = document.createRange();
          var maxLen = tn.nodeValue.length;
          for (var i = 0; i < len; i++) {
            var cIdx = Math.min(i, maxLen - 1);
            range.setStart(tn, cIdx);
            range.setEnd(tn, Math.min(cIdx + 1, maxLen));
            var r = range.getBoundingClientRect();
            var dx = (r.left + r.width / 2 - hRect.left) / (sx || 1);
            var dy = (r.top + r.height / 2 - hRect.top) / (sy || 1);
            chars.push({ dx: dx, dy: dy, w: r.width / (sx || 1) });
          }
        }
        s.chars = chars;
        s.hFontPx = hFontPx;
      };

      var buildMarginLayout = function (label, mt, gutter, basePx) {
        var words = label.split(" ");
        var lines = [];
        var cur = "";
        var wordW = function (str, startIdx) {
          var sum = 0;
          for (var k = 0; k < str.length; k++) sum += mt.adv[startIdx + k] || 0;
          return sum;
        };
        var posIdx = 0;
        var maxNorm = (gutter - 4) / basePx;
        for (var wi = 0; wi < words.length; wi++) {
          var wStr = words[wi];
          var test = cur ? cur + " " + wStr : wStr;
          var startOfTest = cur ? posIdx - cur.length - 1 : posIdx;
          if (cur && lines.length < 1 && wordW(test, startOfTest) > maxNorm) {
            lines.push({ text: cur, start: posIdx - cur.length - 1 });
            cur = wStr;
          } else {
            cur = test;
          }
          posIdx += wStr.length + 1;
        }
        if (cur) lines.push({ text: cur, start: label.length - cur.length });
        var maxLineW = 0.1;
        lines.forEach(function (ln) {
          ln.w = wordW(ln.text, ln.start);
          if (ln.w > maxLineW) maxLineW = ln.w;
        });
        var px = Math.min(basePx, Math.max(10.5, (gutter - 4) / maxLineW));
        var lineH = px * 1.18;
        var totalH = lines.length * lineH;
        var pos = new Array(label.length);
        lines.forEach(function (ln, li) {
          var ry = (li + 0.5) * lineH - totalH / 2;
          var lw = ln.w * px;
          var acc = 0;
          for (var k = 0; k < ln.text.length; k++) {
            var ci = ln.start + k;
            var cw = (mt.adv[ci] || 0) * px;
            pos[ci] = { rx: -(lw - (acc + cw / 2)), ry: ry };
            acc += cw;
          }
        });
        for (var i = 0; i < label.length; i++) {
          if (!pos[i]) pos[i] = i > 0 && pos[i - 1] ? pos[i - 1] : { rx: 0, ry: 0 };
        }
        return { px: px, lines: lines.length, slotH: totalH + 10, pos: pos };
      };

      var buildWords = function () {
        restoreHeadings();
        var l = lang();
        rail.setAttribute("aria-label", l === "en" ? "Page position" : "Позиція на сторінці");
        st.sections = secNodes.map(function (node) {
          var info = extractHeading(node, l);
          if (!info) return null;
          return {
            id: node.id,
            label: info.label,
            el: node,
            hEl: info.hEl,
            hideEl: info.hideEl,
            textEl: info.textEl,
            ownedEl: info.ownedEl,
            anchor: 0,
            bottom: 0,
            chars: [],
            hFontPx: 34,
            ml: null
          };
        }).filter(function (s) { return s && s.id && s.label; });

        wordsLayer.textContent = "";
        if (staticNav) { staticNav.remove(); staticNav = null; }
        st.words = [];
        if (!st.sections.length) {
          wordsLayer.style.display = "none";
          pools.style.display = "none";
          st.showWords = false;
          return;
        }
        if (!full) {
          var vwS = root.clientWidth;
          var railLeftS = getMarginX(vwS) - (LAYOUT.railW - 2);
          var gutterS = Math.max(0, railLeftS - LAYOUT.textPad - 8);
          staticNav = el("nav", "ruler-static");
          staticNav.setAttribute("aria-label", l === "en" ? "Page sections" : "Секції сторінки");
          staticNav.style.cssText = "bottom:" + LAYOUT.queuePad + "px;left:0;width:" + Math.max(0, Math.round(railLeftS - LAYOUT.textPad)) + "px";
          el("div", "ruler-static-pool", staticNav);
          var list = el("ul", "", staticNav);
          st.sections.forEach(function (s) {
            var a = el("a", "", el("li", "", list));
            a.href = "#" + s.id;
            a.textContent = s.label;
            a.style.fontSize = (LAYOUT.queuePx - 1) + "px";
          });
          document.body.appendChild(staticNav);
          staticNav.style.display = st.scrollable && gutterS >= 64 ? "" : "none";
          return;
        }
        st.metrics = measureLabels(st.sections.map(function (s) { return s.label; }));
        var vw = root.clientWidth;
        var marginX = getMarginX(vw);
        var railLeft = marginX - (LAYOUT.railW - 2);
        var gutter = Math.max(0, railLeft - LAYOUT.textPad - 8);
        var showWords = st.scrollable && gutter >= 64;
        var hp = LAYOUT.headingPx;
        st.hp = hp;
        st.showWords = showWords;

        st.sections.forEach(function (s, wi) {
          if (showWords && s.ownedEl) s.ownedEl.classList.add("ruler-heading-owned");
          s.ml = buildMarginLayout(s.label, st.metrics[s.label], Math.max(64, gutter), LAYOUT.queuePx);
          measureHeadingChars(s);
          var hit = el("a", "ruler-word-hit", wordsLayer);
          hit.href = "#" + s.id;
          hit.setAttribute("aria-label", s.label);
          hit.addEventListener("click", jumpToSection(s, wi));
          hit.addEventListener("pointerenter", function () { st.hoverWi = wi; wake(); });
          hit.addEventListener("pointerleave", function () { if (st.hoverWi === wi) st.hoverWi = -1; wake(); });
          var letters = Array.from(s.label).map(function (ch) {
            var span = el("span", "ruler-letter", wordsLayer);
            span.setAttribute("aria-hidden", "true");
            span.textContent = ch;
            span.style.fontSize = hp + "px";
            return span;
          });
          st.words.push({ hit: hit, letters: letters, hoverK: 0, pressUntil: 0, shownBox: "" });
        });

        wordsLayer.style.display = showWords ? "" : "none";
        pools.style.display = showWords ? "" : "none";
        var totalSlotsH = 0;
        st.sections.forEach(function (s) { totalSlotsH += (s.ml ? s.ml.slotH : 24); });
        topPool.style.width = bottomPool.style.width = Math.round(marginX) + "px";
        topPool.style.height = (st.navH + LAYOUT.topPad + totalSlotsH + LOOK.poolPad) + "px";
        bottomPool.style.height = (LAYOUT.queuePad + totalSlotsH + LOOK.poolPad) + "px";
      };

      var measure = function () {
        var docH = root.scrollHeight, vh = window.innerHeight, vw = root.clientWidth;
        var hdr = document.querySelector(".top");
        st.navH = hdr ? hdr.offsetHeight : 0;
        var scrollable = docH > vh + 40;
        if (scrollable !== st.scrollable) {
          st.scrollable = scrollable;
          rail.style.display = scrollable ? "" : "none";
          if (ghost) ghost.style.display = scrollable ? "" : "none";
          if (scrollable) root.dataset.ruler = full ? "on" : "static";
          else delete root.dataset.ruler;
          if (!scrollable) {
            wordsLayer.style.display = "none";
            pools.style.display = "none";
            if (staticNav) staticNav.style.display = "none";
          } else if (full && st.metrics) {
            buildWords();
          }
        }
        st.sections.forEach(function (s) {
          s.anchor = docTop(s.el);
          s.bottom = s.anchor + s.el.offsetHeight;
          if (full && st.showWords) measureHeadingChars(s);
        });
        if (staticNav) {
          var rlS = getMarginX(vw) - (LAYOUT.railW - 2);
          staticNav.style.width = Math.max(0, Math.round(rlS - LAYOUT.textPad)) + "px";
          staticNav.style.display = scrollable && (rlS - LAYOUT.textPad - 8) >= 64 ? "" : "none";
        }
        wake();
        if (docH === st.docH && vh === st.vh && vw === st.vw) return;
        var widthChanged = vw !== st.vw;
        st.docH = docH; st.vh = vh; st.vw = vw;
        if (widthChanged && full && st.metrics) buildWords();
        track.style.height = docH + "px";
        ticks.forEach(function (t) {
          t.docY = (t.pct / 100) * docH;
          t.row.style.top = t.docY + "px";
        });
      };

      var poseHeadings = function (now, dt, y, progress, drift, m) {
        st.spans.length = 0;
        var sections = st.sections, metrics = st.metrics, words = st.words;
        if (!full || !st.showWords || !metrics || !sections.length) return;
        var docH = st.docH, vh = st.vh, vw = st.vw;
        var maxScroll = Math.max(1, docH - vh);
        var yTopLine = st.navH + LAYOUT.topPad;
        var yQueueLine = vh - LAYOUT.queuePad;
        var hp = st.hp || LAYOUT.headingPx;
        var railLeft = getMarginX(vw) - (LAYOUT.railW - 2);
        var rightEdge = railLeft - LAYOUT.textPad;
        var zoomE = easeInOutCubic(st.z);

        // фаза кожної секції p ∈ [-1, 1]: 0 — на екрані, >0 — нижче (у черзі), <0 — вище (у стеку)
        var phases = sections.map(function (s) {
          var top = s.el === secNodes[0] ? 0 : Math.max(0, Math.min(s.anchor - st.navH, maxScroll));
          var extra = Math.max(0, s.el.offsetHeight - (vh - st.navH));
          var p;
          if (y < top) p = (top - y) / vh;
          else if (y > top + extra) p = -(y - top - extra) / vh;
          else p = 0;
          p = Math.max(-1, Math.min(1, p));
          var enterT = p > 0 ? clamp01((0.82 - p) / 0.76) : 1; // 0 = черга внизу, 1 = на заголовку
          var exitSpan = (s === sections[sections.length - 1]) ? 0.26 : 0.76;
          var exitT = p < 0 ? clamp01((-0.04 - p) / exitSpan) : 0; // 0 = на заголовку, 1 = стек угорі
          var onPage = enterT * (1 - exitT);
          return { p: p, enterT: enterT, exitT: exitT, onPage: onPage, yt: yTopLine, yq: yQueueLine };
        });

        // плавні вертикальні слоти у верхньому стеку та нижній черзі
        var topAcc = 0;
        var topK = 0, botK = 0;
        var newestStacked = -1;
        for (var ti = 0; ti < sections.length; ti++) {
          var phT = phases[ti];
          var shT = sections[ti].ml ? sections[ti].ml.slotH : 24;
          phT.yt = yTopLine + topAcc + shT * 0.5;
          topAcc += shT * phT.exitT;
          topK = Math.max(topK, phT.exitT);
          if (phT.exitT > 0.5) newestStacked = ti;
        }
        var botAcc = 0;
        for (var bi = sections.length - 1; bi >= 0; bi--) {
          var phB = phases[bi];
          var shB = sections[bi].ml ? sections[bi].ml.slotH : 24;
          var inQ = 1 - phB.enterT;
          phB.yq = yQueueLine - botAcc - shB * 0.5;
          botAcc += shB * inQ;
          botK = Math.max(botK, inQ);
        }
        put(topPool, "opacity", (LOOK.poolAlpha * Math.max(topK, zoomE)).toFixed(3));
        put(bottomPool, "opacity", (LOOK.poolAlpha * Math.max(botK, zoomE)).toFixed(3));

        for (var idx = 0; idx < sections.length; idx++) {
          var s = sections[idx], mt = metrics[s.label], w = words[idx], ml = s.ml;
          if (!mt || !w || !ml) continue;
          var ph = phases[idx];
          var n = mt.adv.length;

          // живі координати справжнього заголовка h1/h2 (з урахуванням скролу і .depth трансформації)
          var liveRect = s.hEl.getBoundingClientRect();
          var ow = s.hEl.offsetWidth || liveRect.width || 1;
          var oh = s.hEl.offsetHeight || liveRect.height || 1;
          var curSX = liveRect.width ? liveRect.width / ow : 1;
          var curSY = liveRect.height ? liveRect.height / oh : 1;
          var pageScale = (s.hFontPx * curSY) / hp;
          var marginScale = ml.px / hp;

          // безшовна передача: живий DOM-заголовок з'являється лише коли УСІ літери вже стали точно на свої місця
          var landed = ph.onPage >= 0.995;
          var domAlpha = landed ? 1 : 0;
          if (s.hideEl) put(s.hideEl, "opacity", String(domAlpha));
          var flyOpacity = landed ? zoomE : 1;

          var mapY = m.base + (s.anchor / docH) * m.span;
          var hoverGoal = st.hoverWi === idx ? 1 : 0;
          w.hoverK += (hoverGoal - w.hoverK) * (1 - Math.exp(-dt / 0.08));
          if (Math.abs(hoverGoal - w.hoverK) < 0.002) w.hoverK = hoverGoal;
          var hk = w.hoverK;
          var pk = clamp01((w.pressUntil - now) / 350);

          var isEntering = ph.p > 0;
          var prog = isEntering ? ph.enterT : ph.exitT;
          var sf = Math.min(0.08, 0.7 / Math.max(1, n));
          var spanK = 1 + (n - 1) * sf;
          var minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;

          for (var i = 0; i < n; i++) {
            var letter = w.letters[i];
            var ch = s.chars[i] || { dx: i * 14, dy: s.hFontPx * 0.5 };
            var px = liveRect.left + ch.dx * curSX;
            var py = liveRect.top + ch.dy * curSY;
            var mp = ml.pos[i];
            var mx = rightEdge + mp.rx;
            var my = (isEntering ? ph.yq : ph.yt) + mp.ry;
            var mAlpha = (!isEntering && idx === newestStacked) ? 0.85 : LOOK.queueAlpha;

            var ax, ay, asc, aal, bx, by, bsc, bal;
            if (isEntering) {
              ax = mx; ay = my; asc = marginScale; aal = LOOK.queueAlpha;
              bx = px; by = py; bsc = pageScale; bal = 1;
            } else {
              ax = px; ay = py; asc = pageScale; aal = 1;
              bx = mx; by = my; bsc = marginScale; bal = mAlpha;
            }

            // затримка зліва направо: перші літери біля червоної лінії ведуть переліт
            var e = easeInOutCubic(clamp01(prog * spanK - i * sf));
            var cx = (ax + bx) / 2;
            var cy = (ay + by) / 2 - MOTION.arc;
            var u = 1 - e;
            var x = u * u * ax + 2 * u * e * cx + e * e * bx;
            var yy = u * u * ay + 2 * u * e * cy + e * e * by;
            var scale = asc + (bsc - asc) * e;
            var alpha = aal + (bal - aal) * e;

            if (zoomE > 0) {
              var mapX = rightEdge + mp.rx;
              var mapYY = mapY + mp.ry;
              x += (mapX - x) * zoomE;
              yy += (mapYY - yy) * zoomE;
              scale += (marginScale - scale) * zoomE;
              alpha += (LOOK.mapAlpha - alpha) * zoomE;
            }

            var transform = "translate3d(" + x.toFixed(2) + "px, " + yy.toFixed(2) + "px, 0) translate(-50%, -50%) scale(" + scale.toFixed(4) + ")";
            if (transform !== letter.shownT) letter.style.transform = letter.shownT = transform;

            var aEff = alpha + (1 - alpha) * hk;
            var inkVar = (ph.onPage > 0.15 || (!isEntering && idx === newestStacked && ph.exitT > 0.5) || hk > 0.2 || zoomE > 0.3) ? "var(--blue)" : "var(--ink)";
            var base = aEff >= 0.995 ? inkVar : "color-mix(in srgb, " + inkVar + " " + (clamp01(aEff) * 100).toFixed(1) + "%, var(--bg))";
            var color = pk > 0.01 ? "color-mix(in srgb, var(--ruler-ink) " + (pk * 70).toFixed(0) + "%, " + base + ")" : base;
            if (color !== letter.shownC) letter.style.color = letter.shownC = color;
            var opStr = flyOpacity.toFixed(3);
            if (opStr !== letter.shownO) letter.style.opacity = letter.shownO = opStr;

            var wHalf = (mt.adv[i] * hp * scale) / 2 + 2, hHalf = (hp * scale) / 2 + 2;
            minX = Math.min(minX, x - wHalf); maxX = Math.max(maxX, x + wHalf);
            minY = Math.min(minY, yy - hHalf); maxY = Math.max(maxY, yy + hHalf);
          }

          var clickable = (ph.onPage < 0.5 || zoomE > 0.3) && flyOpacity > 0.1;
          if (isFinite(minX)) {
            var box = (minX - 2).toFixed(1) + "|" + (minY - 2).toFixed(1) + "|" + (maxX - minX + 4).toFixed(1) + "|" + (maxY - minY + 4).toFixed(1) + "|" + clickable;
            if (box !== w.shownBox) {
              w.shownBox = box;
              put(w.hit, "transform", "translate(" + (minX - 2).toFixed(1) + "px, " + (minY - 2).toFixed(1) + "px)");
              put(w.hit, "width", (maxX - minX + 4).toFixed(1) + "px");
              put(w.hit, "height", (maxY - minY + 4).toFixed(1) + "px");
              put(w.hit, "pointerEvents", clickable ? "auto" : "none");
            }
          }
        }
      };

      var raf = 0;
      var wake = function () {
        if (raf) return;
        st.lastT = 0;
        raf = requestAnimationFrame(frame);
      };
      var frame = function (now) {
        raf = 0;
        var dt = Math.min((now - (st.lastT || now - 16)) / 1000, 0.1) || 0.016;
        st.lastT = now;
        if (!st.vh || !st.scrollable) return;
        var docH = st.docH, vh = st.vh;

        if (st.jump) {
          var j = st.jump;
          var t = Math.max(0, (now - j.t0) / j.dur);
          setScroll(j.from + (j.to - j.from) * j.ease(Math.min(1, t)));
          if (t >= 1) { st.jump = null; if (j.done) j.done(); }
        } else if (st.chase != null) {
          var k = 1 - Math.pow(1 - MOTION.dragLerp, dt * 60);
          var next = window.scrollY + (st.chase - window.scrollY) * k;
          setScroll(Math.abs(st.chase - next) < 0.5 ? st.chase : next);
          if (!st.dragging && Math.abs(st.chase - window.scrollY) < 0.5) st.chase = null;
        }

        var y = window.scrollY;
        var progress = clamp01(y / Math.max(1, docH - vh));
        var raw = (y - st.lastY) / dt, moved = y !== st.lastY;
        st.lastY = y;
        st.vel += (raw - st.vel) * (1 - Math.exp(-6 * dt));
        if (!moved && Math.abs(st.vel) < 20) st.vel = 0;

        var m = map();
        var drift = m.drift(progress);
        put(track, "transform", "translate3d(0, " + (-y + drift).toFixed(2) + "px, 0)");
        var ny = m.base + progress * m.span;
        put(needle, "transform", "translate3d(0, " + ny.toFixed(2) + "px, 0)");
        put(needle, "opacity", clamp01(progress / Math.max(0.001, LOOK.needleFadePct / 100)).toFixed(3));
        var above = ny > vh - 26;
        if (above !== st.readoutAbove) { st.readoutAbove = above; readout.style.top = above ? "-15px" : "5px"; }

        var pct = Math.round(progress * 100);
        if (pct !== st.prevPct) {
          st.prevPct = pct;
          rail.setAttribute("aria-valuenow", String(pct));
          var str = String(pct).padStart(3, "0");
          for (var c = 0; c < 3; c++) {
            var d = str.charCodeAt(c) - 48;
            if (d !== st.prevDigits[c]) { st.prevDigits[c] = d; cols[c].style.transform = "translateY(" + (-d) + "em)"; }
          }
        }

        if (full) {
          var target = st.zoomIntent || st.dragging ? 1 : 0;
          st.z += (target - st.z) * (1 - Math.exp(-MOTION.zoomLerp * dt));
          if (target === 0 && st.z < 0.0005) st.z = 0;
          if (target === 1 && st.z > 0.9995) st.z = 1;
        }
        var z = full ? st.z : 0;

        if (bracket) {
          put(bracket, "transform", "translate3d(0, " + (m.base + (y / docH) * m.span).toFixed(2) + "px, 0)");
          put(bracket, "height", ((vh / docH) * m.span).toFixed(2) + "px");
          put(bracket, "opacity", z.toFixed(4));
        }
        if (ghost) {
          if (st.ghostActive) {
            put(ghost, "transform", "translate3d(0, " + st.ghostY + "px, 0)");
            put(ghost, "opacity", (LOOK.ghostAlpha * (0.2 + 0.8 * z)).toFixed(4));
          } else {
            put(ghost, "opacity", "0");
          }
        }

        poseHeadings(now, dt, y, progress, drift, m);

        if (full && !st.introDone) {
          if (st.introStart < 0) st.introDone = true;
          else {
            var done = true;
            ticks.forEach(function (tk, i) {
              var kk = (now - st.introStart - i * MOTION.introStagger * 1000) / (MOTION.introDur * 1000);
              if (kk < 1) done = false;
              var ee = power3Out(kk);
              tk.line.style.transform = "scaleX(" + ee + ")";
              tk.line.style.opacity = String(tk.alpha * ee);
            });
            st.introDone = done;
          }
        }

        if (full && st.introDone) {
          var needleDocY = progress * docH;
          var velNorm = clamp01(Math.abs(st.vel) / 3000);
          var writeZoom = z > 0 || st.zoomWrote;
          for (var ti = 0; ti < ticks.length; ti++) {
            var tk = ticks[ti];
            var liveY = tk.docY - y + drift;
            var compactY = m.base + (tk.pct / 100) * m.span;
            if (writeZoom) tk.row.style.transform = z > 0 ? "translate3d(0, " + (z * (compactY - liveY)) + "px, 0)" : "";
            if (tk.label) {
              var ly = liveY + z * (compactY - liveY);
              var fade = 1;
              if (LOOK.yieldPad > 0 && z < 1) {
                for (var spi = 0; spi < st.spans.length; spi++) {
                  var sp = st.spans[spi];
                  var dd = ly < sp.top ? sp.top - ly : ly > sp.bottom ? ly - sp.bottom : 0;
                  if (dd < LOOK.yieldPad) fade = Math.min(fade, 1 - sp.k * (1 - dd / LOOK.yieldPad));
                }
              }
              var lo = (LOOK.labelAlpha * (1 - (1 - fade) * (1 - z))).toFixed(3);
              if (lo !== tk.shownL) tk.label.style.opacity = tk.shownL = lo;
            }
            var dist = Math.abs(tk.docY - needleDocY);
            var tr = "scaleX(1)", op = String(tk.alpha);
            if (dist < MOTION.velRadius) {
              var kk2 = 1 - dist / MOTION.velRadius;
              var boost = velNorm * kk2 * kk2;
              tr = "scaleX(" + (1 + MOTION.velMax * boost).toFixed(3) + ")";
              op = Math.min(1, tk.alpha + 0.6 * boost).toFixed(3);
            }
            if (tr !== tk.shownT) tk.line.style.transform = tk.shownT = tr;
            if (op !== tk.shownO) tk.line.style.opacity = tk.shownO = op;
          }
          st.zoomWrote = z > 0;
        }

        var zGoal = st.zoomIntent || st.dragging ? 1 : 0;
        var busy = moved || st.vel !== 0 || st.jump || st.chase != null || st.dragging
          || (full && (st.z !== zGoal || !st.introDone)) || st.snapSince !== null || st.snapping
          || st.words.some(function (w, wi) { return w.hoverK !== (st.hoverWi === wi ? 1 : 0) || w.pressUntil > now; });
        if (busy) raf = requestAnimationFrame(frame);
      };

      var onClick = function (e) {
        if (st.dragMoved > 4) return;
        jumpTo(e.clientY);
        if (ghostLine && ghostLine.animate) ghostLine.animate([{ opacity: 1 }, { opacity: LOOK.ghostAlpha }], { duration: 450 });
      };
      var onEnter = function () { scheduleZoom(true); };
      var onLeave = function () { st.ghostActive = false; wake(); if (!st.dragging) scheduleZoom(false); };
      var onMove = function (e) {
        wake();
        var m = map();
        var gy = Math.max(m.base, Math.min(m.base + m.span, e.clientY));
        st.ghostActive = true;
        st.ghostY = gy;
        if (st.dragging) {
          st.dragMoved = Math.max(st.dragMoved, Math.abs(e.clientY - st.dragStartY));
          st.jump = null;
          st.chase = clamp01((gy - m.base) / m.span) * Math.max(1, st.docH - st.vh);
        }
      };
      var onDown = function (e) {
        e.preventDefault();
        stopHomeSpring();
        st.dragStartY = e.clientY;
        st.dragMoved = 0;
        st.dragging = true;
        rail.setPointerCapture(e.pointerId);
        wake();
      };
      var onUp = function (e) {
        if (!st.dragging) return;
        st.dragging = false;
        wake();
        var r = rail.getBoundingClientRect();
        if (!(e.clientX >= r.left && e.clientX <= r.right && e.clientY >= r.top && e.clientY <= r.bottom)) {
          st.ghostActive = false;
          scheduleZoom(false);
        }
      };

      rail.addEventListener("click", onClick);
      if (full) {
        rail.addEventListener("pointerenter", onEnter);
        rail.addEventListener("pointerleave", onLeave);
        rail.addEventListener("pointermove", onMove);
        rail.addEventListener("pointerdown", onDown);
        rail.addEventListener("pointerup", onUp);
        rail.addEventListener("pointercancel", onUp);
      }

      var organic = function () { stopAuto(); st.armed = true; };
      var inputs = ["wheel", "touchmove", "keydown"];
      inputs.forEach(function (type) { window.addEventListener(type, organic, { passive: true }); });
      var ro = new ResizeObserver(measure);
      ro.observe(document.body);
      window.addEventListener("resize", measure);
      window.addEventListener("scroll", wake, { passive: true });
      var relabel = new MutationObserver(function () { buildWords(); measure(); });
      relabel.observe(root, { attributes: true, attributeFilter: ["data-lang"] });

      measure();
      buildWords();
      measure();
      if (document.fonts && document.fonts.ready) {
        document.fonts.ready.then(function () { buildWords(); measure(); }).catch(function () {});
      }
      wake();

      return {
        dispose: function () {
          restoreHeadings();
          cancelAnimationFrame(raf);
          clearTimeout(st.zoomTimer);
          ro.disconnect();
          relabel.disconnect();
          window.removeEventListener("resize", measure);
          window.removeEventListener("scroll", wake);
          inputs.forEach(function (type) { window.removeEventListener(type, organic); });
          [rail, ghost, pools, wordsLayer, staticNav].forEach(function (node) { if (node) node.remove(); });
        }
      };
    };

    var apply = function () {
      var mode = !mobileUa && fineMq.matches ? (motionMq.matches ? "full" : "static") : null;
      if (ui && ui.mode === mode) return;
      unmount();
      if (mode) { ui = mount(mode); ui.mode = mode; }
    };
    if (fineMq.addEventListener) fineMq.addEventListener("change", apply);
    if (motionMq.addEventListener) motionMq.addEventListener("change", apply);
    apply();
  })();
})();
