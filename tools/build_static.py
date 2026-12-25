"""Prepare useful HTML metadata and navigation before client JavaScript loads.
No new commercial claims; product cards remain on the existing route.
"""
from pathlib import Path
from html import escape
import re
root=Path(__file__).resolve().parents[1]
base='https://alexeremeev913-glitch.github.io/garden-nursery/'
pages={
 'index':('Питомник растений в Мытищах','Хвойные и лиственные растения, кустарники и многолетники. Подбор посадочного материала, консультации и доставка по согласованию.',['catalog','services','professional','contacts']),
 'catalog':('Каталог растений','Хвойные, лиственные, плодовые растения, многолетники и декоративные травы. Размеры, фасовки и цены из прайса питомника за 2025 год.',['packaging','buyers','supplies']),
 'product':('Карточка растения','Выберите растение в каталоге. Сравните размеры, фасовку, цену из прайса и условия выращивания.',['catalog','packaging','buyers']),
 'professional':('Профессиональным клиентам','Комплектация растений для застройщиков, ландшафтных компаний, оптовиков и постоянных покупателей. Индивидуальное коммерческое предложение.',['catalog','services','contacts']),
 'services':('Услуги питомника','Ландшафтный дизайн, консультация агронома, сезонный уход, подзимний посев, хранение и доставка растений.',['landscape','services.html?id=consultation','services.html?id=care','services.html?id=sowing','services.html?id=storage','services.html?id=delivery','contacts']),
 'landscape':('Ландшафтный дизайн','Обсуждение будущего сада, подбор растений и согласование состава ландшафтных работ.',['projects','catalog','contacts']),
 'buyers':('Как купить растения','Выберите растения, добавьте нужные размеры в корзину и запросите звонок менеджера в WhatsApp. Оплата на сайте не производится.',['catalog','cart','delivery','contacts']),
 'supplies':('Грунты и удобрения','Грунты, субстраты, удобрения и материалы для ухода за растениями. Наличие и стоимость уточняются у менеджера.',['catalog','blog','contacts']),
 'offers':('Акции и специальные предложения','Раздел для актуальных акций и сезонных подборок. Подтверждённые условия и оптовые предложения уточняйте у питомника.',['catalog','professional','contacts']),
 'blog':('Полезные статьи о саде','Рекомендации по посадке, освещению, уходу, почве, обрезке и выбору растений с источниками.',['catalog','packaging','services']),
 'certificates':('Подарочные сертификаты','Запрос подарочного сертификата: номинал, печатный или электронный формат. Срок действия, оплату и выдачу подтверждает менеджер.',['catalog','buyers','contacts']),
 'projects':('Наши работы и фотогалерея','Демонстрационный сад питомника. Реализованные клиентские проекты будут добавлены после подтверждения фотографий владельцем.',['landscape','about','contacts']),
 'packaging':('Фасовка и размеры растений','Пояснения C, P, WRB, RB, BR, размеров штамба и кроны. Неоднозначные коды из прайса уточняются у питомника.',['catalog','delivery','services']),
 'about':('О питомнике «Хвойный сад»','Садовый центр в Мытищах с демонстрационными посадками и коллекциями растений; работает с 2010 года.',['catalog','projects','contacts']),
 'contacts':('Контакты и адрес питомника','Мытищи, экспоцентр растений «Дружба», линия А, экспозиция 2а. Телефон +7 977 923-55-23.',['about','delivery','buyers']),
 'delivery':('Доставка и оплата','Получение растений, самовывоз в Мытищах и согласование доставки по России. Стоимость, наличие и оплату подтверждает менеджер.',['packaging','buyers','contacts']),
 'reviews':('Отзывы о питомнике','Отзывы и впечатления посетителей садового центра.',['about','contacts']),
 'admin':('Управление контентом','Редактор черновиков, статей, проектов, акций и сопутствующих товаров. Для серверной публикации требуется настроенный PHP-хостинг.',['index']),
 'cart':('Корзина','Выбранные растения, предварительные суммы и заявка на обратный звонок.',['catalog','buyers']),
 'checkout':('Оформление заявки','Заявка на обратный звонок; оплата на сайте не производится.',['catalog','cart','contacts']),
 'favorites':('Избранное','Сохранённые растения на этом устройстве.',['catalog'])
}
labels={'services.html?id=consultation':'Консультация агронома','services.html?id=care':'Сезонное обслуживание','services.html?id=sowing':'Подзимний посев','services.html?id=storage':'Хранение растений','services.html?id=delivery':'Доставка растений'}
for page,(title,desc,links) in pages.items():
 p=root/(page+'.html');s=p.read_text()
 s=re.sub(r'<title>.*?</title>',lambda _: '<title>'+escape(title)+' — Хвойный сад</title>',s,count=1,flags=re.S)
 s=re.sub(r'<meta name="description" content="[^"]*">',lambda _: '<meta name="description" content="'+escape(desc,quote=True)+'">',s,count=1)
 # Build metadata without implying a generic canonical for query-driven detail pages.
 s=re.sub(r'<meta (?:property="og:[^"]+"|name="robots")[^>]*>','',s)
 s=re.sub(r'<link rel="canonical"[^>]*>','',s)
 noindex=page in {'admin','cart','checkout','favorites'}
 tags='<meta name="robots" content="'+('noindex, follow' if noindex else 'index, follow')+'">'
 tags+='<meta property="og:title" content="'+escape(title+' — Хвойный сад',quote=True)+'"><meta property="og:description" content="'+escape(desc,quote=True)+'"><meta property="og:type" content="website"><meta property="og:image" content="'+base+'assets/nursery/47.webp">'
 if page not in {'product','services','catalog','blog','supplies','offers','projects','professional'} and not noindex:tags+='<link rel="canonical" href="'+base+page+'.html">'
 s=s.replace('</head>',tags+'</head>',1)
 if page!='catalog':
  nav=''.join('<li><a href="'+escape(l if '.html?' in l else l+'.html',quote=True)+'">'+escape(labels.get(l,pages.get(l,('Перейти',))[0]))+'</a></li>' for l in links)
  body='<div id="app"><main class="wrap section static-fallback"><h1>'+escape(title)+'</h1><p>'+escape(desc)+'</p><nav aria-label="Разделы сайта"><ul>'+nav+'</ul></nav><noscript><p>Для фильтров каталога, сравнения растений, форм и корзины включите JavaScript. Позвонить: <a href="tel:+79779235523">+7 (977) 923-55-23</a>.</p></noscript></main></div>'
  s=re.sub(r'<div id="app">.*?</div>(?=<script)',lambda _:body,s,flags=re.S)
 for from_,to in [('premium.css?v=6','premium.css?v=7'),('premium.js?v=5','premium.js?v=6'),('app.js?v=25','app.js?v=26'),('plant-profiles.js?v=20261222','plant-profiles.js?v=20261223'),('plant-names.js?v=2','plant-names.js?v=3'),('plant-care.js?v=1','plant-care.js?v=2'),('premium.css?v=7', 'premium.css?v=8'),('premium.js?v=6', 'premium.js?v=7'),('app.js?v=26', 'app.js?v=27'),('shop.js?v=3', 'shop.js?v=4'),('plant-profiles.js?v=20261223', 'plant-profiles.js?v=20261223b'),('plant-care.js?v=2', 'plant-care.js?v=3'),('premium.css?v=8','premium.css?v=9'),('premium.js?v=7','premium.js?v=8'),('app.js?v=27','app.js?v=28'),('shop.js?v=4','shop.js?v=5'),('plant-profiles.js?v=20261223b','plant-profiles.js?v=20261223c'),('plant-care.js?v=3','plant-care.js?v=4'),('plant-names.js?v=3','plant-names.js?v=4'),('premium.js?v=8','premium.js?v=9'),('plant-profiles.js?v=20261223c','plant-profiles.js?v=20261223d'),('plant-care.js?v=4','plant-care.js?v=5'),('plant-names.js?v=4','plant-names.js?v=5'),('premium.css?v=9','premium.css?v=10'),('app.js?v=28','app.js?v=29')]:s=s.replace(from_+'"',to+'"')
 p.write_text(s)
print('Prepared metadata and fallback content:',len(pages),'pages')
