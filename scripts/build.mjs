// Builds alevelclassicstutor.com: three sections from one set of pages, plus the shared pages at the root.
// 1. For each section (sections/<slug>/): a copy of src/ in .build/<slug> with that section's data and section.json,
//    built with Astro and moved under dist/<slug>/ with its internal links prefixed.
// 2. The root: a copy of src/ with the section pages removed and root/ laid over it (home page), built into dist/.
// 3. One sitemap for the whole site. scripts/noindex.mjs runs afterwards (see package.json).
import { execSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const DIST = path.join(root, 'dist'), BUILD = path.join(root, '.build');
const DOMAIN = 'https://www.alevelclassicstutor.com';
const SECTIONS = ['classical-civilisation', 'latin', 'greek'];
const SHARED = ['404.html', 'tutors', 'about', 'privacy', 'terms', 'thank-you', 'report'];
const SECTION_PAGES = ['index.astro', 'questions', 'past-papers', 'practice', 'set-texts', 'essays', 'specification', 'analysis', 'today', 'data'];
const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]));
const run = (cmd, cwd) => execSync(cmd, { cwd, stdio: 'inherit', env: process.env });
const read = (f) => JSON.parse(fs.readFileSync(f, 'utf8'));
const esc = (s) => s.replace(/[.*+?^${}()|[\]\\/-]/g, '\\$&');

function workdir(name, publicDir) {
  const work = path.join(BUILD, name);
  fs.rmSync(work, { recursive: true, force: true }); fs.mkdirSync(work, { recursive: true });
  fs.cpSync(path.join(root, 'src'), path.join(work, 'src'), { recursive: true });
  fs.copyFileSync(path.join(root, 'package.json'), path.join(work, 'package.json'));
  fs.symlinkSync(path.join(root, 'node_modules'), path.join(work, 'node_modules'), 'dir');
  fs.mkdirSync(path.join(work, 'public-empty'));
  fs.writeFileSync(path.join(work, 'astro.config.mjs'),
    `import { defineConfig } from 'astro/config';\nexport default defineConfig({ site: '${DOMAIN}', trailingSlash: 'always', publicDir: '${publicDir || './public-empty'}', outDir: './out' });\n`);
  return work;
}
const summary = SECTIONS.map((s) => { const c = read(path.join(root, 'sections', s, 'section.json')), m = read(path.join(root, 'sections', s, 'data', 'meta.json'));
  return { slug: s, name: c.subject, codes: `OCR ${c.codes}`, textsLong: c.textsLong, blurb: c.textsBlurb, ...m }; });

fs.rmSync(DIST, { recursive: true, force: true });

// 2 first: the root (it also copies public/, with the crops)
{
  const work = workdir('_root', path.join(root, 'public'));
  const data = path.join(work, 'src', 'data'), pages = path.join(work, 'src', 'pages');
  for (const p of SECTION_PAGES) fs.rmSync(path.join(pages, p), { recursive: true, force: true });
  fs.cpSync(path.join(root, 'root'), path.join(work, 'src'), { recursive: true });
  fs.copyFileSync(path.join(root, 'sections', '_root', 'section.json'), path.join(data, 'section.json'));
  for (const f of ['questions', 'papers', 'topics', 'spec']) fs.writeFileSync(path.join(data, f + '.json'), '[]');
  fs.writeFileSync(path.join(data, 'meta.json'), '{}'); fs.writeFileSync(path.join(data, 'weighting.json'), '{}');
  fs.writeFileSync(path.join(data, 'sections.json'), JSON.stringify(summary));
  run('npx astro build', work);
  fs.cpSync(path.join(work, 'out'), DIST, { recursive: true });
}

// 1. the sections
for (const sec of SECTIONS) {
  const B = path.join(root, 'sections', sec), work = workdir(sec);
  const data = path.join(work, 'src', 'data');
  for (const f of fs.readdirSync(path.join(B, 'data'))) fs.copyFileSync(path.join(B, 'data', f), path.join(data, f));
  fs.copyFileSync(path.join(B, 'section.json'), path.join(data, 'section.json'));
  fs.writeFileSync(path.join(data, 'sections.json'), JSON.stringify(summary));
  // browser storage keys are per section
  for (const f of walk(path.join(work, 'src'))) {
    if (!/\.(astro|ts|js)$/.test(f)) continue;
    const s = fs.readFileSync(f, 'utf8'), t = s.replace(/(['"`])malt-/g, `$1malt-${sec}-`);
    if (t !== s) fs.writeFileSync(f, t);
  }
  run('npx astro build', work);
  const out = path.join(work, 'out');
  const routes = fs.readdirSync(out, { withFileTypes: true }).filter((e) => e.isDirectory() && !SHARED.includes(e.name) && !e.name.startsWith('_')).map((e) => e.name);
  const rx = new RegExp(`(["'\`(=]|${esc(DOMAIN)})/(${routes.map(esc).join('|')})(?=[/"'?#\`)])`, 'g');
  let n = 0;
  for (const f of walk(out)) {
    const rel = path.relative(out, f), top = rel.split(path.sep)[0];
    if (SHARED.includes(top) || /^sitemap.*\.xml$/.test(rel)) continue;
    const dest = top === '_astro' ? path.join(DIST, rel) : path.join(DIST, sec, rel);
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    if (/\.(html|js|json|css)$/.test(f)) {
      let s = fs.readFileSync(f, 'utf8').replace(rx, (m, pre, r) => `${pre}/${sec}/${r}`);
      if (f.endsWith('.html')) s = s.replace(/href="\/" data-sec-home/g, `href="/${sec}/"`);
      if (rel === 'index.html') s = s.replace(new RegExp(`(href|content)="${esc(DOMAIN)}/"`, 'g'), `$1="${DOMAIN}/${sec}/"`);
      fs.writeFileSync(dest, s);
    } else fs.copyFileSync(f, dest);
    n++;
  }
  console.log(`${sec}: routes ${routes.join(', ')}; ${n} files`);
}

// 3. one sitemap
const pages = walk(DIST).filter((f) => f.endsWith('index.html')).map((f) => '/' + path.relative(DIST, path.dirname(f)).split(path.sep).join('/'))
  .map((u) => (u === '/' ? '/' : u + '/')).filter((u) => !/\/(print|data|thank-you)\//.test(u) && u !== '/404/').sort();
for (const f of fs.readdirSync(DIST)) if (/^sitemap.*\.xml$/.test(f)) fs.rmSync(path.join(DIST, f));
fs.writeFileSync(path.join(DIST, 'sitemap-0.xml'), `<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${pages.map((u) => `<url><loc>${DOMAIN}${u}</loc></url>`).join('')}</urlset>`);
fs.writeFileSync(path.join(DIST, 'sitemap-index.xml'), `<?xml version="1.0" encoding="UTF-8"?><sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><sitemap><loc>${DOMAIN}/sitemap-0.xml</loc></sitemap></sitemapindex>`);
console.log(`sitemap: ${pages.length} pages`);
fs.rmSync(BUILD, { recursive: true, force: true });
