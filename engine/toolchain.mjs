// Where the JavaScript tools and Chrome are. Every Node script resolves them here:
// TOOL_ROOT, else this repository, else ~/sticky-tales-tools. CHROME_PATH overrides the macOS default.
import {createRequire} from 'node:module';
import {existsSync} from 'node:fs';
import {homedir} from 'node:os';
import {dirname, join, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';

export const repo = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const toolRoot = resolve(process.env.TOOL_ROOT
  || (existsSync(join(repo, 'node_modules')) ? repo : join(homedir(), 'sticky-tales-tools')));
export const toolRequire = createRequire(join(toolRoot, 'package.json'));
export const nodePaths = [join(toolRoot, 'node_modules')];
export const chromePath = process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
