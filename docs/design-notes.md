# Click Cabs design notes (v3, "ride-app" redesign)

## What a cab website has to do (study)

Patterns that the big ride-hailing and chauffeur sites (Uber, Ola, Lyft,
Blacklane, Savaari) all share, and why:

1. **Booking above the fold.** The first screen asks "where from, where to,
   when". Everything else is secondary. People arrive with a trip in mind.
2. **Very few fields first.** Pickup and drop are joined by a line (dot to
   square) so the route reads as one thing. Extra details come after.
3. **Trip types as big, plain tiles** ("Ride", "Reserve", "Rentals",
   "Intercity"): one tap, an illustration of the car, a "Details" pill.
4. **A ride picker, not a brochure.** Cars are listed like a menu: picture,
   seats, luggage, starting fare, one tap to choose.
5. **Fare transparency and safety** are the two trust questions. Answer them
   with concrete facts (verified drivers, fare before you ride), never with
   invented ratings or ride counts.
6. **Monochrome UI, colour in photos.** Black, white and greys keep the
   interface calm, so photos and the one brand colour stand out.
7. **Big type, tight tracking, lots of white space.** Headlines in a
   geometric grotesk, short sentences.
8. **Motion explains, it doesn't decorate.** A route drawing itself, a
   message arriving, a card sliding in: each shows how the service works.
   All of it switches off with "reduce motion".
9. **Thumb-reach actions on mobile.** Call, WhatsApp and Book stay pinned
   to the bottom of the screen.
10. **Separate doors for riders, drivers and businesses.** Each gets its own
    section and its own call to action.

## How this site applies it

- Type: Inter Tight (display) + Inter (text). Colour: black / white / greys,
  with Click Cabs sun-yellow as the only accent.
- Home hero: "Go anywhere" headline with rotating destinations, the booking
  card on the left, and a photo on the right with an animated trip (route
  draws, booking sent, fare confirmed, driver on the way).
- "Ways to ride" tiles, a ride picker with a live preview, a scroll-driven
  "How it works" where the WhatsApp chat builds as you scroll, a city
  marquee, and split sections for safety, drivers and business.
- Motion lives in `js/cc-motion.js` and the bottom of `css/cc.css`.
  `prefers-reduced-motion` turns all of it off.

## Imagery

Real photography is the main face of the site: the hero, every route, tour, airport and occasion card, the split sections and the CTA bands. The photos come from Pexels (see `photo-credits.md`). Hand-made SVG art is used only where a photo can't do the job: the car silhouettes in the ride picker and "Ways to ride" tiles, where every car must share one angle and scale and the wheels spin on hover.

The best upgrade from here is a single day of real photography: Click Cabs' own cars, drivers in uniform, and a pickup at the airport kerb. Stock photos can't show the actual fleet.

## v4 direction: "Mumbai night + kaali-peeli" (Dec 2026)

The light, mostly white v3 was replaced after feedback that it looked plain.
The research behind v4 is in the separate report ("Cab website design research").

- **Colour:** night navy `#0b1020` base, taxi yellow `#ffc21a` used in large
  blocks (always with dark `#14110a` text, never white), warm cream `#fbf4e6`
  for cards instead of white. WhatsApp green buttons carry dark text.
- **Photos behind everything:** each section sets a real photo as its
  background (`.pbg` + `.pbg-media`), with a dark overlay (`.pbg--night`) or a
  grey-scale photo multiplied into yellow (`.pbg--sun`). Overlays are at least
  ~75% so text stays readable over bright patches of a photo. Automated
  contrast checkers cannot measure text over photos, so check by eye when you
  change a photo.
- **Type:** Barlow Condensed (headings, uppercase) and Barlow (body), echoing
  Indian road signs and taxi lettering.
- **Booking form:** at most 8 fields, no email and no passenger count; the fare
  comes back on WhatsApp with inclusions listed (hidden charges are the
  category's biggest complaint).
- **No invented proof:** no reviews, ratings, trip counts or offers until real
  ones exist.
