/* Dependency-free storefront smoke tests. Does not send messages or modify public content. */
'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),path=require('path');
process.chdir(path.resolve(__dirname,'..'));
const db=new Map(),openCalls=[],alerts=[];
const mkStore=()=>({getItem:k=>db.get(k)??null,setItem:(k,v)=>db.set(k,v),removeItem:k=>db.delete(k)});
const context=vm.createContext({alert:x=>alerts.push(x),setTimeout:()=>0,clearTimeout:()=>{},window:{open:(...args)=>openCalls.push(args)},location:{pathname:'/services.html',search:'',hash:'',href:'https://alexeremeev913-glitch.github.io/garden-nursery/services.html'},URL,URLSearchParams,localStorage:mkStore(),sessionStorage:mkStore(),console,document:{querySelector:()=>null,querySelectorAll:()=>[],getElementById:()=>null},matchMedia:()=>({matches:false}),FormData:class{constructor(f){this.f=f}*[Symbol.iterator](){yield* this.f.testData}}});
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
const field=(value='',checked=false)=>({value,checked,error:'',setCustomValidity(x){this.error=x},reportValidity(){}});
const ph=field('+7 900 000-00-00'),person=field('Тест'),consent=field('',true);
const result={hidden:true,innerHTML:'',querySelector:()=>({value:'',hidden:true})};
context.fake={preventDefault(){},target:{elements:{'Телефон':ph,'Имя':person,consent},dataset:{subject:'Запрос услуги: тест'},testData:[['Имя','Тест'],['Телефон',ph.value],['consent','on']],querySelector:()=>result}};
run('submitShopRequest(fake)');
assert.equal(openCalls.length,1);const link=new URL(openCalls[0][0]);assert.equal(link.origin,'https://wa.me');assert(link.searchParams.get('text').includes('Запрос услуги: тест'));assert(!link.searchParams.get('text').includes('consent'));assert(!result.hidden);

person.value='   ';run('submitShopRequest(fake)');assert(person.error);assert.equal(openCalls.length,1);
person.value='Тест';consent.checked=false;run('submitShopRequest(fake)');assert(consent.error);assert.equal(openCalls.length,1);
consent.checked=true;ph.value='123';run('submitShopRequest(fake)');assert(ph.error);assert.equal(openCalls.length,1);
ph.value='+7 900 000-00-00';context.fake.target.testData=[['Имя','Тест'],['Телефон',ph.value],['Номинал','custom'],['Желаемая сумма, руб.','7500'],['consent','on']];
run('submitShopRequest(fake)');const giftText=new URL(openCalls.at(-1)[0]).searchParams.get('text');assert(giftText.includes('7500'));assert(!giftText.includes('custom'));
assert.equal(run("packageInfo('ОКС').kind"),'bare');
assert.equal(run("packageCodeKey('С 7,5')"),run("packageCodeKey('C7.5')"));
assert.equal(run("packageCodeKey('С2/С3')"),run("packageCodeKey('C2/3')"));
assert(run('data.map(p=>dimensions(p).pack).filter(Boolean).every(raw=>packageAliases().some(([key,aliases])=>key===packageCodeKey(raw)&&aliases.has(raw)))'));
assert(run('new Set(packageAliases().map(([key])=>key)).size===packageAliases().length'));
assert(run('validContent(shopContent)'),'Published content must pass the same validation as the editor');
assert.equal(run("moscowDate(new Date('2026-12-23T21:00:00Z'))"),'2026-12-24');
assert.equal(run("activeOffers([{until:'2026-12-23'},{until:'2026-12-24'},{until:''}],new Date('2026-12-23T21:00:00Z')).length"),2);
assert(run("validOfferDate('2028-02-29')&&!validOfferDate('2026-02-29')&&!validOfferDate('2026-13-01')"));
assert(!run("validContent({...shopContent,offers:[{id:'a',title:'a'},{id:'a',title:'b'}]})"));
assert(!run("validContent({...shopContent,articles:[{id:'a',title:'a',source:'javascript:alert(1)'}]})"));
assert(!run("validContent({...shopContent,projects:[{id:'a',title:'a',gallery:[123456]}]})"));
assert(!run("validContent({...shopContent,projects:[{id:'a',title:'a',gallery:['']}]})"));
assert(run("editorGalleryPreview([1,'https://example.com/a.webp']).includes('removeGallery')"));
run('editorDraft=readDraft();let candidate={...editorDraft,offers:[{id:"sample",title:"Тестовое предложение",until:"2026-12-24"}]}');
const write=context.localStorage.setItem;
context.localStorage.setItem=()=>{throw Error('quota')};
assert.equal(run('saveDraft(candidate)'),false);assert.equal(run('editorDraft.offers.length'),0);
context.localStorage.setItem=write;
assert.equal(run('saveDraft(candidate)'),true);assert.equal(run('editorDraft.offers.length'),1);
db.set('garden_shop_draft','{legacy-invalid}');
run('editorDraft=readDraft()');
assert.equal(run('editorRecovery'),'{legacy-invalid}');assert(run("adminPage().includes('Скачать прежний черновик')"));
assert.equal(run('saveDraft(candidate)'),false);assert.equal(db.get('garden_shop_draft'),'{legacy-invalid}');
assert.equal(run('saveDraft(candidate,true)'),true);assert.equal(run('editorRecovery'),null);
run('let priced=data.find(p=>p.price!==null);let badCart=normalizedCart([{id:priced.id,v:0,qty:80},{id:priced.id,v:0,qty:90},{id:priced.id,v:0,qty:-1},{id:priced.id,v:1,qty:2},{id:0,v:0,qty:3}])');
assert.equal(run('badCart.length'),1);assert.equal(run('badCart[0].qty'),99);
run('cart=[];add(priced.id,1,1);add(priced.id,0,-5);add(priced.id,0,1.5)');assert.equal(run('cart.length'),0);
const origQuery=context.document.querySelector;
context.document.querySelector=sel=>sel==='.toast'?{textContent:'',classList:{add(){},remove(){}}}:null;
run('add(priced.id,0,1000);add(priced.id,0,2)');assert.equal(run('cart[0].qty'),99);
context.document.querySelector=origQuery;
assert(run("plantProfile(data.find(x=>x.name==='Сосна горная «PUMILIO»')).photo.type==='Фото формы'"));
assert(run("plantProfile(data.find(x=>x.name==='Бересклет крылатый Compactus')).photo.type==='Фото сорта'"));
assert(run("plantName(data.find(x=>x.name.includes('Пауль Скарлет'))).latin.startsWith('Crataegus × media')"));
assert(run("plantProfile(data.find(x=>x.name==='Туя западная «GOLDEN GLOBE»')).source.includes('conifersociety.org')"));

