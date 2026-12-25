/* Deterministic test of wheel easing, scroll cancellation and native input paths. */
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'../app.js'),'utf8');
const code=source.slice(source.indexOf('function installSmoothWheel(){'),source.indexOf('function installLivingBackground(){'));
assert(code.includes('function installSmoothWheel'));
function setup({start=400,reduced=false}={}){
 let now=0,id=0,modal=false,hidden=false;const frames=new Map(),handlers=new Map(),docHandlers=new Map(),classes=new Set();
 const root={clientHeight:800,scrollHeight:3200,classList:{contains:x=>classes.has(x)}};
 const body={parentElement:root};
 const element={closest:()=>null,parentElement:body,scrollHeight:0,clientHeight:0};
 const motion={matches:reduced,addEventListener:(_,f)=>motion.change=f};
 const document={documentElement:root,body,scrollingElement:root,get hidden(){return hidden},querySelector:()=>modal?{}:null,addEventListener:(name,fn)=>docHandlers.set(name,fn)};
 const window={scrollY:start,scrollX:0,addEventListener:(name,fn)=>handlers.set(name,fn),scrollTo(o){assert.equal(o.behavior,'instant');this.scrollY=Math.round(Math.min(root.scrollHeight-root.clientHeight,Math.max(0,o.top)))}};
 vm.runInNewContext(code+'\ninstallSmoothWheel();',{window,document,matchMedia:()=>motion,getComputedStyle:el=>({overflowY:el.overflow||'visible'}),performance:{now:()=>now},requestAnimationFrame:fn=>{frames.set(++id,fn);return id},cancelAnimationFrame:id=>frames.delete(id)});
 return {window,root,motion,classes,frames,handlers,element,setModal:v=>modal=v,hide:()=>{hidden=true;docHandlers.get('visibilitychange')()},wheel(dy,extra={}){const e={deltaY:dy,deltaX:0,deltaMode:0,cancelable:true,defaultPrevented:false,target:element,preventDefault(){this.defaultPrevented=true},...extra};handlers.get('wheel')(e);return e.defaultPrevented},tick(ms=16){now+=ms;const todo=[...frames.values()];frames.clear();for(const fn of todo)fn(now);return window.scrollY},settle(){for(let i=0;i<100&&frames.size;i++)this.tick();assert.equal(frames.size,0);return window.scrollY}};
}
let s=setup();assert(s.wheel(120));assert.equal(s.window.scrollY,400);const first=s.tick();assert(first>400&&first<520);const second=s.tick();assert(second>first&&second<520);assert(second-first<first-400,'decelerates');assert.equal(s.settle(),520);
assert(s.wheel(-120));const up=s.tick();assert(up<520&&up>400);assert.equal(s.settle(),400);
s=setup();s.wheel(120);s.tick();s.wheel(120);assert.equal(s.settle(),640);
s=setup();s.wheel(120);const before=s.tick();s.wheel(-120);assert(s.tick()<before,'immediate reversal');assert.equal(s.settle(),before-120);
s=setup({start:2390});s.wheel(120);assert.equal(s.settle(),2400);assert(!s.wheel(120));
s=setup({start:10});s.wheel(-120);assert.equal(s.settle(),0);assert(!s.wheel(-120));
s=setup();s.wheel(3,{deltaMode:1});assert.equal(s.settle(),454);
for(const extra of [{ctrlKey:true},{shiftKey:true},{deltaX:120},{defaultPrevented:true},{cancelable:false}]){s=setup();assert.equal(s.wheel(120,extra),Boolean(extra.defaultPrevented));assert.equal(s.frames.size,0)}
s=setup();assert(!s.wheel(12));assert(!s.wheel(120.25));
s=setup();assert(!s.wheel(120,{target:{...s.element,closest:()=>true}}));
s=setup();assert(!s.wheel(120,{target:{...s.element,scrollHeight:600,clientHeight:200,overflow:'auto'}}));
s=setup({reduced:true});assert(!s.wheel(120));
for(const lock of ['wave-active','garden-intro-active']){s=setup();s.classes.add(lock);assert(!s.wheel(120))}
s=setup();s.wheel(120);const locked=s.tick();s.setModal(true);assert.equal(s.tick(),locked);assert(!s.wheel(120));
s=setup();s.wheel(120);s.tick();s.window.scrollY=1000;assert.equal(s.tick(),1000);assert.equal(s.frames.size,0);
for(const name of ['pointerdown','touchstart','keydown','popstate','hashchange','pagehide','blur']){s=setup();s.wheel(120);s.handlers.get(name)();assert.equal(s.frames.size,0)}
s=setup();s.wheel(120);s.motion.matches=true;s.motion.change();assert.equal(s.frames.size,0);
s=setup();s.wheel(120);s.hide();assert.equal(s.frames.size,0);
console.log('Smooth wheel checks passed: direction, deceleration, accumulation, reversal, limits, native input, reduced motion, cancellation');
