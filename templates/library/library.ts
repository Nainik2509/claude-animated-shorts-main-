// Sticky Tales CC0 model library loader (three 0.187, esbuild bundle in headless Chrome).
//
// Library on disk: templates/library/ (CATALOGUE.json, models/<category>/<name>.glb, textures/, hdri/, previews/).
// A film serves it next to its page: symlink templates/library into the film folder as `library`
// (films/<film>/library -> ../../templates/library); the page at films/<film>/render/index.html then reaches it at
// ../library/ (the default root; change with setLibraryRoot).
//
// Determinism: nothing here depends on time or Math.random. `await preloadLibrary([...names])` BEFORE the film signals
// ready, then use the synchronous loadModel()/scatter(). Every async load is tracked; librarySettled() waits for all.
//
//   await preloadLibrary(['car.sedan', 'ph.street_lamp_01', 'nature.tree_oak', 'Asphalt010', 'kloofendal_43d_clear_puresky']);
//   const car = loadModel('car.sedan', {real: true, look: 'pbr'});             // real-world size from the catalogue
//   const lamp = loadModel('ph.street_lamp_01', {height: 6});                  // or {scale: 1} for native metres
//   scene.add(scatter('nature.tree_oak', scatterArea({count: 40, area: [-50, 50, -80, -20], seed: 7, minDist: 4, scale: [.8, 1.3]}), {height: 9}));
//   await libraryEnv(scene, renderer, 'kloofendal_43d_clear_puresky', {background: true, envIntensity: .8});
//   ground.material = libraryMaterial('Asphalt010', 20, 20);
//
// Looks (material normaliser, see Look below):
//   'pbr'       keeps the model's maps (normal, roughness, metalness, AO), gentle roughness floor, albedo graded for the
//               channel: soft chroma knee (no neon), luminance range kept off pure black/white, optional world-space
//               "wear" variation that breaks up flat-colour low-poly surfaces so they read as material, not plastic.
//   'stylised'  flatter: normal maps at half strength, uniform roughness, richer but still knee-limited colour.
// Ink: films using kit.ts InkPass get screen-space outlines automatically for anything on layer 0 (ink: 'pass', the
//   default). ink: false moves the model to layer NOINK (3: dense foliage, distant clutter). ink: 'shell' adds an
//   inverted-hull outline like character.ts outlined() for scenes rendered without InkPass (previews, thumbnails).
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js';

const NOINK = 3; // = kit.NO = ink.NOINK
let ROOT = '../library/';
/** Where the page reaches templates/library (default ../library/). */
export function setLibraryRoot(root: string) {ROOT = root.endsWith('/') ? root : root + '/';}

export type Entry = {
  name: string, kind: 'model' | 'texture' | 'hdri', category: string, tags: string[], file?: string,
  files?: Record<string, string>, source: string, licence: string, author: string,
  real_height_m?: number | 'native' | null, size_m?: [number, number, number], tris?: number, preview?: string, style?: string,
};
// ---------------------------------------------------------------- catalogue ----------------------------------------------------------------
const pending = new Set<Promise<unknown>>();
const track = <T>(p: Promise<T>) => {pending.add(p); p.finally(() => pending.delete(p)).catch(() => {}); return p;};
let cat: Promise<Record<string, Entry & {url: string}>> | null = null;
const catSync: Record<string, Entry & {url: string}> = {};
export function catalogue() {
  if (!cat) cat = track((async () => {
    const r = await fetch(ROOT + 'CATALOGUE.json');
    if (!r.ok) throw Error('library: no ' + ROOT + 'CATALOGUE.json (symlink templates/library into the film as `library`?)');
    const j = await r.json() as {assets: Entry[]};
    for (const e of j.assets) catSync[e.name] = {...e, url: ROOT};
    return catSync;
  })());
  return cat;
}
/** Catalogue entry (after preloadLibrary or `await catalogue()`). */
export function info(name: string) {const e = catSync[name]; if (!e) throw Error(`library: unknown asset "${name}" (await catalogue() first?)`); return e;}
/** Names matching a category and/or all given tags (after `await catalogue()`). */
export function findModels(q: {category?: string, tags?: string[], style?: string} = {}) {
  return Object.values(catSync).filter(e => e.kind === 'model' && (!q.category || e.category === q.category) && (!q.style || e.style === q.style) && (q.tags || []).every(t => e.tags.includes(t) || e.name.includes(t))).map(e => e.name);
}

