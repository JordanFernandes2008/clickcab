# Cab booking website (brand name still a placeholder)

> **The brand is a placeholder.** The site says "BrandName", the phone is
> `+91 00000 00000`, the email is `bookings@example.com` and the domain is
> `example.com`. WhatsApp opens with the message filled in but no number, so
> the customer picks the chat. Bookings are **not** saved anywhere until you
> switch saving on. See "Set the real brand" below.

Static HTML, CSS and JavaScript. No build step: what is in this folder is
what gets uploaded. Hosted on Vercel (see `vercel.json`); the customer and
partner portals live in the separate `clickcab-portals` repo and are served
at `/account/` (staging) and the production portal domain set in `js/site-config.js`.

## What's where

| Path | What it is |
|---|---|
| `index.html`, `outstation.html`, … | One file per page. Each is complete and can be uploaded on its own. |
| `css/cc.css` | The whole design system: colours, type, every component. One stylesheet for every page. |
| `js/site-config.js` | Brand name, phone, WhatsApp number, email, booking-reference prefix, portal URL, and whether bookings are saved to Firestore. Loaded before every other script. |
| `js/cc-site.js` | Header, mobile menu, log-in menu and log-out state, side tabs, booking-card tabs, scroll reveals. |
| `js/cc-forms.js` | Every booking and enquiry form. Validates, writes the WhatsApp message, hands off to `cc-booking.js`. |
| `js/cc-booking.js` | Saves each booking to Firestore (with an offline retry queue) and opens WhatsApp. WhatsApp always opens, even if the save fails. |
| `js/cc-places.js` | Google Places address suggestions on pickup and drop fields. |
| `js/cc-motion.js` | All motion: scroll progress bar, hide-on-scroll header, photo parallax, rotating hero word, sliding tab indicator, ride-picker preview, the scroll-driven WhatsApp chat, drag-to-scroll trip rail. Everything switches off under *reduce motion*. |
| `images/brand/` | Placeholder logo icons (favicon, app icons). Replace them when the logo exists. `images/og.jpg` is the social-share image. |
| `images/icons.svg` | Icon sprite. Use `<svg class="i"><use href="images/icons.svg#phone"/></svg>`. |
| `images/photo/` | The real photos the pages show (from Pexels; sources in `docs/photo-credits.md`). Two sizes each, `name.webp` and `name-sm.webp`; full-width hero photos also have `name-lg.webp`. Most sections show one of these as a background behind the content (`.pbg`). To change a picture, replace both files and keep the name. |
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

## Set the real brand

1. Edit `js/site-config.js`: `brand`, `whatsapp` (digits with country code,
   e.g. `919800000000`), `phone`, `email`, `refPrefix`, `domain`, `portal`.
   That covers everything the scripts write (WhatsApp message, booking
   reference, portal links, the work-with-us tab).
2. Search the HTML and `partials/` for `BrandName`, `00000 00000`,
   `0000000000`, `example.com` and `grievance@example.com`, and replace them.
   Then run `node tools/sync-partials.mjs`.
3. Replace the logo mark (`.logo-mark` in `css/cc.css`) and the icons in
   `images/brand/`.
4. To save bookings, point the Firebase config in `js/cc-booking.js` at a
   project you own, then set `saveBookings: true` in `js/site-config.js`.
   (The config still in the file belongs to the previous client's project:
   don't switch saving on until you've replaced it.)
5. Fill in the grievance officer's name in the footer
   (`partials/footer.html`); the MoRTH aggregator guidelines expect it.

## Before going live

- Restrict the Google Maps key in `js/cc-places.js` to your domains and to
  the Places API (New) and Geocoding API, in Google Cloud Console.
- Turn on Firebase App Check (`CC_APPCHECK_SITE_KEY` in `js/cc-booking.js`)
  so bots can't fill the bookings collection.
- The prices on `local-rental.html` and in the ride picker (8 hrs / 80 km from
  ₹2,499) are the previous client's. Replace them with your own fares.
- Check every promise on the site against what the business actually does:
  flight tracking, waiting time in the quote, itemised fares, GPS-tracked cars,
  one monthly GST invoice for business accounts, background-checked drivers.
- The homepage has no customer reviews on purpose. The previous build
  showed invented reviews and a made-up "4.8/5 from 1200+ reviews" score.
  Add real reviews (Google reviews, with permission) when you have them.
