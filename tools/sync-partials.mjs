#!/usr/bin/env node
/* ============================================================
   Copy partials/header.html and partials/footer.html into every page.

   Every page is plain HTML that can be uploaded as-is, so the header and
   footer are written out in full in each one. To change them, edit the
   file in partials/ and run, from the repo root:

       node tools/sync-partials.mjs

   It replaces whatever sits between
       <!-- @partial header ... -->   and   <!-- /@partial -->
   in each *.html file at the root, then marks the current page's header links
   with aria-current="page". No dependencies; needs Node 18+.
============================================================ */
import { readFileSync, writeFileSync, readdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const partials = ['header', 'footer'];
const pages = readdirSync(root).filter((f) => f.endsWith('.html'));
let changed = 0;

for (const page of pages) {
  const path = join(root, page);
  let html = readFileSync(path, 'utf8');
  const before = html;
  for (const name of partials) {
    let body = readFileSync(join(root, 'partials', name + '.html'), 'utf8').replace(/ aria-current="page"/g, '');
    if (name === 'header') {
      body = body.replace(new RegExp('(<a href="' + page.replace(/\./g, '\\.') + '")', 'g'), '$1 aria-current="page"');
    }
    const re = new RegExp('(<!-- @partial ' + name + '\\b[^>]*-->\\n)[\\s\\S]*?(<!-- /@partial -->)');
    if (re.test(html)) html = html.replace(re, (_, open, close) => open + body + close);
  }
  if (html !== before) { writeFileSync(path, html); changed++; console.log('updated', page); }
}
console.log(changed ? `${changed} page(s) updated.` : 'Everything already up to date.');