// ---------------------------------------------------------------- models ----------------------------------------------------------------
const gltf = new GLTFLoader();
const sources = new Map<string, Promise<THREE.Group>>();
const ready = new Map<string, THREE.Group>();
function source(name: string) {
  let p = sources.get(name);
  if (!p) {
    p = track(catalogue().then(c => {
      const e = c[name];
      if (!e || e.kind !== 'model') throw Error(`library: no model named "${name}"`);
      return gltf.loadAsync(e.url + e.file);
    }).then(g => {const s = g.scene as unknown as THREE.Group; s.name = name; s.updateMatrixWorld(true); ready.set(name, s); return s;}));
    sources.set(name, p);
  }
  return p;
}

// ---------------------------------------------------------------- the look (material normaliser) ----------------------------------------------------------------
export type Look = {
  look?: 'pbr' | 'stylised',
  sat?: number,        // chroma multiplier before the knee (pbr .92, stylised 1.05)
  knee?: number,       // chroma above this is compressed (no neon); default .22
  bright?: number,     // albedo multiplier (default 1)
  lift?: number,       // albedo floor (default .035): no pure black surfaces
  ceil?: number,       // albedo ceiling (default .86): no paper-white surfaces that blow out under the sun
  tint?: THREE.ColorRepresentation, // multiply albedo
  hue?: THREE.ColorRepresentation, hueMix?: number, // repaint towards a palette colour (keeps the texture's light/dark)
  rough?: number,      // roughness override; otherwise source roughness, floored at roughMin
  roughMin?: number,   // gentle roughness floor (default .38)
  metal?: number,      // metalness override (default: source, capped at .75)
  normal?: number,     // normal-map strength (pbr 1, stylised .5)
  env?: number,        // envMapIntensity (pbr 1, stylised .8)
  wear?: number,       // 0..1 world-space variation (dirt/value breakup); default pbr .35 on flat-colour models, 0 on textured
  wearScale?: number,  // metres per noise cell (default 1.6)
  emissive?: number,   // emissive multiplier (default 1)
};
const styled = new Map<string, THREE.Material>();
const LKEYS = ['look', 'sat', 'knee', 'bright', 'lift', 'ceil', 'tint', 'hue', 'hueMix', 'rough', 'roughMin', 'metal', 'normal', 'env', 'wear', 'wearScale', 'emissive'] as const;
function grade(m: THREE.MeshStandardMaterial, o: Required<Pick<Look, 'sat' | 'knee' | 'bright' | 'lift' | 'ceil' | 'hueMix' | 'wear' | 'wearScale'>> & {hue?: THREE.ColorRepresentation}) {
  const key = [o.sat, o.knee, o.bright, o.lift, o.ceil, o.hueMix, o.wear, o.wearScale, String(o.hue ?? '')].join('|');
  m.customProgramCacheKey = () => 'liblook' + key;
  const hue = new THREE.Color(o.hue ?? '#ffffff');
  m.onBeforeCompile = s => {
    s.uniforms.uLibA = {value: new THREE.Vector4(o.sat, o.knee, o.bright, o.hueMix)};
    s.uniforms.uLibB = {value: new THREE.Vector4(o.lift, o.ceil, o.wear, 1 / o.wearScale)};
    s.uniforms.uLibHue = {value: hue};
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vLibW;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
      { vec4 lw = vec4(transformed, 1.0);
      #ifdef USE_INSTANCING
        lw = instanceMatrix * lw;
      #endif
        vLibW = (modelMatrix * lw).xyz; }`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      uniform vec4 uLibA; uniform vec4 uLibB; uniform vec3 uLibHue; varying vec3 vLibW;
      float libH(vec3 p){ return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
      float libN(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
        return mix(mix(mix(libH(i), libH(i+vec3(1,0,0)), f.x), mix(libH(i+vec3(0,1,0)), libH(i+vec3(1,1,0)), f.x), f.y),
                   mix(mix(libH(i+vec3(0,0,1)), libH(i+vec3(1,0,1)), f.x), mix(libH(i+vec3(0,1,1)), libH(i+vec3(1,1,1)), f.x), f.y), f.z); }`)
      .replace('#include <map_fragment>', `#include <map_fragment>
      { vec3 c = max(diffuseColor.rgb, vec3(0.0));
        float l = dot(c, vec3(.2126, .7152, .0722));
        c = mix(c, uLibHue * (0.3 + 1.4 * l), uLibA.w);
        l = dot(c, vec3(.2126, .7152, .0722));
        vec3 ch = (c - l) * uLibA.x; float k = length(ch);
        if (k > uLibA.y) ch *= (uLibA.y + (k - uLibA.y) / (1.0 + 2.5 * (k - uLibA.y))) / k;   // soft chroma knee: no neon
        l = clamp(l * uLibA.z, uLibB.x, uLibB.y);
        c = max(vec3(l) + ch, vec3(0.0));
        if (uLibB.z > 0.0) { vec3 q = vLibW * uLibB.w;
          float n = libN(q) * .6 + libN(q * 3.1) * .3 + libN(q * 9.7) * .1;              // large blotches + fine grain
          c *= mix(1.0, 0.8 + 0.34 * n, uLibB.z); }
        diffuseColor.rgb = c; }`);
  };
}
function normaliseMaterial(src: THREE.Material, o: Look, textured: boolean): THREE.Material {
  const key = src.uuid + '|' + textured + '|' + LKEYS.map(k => String((o as any)[k])).join('|');
  const hit = styled.get(key); if (hit) return hit;
  const s = src as THREE.MeshStandardMaterial & THREE.MeshPhysicalMaterial;
  const pbr = (o.look ?? 'pbr') === 'pbr';
  const normal = o.normal ?? (pbr ? 1 : .5);
  const m = new THREE.MeshStandardMaterial({
    name: s.name, map: s.map ?? null, color: s.color ? s.color.clone() : new THREE.Color('#fff'), vertexColors: s.vertexColors,
    normalMap: normal > 0 ? (s.normalMap ?? null) : null,
    roughnessMap: pbr && o.rough === undefined ? (s.roughnessMap ?? null) : null,
    metalnessMap: pbr && o.metal === undefined ? (s.metalnessMap ?? null) : null,
    aoMap: s.aoMap ?? null, aoMapIntensity: s.aoMapIntensity ?? 1,
    emissive: s.emissive ? s.emissive.clone() : new THREE.Color(0), emissiveMap: s.emissiveMap ?? null, emissiveIntensity: (s.emissiveIntensity ?? 1) * (o.emissive ?? 1),
    alphaMap: s.alphaMap ?? null, transparent: s.transparent, opacity: s.opacity, alphaTest: s.alphaTest, depthWrite: s.depthWrite, side: s.side,
    envMapIntensity: o.env ?? (pbr ? 1 : .8),
  });
  if (s.normalScale) m.normalScale.copy(s.normalScale).multiplyScalar(normal); else m.normalScale.setScalar(normal);
  const srcRough = s.roughness ?? .8, srcMetal = s.metalness ?? 0;
  m.roughness = o.rough ?? (pbr ? Math.max(o.roughMin ?? .38, srcRough) : .72);
  m.metalness = o.metal ?? (pbr ? Math.min(.75, srcMetal) : Math.min(.3, srcMetal));
  // A metal with no map reflects only the environment: lift its roughness so it never reads as chrome.
  if (m.metalness > .5 && !m.roughnessMap) m.roughness = Math.max(m.roughness, .45);
  if (o.tint !== undefined) m.color.multiply(new THREE.Color(o.tint));
  grade(m, {sat: o.sat ?? (pbr ? .92 : 1.05), knee: o.knee ?? .22, bright: o.bright ?? 1, lift: o.lift ?? .035, ceil: o.ceil ?? .86,
    hue: o.hue, hueMix: o.hueMix ?? 0, wear: o.wear ?? (pbr && !textured ? .35 : 0), wearScale: o.wearScale ?? 1.6});
  styled.set(key, m);
  return m;
}
/** Convert every material under obj to the library look, in place (also usable on procedural props). */
export function normalise<T extends THREE.Object3D>(obj: T, o: Look = {}): T {
  obj.traverse(x => {
    const mesh = x as THREE.Mesh;
    if (!mesh.isMesh || (mesh.material as any)?.isShaderMaterial) return;
    const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    // "textured" = has a real albedo texture (Poly Haven, Quaternius). Kenney colormaps are palette swatches: treat as flat.
    const tex = (m: any) => !!m.map && (m.map.image?.width ?? 0) > 64 && !/colormap/i.test(m.map.name || m.name || '');
    const out = mats.map(m => normaliseMaterial(m, o, tex(m)));
    mesh.material = Array.isArray(mesh.material) ? out : out[0];
  });
  return obj;
}

