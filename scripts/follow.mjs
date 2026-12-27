// Stamps every step, job, cause and part label with the place of its part, so that views, labels and turning points move with the part.
//   node scripts/follow.mjs CAR [BASE] [--dry]
// CAR   the folder to write to, cars/KEY.  BASE  a copy of that folder whose views fitted its parts.
// What is the same in both is measured in BASE, so it follows the parts to where they are in CAR. What was changed or added in CAR is measured in CAR.
// What already has a `was` is left alone. After changing a view by hand, delete the `was` beside it and run this again.
import fs from 'fs'; import os from 'os'; import path from 'path'; import { pathToFileURL } from 'url'; import { parse } from 'acorn'; import { ancestor } from 'acorn-walk';
const args = process.argv.slice(2), dry = args.includes('--dry'), [APP, BASE] = args.filter(a => a !== '--dry').map(a => path.resolve(a));
const { FIELDS, pointsIn } = await import('../js/places.js'); // from the app itself, so both know the same fields
const key = p => p.key?.name ?? p.key?.value, js = A => fs.readdirSync(A + '/data', { recursive: true }).filter(f => f.endsWith('.js'));

// ---- where the parts are: the same boxes the viewer makes, from the model files
const mul = (a, b) => { const o = Array(16).fill(0); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o; };
const local = n => { if (n.matrix) return n.matrix; const [x, y, z, w] = n.rotation || [0, 0, 0, 1], [a, b, c] = n.scale || [1, 1, 1], t = n.translation || [0, 0, 0]; return [(1 - 2 * (y * y + z * z)) * a, 2 * (x * y + z * w) * a, 2 * (x * z - y * w) * a, 0, 2 * (x * y - z * w) * b, (1 - 2 * (x * x + z * z)) * b, 2 * (y * z + x * w) * b, 0, 2 * (x * z + y * w) * c, 2 * (y * z - x * w) * c, (1 - 2 * (x * x + y * y)) * c, 0, ...t, 1]; };
const unit = { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 };
function boxes(file) {
  let b = fs.readFileSync(file); if (file.endsWith('.txt')) b = Buffer.from(b.toString('latin1'), 'base64');
  const g = JSON.parse(b.slice(20, 20 + b.readUInt32LE(12))), out = {};
  const walk = (i, m, box) => { const n = g.nodes[i], w = mul(m, local(n)); if (n.mesh != null) for (const p of g.meshes[n.mesh].primitives) { const a = g.accessors[p.attributes.POSITION], k = a.normalized ? unit[a.componentType] : 1; for (let c = 0; c < 8; c++) { const v = [0, 1, 2].map(j => Math.max(-1e9, (c >> j & 1 ? a.max : a.min)[j] / k)); for (let r = 0; r < 3; r++) { const q = w[r] * v[0] + w[4 + r] * v[1] + w[8 + r] * v[2] + w[12 + r]; box[0][r] = Math.min(box[0][r], q); box[1][r] = Math.max(box[1][r], q); } } } for (const c of n.children || []) walk(c, w, box); };
  for (const i of g.scenes[g.scene || 0].nodes) { const box = [[1e9, 1e9, 1e9], [-1e9, -1e9, -1e9]]; walk(i, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], box); if (g.nodes[i].name) out[g.nodes[i].name] = box; }
  return out;
}

// puts a property last in an object that starts and ends here
const last = (t, start, end, what) => { let e = end; while (/\s/.test(t[e - 1])) e--; const none = t[e - 1] === ',' || e === start; return t.slice(0, e) + (none ? ' ' : ', ') + what + (t[e - 1] === ',' ? ',' : '') + t.slice(e); };

