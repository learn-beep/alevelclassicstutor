# alevelclassicstutor.com

Free OCR A-level revision site for Classical Civilisation (H408/H008), Latin (H443/H043) and Classical Greek (H444/H044), built from the three question banks. Static Astro site for Netlify.

- `src/`: one set of pages used by all three sections and the shared pages (tutors, about, legal).
- `root/`: the site home page (subject chooser), laid over `src/` for the root build.
- `sections/<slug>/section.json`: every subject difference (names, codes, groups, paper rubrics, wording). `sections/<slug>/data/`: exported bank data.
- `scripts/export.py <section> "<Question Bank folder>"`: bank `data/index.js` to site data. `scripts/images.py "<Question Bank folder>" ...`: crops to lossless WebP in `public/img/`.
- `scripts/build.mjs`: builds the root and the three sections into `dist/` (`/classical-civilisation/`, `/latin/`, `/greek/`), one sitemap. `scripts/noindex.mjs`: marks paper and question-type pages noindex.
- `npm run build` runs both. `CROPS=off` swaps every crop for a link to OCR.

The banks' per-question notes are not exported (decision of 10 December 2026). Set `src/data/tutors.json` when a tutor is named.
