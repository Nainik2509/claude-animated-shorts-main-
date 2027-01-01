// Cover composer: puts a two-line title and a brand tag on a background still.
// Text stays inside the centred 3:4 crop of a 9:16 frame, so feed crops do not cut it.
// Headless Chrome does the text shaping, so Devanagari renders correctly.
//
//   node engine/cover.mjs --bg still.png --l1 "TEXT" --l2 "TEXT" --out cover.png
//
// Options: --font montserrat|devanagari, --w 1080, --h 1920, --tag "DOODLE STORY TALES",
//          --y 0.64 (title top, 0-1), --accent #ffd23f. A wide frame (w > h) left-aligns the title.
import {createRequire} from 'node:module';
import {existsSync, readFileSync} from 'node:fs';
import {homedir} from 'node:os';
import {dirname, join, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';

const args = process.argv.slice(2);
const option = (name, fallback) => {
  const i = args.indexOf(name);
  return i < 0 ? fallback : args[i + 1];
};
if (!option('--bg') || !option('--out')) {
  console.error('usage: node engine/cover.mjs --bg still.png --l1 "TEXT" --l2 "TEXT" --out cover.png');
  process.exit(1);
}

const width = Number(option('--w', 1080));
const height = Number(option('--h', 1920));
const background = resolve(option('--bg'));
const out = resolve(option('--out'));
const line1 = option('--l1', '');
const line2 = option('--l2', '');
const tag = option('--tag', 'DOODLE STORY TALES');
const accent = option('--accent', '#ffd23f');
const titleTop = Number(option('--y', 0.64));
const devanagari = option('--font', 'montserrat') === 'devanagari';
const landscape = width > height;

const repo = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const toolRoot = resolve(process.env.TOOL_ROOT
  || (existsSync(join(repo, 'node_modules')) ? repo : join(homedir(), 'sticky-tales-tools')));
const require = createRequire(join(toolRoot, 'package.json'));
const chromePath = process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const dataUrl = (path, type) => `data:${type};base64,${readFileSync(path).toString('base64')}`;

// Largest size at which a line still fits its box.
const boxWidth = width * (landscape ? 0.6 : 0.84);
const maxSize = (landscape ? height : width) * 0.16;
const charWidth = devanagari ? 0.62 : 0.7;
const fitSize = text => Math.round(Math.min(maxSize, boxWidth / (Math.max(1, [...text].length) * charWidth)));
const size1 = fitSize(line1);
const size2 = fitSize(line2);

const family = devanagari
  ? "'Kohinoor Devanagari','Devanagari Sangam MN','Mukta',sans-serif"
  : "'Montserrat',sans-serif";

const html = `<!doctype html><meta charset="utf-8"><style>
@font-face{font-family:Montserrat;src:url(${dataUrl(join(repo, 'engine/fonts/Montserrat.ttf'), 'font/ttf')});font-weight:100 900}
html,body{margin:0;width:${width}px;height:${height}px;overflow:hidden;background:#000}
.bg{position:absolute;inset:0;background:url(${dataUrl(background, background.endsWith('.jpg') ? 'image/jpeg' : 'image/png')}) center/cover}
.shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) ${landscape ? 30 : 38}%,rgba(10,6,30,.62) ${landscape ? 100 : 84}%)}
.t{position:absolute;left:${landscape ? '6%' : '50%'};${landscape ? '' : 'transform:translateX(-50%);'}top:${titleTop * 100}%;width:${landscape ? '60%' : '84%'};text-align:${landscape ? 'left' : 'center'};font-family:${family};font-weight:900;line-height:1.08;text-transform:uppercase;letter-spacing:${devanagari ? 0 : '.01em'};
 -webkit-text-stroke:${Math.round(Math.min(size1, size2) * 0.14)}px #17101f;paint-order:stroke fill;text-shadow:0 ${Math.round(size1 * 0.07)}px 0 #17101f,0 ${Math.round(size1 * 0.12)}px ${Math.round(size1 * 0.3)}px rgba(0,0,0,.55)}
.l1{font-size:${size1}px;color:#fff;white-space:nowrap}.l2{font-size:${size2}px;color:${accent};white-space:nowrap}
.tag{position:absolute;left:50%;transform:translateX(-50%);bottom:${landscape ? '5%' : '11%'};font-family:Montserrat;font-weight:800;white-space:nowrap;font-size:${Math.round((landscape ? height : width) * 0.034)}px;letter-spacing:.14em;color:#17101f;background:${accent};padding:.35em .9em;border-radius:999px;border:${Math.round(width * 0.004)}px solid #17101f}
</style><body><div class="bg"></div><div class="shade"></div><div class="t"><div class="l1">${line1}</div><div class="l2">${line2}</div></div><div class="tag">${tag}</div>`;

const browser = await require('playwright').chromium.launch({executablePath: chromePath, headless: true});
try {
  const page = await browser.newPage({viewport: {width, height}});
  await page.setContent(html);
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(400);
  await page.screenshot({path: out, type: 'png'});
  console.log('wrote', out);
} finally {
  await browser.close();
}
