/* ============================================================
   Site chrome shared by every page
   ============================================================

   1. Header: shadow once the page scrolls.
   2. Mobile drawer: open / close, Esc, focus returned to the button.
   3. "Log in" menu: closes on an outside click or Esc. It is a <details>
      element, so it already works with no JavaScript at all.
   4. Signed-in state: "Log in" becomes "Log out" (see below).
   5. Side docks: the homepage Offers tab and the "Work with us" tab.
   6. Booking card tabs, and every [data-book] button that jumps to the
      booking form (optionally picking a vehicle or tour on the way).
   7. Reveal-on-scroll and the legal pages' table of contents.

   The previous build put a 1.4-second animated loading screen in front of
   the first page of every visit. It is gone: the page itself is now the
   first thing a customer sees.
============================================================ */
(function () {
  'use strict';

  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var reduce = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);

  function ready(fn) {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fn);
    else fn();
  }

  /* Build an icon from the sprite. Used by the scripts that create markup. */
  window.ccIcon = function (name, cls) {
    return '<svg class="i' + (cls ? ' ' + cls : '') + '" aria-hidden="true" focusable="false"><use href="images/icons.svg#' + name + '"></use></svg>';
  };

  /* ================= 1. header ================= */
  ready(function () {
    var head = $('.site-head');
    if (!head) return;
    var on = false;
    function check() {
      var s = window.scrollY > 8;
      if (s !== on) { on = s; head.classList.toggle('is-scrolled', s); }
    }
    window.addEventListener('scroll', check, { passive: true });
    check();
  });

  /* ================= 2. mobile drawer ================= */
  ready(function () {
    var drawer = $('#drawer');
    var btn = $('.burger');
    if (!drawer || !btn) return;
    function shut() {
      drawer.classList.remove('open');
      drawer.setAttribute('hidden', '');
      btn.setAttribute('aria-expanded', 'false');
      document.body.style.overflow = '';
    }
    btn.addEventListener('click', function () {
      drawer.classList.add('open');
      drawer.removeAttribute('hidden');
      btn.setAttribute('aria-expanded', 'true');
      document.body.style.overflow = 'hidden';
      var first = $('.drawer-close', drawer);
      if (first) first.focus();
    });
    $$('[data-close-drawer]', drawer).forEach(function (el) {
      el.addEventListener('click', function () { shut(); btn.focus(); });
    });
    $$('a', drawer).forEach(function (a) { a.addEventListener('click', shut); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && drawer.classList.contains('open')) { shut(); btn.focus(); }
    });
  });

  /* ================= 3. log-in menu ================= */
  document.addEventListener('click', function (e) {
    $$('details.acct[open]').forEach(function (d) { if (!d.contains(e.target)) d.removeAttribute('open'); });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var d = $('details.acct[open]');
    if (!d) return;
    d.removeAttribute('open');
    var s = $('summary', d);
    if (s) s.focus();
  });

  /* ================= 4. "Log in" becomes "Log out" =================
     Where the portals live:
       production  SITE.portal (js/site-config.js)
       staging     /account/ on this same address (a Vercel rewrite)
     Links in the HTML point at production. On any other host they are
     pointed at /account/ below, so a preview copy behaves the same way.

     The portal's login pages set a small cookie, cc_auth, holding only the
     user's initial. In production it is set for the whole site domain,
     so this page can see it. No Firebase code runs here for any of it.
     "Log out" goes to the portal's logout page, which signs out where the
     login actually lives, clears the cookie, and brings the visitor back. */
  var SITE = window.SITE || {};
  var DOMAIN = String(SITE.domain || '').toLowerCase();
  var ON_PROD = !!DOMAIN && (location.hostname === DOMAIN || location.hostname.slice(-DOMAIN.length - 1) === '.' + DOMAIN);
  var PROD_PORTAL = SITE.portal || 'https://portal.example.com/';
  var PORTAL = ON_PROD ? PROD_PORTAL : '/account/';
  window.ccPortal = PORTAL;

  function retargetPortalLinks() {
    if (ON_PROD) return;
    $$('a[href^="' + PROD_PORTAL + '"]').forEach(function (a) {
      a.setAttribute('href', PORTAL + a.getAttribute('href').slice(PROD_PORTAL.length));
    });
  }

  function readAuthCookie() {
    var m = document.cookie.match(/(?:^|;\s*)cc_auth=([^;]*)/);
    if (!m) return '';
    var v = '';
    try { v = decodeURIComponent(m[1]); } catch (e) { return ''; }
    return v.replace(/[^A-Za-z0-9]/g, '').charAt(0).toUpperCase();
  }

  function logOut() {
    var b = $('.acct-out');
    if (b) { b.disabled = true; $('.acct-label', b).textContent = 'Logging out…'; }
    location.href = PORTAL + 'logout.html?next=' + encodeURIComponent(location.href);
  }

  function render(user) {
    var menu = $('details.acct');
    var existing = $('.acct--in');
    var drawerAcct = $('[data-acct-signedout]');
    var drawerOut = $('[data-acct-signedin]');

    if (!user) {
      if (existing) existing.parentNode.removeChild(existing);
      if (menu) menu.style.display = '';
      if (drawerAcct) drawerAcct.hidden = false;
      if (drawerOut) drawerOut.hidden = true;
      return;
    }
    if (menu) {
      menu.style.display = 'none';
      menu.removeAttribute('open');
      if (!existing) {
        existing = document.createElement('div');
        existing.className = 'acct acct--in';
        existing.innerHTML =
          '<button type="button" class="acct-btn acct-out">' +
            '<span class="acct-avatar" aria-hidden="true"></span>' +
            '<span class="acct-label">Log out</span>' + window.ccIcon('logout', 'acct-caret') +
          '</button>';
        menu.parentNode.insertBefore(existing, menu.nextSibling);
        $('button', existing).addEventListener('click', logOut);
      }
      var b = $('button', existing);
      $('.acct-avatar', b).textContent = user.initial || '?';
      var who = user.email ? 'Signed in as ' + user.email + '. ' : '';
      b.setAttribute('title', who + 'Log out');
      b.setAttribute('aria-label', who + 'Log out');
    }
    if (drawerAcct) drawerAcct.hidden = true;
    if (drawerOut) {
      drawerOut.hidden = false;
      var a = $('a', drawerOut);
      if (a && !a.dataset.wired) {
        a.dataset.wired = '1';
        a.addEventListener('click', function (e) { e.preventDefault(); logOut(); });
      }
    }
  }
  window.ccAccount = { render: render };   // for checking both states from the console

  ready(function () {
    retargetPortalLinks();
    var initial = readAuthCookie();
    if (initial) render({ initial: initial, email: '' });
  });

  /* ================= 5. side docks ================= */
  function wireDock(dock, onOpen) {
    var tab = $('.dock-tab', dock);
    function setOpen(open) {
      dock.classList.toggle('open', open);
      tab.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (open && onOpen) onOpen();
    }
    tab.addEventListener('click', function () { setOpen(!dock.classList.contains('open')); });
    var x = $('.dock-x', dock);
    if (x) x.addEventListener('click', function () { setOpen(false); tab.focus(); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && dock.classList.contains('open')) { setOpen(false); tab.focus(); }
    });
    return setOpen;
  }

  ready(function () {
    if ($('#ccWorkDock')) return;
    var dock = document.createElement('div');
    dock.className = 'dock dock--work';
    dock.id = 'ccWorkDock';
    dock.innerHTML =
      '<button type="button" class="dock-tab" aria-expanded="false" aria-controls="ccWorkPanel">' +
        window.ccIcon('handshake') + '<span>Work with us</span></button>' +
      '<div class="dock-panel" id="ccWorkPanel" role="region" aria-label="Work with us">' +
        '<button type="button" class="dock-x" aria-label="Close">' + window.ccIcon('x') + '</button>' +
        '<h3>Drive with ' + (SITE.brand || 'us') + '</h3>' +
        '<p>Attach your cab to our fleet and take local, airport and outstation bookings.</p>' +
        '<a class="btn btn--navy btn--block" href="' + PORTAL + 'vendor-signup.html">Become a partner ' + window.ccIcon('arrow-right') + '</a>' +
        '<small>Already a partner? <a style="color:var(--navy);font-weight:700;text-decoration:underline" href="' + PORTAL + 'vendor-login.html">Log in</a></small>' +
      '</div>';
    document.body.appendChild(dock);

    var offer = $('#offerDock');
    var setWork = wireDock(dock, function () { if (offer) offer.classList.remove('open'); });
    if (offer) wireDock(offer, function () { setWork(false); });
  });

  /* Offers dock: dismissal is remembered per offer, for 7 days.
     WHEN YOU CHANGE THE OFFER, CHANGE data-offer-id on #offerDock, so a new
     promotion reappears even for visitors who dismissed the last one. */
  ready(function () {
    var d = $('#offerDock');
    if (!d) return;
    var id = d.getAttribute('data-offer-id') || 'offer';
    try {
      var raw = localStorage.getItem('cc_offer_dismissed');
      if (raw && raw.charAt(0) === '{') {
        var s = JSON.parse(raw);
        if (s && s.id === id && Date.now() < s.until) d.classList.add('gone');
      }
    } catch (e) {}
    var snooze = $('[data-offer-snooze]', d);
    if (snooze) snooze.addEventListener('click', function () {
      d.classList.remove('open'); d.classList.add('gone');
      try { localStorage.setItem('cc_offer_dismissed', JSON.stringify({ id: id, until: Date.now() + 7 * 86400000 })); } catch (e) {}
    });
  });

  /* ================= 6. booking tabs and [data-book] ================= */
  ready(function () {
    $$('[role="tablist"].bk-tabs').forEach(function (list) {
      var tabs = $$('[role="tab"]', list);
      function select(tab, focus) {
        tabs.forEach(function (t) {
          var on = t === tab;
          t.setAttribute('aria-selected', on ? 'true' : 'false');
          t.tabIndex = on ? 0 : -1;
          var panel = document.getElementById(t.getAttribute('aria-controls'));
          if (panel) panel.hidden = !on;
        });
        if (focus) tab.focus();
      }
      tabs.forEach(function (t, i) {
        t.addEventListener('click', function () { select(t); });
        t.addEventListener('keydown', function (e) {
          var n = null;
          if (e.key === 'ArrowRight') n = tabs[(i + 1) % tabs.length];
          if (e.key === 'ArrowLeft') n = tabs[(i - 1 + tabs.length) % tabs.length];
          if (e.key === 'Home') n = tabs[0];
          if (e.key === 'End') n = tabs[tabs.length - 1];
          if (n) { e.preventDefault(); select(n, true); }
        });
      });
      list.ccSelect = function (name) {
        var t = tabs.filter(function (x) { return x.dataset.tab === name; })[0];
        if (t) select(t);
      };
    });

    /* <button data-book data-vehicle="Ertiga" data-tab="local" data-tour="Goa Tour"> */
    document.addEventListener('click', function (e) {
      var b = e.target.closest && e.target.closest('[data-book]');
      if (!b) return;
      var card = document.getElementById('book') || $('.bk-card');
      if (!card) return;
      e.preventDefault();
      if (b.dataset.tab) {
        var list = $('.bk-tabs', card);
        if (list && list.ccSelect) list.ccSelect(b.dataset.tab);
      }
      var form = $$('form[data-cc-form]', card).filter(function (f) { return !f.closest('[hidden]'); })[0];
      if (!form) return;
      ['vehicle', 'tour', 'package', 'drop'].forEach(function (k) {
        var v = b.getAttribute('data-' + k);
        var el = form.elements[k];
        if (!v || !el) return;
        if (el.tagName === 'SELECT') {
          Array.prototype.forEach.call(el.options, function (o) { if (o.value === v || o.text === v) el.value = o.value; });
        } else { el.value = v; }
      });
      card.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'center' });
      var first = Array.prototype.filter.call(form.elements, function (el) {
        return (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA') && el.type !== 'date' && el.type !== 'time' && !el.classList.contains('cc-hp') && !el.value;
      })[0];
      if (first) setTimeout(function () { try { first.focus({ preventScroll: true }); } catch (x) { first.focus(); } }, reduce ? 0 : 550);
    });
  });

  /* ================= 7. reveal + table of contents ================= */
  ready(function () {
    var els = $$('.rv');
    if (!els.length) return;
    if (reduce || !('IntersectionObserver' in window)) { els.forEach(function (el) { el.classList.add('in'); }); return; }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    els.forEach(function (el) { io.observe(el); });
  });

  ready(function () {
    var toc = $('.toc ol');
    var prose = $('.prose');
    if (!toc || !prose) return;
    var hs = $$('h2', prose);
    hs.forEach(function (h, i) {
      if (!h.id) h.id = 's' + (i + 1) + '-' + h.textContent.toLowerCase().replace(/^[\d.\s]+/, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40);
      var li = document.createElement('li');
      var a = document.createElement('a');
      a.href = '#' + h.id;
      a.textContent = h.textContent;
      li.appendChild(a);
      toc.appendChild(li);
    });
    if (!('IntersectionObserver' in window)) return;
    var links = $$('a', toc);
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        links.forEach(function (l) { l.classList.toggle('on', l.getAttribute('href') === '#' + en.target.id); });
      });
    }, { rootMargin: '0px 0px -70% 0px' });
    hs.forEach(function (h) { io.observe(h); });
  });

  ready(function () {
    $$('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });
  });
})();
