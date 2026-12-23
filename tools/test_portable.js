/* Test exported standalone scripts, lazy photo resolution and navigation without network. */
'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const source=fs.readFileSync(process.argv[2],'utf8');
const scripts=[...source.matchAll(/<script(?: [^>]*)?>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
assert.equal(scripts.length,10);
for(let i=0;i<scripts.length;i++)new vm.Script(scripts[i],{filename:'inline-'+i});
let created=0;
const db=new Map(),storage={getItem:k=>db.get(k)??null,setItem:(k,v)=>db.set(k,v),removeItem:k=>db.delete(k)};
class MockURL extends URL{static createObjectURL(blob){assert(blob.size>0);return 'blob:test/'+(++created)}}
const c=vm.createContext({window:{},location:{pathname:'/index.html',search:'',hash:'',href:'file:///index.html'},URL:MockURL,URLSearchParams,Blob,atob,localStorage:storage,sessionStorage:storage,document:{createElement:()=>({}),head:{append(){}},querySelector:()=>null,querySelectorAll:()=>[],getElementById:()=>null},matchMedia:()=>({matches:false}),console});
const run=code=>vm.runInContext(code,c);
run(scripts[0]);const init=created,assets=run('Object.keys(embeddedAssets).length');
assert(init<assets/3,'Too many assets eagerly decoded');
for(let i=2;i<scripts.length;i++){
 let code=scripts[i];
 if(i===scripts.length-1)code=code.replace(/^window\.addEventListener\('pageshow'.*$/m,'/* Skip browser startup in isolated test */');
 run(code);
}
assert.equal(run("Object.keys(files).filter(p=>p.startsWith('assets/plants/')).length"),0,'Plant photo assets must not be decoded at startup');
const sample=run("data.find(p=>p.name.includes('ISELI FASTIGIATE'))");
c.sample=sample;
assert(run("plantImage(plantProfile(sample).photo)").includes('blob:test/'));
const once=created;assert(run("plantImage(plantProfile(sample).photo)").includes('blob:test/'));assert.equal(once,created);
assert(run("url('product','id=10001')")==='#product?id=10001');
assert(run("premiumProduct(sample)").includes('CC BY-SA 3.0 RS'));
assert(run("files['assets/price-2025.xlsx']").startsWith('blob:test/'));
console.log('Portable asset and inline-script checks passed:',{assets,decodedAtBootstrap:init});
