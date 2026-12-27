// unique steps and checks of a job into OUT: APP=app node scripts/steps-once.mjs JOB OUT [side]
import fs from 'fs';import {start} from './serve.mjs';
const [job,out,side='driver']=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});const {g,end}=await start(1280,720,false);
await g.waitForFunction("garage.loaded()",{timeout:90000}).catch(()=>console.log('files not all in'));
await g.evaluate((j,s)=>{garage.debug.stop();localStorage['garage-side-'+j]=JSON.stringify(s)},job,side);
const L=await g.evaluate(async j=>{const c=(await import('/'+garage.at+'data/checks.js')).default[j],o=[],seen=new Set;const add=id=>garage.plan(id).steps.forEach((s,i)=>{const k=s.proc+'_'+s.i+(s.side||'');if(!seen.has(k)){seen.add(k);o.push(['s',id,i,k])}});if(!c)add(j);else{for(const k in c.steps||{})if(c.steps[k].ask)o.push(['c',k,0,'0check_'+k]);for(const e in c.ends)add(j+'/'+e)}return o},job);
console.log(job,L.length);let n=0;
for(const [t,id,i,k] of L){await g.evaluate((t,id,i,j,side)=>{const K='garage-check-'+j+(side==='passenger'?'@passenger':'');if(t==='c'){localStorage[K]=JSON.stringify({path:[],at:id});garage.check(j)}else{localStorage.removeItem(K);garage.guide(id,i)}},t,id,i,job,side);
await g.waitForFunction('garage.ready()',{timeout:90000});const u=await g.evaluate(()=>{garage.debug.set(2.0);garage.debug.draw(1000,true);const c=garage.debug.renderer.domElement;return{u:c.toDataURL('image/jpeg',.85),t:document.getElementById('sheet').innerText.split('\n')[0]}});fs.writeFileSync(`${out}/${String(n++).padStart(3,'0')}_${k}.jpg`,Buffer.from(u.u.split(',')[1],'base64'));fs.appendFileSync(out+'/text.txt',`${n-1} ${k}: ${u.t}\n`)}
await end();
