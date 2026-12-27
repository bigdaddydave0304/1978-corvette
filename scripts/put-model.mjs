// Puts a finished model file on a car: node scripts/put-model.mjs KEY NAME FILE.glb   -> cars/KEY/model/NAME.glb.txt
// Prints the size of the model and the names of its objects, as the app will see them. A raw scan is refused.
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), stop = why => { console.error('STOPPED: ' + why); process.exit(1); };
const [key, name, file] = process.argv.slice(2), dir = `${ROOT}/cars/${key}/model`;
if (!file || !/^[a-z0-9_]+$/.test(name)) stop('put-model.mjs KEY NAME FILE.glb, with small letters, digits and _ in NAME'); if (!key || !fs.existsSync(dir)) stop(`there is no cars/${key}`);
const b = fs.readFileSync(file); if (b.toString('latin1', 0, 4) !== 'glTF') stop(file + ' is not a .glb file');
const doc = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12))), { nodes = [], meshes = [], accessors = [], asset = {} } = doc;
if (/scaniverse|polycam|3d ?scanner|kiri|luma|realitycapture|realityscan|metashape/i.test(JSON.stringify(asset))) stop(`${file} is a raw scan (${asset.generator}). Model the parts to it instead: car-src/README.md`);
if (nodes.some(n => n.mesh != null && !n.name)) stop('an object has no name');
const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], mul = (a, c) => Array.from({ length: 16 }, (_, i) => [0, 1, 2, 3].reduce((s, k) => s + a[k * 4 + i % 4] * c[(i >> 2) * 4 + k], 0));
const local = n => { if (n.matrix) return n.matrix; const [x, y, z, w] = n.rotation || [0, 0, 0, 1], [a, c, d] = n.scale || [1, 1, 1], t = n.translation || [0, 0, 0]; return [(1 - 2 * (y * y + z * z)) * a, 2 * (x * y + z * w) * a, 2 * (x * z - y * w) * a, 0, 2 * (x * y - z * w) * c, (1 - 2 * (x * x + z * z)) * c, 2 * (y * z + x * w) * c, 0, 2 * (x * z + y * w) * d, 2 * (y * z - x * w) * d, (1 - 2 * (x * x + y * y)) * d, 0, ...t, 1]; };
const step = { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 };
function walk(i, up) {
  const n = nodes[i], m = mul(up, local(n)); for (const c of n.children || []) walk(c, m);
  for (const p of meshes[n.mesh]?.primitives || []) { const a = accessors[p.attributes.POSITION], s = a.normalized ? step[a.componentType] : 1; for (let k = 0; k < 8; k++) { const q = [0, 1, 2].map(j => (k >> j & 1 ? a.max : a.min)[j] / s); for (let j = 0; j < 3; j++) { const v = m[j] * q[0] + m[4 + j] * q[1] + m[8 + j] * q[2] + m[12 + j]; lo[j] = Math.min(lo[j], v); hi[j] = Math.max(hi[j], v); } } }
}
for (const i of doc.scenes[doc.scene || 0].nodes) walk(i, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
const out = `${dir}/${name}.glb.txt`; fs.writeFileSync(out, b.toString('base64'));
const cm = j => `${(lo[j] * 10).toFixed(1)} to ${(hi[j] * 10).toFixed(1)}`;
console.log(`cars/${key}/model/${name}.glb.txt, ${(fs.statSync(out).size / 1048576).toFixed(1)} MB\ncm from the middle of the front axle, on the ground: ${cm(0)} to the left, ${cm(1)} up, ${cm(2)} forward`);
console.log(nodes.filter(n => n.mesh != null).map(n => n.name).join('\n'));
