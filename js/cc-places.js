/* ============================================================
   Click Cabs — address search for pickup and drop fields (v2)
   ============================================================
   Moved here unchanged in behaviour from the inline copy that used to sit
   in six pages. Wires every input with data-role="pickup" or "drop".

     · suggestions drop straight under the field as you type
     · "Use current location" pinned to the top of the list
     · recently used places remembered and shown before typing
     · the part you typed is highlighted in each result
     · picking pickup jumps you to the drop field automatically

   Runs on the Places API (New) REST endpoint and draws its own list, so
   Google never injects markup into the page. If the request fails the
   field simply stays a normal typing box.

   SECURITY NOTE: the key below is visible to anyone who opens the page,
   which is normal for a browser Maps key. Keep it restricted in Google
   Cloud Console to HTTP referrers https://clickcabs.in/* and
   https://*.clickcabs.in/*, and to the Places API (New) + Geocoding API
   only, or anyone can run up your Maps bill with it.
============================================================ */
(function () {
  var GOOGLE_MAPS_API_KEY = 'AIzaSyBPXLMtRomjw5kdtWyHKP4qpAvteUsqCzg';

  (function () {
    'use strict';

    var ENDPOINT = 'https://places.googleapis.com/v1/places:autocomplete';
    var RECENT_KEY = 'cc_recent_places';
    var searchOffUntil = 0;   // pause briefly after a failure, then retry
    var lastWarnAt = 0;

    /* ---------- recent places ---------- */
    function getRecent() {
      try { return JSON.parse(localStorage.getItem(RECENT_KEY) || '[]'); }
      catch (e) { return []; }
    }
    function addRecent(place) {
      try {
        var list = getRecent().filter(function (p) { return p.full !== place.full; });
        list.unshift(place);
        localStorage.setItem(RECENT_KEY, JSON.stringify(list.slice(0, 4)));
      } catch (e) { /* private browsing */ }
    }

    /* ---------- highlight the typed part ---------- */
    function highlight(text, term) {
      var frag = document.createDocumentFragment();
      var i = text.toLowerCase().indexOf(term.toLowerCase());
      if (!term || i === -1) {
        frag.appendChild(document.createTextNode(text));
        return frag;
      }
      frag.appendChild(document.createTextNode(text.slice(0, i)));
      var b = document.createElement('span');
      b.style.cssText = 'font-weight:800;color:#01456c;';
      b.textContent = text.slice(i, i + term.length);
      frag.appendChild(b);
      frag.appendChild(document.createTextNode(text.slice(i + term.length)));
      return frag;
    }

    function fetchSuggestions(text, cb) {
      if (Date.now() < searchOffUntil) return cb([], 'paused');
      fetch(ENDPOINT, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-Goog-Api-Key': GOOGLE_MAPS_API_KEY
        },
        body: JSON.stringify({ input: text, includedRegionCodes: ['in'] })
      })
      .then(function (r) {
        if (!r.ok) throw new Error('status ' + r.status);
        return r.json();
      })
      .then(function (data) {
        cb((data.suggestions || []).map(function (s) {
          var p = s.placePrediction || {};
          var sf = p.structuredFormat || {};
          return {
            main: (sf.mainText && sf.mainText.text) || (p.text && p.text.text) || '',
            secondary: (sf.secondaryText && sf.secondaryText.text) || '',
            full: (p.text && p.text.text) || ''
          };
        }).filter(function (x) { return x.main; }));
      })
      .catch(function (err) {
        var m = err && err.message ? err.message : 'unknown';
        /* Back off for a few seconds rather than giving up for good,
           so a temporary block or a key change can recover on its own. */
        searchOffUntil = Date.now() + 8000;
        console.warn('[ClickCab] Address search failed (' + m + ')');
        cb([], m);
      });
    }

    function wire(input) {
      if (input.dataset.ccSearch === '1') return;
      input.dataset.ccSearch = '1';
      input.setAttribute('autocomplete', 'off');

      var panel = document.createElement('div');
      panel.className = 'cc-search-panel';
      document.body.appendChild(panel);

      var timer = null, rows = [], active = -1, lastError = '';

      function place() {
        var r = input.getBoundingClientRect();
        panel.style.left = (r.left + window.scrollX) + 'px';
        panel.style.top = (r.bottom + window.scrollY + 6) + 'px';
        panel.style.width = Math.max(r.width, 260) + 'px';
      }
      function close() { panel.style.display = 'none'; active = -1; }

      function choose(item) {
        input.value = item.full || item.main;
        input.dataset.formatted = item.full || item.main;
        addRecent(item);
        close();
        // Uber-style: move straight on to the next field.
        var pane = input.closest('form, .bk-card') || document;
        if (input.dataset.role === 'pickup') {
          var next = pane.querySelector('[data-role="drop"]');
          if (next && !next.value) { setTimeout(function () { next.focus(); }, 60); }
        }
      }

      function makeRow(opts) {
        var row = document.createElement('div');
        row.className = 'cc-search-row';
        var ico = document.createElement('div');
        ico.className = 'cc-search-ico';
        ico.innerHTML = window.ccIcon ? window.ccIcon(opts.icon) : '';
        if (opts.accent) ico.style.color = opts.accent;
        row.appendChild(ico);
        var txt = document.createElement('div');
        txt.className = 'cc-search-txt';
        var m = document.createElement('div');
        m.className = 'cc-search-main';
        m.appendChild(opts.mainNode || document.createTextNode(opts.main));
        txt.appendChild(m);
        if (opts.secondary) {
          var s = document.createElement('div');
          s.className = 'cc-search-sub';
          s.textContent = opts.secondary;
          txt.appendChild(s);
        }
        row.appendChild(txt);
        row.addEventListener('mousedown', function (e) {
          e.preventDefault();
          opts.onPick();
        });
        return row;
      }

      function useCurrentLocation(row) {
        if (!navigator.geolocation) {
          window.ccNotice('Location isn\'t available in this browser.');
          return;
        }
        var label = row.querySelector('.cc-search-main');
        var original = label.textContent;
        label.textContent = 'Getting your location\u2026';

        function done(text) {
          label.textContent = original;
          choose({ main: text, secondary: '', full: text });
        }
        function giveUp(reason) {
          label.textContent = original;
          console.warn('[ClickCab] Current location failed -> ' + reason);
          window.ccNotice('Couldn\'t find your address automatically — please type it in.');
        }

        navigator.geolocation.getCurrentPosition(function (pos) {
          var lat = pos.coords.latitude, lng = pos.coords.longitude;

          /* Places API (New) — this one DOES accept browser keys that are
             locked to a website, which is what our key is. (The Geocoding
             web service refuses such keys outright, so it isn't used.) */
          fetch('https://places.googleapis.com/v1/places:searchNearby', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              'X-Goog-Api-Key': GOOGLE_MAPS_API_KEY,
              'X-Goog-FieldMask': 'places.formattedAddress,places.displayName'
            },
            body: JSON.stringify({
              maxResultCount: 5,
              rankPreference: 'DISTANCE',
              includedTypes: [
                'street_address', 'premise', 'subpremise',
                'point_of_interest', 'establishment'
              ],
              locationRestriction: {
                circle: {
                  center: { latitude: lat, longitude: lng },
                  radius: 1000
                }
              }
            })
          })
          .then(function (r) {
            return r.json().then(function (j) { return { status: r.status, body: j }; });
          })
          .then(function (res) {
            var p = (res.body.places || [])[0];
            if (p && p.formattedAddress) { done(p.formattedAddress); return; }
            var msg = res.status + (res.body.error && res.body.error.message
                        ? ' ' + res.body.error.message : ' no results');
            /* Last resort: the Maps JavaScript library's own geocoder, which
               also works with website-locked keys. Loaded only if needed. */
            geocodeViaMapsJs(lat, lng, done, function () { giveUp(msg); });
          })
          .catch(function () {
            geocodeViaMapsJs(lat, lng, done, function () { giveUp('network'); });
          });
        }, function (err) {
          label.textContent = original;
          if (err && err.code === 1) {
            window.ccNotice('Location access was blocked — please type your address.');
          } else {
            window.ccNotice('Couldn\'t get your location — please type your address.');
          }
        }, { enableHighAccuracy: true, timeout: 12000, maximumAge: 60000 });
      }

      /* Loads the Maps JS library once, on demand, purely for reverse
         geocoding. No Places widget is used, so Google cannot inject its
         own markup into the page. */
      function geocodeViaMapsJs(lat, lng, ok, fail) {
        function run() {
          try {
            new google.maps.Geocoder().geocode(
              { location: { lat: lat, lng: lng } },
              function (results, status) {
                if (status === 'OK' && results && results[0]) {
                  ok(results[0].formatted_address);
                } else { fail(); }
              }
            );
          } catch (e) { fail(); }
        }
        if (window.google && google.maps && google.maps.Geocoder) { run(); return; }
        if (window.__ccMapsFailed) { fail(); return; }
        window.gm_authFailure = function () { window.__ccMapsFailed = true; };
        var s = document.createElement('script');
        s.src = 'https://maps.googleapis.com/maps/api/js?key=' +
                GOOGLE_MAPS_API_KEY + '&callback=__ccMapsReady';
        s.async = true;
        window.__ccMapsReady = function () {
          if (window.__ccMapsFailed) { fail(); return; }
          run();
        };
        s.onerror = function () { window.__ccMapsFailed = true; fail(); };
        document.head.appendChild(s);
        setTimeout(function () {
          if (!(window.google && google.maps && google.maps.Geocoder)) fail();
        }, 7000);
      }

      function render(list, term, loading) {
        panel.innerHTML = '';
        rows = [];

        // "Use current location" always sits at the top, like Uber.
        var cur = makeRow({
          icon: 'crosshair',
          accent: '#01456c',
          main: 'Use current location',
          onPick: function () { useCurrentLocation(cur); }
        });
        cur.classList.add('cc-search-current');
        panel.appendChild(cur);

        if (loading) {
          var l = document.createElement('div');
          l.className = 'cc-search-note';
          l.textContent = 'Searching…';
          panel.appendChild(l);
        }

        var recents = (!term ? getRecent() : []);
        if (recents.length) {
          var rh = document.createElement('div');
          rh.className = 'cc-search-head';
          rh.textContent = 'Recent';
          panel.appendChild(rh);
          recents.forEach(function (item) {
            var r = makeRow({
              icon: 'history',
              main: item.main,
              secondary: item.secondary,
              onPick: function () { choose(item); }
            });
            rows.push(r); panel.appendChild(r);
          });
        }

        list.forEach(function (item) {
          var r = makeRow({
            icon: 'pin',
            mainNode: highlight(item.main, term),
            secondary: item.secondary,
            onPick: function () { choose(item); }
          });
          rows.push(r); panel.appendChild(r);
        });

        if (!loading && term && term.length >= 3 && !list.length) {
          var n = document.createElement('div');
          n.className = 'cc-search-note';
          n.textContent = lastError
            ? 'Type your address in full and continue.'
            : 'No matches — you can type the address in full.';
          panel.appendChild(n);
        }

        place();
        panel.style.display = 'block';
      }

      input.addEventListener('focus', function () {
        render([], '', false);
      });

      input.addEventListener('input', function () {
        delete input.dataset.formatted;
        var v = input.value.trim();
        if (timer) clearTimeout(timer);
        if (v.length < 3) { render([], '', false); return; }
        render([], v, true);
        timer = setTimeout(function () {
          fetchSuggestions(v, function (list, errCode) {
            lastError = errCode && errCode !== 'paused' ? errCode : lastError;
            if (input.value.trim() === v) render(list, v, false);
          });
        }, 280);
      });

      input.addEventListener('keydown', function (e) {
        if (panel.style.display === 'none' || !rows.length) return;
        if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
          e.preventDefault();
          active += (e.key === 'ArrowDown' ? 1 : -1);
          if (active < 0) active = rows.length - 1;
          if (active >= rows.length) active = 0;
          rows.forEach(function (r, i) { r.classList.toggle('on', i === active); });
          rows[active].scrollIntoView({ block: 'nearest' });
        } else if (e.key === 'Enter') {
          e.preventDefault();
          if (active >= 0 && rows[active]) {
            rows[active].dispatchEvent(new MouseEvent('mousedown', { bubbles: true }));
          } else { close(); }
        } else if (e.key === 'Escape') { close(); }
      });

      input.addEventListener('blur', function () { setTimeout(close, 180); });
      window.addEventListener('scroll', function () {
        if (panel.style.display !== 'none') place();
      }, true);
      window.addEventListener('resize', function () {
        if (panel.style.display !== 'none') place();
      });
    }

    function wireAll() {
      document.querySelectorAll('[data-role="pickup"], [data-role="drop"]').forEach(wire);
    }

    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', wireAll);
    } else { wireAll(); }

    document.addEventListener('click', function (e) {
      if (e.target.closest && e.target.closest('.widget-tab')) setTimeout(wireAll, 80);
    });
  })();
})();