// ---------------------------------------------------------------- ink ----------------------------------------------------------------
const shellMats = new Map<string, THREE.ShaderMaterial>();
function shellMat(px: number, color: string) {
  const key = px + color; let m = shellMats.get(key);
  if (!m) {
    m = new THREE.ShaderMaterial({side: THREE.BackSide, uniforms: {w: {value: px}, uC: {value: new THREE.Color(color)}},
      // Screen-constant width (px at 1080x1920): offset along the view-space normal, scaled with depth.
      vertexShader: 'uniform float w;void main(){vec4 m=modelViewMatrix*vec4(position,1.);vec3 n=normalize(normalMatrix*normal);n.z=0.;n=normalize(n+1e-5);vec4 c=projectionMatrix*m;float k=w/1920.*2.*c.w/projectionMatrix[1][1];m.xyz+=n*k;gl_Position=projectionMatrix*m;}',
      fragmentShader: 'uniform vec3 uC;void main(){gl_FragColor=vec4(uC,1.);}'});
    shellMats.set(key, m);
  }
  return m;
}
/** Inverted-hull outline on every mesh (for renders without kit InkPass). Width in px at 1920 output height. */
export function inkShell<T extends THREE.Object3D>(obj: T, px = 2.2, color = '#1a1220'): T {
  const meshes: THREE.Mesh[] = []; obj.traverse(x => {if ((x as THREE.Mesh).isMesh && !(x as any).userData.libShell) meshes.push(x as THREE.Mesh);});
  for (const m of meshes) {const s = new THREE.Mesh(m.geometry, shellMat(px, color)); s.userData.libShell = true; s.castShadow = false; s.receiveShadow = false; m.add(s);}
  return obj;
}
export function noInk<T extends THREE.Object3D>(obj: T): T {obj.traverse(x => x.layers.set(NOINK)); return obj;}

