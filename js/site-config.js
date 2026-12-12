/* ============================================================
   Brand and contact details: the one place to change them.

   The brand is a placeholder ("BrandName") until the real name is chosen.
   To launch under a real name:
     1. Fill in the values below.
     2. Find and replace "BrandName", "+91 00000 00000", "0000000000" and
        "example.com" across the *.html files (page text, titles, links).
     3. Replace images/brand/ (logo and icons).

   Loaded before every other script; other scripts read window.SITE.
============================================================ */
window.SITE = Object.assign({
  brand: 'BrandName',

  /* Digits with country code, e.g. '919800012345'. Empty: WhatsApp opens
     with the booking message ready and the customer picks who to send it to. */
  whatsapp: '',

  phone: '+91 00000 00000',
  email: 'bookings@example.com',

  /* Prefix of booking references: BK-7KQ2M */
  refPrefix: 'BK',

  /* true = also record each booking in Firestore. Only switch this on after
     js/cc-booking.js points at a Firebase project you own. */
  saveBookings: false,

  /* The live domain (e.g. 'yourbrand.in') and the customer/partner portal.
     On any other host (Vercel previews) portal links go to /account/. */
  domain: '',
  portal: 'https://portal.example.com/'
}, window.SITE || {});