// A competing editor tab must not silently overwrite the stored draft.
const previous=db.get('garden_shop_draft');
db.set('garden_shop_draft',JSON.stringify({...JSON.parse(previous),offers:[]}));
assert.equal(run('saveDraft(candidate)'),false);
assert.equal(JSON.parse(db.get('garden_shop_draft')).offers.length,0);
run('editorDraft=readDraft()');
assert.equal(run('saveDraft(candidate)'),true);
assert(run("plantProfile(data.find(p=>p.name==='Сосна крючковатая «NANA»')).scope==='species'"));
assert(run("plantProfile(data.find(p=>p.name==='Гортензия древовидная «Анабель»')).photo.type==='Фото сорта'"));
assert(run("plantName(data.find(p=>p.name.includes('Ruby Annabelle'))).latin.includes('Ncha3')"));
assert(run("plantProfile(data.find(p=>p.name==='Пион « Бартзелла»')).photo.type==='Фото сорта'"));
assert(run("plantName(data.find(p=>p.name==='Пион « Бартзелла»')).latin==='Paeonia ‘Bartzella’'"));
const dom=new Map();
context.document.createElement=()=>({setAttribute(k,v){this[k]=v}});
context.document.head={append(n){if(n.rel==='canonical')dom.set('link[rel=canonical]',n);else if(n.id)dom.set('#'+n.id,n);else if(n.name)dom.set('meta[name="'+n.name+'"]',n);else if(n.property)dom.set('meta[property="'+n.property+'"]',n)}};
context.document.querySelector=sel=>dom.get(sel)??(sel==='main h1'?{textContent:'Растения'}:null);
run("updateSEO('product',new URLSearchParams('id='+data.find(p=>p.name==='Гортензия древовидная «Анабель»').id))");
let schema=JSON.parse(dom.get('#shop-seo').textContent)['@graph'][0];assert.equal(schema['@type'],'Product');assert(schema.image[0].includes('verified-annabelle'));assert(!schema.brand&&!schema.offers);
run("updateSEO('product',new URLSearchParams('id='+data.find(p=>p.name==='Сосна крючковатая «NANA»').id))");
schema=JSON.parse(dom.get('#shop-seo').textContent)['@graph'][0];assert(!schema.image,'Do not advertise a botanical example as the product image');
run("updateSEO('product',new URLSearchParams('id=0'))");
assert.equal(dom.get('meta[name="robots"]').content,'noindex, follow');
assert(JSON.parse(dom.get('#shop-seo').textContent)['@graph'].every(x=>x['@type']!=='Product'));
context.document.querySelector=origQuery;

run('cart=[{id:data.find(p=>p.price!==null).id,v:0,qty:2}]');
assert(run('checkout()').includes('WhatsApp'));
assert(run('cartPage()').includes('Корзина'));
const photos=run("Object.values(plantPhotos)");
for(const photo of photos){assert(fs.existsSync(photo.file),photo.file);assert(photo.author&&photo.terms&&photo.license&&photo.page)}
const metrics=run(`({variants:data.length,names:new Set(data.map(p=>p.name)).size,exactPhotos:Object.values(plantIndex).filter(v=>plantPhotos[v[0]].type==='Фото сорта').length,sourceDescriptions:[...new Map(data.map(p=>[p.name,p])).values()].filter(p=>plantProfile(p).source).length,speciesDescriptions:[...new Map(data.map(p=>[p.name,p])).values()].filter(p=>plantProfile(p).scope==='species').length,verifiedTaxonPhotos:Object.values(plantIndex).filter(v=>["Фото формы","Фото вида","Фото подвида"].includes(plantPhotos[v[0]].type)).length,remainingGeneral:[...new Map(data.map(p=>[p.name,p])).values()].filter(p=>plantProfile(p).scope==='general').length})`);
console.log('All route, product, comparison, callback and data integrity smoke checks passed.',metrics);