// ---------------------------------------------------------------- fit & load ----------------------------------------------------------------
export type ModelOpts = Look & {
  height?: number,      // scale so the bounding box is this tall (m)
  width?: number,       // ... or this wide (larger of x/z)
  length?: number,      // ... or this long (larger of x/z), alias of width
  scale?: number,       // ... or a plain uniform scale (Poly Haven models are already in metres: scale 1)
  real?: boolean,       // use the catalogue's real_height_m (falls back to native size)
  center?: boolean,     // centre on x/z (default true); always stands on y = 0
  castShadow?: boolean, receiveShadow?: boolean,  // default true / true
  ink?: 'pass' | 'shell' | false,                  // default 'pass'
  inkPx?: number,
  at?: [number, number, number], ry?: number, parent?: THREE.Object3D,
  rot?: [number, number, number], // re-orient the source before fitting (radians XYZ), e.g. [0, 0, Math.PI / 2] lays a vertical pipe along x
  parts?: string[],     // multi-piece kits (catalogue `parts`, e.g. Poly Haven "modular_*"): keep only root nodes whose name contains one of these
};
const fitCache = new Map<string, {k: number, off: THREE.Vector3, size: THREE.Vector3}>();
function measure(name: string, s: THREE.Group, rot?: [number, number, number]) {
  if (rot) name += '@' + rot.join(',');
  let r = fitCache.get(name);
  if (!r) {const b = new THREE.Box3(); s.updateMatrixWorld(true); const R = rot ? new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...rot)) : null;
    s.traverse(x => {const me = x as THREE.Mesh; if (!me.isMesh) return; me.geometry.computeBoundingBox(); const bb = me.geometry.boundingBox!.clone().applyMatrix4(me.matrixWorld); if (R) bb.applyMatrix4(R); b.union(bb);});
    r = {k: 1, off: b.getCenter(new THREE.Vector3()).setY(b.min.y), size: b.getSize(new THREE.Vector3())}; fitCache.set(name, r);}
  return r;
}
/** Native bounding-box size of a preloaded model (before any scaling). */
export function nativeSize(name: string) {const s = ready.get(name); if (!s) throw Error(`library: "${name}" not preloaded`); return measure(name, s).size.clone();}
function scaleFor(name: string, size: THREE.Vector3, o: ModelOpts) {
  if (o.scale !== undefined) return o.scale;
  if (o.height) return o.height / size.y;
  const w = o.width ?? o.length; if (w) return w / Math.max(size.x, size.z);
  if (o.real) {const h = catSync[name]?.real_height_m; if (typeof h === 'number') return h / size.y;}
  return 1;
}
/** Synchronous: a fitted, look-normalised clone of a preloaded model (geometry shared with the cache). */
const partCache = new Map<string, THREE.Group>();
function partsOf(name: string, s: THREE.Group, parts: string[]) {
  const key = name + '#' + parts.join('|'); let g = partCache.get(key);
  if (!g) {
    g = new THREE.Group(); g.name = key;
    for (const c of s.children) if (parts.some(p => c.name === p) || (!s.children.some(x => parts.includes(x.name)) && parts.some(p => c.name.includes(p)))) g.add(c.clone(true));
    if (!g.children.length) throw Error(`library: "${name}" has no part matching ${parts.join(', ')} (see catalogue parts)`);
    g.updateMatrixWorld(true); partCache.set(key, g);
  }
  return g;
}
export function loadModel(name: string, o: ModelOpts = {}): THREE.Group {
  const s0 = ready.get(name);
  if (!s0) throw Error(`library: model "${name}" not preloaded (await preloadLibrary([...]) first)`);
  const s = o.parts ? partsOf(name, s0, o.parts) : s0;
  const m = measure(o.parts ? s.name : name, s, o.rot), k = scaleFor(name, m.size, o);
  const inner = s.clone(true); inner.scale.multiplyScalar(k); if (o.rot) inner.rotation.set(...o.rot);
  inner.position.set(o.center === false ? 0 : -m.off.x * k, -m.off.y * k, o.center === false ? 0 : -m.off.z * k);
  const g = new THREE.Group(); g.name = name; g.add(inner);
  normalise(g, o);
  const cs = o.castShadow ?? true, rs = o.receiveShadow ?? true;
  g.traverse(x => {if ((x as THREE.Mesh).isMesh) {x.castShadow = cs; x.receiveShadow = rs;}});
  if (o.ink === 'shell') inkShell(g, o.inkPx ?? 2.2); else if (o.ink === false) noInk(g);
  if (o.at) g.position.set(...o.at);
  if (o.ry) g.rotation.y = o.ry;
  o.parent?.add(g);
  g.userData.library = {name, scale: k, size: m.size.clone().multiplyScalar(k)};
  return g;
}
/** Async convenience (loads on demand). Prefer preloadLibrary + loadModel for deterministic films. */
export async function loadModelAsync(name: string, o: ModelOpts = {}) {await source(name); return loadModel(name, o);}

