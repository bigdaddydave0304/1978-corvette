// node pic.mjs OUT.png 'code run in the page' ... : one picture per code, at 1440 x 820
import {start} from './serve.mjs';
const [out,...codes]=process.argv.slice(2);const {g,end}=await start(+(process.env.W||1440),+(process.env.H||820),!!process.env.DARK);
await g.evaluate(()=>garage.debug.stop());await g.waitForFunction("garage.loaded()",{timeout:300000});await new Promise(r=>setTimeout(r,300));await g.evaluate(()=>garage.debug.stop());let i=0;
for(const c of codes){await g.evaluate(c);await g.waitForFunction('garage.ready()',{timeout:240000});await g.evaluate(async()=>{document.getElementById('snap')?.remove();garage.debug.set(2.6);garage.debug.draw(1000,true);const i=Object.assign(new Image(),{id:'snap'});i.style.cssText='position:absolute;inset:0;width:100%;height:100%;pointer-events:none';i.src=garage.debug.renderer.domElement.toDataURL('image/png');document.getElementById('gl').after(i);await i.decode()});await g.screenshot({path:`${out}_${i++}.png`})}
await end();
