# Handover — cab booking website

Short, current-state handover for picking this up in a fresh session.

## What this is
A static marketing site (HTML/CSS/JS, **no build step**) for a Mumbai cab
service — outstation, airport, local rental, tours, corporate. Hosted on
Vercel; pushing to `main` auto-deploys production. The customer/partner
portals are a **separate repo** (`clickcab-portals`).

- Repos (owner `JordanFernandes2008`): `clickcab` (this one, public site),
  `clickcab-portals` (admin/vendor/customer portals).
- Main-site work branch: `claude/redesign`, fast-forwarded to `main` after each
  change so Vercel redeploys. Vercel project `clickcab-7fv3`, team
  `digital-coyotes`.
- Commit author: name `Claude`, email `noreply@anthropic.com`. No model names
  anywhere in commits or code.

## Current state (done)
The site was redesigned to **v4 "Mumbai night + kaali-peeli"**: inky navy base,
taxi-yellow colour blocks, cream cards, Barlow Condensed/Barlow type, a real
Pexels photo behind most sections. All 13 pages regenerate cleanly and pass:
axe (WCAG 2.1 AA), no console errors, no broken images, no overflow (desktop
+ mobile), no duplicate IDs / dead anchors / orphan labels. Forms and tabs
tested.

The brand is a **placeholder**: "BrandName", phone `+91 00000 00000`, email
`bookings@example.com`, domain `example.com`. Driven from `js/site-config.js`.
WhatsApp opens with no fixed number; Firestore saving is **off**
(`saveBookings:false`) so demo bookings don't hit the previous client's data.
See the README section "Set the real brand".

## NEXT — what the user asked for (not yet done)
1. **Make it easier to navigate; everything shows up front.** The user wants
   less progressive disclosure — less content hidden behind scroll-reveals,
   hover, or accordions. Candidates to reconsider:
   - The scroll-reveal animations (`.rv` / `js .rv`) — content starts invisible
     until scrolled into view. Consider showing content immediately (or make the
     reveals much subtler) so nothing feels hidden.
   - The ride picker preview only fills in on hover/tap; the FAQ is an
     accordion; "how it works" reveals the chat on scroll. The user wants the
     key info visible without interaction.
   - Consider a clearer top nav / in-page jump links so services are reachable
     without hunting.
2. **Avoid flat colour blocks; use real images in all parts.** The user finds
   the solid-colour sections (the yellow `.pbg--sun` bands, any flat areas)
   less attractive. Replace them with sections that have a **real photo behind
   the content** (the `.pbg` + `bgimg()` pattern already used elsewhere), so
   every section has real imagery, not a plain block. More photography overall.

## Other pending items (raised earlier, user aware)
- **Portals still say "Click Cabs"** — rebrand `clickcab-portals` to match.
- **Airport sub-pages** the research recommended: separate Mumbai T1, T2, Navi
  Mumbai (NMI), Pune (PNQ) pages.
- **Prices** (₹2,499 etc.) are the previous client's — replace with real fares.
- **Promises to verify or remove**: flight tracking, waiting time in quote,
  GPS-tracked cars, monthly GST invoice, background-checked drivers.
- **Grievance officer** name is a placeholder in the footer (MoRTH aggregator
  rules expect a real one).
- Google Maps key in `js/cc-places.js` is locked to `clickcabs.in` referrers.

## How to build / change pages
Pages are **generated**, do not hand-edit the `.html`:
- Generator lives in the scratchpad: `tools/gen.py` (base/v2/v3 layers) and
  `tools/gen4.py` (v4 overrides). Run `python3 tools/gen4.py` from the
  scratchpad `tools/` dir to rebuild all pages into this repo.
  - `gen4.py` does `import gen as G` and overrides head/header/footer/forms/
    heroes/sections, then runs gen's page functions. Edit v4 there.
  - Brand placeholders come from constants in `gen.py` + `brandify()`, which
    asserts no "Click Cabs"/old-phone leftovers remain.
  - `PAGE_BGS` in `gen4.py` maps each inner page to its section background
    photos; `photoize()` wraps plain `.section`s into photo-backed `.pbg`.
- After generating, refresh partials from a generated page's `@partial`
  regions, then `node tools/sync-partials.mjs` (must say "already up to date").
- Photos: `images/photo/<name>.webp` (1600px), `-sm.webp` (800), `-lg.webp`
  (1920, hero/full-bleed). Sourced from Pexels by ID; map + credits in
  `docs/photo-credits.md`. `bgimg(name)` in `gen4.py` emits the background
  `<img>` with srcset.

## QA scripts (scratchpad)
Serve first: `python3 -m http.server 8811` from this repo. Then from the
scratchpad: `shot4.js <url> <out> <w> <h>` (screenshot), `axe3.js` (a11y all
pages), `formtest.js <page>` (booking flow), `tabtest.js`. Chromium +
Playwright are preinstalled.

## Design tokens (css/cc.css, top of file)
night `#0b1020`, surfaces `#121a2e`/`#1a2440`, text `#f7f3ea`, taxi yellow
`#ffc21a` (ALWAYS dark `#14110a` text on yellow, never white), cream `#fbf4e6`,
WhatsApp `#25d366` (dark label). Fonts Barlow Condensed (display) + Barlow.

## Rules that still apply
- No invented proof: no reviews, ratings, trip counts or offers until real ones
  exist.
- Real photos as the main visuals; the SVG car art is only a niche accent.
- Keep every JS-required class when restyling (header `.is-scrolled`/`.is-hidden`,
  `.drawer`, `.dock`, `.bk-tabs`/`.bk-tab`, `.fld`/`.bk-route`, `.cc-ref`/
  `.cc-search-*`, `.rv`/`.rv-clip`, `.rot`, `.ride`/`.ride-preview-car`, `.hw`/
  `.hw-step`, `.chat` with `data-at`, `.trips`/`.trip-btn`, `.marquee`).