// ---------------------------------------------------------------- instancing / scattering ----------------------------------------------------------------
export type Xform = {p: [number, number, number], ry?: number, s?: number, tint?: THREE.ColorRepresentation};
/** One InstancedMesh per sub-mesh of the model: hundreds of trees/rocks/buildings for a few draw calls. */
export function scatter(name: string, xf: Xform[], o: ModelOpts = {}): THREE.Group {
  const proto = loadModel(name, {...o, at: undefined, ry: undefined, parent: undefined, ink: o.ink === 'shell' ? 'pass' : o.ink});
  proto.updateMatrixWorld(true);
  const out = new THREE.Group(); out.name = 'scatter:' + name;
  const T = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0), P = new THREE.Vector3(), M = new THREE.Matrix4();
  proto.traverse(x => {
    const mesh = x as THREE.Mesh; if (!mesh.isMesh || mesh.userData.libShell) return;
    const im = new THREE.InstancedMesh(mesh.geometry, mesh.material, xf.length);
    xf.forEach((t, i) => {
      T.compose(P.set(...t.p), Q.setFromAxisAngle(Y, t.ry ?? 0), S.setScalar(t.s ?? 1));
      im.setMatrixAt(i, M.multiplyMatrices(T, mesh.matrixWorld));
      if (t.tint !== undefined) im.setColorAt(i, new THREE.Color(t.tint));
    });
    im.castShadow = o.castShadow ?? true; im.receiveShadow = o.receiveShadow ?? true; im.layers.mask = mesh.layers.mask;
    im.computeBoundingSphere(); out.add(im);
  });
  return out;
}
/** Deterministic PRNG (mulberry32). */
export function rng(seed: number) {let a = seed >>> 0; return () => {a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296;};}
/** Deterministic Poisson-ish scatter in a rectangle [x0,x1,z0,z1] (or around a polyline `along` with `spread`). */
export function scatterArea(o: {count: number, area?: [number, number, number, number], along?: [number, number][], spread?: number, seed?: number, minDist?: number,
  scale?: [number, number], y?: (x: number, z: number) => number, avoid?: (x: number, z: number) => boolean, tints?: THREE.ColorRepresentation[]}): Xform[] {
  const r = rng(o.seed ?? 1), out: Xform[] = [], md2 = (o.minDist ?? 0) ** 2;
  for (let tries = 0; out.length < o.count && tries < o.count * 60; tries++) {
    let x: number, z: number;
    if (o.along && o.along.length > 1) {const i = Math.floor(r() * (o.along.length - 1)), u = r(), a = o.along[i], b = o.along[i + 1]; x = a[0] + (b[0] - a[0]) * u + (r() * 2 - 1) * (o.spread ?? 2); z = a[1] + (b[1] - a[1]) * u + (r() * 2 - 1) * (o.spread ?? 2);}
    else {const A = o.area ?? [-10, 10, -10, 10]; x = A[0] + (A[1] - A[0]) * r(); z = A[2] + (A[3] - A[2]) * r();}
    if (o.avoid?.(x, z)) continue;
    if (md2 && out.some(t => (t.p[0] - x) ** 2 + (t.p[2] - z) ** 2 < md2)) continue;
    const sc = o.scale ? o.scale[0] + (o.scale[1] - o.scale[0]) * r() : 1;
    out.push({p: [x, o.y ? o.y(x, z) : 0, z], ry: r() * Math.PI * 2, s: sc, tint: o.tints ? o.tints[Math.floor(r() * o.tints.length)] : undefined});
  }
  return out;
}
/** Evenly spaced placements along a line (street of buildings, row of lamps). jitter in m. */
export function row(from: [number, number, number], to: [number, number, number], n: number, o: {ry?: number, jitter?: number, seed?: number} = {}): Xform[] {
  const r = rng(o.seed ?? 3);
  return Array.from({length: n}, (_, i) => {const u = n === 1 ? .5 : i / (n - 1), j = (o.jitter ?? 0) * (r() * 2 - 1);
    return {p: [from[0] + (to[0] - from[0]) * u + j, from[1] + (to[1] - from[1]) * u, from[2] + (to[2] - from[2]) * u + j * .3] as [number, number, number], ry: o.ry ?? 0};});
}

