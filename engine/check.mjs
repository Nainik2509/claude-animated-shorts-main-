// Bundles every film, so a broken or missing import fails here without Chrome or media files.
//   npm run check
import {existsSync, readdirSync} from 'node:fs';
import {join} from 'node:path';
import {nodePaths, repo, toolRequire} from './toolchain.mjs';

const {build} = toolRequire('esbuild');
const entries = readdirSync(join(repo, 'films')).map(name => `films/${name}/film.ts`)
  .concat('templates/starter/film.ts', 'templates/library/tools/preview.ts')
  .filter(path => existsSync(join(repo, path)));

let failed = 0;
for (const entry of entries) {
  try {
    await build({absWorkingDir: repo, entryPoints: [entry], bundle: true, write: false, format: 'iife', logLevel: 'silent', nodePaths});
  } catch (error) {
    failed++;
    console.error(`FAIL ${entry}: ${error.errors?.[0]?.text ?? error.message}`);
  }
}
console.log(`${entries.length - failed}/${entries.length} bundles built`);
process.exitCode = failed ? 1 : 0;