// ---- the data of an app, with a mark in every object that may need a stamp, so that values can be traced to their place in the file
async function read(A) {
  const top = fs.mkdtempSync(path.join(os.tmpdir(), 'follow-')), T = top + '/cars/car', spots = {};
  fs.cpSync(A + '/data', T + '/data', { recursive: true }); fs.cpSync(new URL('../cars/shared', import.meta.url), top + '/cars/shared', { recursive: true }); fs.writeFileSync(top + '/package.json', '{"type":"module"}');
  for (const f of js(A)) {
    const src = fs.readFileSync(A + '/data/' + f, 'utf8'), at = [];
    ancestor(parse(src, { ecmaVersion: 'latest', sourceType: 'module' }), { ObjectExpression(o) { const k = o.properties.map(key); if (k.includes('do') || k.includes('anchor') || k.includes('view') || k.includes('at') && k.includes('size')) at.push([o.start + 1, `${f}#${o.start}`, o.end - 1]); } });
    let out = src; for (const [i, id, end] of [...at].sort((a, b) => b[2] - a[2])) { out = last(out, i, end, `_at: '${id}'`); spots[id] = { f, end, start: i }; }
    fs.writeFileSync(T + '/data/' + f, out);
  }
  const get = async f => (await import(pathToFileURL(T + '/data/' + f + '.js'))).default, areas = await import(pathToFileURL(T + '/data/areas.js'));
  const D = { parts: await get('parts'), procedures: await get('procedures'), checks: await get('checks'), jobs: await get('jobs') }, box = {}; fs.rmSync(top, { recursive: true });
  for (const m of Object.values(areas.files).map(f => f.model)) Object.assign(box, boxes(A + '/' + m));
  const stand = {}, size = {};
  for (const id in D.parts) { const L = D.parts[id].nodes.map(n => box[n]).filter(Boolean); if (!L.length) continue; const lo = [0, 1, 2].map(i => Math.min(...L.map(b => b[0][i]))), hi = [0, 1, 2].map(i => Math.max(...L.map(b => b[1][i]))); stand[id] = lo.map((v, i) => (v + hi[i]) / 2); size[id] = lo.map((v, i) => hi[i] - v); }
  // everything that holds car coordinates: [name, object, its part]
  const all = [], n = {}, put = (name, o, part) => { n[name] = (n[name] || 0) + 1; all.push([name + (n[name] > 1 ? ' ' + n[name] : ''), o, part]); };
  for (const id in D.parts) { const p = D.parts[id]; if (p.anchor) put('part ' + id, { anchor: p.anchor, _at: p._at, was: p.was }, id); if (p.head) put('head of ' + id, { head: p.head, _at: p.head._at, was: p.head.was }, id); }
  for (const p in D.procedures) for (const s of D.procedures[p].steps) put(`${p}: ${s.do} [${s.part}]`, s, s.part);
  for (const j in D.checks) { for (const k in D.checks[j].steps || {}) if (D.checks[j].steps[k].ask) put(`${j} check ${k}`, D.checks[j].steps[k], D.checks[j].steps[k].part); for (const k in D.checks[j].ends) if (D.checks[j].ends[k].view) put(`${j}/${k}`, D.checks[j].ends[k], D.checks[j].ends[k].part || D.jobs[j].part); }
  for (const j in D.jobs) if (D.jobs[j].view) put('job ' + j, D.jobs[j], D.jobs[j].part);
  return { all, stand, size, spots, D };
}
const fixed = o => Object.fromEntries(Object.keys(FIELDS).map(k => [k, pointsIn(o, k)]));
const has = v => JSON.stringify(v).match(/\d/), str = v => JSON.stringify(v ?? null);

const now = await read(APP), old = BASE && await read(BASE), was = old && Object.fromEntries(old.all.map(([n, o]) => [n, o]));
const stamp = {}, look = [], count = { 'measured in BASE': 0, 'measured in APP': 0, 'left alone': 0, 'no part, stays fixed': 0 };
for (const [name, o, part] of now.all) {
  const f = fixed(o); if (!has(Object.values(f))) continue; if (o.was?.[part] || o.was && !o.was[part] && !name.startsWith('part ')) { count['left alone']++; continue; } if (!part || !now.stand[part]) { count['no part, stays fixed']++; if (part) look.push([name, 'its part has no model']); continue; }
  const b = was?.[name], g = b && fixed(b), used = Object.keys(f).filter(k => f[k] && has(f[k])), same = g ? used.filter(k => str(f[k]) === str(g[k])) : [], from = same.length === used.length && old.stand[part] ? old : now; count[from === old ? 'measured in BASE' : 'measured in APP']++;
  const d = old?.stand[part] && Math.hypot(...now.stand[part].map((v, i) => v - old.stand[part][i])), grew = old?.size[part] && Math.max(...now.size[part].map((v, i) => Math.abs(v - old.size[part][i])));
  if (from === old && grew > .3) look.push([name, `new shape: ${(grew * 10).toFixed(0)} cm bigger or smaller, middle moved ${(d * 10).toFixed(1)} cm`]);
  if (g && from === now && f.view[1] && g.view[1] && d != null) { const e = Math.hypot(...f.view[1].map((v, i) => v - g.view[1][i] - (now.stand[part][i] - old.stand[part][i]))); if (e > .15) look.push([name, `view and part moved apart by ${(e * 10).toFixed(1)} cm`]); }
  if (from === now && same.length && d > .05) look.push([name, `moved: ${used.filter(k => !same.includes(k))}, not moved: ${same}`]);
  if (!now.spots[o._at]) { look.push([name, 'made by code, add `was` by hand']); continue; }
  ((stamp[o._at] ||= {})[part] = from.stand[part].map(v => +v.toFixed(2)));
}
const edits = {}; for (const id in stamp) { const s = now.spots[id]; (edits[s.f] ||= []).push([s.start, s.end, stamp[id]]); }
if (!dry) for (const f in edits) {
  let t = fs.readFileSync(`${APP}/data/${f}`, 'utf8');
  for (const [start, end, w] of edits[f].sort((a, b) => b[1] - a[1])) t = last(t, start, end, `was: { ${Object.entries(w).map(([k, v]) => `${k}: [${v.join(', ')}]`).join(', ')} }`);
  fs.writeFileSync(`${APP}/data/${f}`, t);
}
console.log(count); if (look.length) console.log(`\n${look.length} to look at:`); for (const [n, w] of look) console.log(`- ${n.slice(0, 110)}: ${w}`);