// ---------------------------------------------------------------- textures & skies ----------------------------------------------------------------
const texLoader = new THREE.TextureLoader();
const texP = new Map<string, Promise<THREE.Texture>>(), texR = new Map<string, THREE.Texture>();
function tex(url: string, srgb: boolean) {
  let p = texP.get(url);
  if (!p) {p = track(texLoader.loadAsync(url).then(t => {t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 16; texR.set(url, t); return t;})); texP.set(url, p);}
  return p;
}
const SLOT: Record<string, string[]> = {diff: ['diff', 'Diffuse'], nor: ['nor', 'nor_gl'], rough: ['rough', 'Rough'], ao: ['ao']};
const slotUrl = (e: Entry & {url: string}, s: string) => {for (const k of SLOT[s]) if (e.files?.[k]) return e.url + e.files[k]; return undefined;};
/** Tiling PBR material from a texture set (ambientCG in the library, or "v5.<name>" Poly Haven sets). Requires preload. */
export function libraryMaterial(name: string, repeatX = 1, repeatY = repeatX, o: Look & {rot?: number} = {}): THREE.MeshStandardMaterial {
  const e = info(name); if (e.kind !== 'texture') throw Error(`library: "${name}" is not a texture set`);
  const rep = (s: string) => {const u = slotUrl(e, s); if (!u) return null; const t0 = texR.get(u); if (!t0) throw Error(`library: texture "${name}" not preloaded`);
    const t = t0.clone(); t.repeat.set(repeatX, repeatY); t.rotation = o.rot ?? 0; t.needsUpdate = true; return t;};
  const m = new THREE.MeshStandardMaterial({map: rep('diff'), normalMap: (o.normal ?? 1) > 0 ? rep('nor') : null, roughnessMap: o.rough === undefined ? rep('rough') : null,
    aoMap: rep('ao'), roughness: o.rough ?? 1, metalness: o.metal ?? 0, envMapIntensity: o.env ?? 1, color: new THREE.Color(o.tint ?? '#ffffff')});
  m.normalScale.setScalar(o.normal ?? 1);
  grade(m, {sat: o.sat ?? .95, knee: o.knee ?? .22, bright: o.bright ?? 1, lift: o.lift ?? .03, ceil: o.ceil ?? .86, hue: o.hue, hueMix: o.hueMix ?? 0, wear: o.wear ?? 0, wearScale: o.wearScale ?? 4});
  return m;
}
const hdrLoader = new HDRLoader();
const hdrP = new Map<string, Promise<THREE.DataTexture>>(), hdrR = new Map<string, THREE.DataTexture>();
function hdri(name: string) {
  let p = hdrP.get(name);
  if (!p) {p = track(catalogue().then(c => {const e = c[name]; if (!e || e.kind !== 'hdri') throw Error(`library: no hdri "${name}"`); return hdrLoader.loadAsync(e.url + e.file);})
    .then(t => {t.mapping = THREE.EquirectangularReflectionMapping; hdrR.set(name, t); return t;})); hdrP.set(name, p);}
  return p;
}
export type Sky = {env: THREE.Texture, background: THREE.Texture, apply(): void};
/** HDRI as image-based light (PMREM) and optionally the visible background. Re-call sky.apply() if kit.look() overwrote it. */
export async function libraryEnv(scene: THREE.Scene, renderer: THREE.WebGLRenderer, name: string,
  o: {background?: boolean, envIntensity?: number, bgIntensity?: number, blur?: number, rotation?: number} = {}): Promise<Sky> {
  const t = await hdri(name); const pm = new THREE.PMREMGenerator(renderer); const env = pm.fromEquirectangular(t).texture; pm.dispose();
  const rot = new THREE.Euler(0, o.rotation ?? 0, 0);
  const apply = () => {
    scene.environment = env; scene.environmentIntensity = o.envIntensity ?? 1; scene.environmentRotation.copy(rot);
    if (o.background !== false) {scene.background = t; scene.backgroundIntensity = o.bgIntensity ?? 1; scene.backgroundBlurriness = o.blur ?? 0; scene.backgroundRotation.copy(rot);}
  };
  apply(); return {env, background: t, apply};
}

