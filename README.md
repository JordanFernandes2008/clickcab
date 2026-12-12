# Click Cabs — public website

Static HTML, CSS and JavaScript. No build step: what is in this folder is
what gets uploaded. Hosted on Vercel (see `vercel.json`); the customer and
partner portals live in the separate `clickcab-portals` repo and are served
at `/account/` (staging) and `portal.clickcabs.in` (production).

## What's where

| Path | What it is |
|---|---|
| `index.html`, `outstation.html`, … | One file per page. Each is complete and can be uploaded on its own. |
| `css/cc.css` | The whole design system: colours, type, every component. One stylesheet for every page. |
| `js/cc-site.js` | Header, mobile menu, log-in menu and log-out state, side tabs, booking-card tabs, scroll reveals. |
| `js/cc-forms.js` | Every booking and enquiry form. Validates, writes the WhatsApp message, hands off to `cc-booking.js`. |
| `js/cc-booking.js` | Saves each booking to Firestore (with an offline retry queue) and opens WhatsApp. WhatsApp always opens, even if the save fails. |
| `js/cc-places.js` | Google Places address suggestions on pickup and drop fields. |
| `js/cc-motion.js` | All motion: scroll progress bar, hide-on-scroll header, photo parallax, rotating hero word, sliding tab indicator, ride-picker preview, the scroll-driven WhatsApp chat, drag-to-scroll trip rail. Everything switches off under *reduce motion*. |
| `images/icons.svg` | Icon sprite. Use `<svg class="i"><use href="images/icons.svg#phone"/></svg>`. |
| `images/photo/` | The real photos the pages show (from Pexels; sources in `docs/photo-credits.md`). Two sizes each: `name.webp` and `name-sm.webp`. To change a picture, replace both files and keep the name. |
| `images/art/` | SVG illustrations made by `tools/art.py`: the cars in the ride picker and tiles, plus spare scenes. |
| `images/opt/` | WebP copies of the photos, resized for the web. The pages use these. The originals stay in `images/` for links that already point at them (social previews, portals). |
| `partials/` | The shared header and footer. |
| `tools/sync-partials.mjs` | Copies `partials/` into every page. |
| `tools/art.py` | Rebuilds `images/art/` (`python3 tools/art.py`). |
| `docs/design-notes.md` | What a cab-booking site needs and how this one does it. |

## Common edits

**Change the header or footer.** Edit `partials/header.html` or
`partials/footer.html`, then run `node tools/sync-partials.mjs` from this
folder (Node 18+). Don't edit the header or footer inside a page: the next
sync overwrites it.

**Add a booking form.** Copy any `<form data-cc-form …>` block. The
`data-service`, `data-label` and the `name=""` of each field are what
matter. The supported names and data attributes are listed at the top of
`js/cc-forms.js`. Bookings land in the `bookings` collection that the admin
dashboard reads.

**Change the offer.** The offer appears in two places on `index.html`: the band in
the middle of the page and the side tab (`#offerDock`). When the offer
changes, also change `data-offer-id` on `#offerDock` so people who
dismissed the old offer see the new one.

**Change the phone or WhatsApp number.** It appears in:
`js/cc-booking.js` (`WA_NUMBER`), `js/cc-forms.js` (`WA_NUMBER`),
`partials/header.html`, `partials/footer.html`, and the body of the pages
(search for `9702290804`).

## Before going live

- Restrict the Google Maps key in `js/cc-places.js` to your domains and to
  the Places API (New) and Geocoding API, in Google Cloud Console.
- Turn on Firebase App Check (`CC_APPCHECK_SITE_KEY` in `js/cc-booking.js`)
  so bots can't fill the bookings collection.
- The prices on `local-rental.html` (8 hrs / 80 km from ₹2,499) come from the
  current local-package poster. Update them when that changes.
- The homepage has no customer reviews on purpose. The previous build
  showed invented reviews and a made-up "4.8/5 from 1200+ reviews" score.
  Add real reviews (Google reviews, with permission) when you have them.
