// Render templates/library/previews/<category>.jpg contact sheets and write size/tris/preview back into CATALOGUE.json.
// usage (from repo root): node templates/library/tools/previews.mjs [category ...]
// Needs three/esbuild/playwright: TOOL_ROOT (default ~/sticky-tales-tools) and Chrome.
import {createRequire} from 'node:module';
import {createServer} from 'node:http';
import {resolve, join} from 'node:path';
import {readFile, writeFile, mkdir} from 'node:fs/promises';
import {homedir} from 'node:os';
const lib = resolve('templates/library');
const toolRoot = resolve(process.env.TOOL_ROOT || join(homedir(), 'sticky-tales-tools'));
const require = createRequire(join(toolRoot, 'package.json'));
const code = (await require('esbuild').build({entryPoints: [join(lib, 'tools', 'preview.ts')], bundle: true, write: false, format: 'iife', minify: true, nodePaths: [join(toolRoot, 'node_modules')]})).outputFiles[0].text;
const html = '<!doctype html><meta charset="utf-8"><body style="margin:0"><script src="/_preview/p.js"></script></body>';
const server = createServer(async (req, res) => {
  const rel = decodeURIComponent((req.url || '/').split('?')[0]);
  if (rel === '/_preview/index.html') {res.setHeader('Content-Type', 'text/html'); res.end(html); return;}
  if (rel === '/_preview/p.js') {res.setHeader('Content-Type', 'text/javascript'); res.end(code); return;}
  const p = resolve(lib, '.' + rel); if (!p.startsWith(lib + '/')) {res.writeHead(403); res.end(); return;}
  try {res.end(await readFile(p));} catch {res.writeHead(404); res.end();}
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const browser = await require('playwright').chromium.launch({executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--js-flags=--max-old-space-size=4096']});
const catPath = join(lib, 'CATALOGUE.json'), cat = JSON.parse(await readFile(catPath, 'utf8'));
const cats = process.argv.slice(2).length ? process.argv.slice(2) : [...new Set(cat.assets.filter(a => a.kind === 'model').map(a => a.category))].sort();
await mkdir(join(lib, 'previews'), {recursive: true});
try {
  const page = await browser.newPage(); page.on('pageerror', e => console.error('PAGE', e.message)); page.on('console', m => {if (m.type() === 'error') console.error('CONSOLE', m.text().slice(0, 400));});
  await page.goto(`http://127.0.0.1:${server.address().port}/_preview/index.html`); await page.waitForFunction(() => window.ready, undefined, {timeout: 60000});
  for (const c of cats) {
    const n = cat.assets.filter(a => a.category === c && a.kind === 'model').length, cols = n > 120 ? 12 : n > 40 ? 10 : 8;
    const t0 = Date.now(); const out = await page.evaluate(([c, cols]) => window.renderSheet(c, cols), [c, cols]);
    await writeFile(join(lib, 'previews', c + '.jpg'), Buffer.from(out.jpeg.split(',')[1], 'base64'));
    const by = Object.fromEntries(out.metrics.map(m => [m.name, m]));
    for (const a of cat.assets) if (by[a.name]) {a.native_size = by[a.name].size; a.tris = by[a.name].tris; a.preview = `previews/${c}.jpg`;
      const h = typeof a.real_height_m === 'number' ? a.real_height_m : (a.native_scale_m ? a.native_size[1] : null);
      a.approx_size_m = h ? a.native_size.map(v => +(v * h / a.native_size[1]).toFixed(2)) : null;}
    console.log(c, out.metrics.length, ((Date.now() - t0) / 1000).toFixed(1) + 's');
    await writeFile(catPath, JSON.stringify(cat, null, 1));
  }
} finally {await browser.close(); server.close();}
