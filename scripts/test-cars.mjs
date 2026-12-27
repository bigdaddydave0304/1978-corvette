// Several cars side by side: a new one from new-car.mjs opens, the choice is kept, and neither car sees what is saved for the other.
// APP=app node scripts/test-cars.mjs [picture folder]   Works in a copy, about 20 seconds.
import fs from 'fs';import os from 'os';import path from 'path';import {execFileSync} from 'child_process';
const A=path.resolve(process.env.APP),pics=process.argv[2],T=fs.mkdtempSync(path.join(os.tmpdir(),'cars-'));
for(const d of ['index.html','app.css','js','cars','lib'])fs.cpSync(`${A}/${d}`,`${T}/${d}`,{recursive:true});fs.mkdirSync(T+'/scripts');for(const f of ['new-car.mjs','put-model.mjs','check-layout.mjs'])fs.copyFileSync(`${A}/scripts/${f}`,`${T}/scripts/${f}`);
const run=(...a)=>execFileSync('node',a,{cwd:T,encoding:'utf8'});run('scripts/new-car.mjs','test-car','2000 Test’s Car','--length','400','--width','170','--height','125','--wheelbase','233');run('scripts/new-car.mjs','second-car','2001 Second Car','--length','410','--width','172','--height','130','--wheelbase','240');
const first=(await import(A+'/cars/index.js')).default[0],firstName=(await import(`${A}/${first.at}data/car.js`)).default.name;
// a part and a job in each, as somebody would add them
const put=(car,f,s)=>fs.writeFileSync(`${T}/cars/${car}/data/${f}.js`,s),fill=(car,job,name,a,b)=>{
 put(car,'procedures',`export default { doIt: { name: '${name} the car', steps: [{ part: 'placeholder', do: '${a}', tools: [] }, { part: 'placeholder', do: '${b}', tools: ['rags'] }] } };`);
 put(car,'jobs',`export default { ${job}: { name: '${name}', part: 'placeholder', parts: [], procedures: ['doIt'] } };`);put(car,'menu',`export default [['Outside', ['${job}']]];`);
 put(car,'tools',fs.readFileSync(`${T}/cars/${car}/data/tools.js`,'utf8').replace('use = []',"use = ['rags']"))};
fill('test-car','wash','Wash','Rinse the car.','Dry the car.');fill('second-car','polish','Polish','Spread the polish.','Wipe it off.');
let bad=0;const ok=(what,yes,more='')=>{if(!yes)bad++;console.log(yes?'ok   ':'WRONG',what,yes?'':more)};
let out='';try{out=execFileSync('node',[A+'/scripts/check-data.mjs',T+'/cars/test-car'],{encoding:'utf8'})}catch(e){out=e.stdout}
ok('the only thing wrong with a new car is its gray box',out.split('\n').filter(l=>l.startsWith('WRONG')).length===1&&/placeholder is still/.test(out),out);
// two new cars side by side pass the layout check, which asks git for the files
execFileSync('git',['init','-q'],{cwd:T});execFileSync('git',['add','-A'],{cwd:T});
let tidy;try{tidy=run('scripts/check-layout.mjs')}catch(e){tidy=e.stdout}ok('new cars pass the layout check',/^all right/.test(tidy),tidy);
process.env.APP=T;const {start}=await import('./serve.mjs');const {g,end}=await start(1280,720,false,{car:'test-car'});await g.waitForFunction('garage.loaded()',{timeout:60000});
const brand=()=>g.evaluate(()=>document.getElementById('brand').textContent),W=t=>new Promise(r=>setTimeout(r,t)),key=k=>g.evaluate(k=>localStorage[k]??null,k);
ok('the new car opens',await brand()==='2000 Test’s Car',await brand());ok('with its model',await g.evaluate(()=>garage.hasNode('placeholder')));ok('without the wiring section',await g.evaluate(()=>document.querySelector('[data-section=wiring]').hidden));
if(pics){await W(2500);await g.screenshot({path:pics+'/new-car.png'})}
await g.evaluate(()=>garage.guide('wash',1));await W(300);ok('its job runs',/Dry the car/.test(await g.evaluate(()=>document.getElementById('sheet').textContent)));ok('and is saved under its own name',!!await key('garage-test-car~at-wash')&&!await key('garage-second-car~at-wash'));
await g.evaluate(()=>{localStorage['garage-second-car~at-polish']=JSON.stringify({proc:'doIt',i:0});garage.openCars()});if(pics){await W(500);await g.screenshot({path:pics+'/cars.png'})}
const go=async n=>{await Promise.all([g.waitForNavigation({timeout:30000}),g.evaluate(n=>[...document.querySelectorAll('#sheet .row')].find(r=>r.textContent.includes(n)).click(),n)]);await W(1500)};
await go('Second Car');ok('another car can be chosen',await brand()==='2001 Second Car',await brand());
const jobs=()=>g.evaluate(()=>{document.querySelector('[data-section=jobs]').click();return document.getElementById('sheet').textContent});const t=await jobs();
ok('it shows its own progress only',/Under way/.test(t)&&/Polish/.test(t)&&!/Wash/.test(t),t.slice(0,200));
await g.reload();await W(1500);ok('the choice is kept',await brand()==='2001 Second Car');
await g.evaluate(()=>[...document.querySelectorAll('#sheet button')]);await jobs();await g.evaluate(()=>[...document.querySelectorAll('button')].find(b=>b.textContent==='Reset all jobs').click());await g.evaluate(()=>[...document.querySelectorAll('button')].find(b=>b.textContent==='Clear').click());
ok('Reset all jobs leaves the other car alone',!await key('garage-second-car~at-polish')&&!!await key('garage-test-car~at-wash'));
await g.evaluate(()=>localStorage['shown-car']='gone');await g.reload();await W(1500);ok('a car that is gone falls back to the first',await brand()===firstName,await brand());
await end();fs.rmSync(T,{recursive:true});console.log(bad?bad+' wrong':'all right');process.exit(bad?1:0);
