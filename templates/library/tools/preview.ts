// Contact-sheet renderer for the library (driven by tools/previews.mjs). Renders every model of a category with the
// library loader ('pbr' look, shell ink) under an HDRI + soft sun, and measures its native size and triangle count.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {setLibraryRoot, catalogue, loadModelAsync, libraryEnv, preloadLibrary, nativeSize, librarySettled} from '../library';
setLibraryRoot('/');
const T = 230, LBL = 34;
const r = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true});
r.setPixelRatio(1); r.setSize(T * 2, T * 2); r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.0;
r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.background = new THREE.Color('#dfe3e8');
const cam = new THREE.PerspectiveCamera(30, 1, .01, 5000);
const sun = new THREE.DirectionalLight('#fff4e0', 2.2); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 4; sun.shadow.bias = -.0005; sun.shadow.normalBias = .02; scene.add(sun, sun.target);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShadowMaterial({opacity: .28})); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
let envReady = false;
(window as any).renderSheet = async (category: string, cols: number) => {
  const c = await catalogue();
  if (!envReady) {if (c['kloofendal_43d_clear_puresky']) {await preloadLibrary(['kloofendal_43d_clear_puresky']); await libraryEnv(scene, r, 'kloofendal_43d_clear_puresky', {background: false, envIntensity: .9});} else {const pm = new THREE.PMREMGenerator(r); scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture;} envReady = true;}
  const names = Object.values(c).filter(e => e.kind === 'model' && e.category === category && !e.name.startsWith('v5.')).map(e => e.name).sort();
  const rows = Math.ceil(names.length / cols);
  const sheet = document.createElement('canvas'); sheet.width = cols * T; sheet.height = 56 + rows * (T + LBL);
  const g = sheet.getContext('2d')!; g.fillStyle = '#f4f5f7'; g.fillRect(0, 0, sheet.width, sheet.height);
  g.fillStyle = '#1b1b24'; g.font = '700 30px Helvetica, Arial'; g.fillText(`${category}  (${names.length} models, CC0)  templates/library/models/${category}/`, 14, 38);
  const metrics: any[] = [];
  for (let i = 0; i < names.length; i++) {
    const n = names[i];
    const m = await loadModelAsync(n, {look: 'pbr', ink: 'shell', inkPx: 3});
    await librarySettled();
    const size = nativeSize(n);
    let tris = 0; m.traverse(x => {const me = x as THREE.Mesh; if (me.isMesh && !me.userData.libShell) {const gg = me.geometry; tris += (gg.index ? gg.index.count : gg.attributes.position.count) / 3;}});
    const box = new THREE.Box3().setFromObject(m), sph = box.getBoundingSphere(new THREE.Sphere());
    const R = Math.max(sph.radius, 1e-3), ctr = sph.center;
    scene.add(m);
    ground.scale.setScalar(R * 12); ground.position.set(ctr.x, box.min.y, ctr.z);
    const d = R / Math.sin(THREE.MathUtils.degToRad(cam.fov / 2)) * 1.02;
    const dir = new THREE.Vector3(.62, .48, .9).normalize();
    cam.position.copy(ctr).addScaledVector(dir, d); cam.near = d / 50; cam.far = d * 10; cam.lookAt(ctr); cam.updateProjectionMatrix();
    sun.position.copy(ctr).add(new THREE.Vector3(-.5, 1.1, .7).multiplyScalar(R * 4)); sun.target.position.copy(ctr);
    const sc = sun.shadow.camera as THREE.OrthographicCamera; sc.left = sc.bottom = -R * 2; sc.right = sc.top = R * 2; sc.near = .01; sc.far = R * 12; sc.updateProjectionMatrix();
    r.render(scene, cam);
    const col = i % cols, row = Math.floor(i / cols), x = col * T, y = 56 + row * (T + LBL);
    g.drawImage(r.domElement, x, y, T, T);
    g.fillStyle = '#ffffff'; g.fillRect(x, y + T, T, LBL);
    g.fillStyle = '#1b1b24'; g.font = '600 14px Helvetica, Arial'; g.fillText(n.length > 30 ? n.slice(0, 29) + '…' : n, x + 6, y + T + 15);
    g.fillStyle = '#5b5b68'; g.font = '12px Helvetica, Arial'; g.fillText(`${size.x.toFixed(1)}×${size.y.toFixed(1)}×${size.z.toFixed(1)} u · ${Math.round(tris)} tris`, x + 6, y + T + 29);
    g.strokeStyle = '#d0d3d8'; g.strokeRect(x + .5, y + .5, T - 1, T + LBL - 1);
    scene.remove(m);
    metrics.push({name: n, size: [size.x, size.y, size.z].map(v => +v.toFixed(3)), tris: Math.round(tris)});
  }
  return {jpeg: sheet.toDataURL('image/jpeg', .86), metrics};
};
(window as any).ready = true;
