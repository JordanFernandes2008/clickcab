/* ============================================================
   Every booking and enquiry form on the site
   ============================================================

   The previous build carried six hand-written copies of the same
   validate-then-WhatsApp function, one per page, each slightly different.
   This file replaces all of them. A form opts in with data attributes:

     <form data-cc-form
           data-service="outstation"          // stored on the booking; max 20 chars
           data-label="an OUTSTATION CAB"     // "Hi <brand>, I would like to book …"
           data-intro="…"  data-outro="…"     // optional: override first / last line
           novalidate>
       <input name="pickup" required data-msg="Please enter your pickup city.">
       …
     </form>

   Recognised field names (anything else is ignored):
     trip pickup drop airport flight topic tour package date time
     passengers vehicle company name phone email message
   Fields the database has no column for (trip, flight, company, topic) are
   folded into the stored booking's package or message, so the Firestore
   rules do not need to change.

   Validation runs first, so the booking team never gets a half-filled
   enquiry. Then cc-booking.js records the booking and opens WhatsApp. If
   cc-booking.js failed to load, WhatsApp still opens, without a reference.
============================================================ */
(function () {
  'use strict';

  var SITE = window.SITE || {};
  var WA_NUMBER = String(SITE.whatsapp || '').replace(/\D/g, '');  /* empty: customer picks the chat */

  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var icon = function (n) { return window.ccIcon ? window.ccIcon(n) : ''; };

  function ready(fn) {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fn);
    else fn();
  }

  /* ---------- formatting ---------- */
  var DAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  var MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

  function prettyDate(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso || '');
    if (!m) return iso || '';
    var d = new Date(+m[1], +m[2] - 1, +m[3]);
    return DAYS[d.getDay()] + ', ' + d.getDate() + ' ' + MONTHS[d.getMonth()] + ' ' + d.getFullYear();
  }

  /* "14:30" -> "02:30 PM", the format the dashboard already shows */
  function prettyTime(v) {
    var m = /^(\d{1,2}):(\d{2})/.exec(v || '');
    if (!m) return v || '';
    var h = +m[1], ap = h >= 12 ? 'PM' : 'AM';
    h = h % 12 || 12;
    return (h < 10 ? '0' : '') + h + ':' + m[2] + ' ' + ap;
  }

  function todayISO() {
    var d = new Date();
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  }

  /* ---------- small inline notice (also used by the address search) ---------- */
  window.ccNotice = function (message, field) {
    var host = (field && field.closest('form, .bk-card')) || Array.prototype.filter.call(document.querySelectorAll('form[data-cc-form]'), function (f) { return !f.closest('[hidden]'); })[0];
    if (!host) return;
    var old = host.querySelector('.cc-notice');
    if (old) old.remove();
    var n = document.createElement('div');
    n.className = 'cc-notice';
    n.setAttribute('role', 'status');
    n.innerHTML = icon('info') + '<span></span>';
    n.querySelector('span').textContent = message;
    host.appendChild(n);
    requestAnimationFrame(function () { n.classList.add('in'); });
    clearTimeout(window.__ccNoticeTimer);
    window.__ccNoticeTimer = setTimeout(function () {
      n.classList.remove('in');
      setTimeout(function () { n.remove(); }, 300);
    }, 4200);
  };

  /* ---------- field errors ---------- */
  function fieldWrap(el) { return el.closest('.fld'); }

  function setError(el, msg) {
    var f = fieldWrap(el);
    el.setAttribute('aria-invalid', msg ? 'true' : 'false');
    if (!f) { if (msg) window.ccNotice(msg, el); return; }
    var err = f.querySelector('.fld-err');
    if (!err) {
      err = document.createElement('span');
      err.className = 'fld-err';
      err.id = (el.id || el.name + Math.random().toString(36).slice(2, 7)) + '-err';
      err.setAttribute('aria-live', 'polite');
      f.appendChild(err);
      el.setAttribute('aria-describedby', err.id);
    }
    err.textContent = msg || '';
    f.classList.toggle('is-invalid', !!msg);
  }

  var DEFAULT_MSG = {
    pickup: 'Please enter your pickup location.',
    drop: 'Please enter your drop location.',
    date: 'Please choose a date.',
    name: 'Please enter your name.',
    phone: 'Please enter a valid 10-digit mobile number.',
    email: 'That email address does not look right.',
    tour: 'Please choose a tour.',
    message: 'Please tell us a little about what you need.'
  };

  function normalisePhone(raw) {
    if (window.ccBooking) return window.ccBooking.normalisePhone(raw);
    var d = String(raw || '').replace(/\D/g, '');
    var m = d.match(/^(?:91|0)?([6-9]\d{9})$/);
    return m ? m[1] : '';
  }
  function looksLikeEmail(raw) {
    var s = String(raw || '').trim();
    return s === '' || /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(s);
  }

  /* ---------- read a form ---------- */
  function read(form, name) {
    var el = form.elements[name];
    if (!el) return '';
    /* the address search stores the full address it picked */
    return String((el.dataset && el.dataset.formatted) || el.value || '').trim();
  }

  function validate(form) {
    var firstBad = null;
    $$('[name]', form).forEach(function (el) {
      if (el.classList.contains('cc-hp')) return;
      var v = read(form, el.name);
      var msg = '';
      if (el.required && !v) msg = el.dataset.msg || DEFAULT_MSG[el.name] || 'This field is required.';
      else if (el.name === 'name' && v && v.length < 2) msg = DEFAULT_MSG.name;
      else if (el.name === 'phone' && (el.required || v) && !normalisePhone(v)) msg = DEFAULT_MSG.phone;
      else if (el.name === 'email' && !looksLikeEmail(v)) msg = DEFAULT_MSG.email;
      setError(el, msg);
      if (msg && !firstBad) firstBad = el;
    });
    if (firstBad) { try { firstBad.focus({ preventScroll: false }); } catch (e) { firstBad.focus(); } }
    return !firstBad;
  }

  /* ---------- build the WhatsApp message ---------- */
  function buildMessage(form, data) {
    var ds = form.dataset;
    var intro = ds.intro || ('Hi ' + (SITE.brand || 'there') + ', I would like to book ' + (ds.label || 'a cab') + '.');
    var outro = ds.outro || 'Please confirm availability and fare.';
    return function (ref) {
      var L = [intro, ''];
      if (ref) L.push('Booking Ref: ' + ref);
      L.push('Name: ' + data.name);
      L.push('Mobile: ' + data.phone);
      if (data.email) L.push('Email: ' + data.email);
      L.push('');
      var rows = [
        ['company', 'Company'],
        ['trip', 'Trip'],
        ['pickup', 'Pickup'],
        ['drop', ds.dropLabel || 'Drop'],
        ['airport', 'Airport'],
        ['flight', 'Flight'],
        ['topic', 'Service'],
        ['tour', 'Tour'],
        ['package', 'Package'],
        ['date', ds.dateLabel || 'Date'],
        ['time', 'Time'],
        ['passengers', ds.paxLabel || 'Passengers'],
        ['vehicle', 'Vehicle']
      ];
      rows.forEach(function (r) {
        var v = data[r[0]];
        if (!v) return;
        if (r[0] === 'date') v = prettyDate(v);
        L.push(r[1] + ': ' + v);
      });
      if (data.message) L.push('', 'Notes: ' + data.message);
      L.push('', outro);
      return L.join('\n');
    };
  }

  function submit(form) {
    if (!validate(form)) return;

    var data = {};
    ['trip', 'pickup', 'drop', 'airport', 'flight', 'topic', 'tour', 'package', 'date', 'time',
     'passengers', 'vehicle', 'company', 'name', 'phone', 'email', 'message'].forEach(function (k) {
      data[k] = read(form, k);
    });
    data.phone = normalisePhone(data.phone) || data.phone;
    if (data.time) data.time = prettyTime(data.time);

    var message = buildMessage(form, data);
    var btn = form.querySelector('[type="submit"]');

    if (window.ccBooking) {
      window.ccBooking.send({
        service: form.dataset.service || 'other',
        source: form.dataset.source || (location.pathname.split('/').pop() || 'index.html'),
        host: form,
        fields: {
          name: data.name, phone: data.phone, email: data.email,
          pickup: data.pickup, drop: data.drop || data.airport,
          date: data.date, time: data.time, passengers: data.passengers,
          vehicle: data.vehicle, package: data.package || data.trip, tour: data.tour,
          message: [
            data.company && 'Company: ' + data.company,
            data.flight && 'Flight: ' + data.flight,
            data.topic && 'Service: ' + data.topic,
            data.message
          ].filter(Boolean).join('. ')
        },
        message: message
      });
    } else {
      window.open('https://wa.me/' + WA_NUMBER + '?text=' + encodeURIComponent(message('')), '_blank');
    }

    if (btn) {
      var label = btn.innerHTML;
      btn.disabled = true;
      btn.innerHTML = icon('check') + ' Opening WhatsApp…';
      setTimeout(function () { btn.disabled = false; btn.innerHTML = label; }, 2600);
    }
  }

  /* ---------- wire everything up ---------- */
  ready(function () {
    var today = todayISO();
    var nextHour = (function () {
      var d = new Date(Date.now() + 90 * 60000);
      return String(d.getHours()).padStart(2, '0') + ':00';
    })();

    $$('form[data-cc-form]').forEach(function (form) {
      $$('input[type="date"]', form).forEach(function (el) { if (!el.value) el.value = today; el.min = today; });
      $$('input[type="time"]', form).forEach(function (el) { if (!el.value) el.value = nextHour; });

      form.addEventListener('submit', function (e) {
        e.preventDefault();
        submit(form);
      });

      /* clear an error as soon as the person starts fixing it */
      form.addEventListener('input', function (e) {
        var el = e.target;
        if (el.getAttribute && el.getAttribute('aria-invalid') === 'true') setError(el, '');
      });
      form.addEventListener('change', function (e) {
        var el = e.target;
        if (el.getAttribute && el.getAttribute('aria-invalid') === 'true') setError(el, '');
      });

      /* swap pickup and drop */
      var swap = form.querySelector('[data-swap]');
      if (swap) swap.addEventListener('click', function () {
        var a = form.elements.pickup, b = form.elements.drop;
        if (!a || !b) return;
        var av = a.value, af = a.dataset.formatted;
        a.value = b.value; b.value = av;
        if (b.dataset.formatted) a.dataset.formatted = b.dataset.formatted; else delete a.dataset.formatted;
        if (af) b.dataset.formatted = af; else delete b.dataset.formatted;
      });
    });
  });

  window.ccForms = { prettyDate: prettyDate, prettyTime: prettyTime };
})();
