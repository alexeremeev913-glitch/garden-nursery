/* Dependency-free storefront smoke tests. Does not send messages or modify public content. */
'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),path=require('path');
process.chdir(path.resolve(__dirname,'..'));
const db=new Map(),openCalls=[];
const mkStore=()=>({getItem:k=>db.get(k)??null,setItem:(k,v)=>db.set(k,v),removeItem:k=>db.delete(k)});
const context=vm.createContext({window:{open:(...args)=>openCalls.push(args)},location:{pathname:'/services.html',search:'',hash:'',href:'https://alexeremeev913-glitch.github.io/garden-nursery/services.html'},URL,URLSearchParams,localStorage:mkStore(),sessionStorage:mkStore(),console,document:{querySelector:()=>null,querySelectorAll:()=>[],getElementById:()=>null},matchMedia:()=>({matches:false}),FormData:class{constructor(f){this.f=f}*[Symbol.iterator](){yield* this.f.testData}}});
for(const file of ['nursery-data.js','plant-profiles.js','plant-names.js','shop-content.js','shop.js','plant-care.js','premium.js','app.js']){
 let code=fs.readFileSync(file,'utf8');if(file==='app.js')code=code.replace(/^window\.addEventListener\('pageshow'.*$/m,'/* Skip browser startup in isolated smoke test. */');vm.runInContext(code,context,{filename:file});
}
const run=code=>vm.runInContext(code,context);
for(const [page,needle] of Object.entries({professional:'Запрос коммерческого предложения',services:'Начнём с вашего сада',landscape:'Расскажите о будущем саде',supplies:'Наличие и стоимость',offers:'Подтверждённых акций сейчас нет',blog:'Полезные статьи',certificates:'Желаемый номинал',projects:'Фотогалерея',packaging:'WRB',admin:'Управление контентом',buyers:'Как купить'})){
 assert(run(`extraPage('${page}',new URLSearchParams())`).includes(needle),page);
}
for(const id of run('serviceData.map(x=>x.id)'))assert(run(`servicesPage(new URLSearchParams('id=${id}'))`).includes('class="shop-request callback-form"'));
assert.equal(run('data.length'),612);assert.equal(run('new Set(data.map(x=>x.name)).size'),478);
assert(run('data.every(p=>plantName(p).latin&&plantProfile(p).description&&plantProfile(p).photo.file)'));
assert.equal(run("packageInfo('С 10').title"),'Контейнер · 10 л');
assert.equal(run("packageInfo('WRB').title"),'Земляной ком в сетке');
assert.equal(run("packageInfo('T40').kind"),'unknown');
assert(run("searchKey(\"Thuja 'Smaragd'\")==='thuja smaragd'"));
for(const p of run('data.map(x=>x.id)')){
 const markup=run(`premiumProduct(find(${p}))`);
 assert(markup.includes('Выберите посадочный материал'));
 assert(markup.includes('Сравнить'));
 assert(!markup.includes('undefined ₽'));
}
assert(run("tradeForm(data.find(p=>p.name.includes('СТРИЖАННАЯ')))==='Стриженая форма (по прайсу)'"));
assert(run("tradeForm(data.find(p=>p.name.includes('ЧУПА-ЧУПС')))==='Шаровидная формировка (по прайсу)'"));
assert(run("careProfile(data.find(p=>p.name.includes('INVERSA')&&p.name.includes('Pa'))).habit===''"));
assert(run("extraPage('services',new URLSearchParams()).includes('data-callback=\"service\"')"));
assert(run("plantProfile(data.find(p=>p.name.includes('ISELI FASTIGIATE'))).photo.type==='Фото сорта'"));
assert(run("plantProfile(data.find(p=>p.name.includes('CHENTRY BLUE'))).source.includes('rhs.org.uk')"));
assert(fs.readFileSync('premium.css','utf8').includes('html:has(dialog[open]){overflow:hidden!important'));
const groups=run("familyGroups('conifers')");assert.equal(groups.reduce((sum,g)=>sum+g.count,0),154);
assert(run("catalogParams(new URLSearchParams('cat=conifers&group=Туя&hmin=50&hmax=150')).get('group')")==='Туя');
const [a,b,c,d,e]=run('Array.from(new Map(data.map(p=>[p.name,p.id])).values()).slice(0,5)');
for(const id of [a,b,c,d])run(`toggleCompare(${id})`);
assert.equal(run('compareIds().length'),4);
assert(run('comparisonMarkup()').includes('Цена за шт.'));
assert(run('comparisonMarkup()').includes('Влажность и дренаж'));
assert(run('comparisonMarkup()').includes('Размер саженца'));
run(`toggleCompare(${b})`);assert.equal(run('compareIds().length'),3);
run(`toggleCompare(${e})`);assert.equal(run('compareIds().length'),4);
run('clearComparison()');assert.equal(run('compareIds().length'),0);
const ph={value:'+7 900 000-00-00',setCustomValidity(){},reportValidity(){}};
const result={hidden:true,innerHTML:'',querySelector:()=>({value:'',hidden:true})};
context.fake={preventDefault(){},target:{elements:{'Телефон':ph},dataset:{subject:'Запрос услуги: тест'},testData:[['Имя','Тест'],['Телефон',ph.value],['consent','on']],querySelector:()=>result}};
run('submitShopRequest(fake)');
assert.equal(openCalls.length,1);const link=new URL(openCalls[0][0]);assert.equal(link.origin,'https://wa.me');assert(link.searchParams.get('text').includes('Запрос услуги: тест'));assert(!link.searchParams.get('text').includes('consent'));assert(!result.hidden);
run('cart=[{id:data.find(p=>p.price!==null).id,v:0,qty:2}]');
assert(run('checkout()').includes('WhatsApp'));
assert(run('cartPage()').includes('Корзина'));
const photos=run("Object.values(plantPhotos)");
for(const photo of photos){assert(fs.existsSync(photo.file),photo.file);assert(photo.author&&photo.terms&&photo.license&&photo.page)}
const metrics=run(`({variants:data.length,names:new Set(data.map(p=>p.name)).size,exactPhotos:Object.values(plantIndex).filter(v=>plantPhotos[v[0]].type==='Фото сорта').length,sourceDescriptions:[...new Map(data.map(p=>[p.name,p])).values()].filter(p=>plantProfile(p).source).length,speciesDescriptions:[...new Map(data.map(p=>[p.name,p])).values()].filter(p=>plantProfile(p).scope==='species').length,remainingGeneral:[...new Map(data.map(p=>[p.name,p])).values()].filter(p=>plantProfile(p).scope==='general').length})`);
console.log('All route, product, comparison, callback and data integrity smoke checks passed.',metrics);