// ---------------------------------------------------------------- preload ----------------------------------------------------------------
/** Load models, texture sets and HDRIs by catalogue name (library names or "v5.<name>"); resolves when all are ready. */
export async function preloadLibrary(names: string[]) {
  const c = await catalogue();
  await Promise.all(names.map(async n => {
    const e = c[n]; if (!e) throw Error(`library: unknown asset "${n}"`);
    if (e.kind === 'model') await source(n);
    else if (e.kind === 'texture') await Promise.all(Object.keys(SLOT).map(s => {const u = slotUrl(e, s); return u ? tex(u, s === 'diff') : null;}));
    else await hdri(n);
  }));
  await librarySettled();
}
/** Wait for every load the library has started. */
export async function librarySettled() {while (pending.size) await Promise.all([...pending]);}
/** Upload all textures under scene to the GPU and compile shaders now, so frame 1 matches later frames. */
export function warmLibrary(renderer: THREE.WebGLRenderer, scene: THREE.Scene, camera: THREE.Camera) {
  scene.traverse(o => {const m = (o as THREE.Mesh).material; for (const x of (Array.isArray(m) ? m : m ? [m] : [])) for (const v of Object.values(x)) if ((v as THREE.Texture)?.isTexture) renderer.initTexture(v as THREE.Texture);});
  renderer.compile(scene, camera);
}
