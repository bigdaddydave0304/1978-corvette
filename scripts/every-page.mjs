// Every page, check and step at a small laptop size, without drawing: errors, cut-off text, buttons out of sight, a part that is off screen.
// APP=app [CAR=key] node every-page.mjs PART OF [w] [h]
import {start} from './serve.mjs';
const [k,of,w=1280,h=680]=process.argv.slice(2).map(Number);const {g,end}=await start(w,h,false,{car:process.env.CAR||''});
await g.evaluate(()=>garage.debug.stop());await g.waitForFunction("garage.loaded()",{timeout:290000});await g.evaluate(()=>garage.debug.stop());await g.waitForFunction("Object.values(garage.debug.nodes).every(o=>o.meshes.every(m=>m.geometry.boundsTree))",{timeout:60000});
// the list of pages stays in the browser and is worked off in short calls: one long call would run into the browser's time limit as the app grows
const total=await g.evaluate(async()=>{const C=(await import('/'+garage.at+'data/checks.js')).default,J=(await import('/'+garage.at+'data/jobs.js')).default,W=(await import('/'+garage.at+'data/circuits.js')).default,P=(await import('/'+garage.at+'data/parts.js')).default,$=i=>document.getElementById(i),seen=new Set,T=[];
 for(const j in J){T.push([j,()=>garage.openJob(j)]);if(C[j])for(const q in C[j].steps||{})if(C[j].steps[q].ask)T.push([j+'?'+q,()=>{localStorage['garage-check-'+j]=JSON.stringify({path:[],at:q});garage.check(j)}]);
  for(const id of C[j]?Object.keys(C[j].ends).map(e=>j+'/'+e):[j]){T.push([id,()=>{localStorage.removeItem('garage-check-'+j);garage.openJob(id)}]);garage.plan(id).steps.forEach((s,i,all)=>{const u=s.proc+s.i+(s.side||'')+j;if(!seen.has(u)){seen.add(u);T.push([id+' '+(i+1),()=>garage.guide(id,i),[0,all.length>>1,all.length-1].includes(i)])}})}}
 for(const c in W)T.push(['wiring '+c,()=>garage.openCircuit(c)]);
 for(const p in P)if(!P[p].hidden&&!P[p].spare)T.push(['part '+p,()=>garage.openPart(p)]);
 let home=0;window.openPages=async(from,of,n)=>{const bad=[];for(let i=from;i<T.length&&n--;i+=of){const[name,go,open]=T[i];try{if(name.startsWith('part ')&&!home++)garage.home();go();const s=$('sheet'),nav=s.querySelector('nav'),V=$('view').getBoundingClientRect(),say=x=>bad.push(name+': '+x);
  for(const e of document.querySelectorAll('#side *,#detail *'))if(e.scrollWidth>e.clientWidth+9&&e.clientWidth&&e.checkVisibility()&&getComputedStyle(e).display!='inline'&&!e.closest('svg')){say('too wide '+(e.id||e.className||e.tagName)+' '+e.textContent.slice(0,40));break}
  if(nav&&!nav.hidden){const r=nav.getBoundingClientRect();if(r.bottom>innerHeight+1||r.height<40)say('buttons out of sight')}
  const now=$('now');if(now&&now.scrollHeight>now.clientHeight+2)say('step text scrolls by '+(now.scrollHeight-now.clientHeight));
  // the list of steps is folded; on a few pages of each job it is opened to see that the current step is in sight
  const list=open&&$('outline').closest('details');if(list){const turn=on=>new Promise(r=>{list.addEventListener('toggle',r,{once:true});list.open=on});await turn(true);const a=list.querySelector('[aria-current]').getBoundingClientRect(),b=list.getBoundingClientRect();if(a.top<list.firstChild.getBoundingClientRect().bottom-1||a.bottom>b.bottom+1)say('current step not in the list view');await turn(false)}
  const f=garage.debug.state(),cam=garage.debug.camera;if(/ \d|^part/.test(name)&&f.fly){const p=cam.position.clone(),q=cam.quaternion.clone();cam.position.copy(f.fly.p1);cam.lookAt(f.fly.a1);cam.updateMatrixWorld();const id=name.startsWith('part ')?name.slice(5):null;const m=id&&f.sel?f.sel.spot.clone().project(cam):null;if(m){const right=1-2*(V.right-$('detail').getBoundingClientRect().left)/V.width;if(m.x>right||m.x<-1||Math.abs(m.y)>1)say('off screen '+m.x.toFixed(2)+','+m.y.toFixed(2))}cam.position.copy(p);cam.quaternion.copy(q)}
 }catch(e){bad.push(name+': ERROR '+e.message)}}return bad};return T.length});
let n=0;const bad=[];for(let i=k;i<total;i+=20*of){bad.push(...await g.evaluate((i,of)=>openPages(i,of,20),i,of));n+=Math.min(20,Math.ceil((total-i)/of))}
console.log(Math.min(n,total),'of',total);bad.forEach(b=>console.log(b));await end();
