// Every check in one go: node scripts/check.mjs   About 15 seconds. Needs Chrome, and installs its own packages the first time.
import fs from 'fs'; import path from 'path'; import { execFile, execFileSync } from 'child_process'; import { fileURLToPath } from 'url';
import cars from '../cars/index.js';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), MB = 1048576, t0 = Date.now(), bad = [];
const run = (args, env = {}) => new Promise(done => execFile('node', args, { cwd: ROOT, encoding: 'utf8', maxBuffer: 1e8, env: { ...process.env, ...env } }, (e, out, err) => done({ failed: !!e, out: out.trim(), err: err.trim() })));
if (!fs.existsSync(ROOT + '/scripts/node_modules/eslint')) execFileSync('npm', ['install', '--no-audit', '--no-fund', '--no-package-lock'], { cwd: ROOT + '/scripts', stdio: 'inherit' });

// ---- what must not get into the repo, among everything git has or would take
const files = [...new Set(execFileSync('git', ['ls-files', '-z', '--cached', '--others', '--exclude-standard'], { cwd: ROOT, encoding: 'utf8', maxBuffer: 1e8 }).split('\0'))].filter(f => f && fs.existsSync(path.join(ROOT, f)));
const PICTURES = ['cars/cover.png'];
for (const f of files) {
  const size = fs.statSync(path.join(ROOT, f)).size, model = /^cars\/[^/]+\/model\/\w+\.glb\.txt$/.test(f);
  if (size > (model ? 24 : 5) * MB) bad.push(`${f}: ${(size / MB).toFixed(0)} MB is too much for one file`);
  if (/\.(png|jpe?g|webp|gif|tiff?|heic|pdf|glb|gltf|obj|ply|usdz|blend|zip|tgz|mp4|mov)$/i.test(f) && !PICTURES.includes(f)) bad.push(`${f}: no photos, scans, manual pages or archives in this repo. They belong in scans/, which git leaves out`);
  if (model || size > 2 * MB) continue;
  const t = fs.readFileSync(path.join(ROOT, f), 'latin1');
  if (/(?:\/Users\/|[A-Z]:[\\/]Users[\\/])(?!me\b)[A-Za-z][\w.-]+[\\/]/.test(t)) bad.push(`${f}: holds a folder path with the name of a computer user`);
  if (/ghp_\w{20}|github_pat_\w{20}|sk-ant-\w{8}|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY/.test(t)) bad.push(`${f}: holds a key`);
  if (/\b1Z87[0-9A-Z]8S\d{6}\b/.test(t)) bad.push(`${f}: holds a VIN`);
}

// ---- the list of cars
for (const c of cars) {
  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(c.id) || c.at !== `cars/${c.id}/` || !c.name) bad.push(`cars/index.js: ${c.id} needs a key of small letters, digits and hyphens, a name, and at: 'cars/KEY/'`);
  const all = files.filter(f => f.startsWith(`${c.at}model/`)).reduce((n, f) => n + fs.statSync(path.join(ROOT, f)).size, 0) / MB; if (all > 40) bad.push(`${c.at}model: ${all.toFixed(0)} MB, 40 is the most for one car`);
}
for (const d of fs.readdirSync(ROOT + '/cars', { withFileTypes: true })) if (d.isDirectory() && d.name !== 'shared' && !cars.some(c => c.id === d.name)) bad.push(`cars/${d.name} is not in cars/index.js`);

// ---- the other checks, side by side. A line of theirs that isn't about the count is something wrong
const wrong = (what, r) => { const L = r.out.split('\n').filter(l => /^WRONG/.test(l)); if (L.length) bad.push(...L.map(l => `${what}: ${l}`)); else if (r.failed) bad.push(`${what}: ${(r.out + '\n' + r.err).trim().slice(-1500)}`); };
const pages = async c => { const r = await run(['scripts/every-page.mjs', '0', '1'], { APP: ROOT, CAR: c.id }), L = r.out.split('\n'), n = L.find(l => /^\d+ of \d+$/.test(l)); if (r.failed || !n) return bad.push(`pages of ${c.id} did not finish: ${(r.out + '\n' + r.err).trim().slice(-1500)}`); console.log(`${c.name}: ${n.split(' ')[0]} pages opened`); bad.push(...L.filter(l => l !== n).map(l => `page of ${c.id}: ${l}`)); };
await Promise.all([
  run(['scripts/check-layout.mjs']).then(r => wrong('layout', r)),
  run(['scripts/node_modules/eslint/bin/eslint.js', '-c', 'scripts/eslint.config.mjs', 'js', 'cars', 'scripts']).then(r => wrong('eslint', r)),
  ...cars.map(c => run(['scripts/check-data.mjs', c.at]).then(r => wrong(`data of ${c.id}`, r))), ...cars.map(pages),
]);
for (const b of bad) console.log('WRONG', b);
console.log(`${bad.length ? bad.length + ' wrong' : 'all right'}, ${((Date.now() - t0) / 1000).toFixed(0)} s`); process.exit(bad.length ? 1 : 0);
