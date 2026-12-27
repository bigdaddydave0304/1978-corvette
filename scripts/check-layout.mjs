// Keeps the repo tidy: one place for each kind of thing. node scripts/check-layout.mjs   (a second, needs no 3D files)
import fs from 'fs'; import path from 'path'; import { execFileSync } from 'child_process'; import { fileURLToPath, pathToFileURL } from 'url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

// Everything that may be at the top of the repo, and what it is for
const TOP = {
  '.gitattributes': 'how git treats 3D files', '.gitignore': 'what stays out',
  'README.md': 'for people who find the repo', 'AGENTS.md': 'how the repo works', 'CLAUDE.md': 'points to AGENTS.md', 'LICENSE': 'MIT', 'THIRD-PARTY.md': 'licenses of what others made',
  'index.html': 'the app’s page', 'app.css': 'the app’s look', 'js': 'the app’s code, the same for every car', 'lib': 'libraries by others',
  'cars': 'the cars: data and 3D files', 'car-src': 'scripts that build their 3D files', 'docs': 'rules for jobs and checks', 'scripts': 'checks and tools',
};
const SHARED = ['cars/shared/tools.js', 'cars/shared/wiring.js'];   // what every car may use: new-car.mjs links to them
const MOST = { code: 700, rules: 120 };                       // lines

const git = (...a) => execFileSync('git', a, { cwd: ROOT, encoding: 'utf8', maxBuffer: 1e8 }).split('\0').filter(Boolean);
const files = [...new Set(git('ls-files', '-z', '--cached', '--others', '--exclude-standard'))].filter(f => fs.existsSync(path.join(ROOT, f)));
const read = f => fs.readFileSync(path.join(ROOT, f), 'utf8'), lines = f => read(f).trimEnd().split('\n').length;
let bad = 0; const no = (...a) => { bad++; console.log('WRONG', ...a); };

// 1. The top of the repo
for (const t of new Set(files.map(f => f.split('/')[0]))) if (!(t in TOP)) no(`${t}: has no place at the top of the repo. Folders and what goes in them: AGENTS.md, "Where things are"`);

// 2. No copies. By git's own hash
const same = {};
const staged = new Set();
for (const l of git('ls-files', '-z', '-s')) { const [info, f] = l.split('\t'); staged.add(f); if (files.includes(f)) (same[info.split(' ')[1]] ??= []).push(f); }
for (const f of files.filter(f => !staged.has(f))) (same[execFileSync('git', ['hash-object', '--', f], { cwd: ROOT, encoding: 'utf8' }).trim()] ??= []).push(f);
for (const all of Object.values(same)) {
  const L = all.filter(f => !/^cars\/[^/]+\/data\//.test(f)); // two cars may both have a file that new-car.mjs made and nobody filled in
  if (L.length > 1 && !(fs.statSync(path.join(ROOT, L[0])).size < 200)) no(`${L.slice(1).join(', ')}: the same as ${L[0]}. Keep one and use it from there`);
}

// 3. Who may import what, looked at by where the import leads
const at = (f, to) => path.posix.normalize(path.posix.join(path.posix.dirname(f), to));
for (const f of files.filter(f => /^(js|cars)\/.*\.m?js$/.test(f))) for (const [, to] of read(f).matchAll(/(?:\bfrom\s*|\bimport\s*\(?\s*)['"`](\.[^'"`]*)['"`]/g)) {
  const goes = at(f, to), car = /^cars\/[^/]+\//.exec(f)?.[0];
  if (f.startsWith('js/')) { if (/^cars\//.test(goes) && f !== 'js/car.js') no(`${f} imports ${to}: the app gets a car's data from js/car.js only`); }
  else if (!goes.startsWith(car || 'cars/') && !SHARED.includes(goes)) no(`${f} imports ${to}: a car imports its own files only, and the shared ${SHARED.join(', ')}`);
}

// 4. The app's code knows no job and no car
const load = async f => { try { return (await import(pathToFileURL(path.join(ROOT, f)))).default; } catch (e) { no(`${f} does not load: ${e.message}`); return []; } };
const cars = await load('cars/index.js'), keys = new Set(cars.map(c => c.id));
for (const c of cars) if (fs.existsSync(path.join(ROOT, c.at, 'data/jobs.js'))) for (const j in await load(`${c.at}data/jobs.js`)) keys.add(j);
for (const f of files.filter(f => /^js\/.*\.js$/.test(f))) {
  read(f).split('\n').forEach((l, i) => { for (const [, a, b] of l.replace(/(^|\s)\/\/.*/, '').matchAll(/['"`]([\w-]+)['"`]|\bjobs\.(\w+)/g)) if (keys.has(a || b)) no(`${f}:${i + 1} names "${a || b}": code in js/ is the same for every job and car. Put what is special about it in its data/`); });
  if (lines(f) > MOST.code) no(`${f}: ${lines(f)} lines, ${MOST.code} is the most. Move one topic to a file of its own`);
}

// 5. Guides stay short, and what they point to exists. Capitals such as KEY or JOB stand for a name
const GUIDES = files.filter(f => /^[^/]+\.md$|^docs\/.*\.md$|^car-src\/(.*\/)?README\.md$/.test(f));
const there = (f, p) => [p, at(f, p)].some(q => !q.startsWith('../') && fs.existsSync(path.join(ROOT, q)));
for (const f of GUIDES) {
  const t = read(f);
  if (f === 'AGENTS.md' && lines(f) > MOST.rules) no(`${f}: ${lines(f)} lines, ${MOST.rules} is the most. Put details in docs/`);
  for (const [, to] of t.matchAll(/\]\(([^)\s#:]+)(?:#[^)]*)?\)/g)) if (!there(f, to)) no(`${f} links to ${to}, which is not there`);
  for (const [, p] of t.matchAll(/`((?:\.{1,2}\/)*[\w.-]+(?:\/[\w.-]+)*\/?)`/g)) {
    const s = p.replace(/^(\.{1,2}\/)+/, '').split('/'), file = /\.(md|js|mjs|py|sh|json|html|css|yml|txt)$/.test(p) && s.length > 1, folder = p.endsWith('/') && s[0] in TOP;
    if ((file || folder) && !s.some(x => /^[A-Z]+(\.(?!md$)|$)/.test(x)) && !there(f, p)) no(`${f} names ${p}, which is not there`);
  }
}
console.log(bad ? `${bad} wrong` : 'all right'); process.exit(bad ? 1 : 0);
