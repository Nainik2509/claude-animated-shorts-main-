// Renders one film folder: bundles its film.ts, draws every frame in headless Chrome, encodes with FFmpeg.
//
//   node engine/render.mjs films/<name> --stills --width 540 --frames 0,60,120
//   node engine/render.mjs films/<name>                    # 1440x2560 -> <film>/Film.mp4
//
// Options: --stills, --frames a,b,c, --width px, --shots 1,2, --output path, --entry file.ts,
//          --proof name, --nocaps, --nopre, --cam spec, --hostat spec, --cover id
import {createRequire} from 'node:module';
import {createServer} from 'node:http';
import {createHash} from 'node:crypto';
import {spawn, spawnSync} from 'node:child_process';
import {once} from 'node:events';
import {existsSync} from 'node:fs';
import {mkdir, readdir, readFile, stat, writeFile} from 'node:fs/promises';
import {homedir} from 'node:os';
import {dirname, join, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {validRenderSegment} from './render-cache.mjs';

const FPS = 30;
const LOAD_TIMEOUT_MS = 120000;
const DEFAULT_STILLS = '70,160,310,410,455,520,575,615,660,730,830,910,975,1020,1100,1170,1290,1420,1500,1550,1610,1685,1736,1755,1788';
const MIME = {
  html: 'text/html', js: 'text/javascript', json: 'application/json', jpg: 'image/jpeg', jpeg: 'image/jpeg',
  png: 'image/png', glb: 'model/gltf-binary', gltf: 'model/gltf+json', bin: 'application/octet-stream',
  hdr: 'image/vnd.radiance', ttf: 'font/ttf', wav: 'audio/wav',
};

const [filmDir, ...args] = process.argv.slice(2);
if (!filmDir || filmDir.startsWith('--')) {
  console.error('usage: node engine/render.mjs films/<name> [options]');
  process.exit(1);
}
const flag = name => args.includes(name);
const option = (name, fallback) => {
  const i = args.indexOf(name);
  return i < 0 ? fallback : args[i + 1];
};

const startedAt = Date.now();
const repo = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const root = resolve(filmDir);
const width = Number(option('--width', flag('--stills') ? '540' : '1440'));
const proof = option('--proof', '');
const renderDir = join(root, 'render');
// Every film's assets/Montserrat.ttf links to engine/fonts/. Fail early instead of timing out in the page.
if (!existsSync(join(root, 'assets', 'Montserrat.ttf'))) {
  throw Error('Missing caption font: save the Montserrat variable TTF as engine/fonts/Montserrat.ttf');
}
for (const dir of ['render', 'qa', 'proofs']) await mkdir(join(root, dir), {recursive: true});

// JS dependencies: TOOL_ROOT, else this repo, else the shared tools folder.
const toolRoot = resolve(process.env.TOOL_ROOT
  || (existsSync(join(repo, 'node_modules')) ? repo : join(homedir(), 'sticky-tales-tools')));
const require = createRequire(join(toolRoot, 'package.json'));
const chromePath = process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';

const bundle = await require('esbuild').build({
  entryPoints: [join(root, option('--entry', 'film.ts'))],
  bundle: true, write: false, format: 'iife', minify: true,
  nodePaths: [join(toolRoot, 'node_modules')],
});
const code = bundle.outputFiles[0].text;

// Assets are part of the picture, so they key the segment cache too.
const assetHash = createHash('sha256');
async function hashTree(dir) {
  for (const name of (await readdir(dir)).sort()) {
    const path = join(dir, name);
    const info = await stat(path);
    if (info.isDirectory()) await hashTree(path);
    else if (info.isFile()) assetHash.update(path.slice(root.length)).update(await readFile(path));
  }
}
if (existsSync(join(root, 'assets'))) await hashTree(join(root, 'assets'));
const cacheKey = createHash('sha256')
  .update(JSON.stringify({code, assets: assetHash.digest('hex'), width, proof, fps: FPS, crf: 16, cacheVersion: 3}))
  .digest('hex').slice(0, 12);

await writeFile(join(renderDir, 'film.js'), code);
await writeFile(join(renderDir, 'index.html'),
  '<!doctype html><meta charset="utf-8"><title>Render</title>'
  + '<style>html,body{margin:0;background:#151b38}canvas{display:block;width:100vw;height:100vh;object-fit:contain}</style>'
  + '<body><script src="film.js"></script></body>');

// Static server limited to the film folder, bound to localhost.
const server = createServer(async (req, res) => {
  try {
    if (req.url === '/favicon.ico') return res.writeHead(204).end();
    const path = resolve(root, '.' + decodeURIComponent(req.url.split('?')[0]));
    if (!path.startsWith(root + '/')) return res.writeHead(403).end();
    res.setHeader('Content-Type', MIME[path.split('.').at(-1)] || 'application/octet-stream');
    res.end(await readFile(path));
  } catch {
    res.writeHead(404).end();
  }
});
await new Promise(done => server.listen(0, '127.0.0.1', done));

// Page switches read by film.ts.
const query = new URLSearchParams({w: String(width), proof});
if (flag('--nocaps')) query.set('nocaps', '1');
if (flag('--nopre')) query.set('pre', '0');
for (const name of ['cam', 'hostat', 'cover']) {
  const value = option(`--${name}`, '');
  if (value) query.set(name, value);
}

const browser = await require('playwright').chromium.launch({
  executablePath: chromePath,
  headless: true,
  args: ['--allow-file-access-from-files', '--disable-background-timer-throttling',
    '--disable-renderer-backgrounding', '--js-flags=--max-old-space-size=4096'],
});

try {
  const page = await browser.newPage({viewport: {width: 540, height: 960}});
  const errors = [];
  page.on('pageerror', e => { errors.push(e.message); console.error(e.message); });
  page.on('console', m => {
    if (m.type() !== 'error') return;
    errors.push(m.text());
    console.error(m.text().slice(0, 1800));
  });
  const failOnPageErrors = () => {
    if (errors.length) throw Error(errors.join('\n').slice(0, 6000));
  };

  await page.goto(`http://127.0.0.1:${server.address().port}/render/index.html?${query}`);
  const loadStarted = Date.now();
  while (!(await page.evaluate(() => window.ready))) {
    failOnPageErrors();
    if (Date.now() - loadStarted > LOAD_TIMEOUT_MS) throw Error('film did not become ready');
    await new Promise(done => setTimeout(done, 300));
  }

  const info = await page.evaluate(() => window.filmInfo);
  const diagnostics = [];
  await writeFile(join(root, 'qa', 'shots.json'), JSON.stringify({
    shots: info.cutFrames.map((a, i) => ({id: i + 1, a, b: info.cutFrames[i + 1] ?? info.totalFrames})),
    xfade: info.dissolveAt.map(f => [f, f + 10]),
    planned: [],
    plannedReasons: {},
  }, null, 2));

  const renderFrame = async (frame, format = 'jpeg') => {
    const result = await page.evaluate(({frame, format}) => ({
      data: window.renderFrame(frame, format),
      diagnostics: window.contactDiagnostics,
    }), {frame, format});
    diagnostics.push({frame, ...result.diagnostics});
    failOnPageErrors();
    return Buffer.from(result.data.split(',')[1], 'base64');
  };

  if (flag('--stills')) {
    for (const frame of option('--frames', DEFAULT_STILLS).split(',').map(Number)) {
      const name = `${proof || 'full'}-frame-${String(frame).padStart(4, '0')}.png`;
      await writeFile(join(root, 'qa', name), await renderFrame(frame, 'png'));
      console.log('Still', frame);
    }
  } else {
    await renderVideo(info, diagnostics, renderFrame, errors);
  }
  await writeFile(join(root, 'proofs', `${option('--diagnostics-name', proof || 'full')}-contacts.json`),
    JSON.stringify(diagnostics, null, 2));
} finally {
  await browser.close();
  server.close();
}

// Encodes one segment per shot (resumable), then joins them and adds the mix.
async function renderVideo(info, diagnostics, renderFrame, errors) {
  const segmentDir = join(renderDir, cacheKey);
  await mkdir(segmentDir, {recursive: true});
  const selected = option('--shots', '').split(',').filter(Boolean).map(Number);
  const shots = selected.length ? info.shots.filter(s => selected.includes(s.id)) : info.shots;
  const segments = [];
  let rendered = 0;
  const encodeStarted = Date.now();

  for (const shot of shots) {
    const path = join(segmentDir, `shot-${String(shot.id).padStart(2, '0')}.mp4`);
    const sidecar = path + '.contacts.json';
    segments.push(path);

    const cached = await readCachedShot(path, sidecar, shot, info.height);
    if (cached) {
      diagnostics.push(...cached);
      console.log('Resume: shot', shot.id, 'already complete');
      continue;
    }

    const first = diagnostics.length;
    const ffmpeg = spawn('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-vcodec', 'mjpeg',
      '-framerate', String(FPS), '-i', 'pipe:0', '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16',
      '-pix_fmt', 'yuv420p', path], {stdio: ['pipe', 'ignore', 'pipe']});
    let stderr = '';
    ffmpeg.stderr.on('data', d => { stderr += d; });
    const closed = once(ffmpeg, 'close');
    for (let f = shot.a; f < shot.b; f++) {
      if (!ffmpeg.stdin.write(await renderFrame(f))) await once(ffmpeg.stdin, 'drain');
      rendered++;
      if (f % 30 === 0) {
        const speed = (rendered / ((Date.now() - encodeStarted) / 1000)).toFixed(1);
        console.log(`Shot ${shot.id}/${info.shots.length} frame ${f}/${info.totalFrames} ${speed}fps`);
      }
    }
    ffmpeg.stdin.end();
    const [status] = await closed;
    if (status !== 0) throw Error(stderr);
    await writeFile(sidecar, JSON.stringify(diagnostics.slice(first)));
    console.log('Completed shot', shot.id);
  }

  const list = join(segmentDir, 'concat.txt');
  await writeFile(list, segments.map(p => `file '${p.replaceAll("'", "'\\''")}'`).join('\n'));
  const output = resolve(option('--output', join(root, width >= 1080 ? 'Film.mp4' : 'preview.mp4')));
  const ffargs = ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list];
  // Partial or proof renders stay silent: the mix only lines up with the whole film.
  if (!selected.length && !proof) {
    ffargs.push('-i', join(root, 'audio', 'mix.wav'), '-map', '0:v:0', '-map', '1:a:0', '-c:a', 'aac', '-b:a', '192k');
  }
  ffargs.push('-c:v', 'copy', '-movflags', '+faststart', output);
  const mux = spawnSync('ffmpeg', ffargs, {encoding: 'utf8'});
  if (mux.status !== 0) throw Error(mux.stderr);
  console.log('EXPORTED', output);

  await writeFile(join(root, 'qa', `render-${width}.json`), JSON.stringify({
    width, height: info.height, frames: info.totalFrames, fps: FPS, duration: info.totalFrames / FPS,
    hash: cacheKey, browserErrors: errors, output,
    renderStartedUTC: new Date(startedAt).toISOString(),
    renderCompletedUTC: new Date().toISOString(),
    elapsedSeconds: (Date.now() - startedAt) / 1000,
  }, null, 2));
}

// A segment is reusable only if both the picture and its per-frame evidence are complete.
async function readCachedShot(path, sidecar, shot, height) {
  const length = shot.b - shot.a;
  if (!validRenderSegment(path, {frames: length, width, height, fps: FPS})) return null;
  try {
    const saved = JSON.parse(await readFile(sidecar, 'utf8'));
    return saved.length === length && saved.every((d, i) => d.frame === shot.a + i) ? saved : null;
  } catch {
    return null;
  }
}
