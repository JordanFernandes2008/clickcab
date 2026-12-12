/* =====================================================================
   Motion layer
   ---------------------------------------------------------------------
   Everything here is progressive: the site works and reads fully
   without it, and "reduce motion" switches the moving parts off.

     progress bar      thin sun-yellow bar showing scroll position
     header            hides when scrolling down, returns when scrolling up
     [data-rotate]     the rotating destination in the home headline
     .bk-tabs          a black pill that slides under the selected tab
     [data-words]      headline words rise in on load
     .rv-clip          illustration frames open as they scroll into view
     [data-parallax]   illustrations drift slower than the page
     .rides            hovering a car previews it, big, beside the list
     .hw               "How it works": the WhatsApp chat builds as you scroll
     .scene[data-tilt] the hero illustration tilts toward the pointer
===================================================================== */
(function () {
  'use strict';
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var finePointer = window.matchMedia('(pointer: fine)').matches;
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }

  function ready(fn) { if (document.readyState !== 'loading') fn(); else document.addEventListener('DOMContentLoaded', fn); }

  ready(function () {
    /* ---- scroll progress + header hide/show (one rAF scroll loop) */
    var bar = document.createElement('div');
    bar.className = 'progress'; bar.setAttribute('aria-hidden', 'true');
    document.body.appendChild(bar);
    var head = $('.site-head'), actionbar = $('.actionbar');
    var lastY = window.scrollY, ticking = false;
    var parallax = (reduce || !finePointer || innerWidth < 900) ? [] : $$('[data-parallax]');

    function onScroll() {
      ticking = false;
      var y = window.scrollY, max = document.documentElement.scrollHeight - innerHeight;
      bar.style.setProperty('--p', max > 0 ? (y / max).toFixed(4) : 0);
      if (head) {
        var drawerOpen = document.querySelector('.drawer.open');
        var down = y > lastY + 4, up = y < lastY - 4;
        if (!drawerOpen && down && y > 320 && !head.contains(document.activeElement)) head.classList.add('is-hidden');
        else if (up || y < 120) head.classList.remove('is-hidden');
      }
      if (actionbar && !reduce) actionbar.style.transform = (y > lastY + 4 && y > 400) ? 'translateY(140%)' : '';
      lastY = y;
      for (var i = 0; i < parallax.length; i++) {
        var el = parallax[i], r = el.parentElement.getBoundingClientRect();
        if (r.bottom < 0 || r.top > innerHeight) continue;
        var k = parseFloat(el.getAttribute('data-parallax')) || .12;
        var lim = r.height * k / 2 - 1;
        var off = Math.max(-lim, Math.min(lim, (r.top + r.height / 2 - innerHeight / 2) * -k));
        el.style.transform = 'translate3d(0,' + off.toFixed(1) + 'px,0) scale(' + (1 + k) + ')';
      }
    }
    window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
    onScroll();

    /* ---- rotating destination: <span class="rot" data-rotate="anywhere|to Pune|..."> */
    $$('[data-rotate]').forEach(function (el) {
      var words = el.getAttribute('data-rotate').split('|');
      el.textContent = '';
      var spans = words.map(function (w, i) {
        var s = document.createElement('span'); s.textContent = w;
        if (i === 0) s.className = 'on';
        el.appendChild(s); return s;
      });
      if (reduce || words.length < 2) return;
      var i = 0;
      setInterval(function () {
        if (document.hidden) return;
        var cur = spans[i]; i = (i + 1) % spans.length; var nxt = spans[i];
        cur.className = 'off';
        nxt.className = '';
        void nxt.offsetWidth;          // restart from below
        nxt.className = 'on';
        setTimeout(function () { if (cur.className === 'off') cur.className = ''; }, 800);
      }, 2400);
    });

    /* ---- sliding tab indicator */
    $$('.bk-tabs').forEach(function (list) {
      var ind = document.createElement('span');
      ind.className = 'bk-tabs-ind'; ind.setAttribute('aria-hidden', 'true');
      list.insertBefore(ind, list.firstChild);
      list.classList.add('has-ind');
      function place() {
        var t = $('[aria-selected="true"]', list);
        if (!t) return;
        ind.style.width = t.offsetWidth + 'px';
        ind.style.transform = 'translateX(' + t.offsetLeft + 'px)';
      }
      new MutationObserver(place).observe(list, { attributes: true, subtree: true, attributeFilter: ['aria-selected'] });
      window.addEventListener('resize', place);
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(place);
      place();
    });

    /* ---- headline words rise in */
    $$('[data-words]').forEach(function (h) {
      if (reduce) return;
      var n = 0;
      function wrap(node) {
        Array.prototype.slice.call(node.childNodes).forEach(function (c) {
          if (c.nodeType === 3) {
            var frag = document.createDocumentFragment();
            c.textContent.split(/(\s+)/).forEach(function (part) {
              if (!part) return;
              if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
              var w = document.createElement('span'); w.className = 'w';
              var inner = document.createElement('span'); inner.textContent = part;
              inner.style.animationDelay = (n++ * 0.06) + 's';
              w.appendChild(inner); frag.appendChild(w);
            });
            c.parentNode.replaceChild(frag, c);
          } else if (c.nodeType === 1 && !c.hasAttribute('data-rotate') && c.tagName !== 'BR') {
            wrap(c);
          }
        });
      }
      wrap(h);
      h.classList.add('words');
    });

    /* ---- frames open as they scroll in */
    var clips = $$('.rv-clip');
    if (reduce || !('IntersectionObserver' in window)) clips.forEach(function (c) { c.classList.add('in'); });
    else {
      var cio = new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); cio.unobserve(e.target); } });
      }, { rootMargin: '0px 0px -10% 0px' });
      clips.forEach(function (c) { cio.observe(c); });
    }

    /* ---- ride picker: hover / focus a ride to preview it */
    $$('[data-rides]').forEach(function (wrap) {
      var rows = $$('.ride', wrap), cars = $$('.ride-preview-car', wrap), name = $('.ride-preview-name', wrap);
      function show(i) {
        rows.forEach(function (r, k) { r.classList.toggle('on', k === i); });
        cars.forEach(function (c, k) { c.classList.toggle('on', k === i); });
        if (name && rows[i]) name.innerHTML = rows[i].getAttribute('data-name') + '<small>' + rows[i].getAttribute('data-sub') + '</small>';
      }
      rows.forEach(function (r, i) {
        r.addEventListener('mouseenter', function () { show(i); });
        r.addEventListener('focus', function () { show(i); });
      });
      show(Math.min(2, rows.length - 1));
    });

    /* ---- how it works: the chat builds as each step reaches the middle of the screen */
    $$('.hw').forEach(function (hw) {
      var steps = $$('.hw-step', hw), chat = $('.chat', hw);
      if (!chat) return;
      function set(i) {
        steps.forEach(function (s, k) { s.classList.toggle('on', k === i); });
        chat.setAttribute('data-step', String(i + 1));
      }
      if (reduce || !('IntersectionObserver' in window) || innerWidth < 900) { chat.setAttribute('data-step', '4'); steps.forEach(function (s) { s.classList.add('on'); }); return; }
      set(0);
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting) set(steps.indexOf(e.target)); });
      }, { rootMargin: '-45% 0px -45% 0px' });
      steps.forEach(function (s) { io.observe(s); });
    });

    /* ---- the hero illustration leans toward the pointer */
    if (!reduce && finePointer) {
      $$('.scene[data-tilt]').forEach(function (sc) {
        sc.addEventListener('pointermove', function (e) {
          var r = sc.getBoundingClientRect();
          var x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
          sc.style.setProperty('--ry', (x * 6).toFixed(2) + 'deg');
          sc.style.setProperty('--rx', (y * -6).toFixed(2) + 'deg');
        });
        sc.addEventListener('pointerleave', function () { sc.style.setProperty('--ry', '0deg'); sc.style.setProperty('--rx', '0deg'); });
      });
    }
  });
})();

/* drag-to-scroll for photo rails (mouse only; touch scrolls natively) */
(function () {
  document.querySelectorAll('[data-drag]').forEach(function (el) {
    var down = false, moved = false, x0 = 0, s0 = 0;
    el.addEventListener('pointerdown', function (e) {
      if (e.pointerType !== 'mouse' || e.button !== 0) return;
      down = true; moved = false; x0 = e.clientX; s0 = el.scrollLeft;
    });
    window.addEventListener('pointermove', function (e) {
      if (!down) return;
      var dx = e.clientX - x0;
      if (!moved && Math.abs(dx) > 6) { moved = true; el.classList.add('is-drag'); }
      if (moved) el.scrollLeft = s0 - dx;
    });
    window.addEventListener('pointerup', function () {
      if (!down) return; down = false;
      setTimeout(function () { el.classList.remove('is-drag'); }, 0);
    });
    el.addEventListener('click', function (e) { if (moved) { e.stopPropagation(); e.preventDefault(); moved = false; } }, true);
  });
})();
