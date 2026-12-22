import json,re,pathlib
root=pathlib.Path(__file__).resolve().parents[1]
src=(root/'plant-profiles.js').read_text()
index=json.loads(re.search(r'const plantIndex = (.*?);\n',src,re.S)[1])
photos=json.loads(re.search(r'const plantPhotos = (.*?);\n',src,re.S)[1])
# The Russian species in the price list is the primary basis for identification.
# Some photo captions describe other botanical species, so they are never used as the sole basis for a species.
taxonomy = '''
Ель обыкновенная|Picea abies
Ель колючая|Picea pungens
Ель канадская|Picea glauca
Ель сербская|Picea omorika
Ель ситхинская|Picea sitchensis
Ель Энгельмана|Picea engelmannii
Лиственница европейская|Larix decidua
Микробиота|Microbiota decussata
Можжевельник обыкновенный|Juniperus communis
Можжевельник чешуйчатый|Juniperus squamata
Можжевельник средний|Juniperus × pfitzeriana
Можжевельник виргинский|Juniperus virginiana
Можжевельник горизонтальный|Juniperus horizontalis
Можжевельник казацкий|Juniperus sabina
Можжевельник китайский|Juniperus chinensis
Можжевельник прибрежный|Juniperus conferta
Можжевельник конферта|Juniperus conferta
Можжевельник скальный|Juniperus scopulorum
Можжевельник Спартан|Juniperus chinensis
Кипарисовик тупой|Chamaecyparis obtusa
Кипарисовик нуттканский|Callitropsis nootkatensis
Пихта бальзамическая|Abies balsamea
Пихта сибирская|Abies sibirica
Пихта корейская|Abies koreana
Пихта одноцветная|Abies concolor
Пихта Нордмана|Abies nordmanniana
Сосна Банкса|Pinus banksiana
Сосна белокорая|Pinus
Сосна гибкая|Pinus flexilis
Сосна густо цветковая|Pinus densiflora
Сосна горная псевдопумилио|Pinus × pseudopumilio
Сосна горная|Pinus mugo
Сосна обыкновенная|Pinus sylvestris
Сосна крючковатая|Pinus uncinata
Сосна кедровая|Pinus
Сосна мелкоцветковая|Pinus parviflora
Сосна красная|Pinus resinosa
Сосна черная крымская|Pinus nigra subsp. pallasiana
Сосна черная|Pinus nigra
Туя западная|Thuja occidentalis
Туя складчатая|Thuja plicata
Тисс средний|Taxus × media
Тсуга канадская|Tsuga canadensis
Арония черноплодная|Aronia melanocarpa
Береза повислая|Betula pendula
Бересклет Европейский|Euonymus europaeus
Бересклет крылатый|Euonymus alatus
Вяз шершавый|Ulmus glabra
Дуб красный|Quercus rubra
Ирга Ламарка|Amelanchier × lamarckii
Каштан конский|Aesculus hippocastanum
Клен Гиннала|Acer tataricum subsp. ginnala
Клен остролистный|Acer platanoides
Клен ложноплатановый|Acer pseudoplatanus
Липа мелколистная|Tilia cordata
Лещина обыкновенная|Corylus avellana
Орех Маньчжурский|Juglans
Рябина обыкновенная|Sorbus aucuparia
Рябина сладкоплодная|Sorbus
Рябина Ария|Sorbus aria
Рябина промежуточная|Sorbus intermedia
Рябина повисла|Sorbus aucuparia
Рябина Невежинкая|Sorbus aucuparia
Сорбарония Мичурина|Aronia mitschurinii
Слива декоративная|Prunus cerasifera
Черемуха виргинская|Prunus virginiana
Черемуха «Маака»|Prunus maackii
Яблоня декоративная|Malus
Яблоня красномякотная|Malus domestica
Актинидия Коломикта|Actinidia kolomikta
Барбарис оттавский|Berberis × ottawensis
Барбарис Тунберга|Berberis thunbergii
Боярышник обыкновенный|Crataegus laevigata
Боярышник Морденский|Crataegus × mordenensis
Боярышник «Кроваво-Красный»|Crataegus sanguinea
Бузина черная|Sambucus nigra
Вейгела цветущая|Weigela florida
Виноград девичий|Parthenocissus
Гортензия древовидная|Hydrangea arborescens
Гортензия метельчатая|Hydrangea paniculata
Гортензия крупноцветковая|Hydrangea macrophylla
Дерен белый|Cornus alba
Дерен отпрысковый|Cornus sericea
Ива ломкая|Salix × fragilis
Ива пурпурная|Salix purpurea
Ива «Хакуро — Нишики»|Salix integra
Ива гибридная|Salix
Жимолость Гекрота|Lonicera × heckrottii
Жимолость приморская|Lonicera periclymenum
Калина обыкновенная|Viburnum opulus
Клематис|Clematis
Кизильник блестящий|Cotoneaster lucidus
Кизильник горизонтальный|Cotoneaster horizontalis
Лапчатка кустарниковая|Dasiphora fruticosa
Сирень Престона|Syringa × prestoniae
Сирень гиацинтовая|Syringa × hyacinthiflora
Сирень обыкновенная|Syringa vulgaris
Сирень раскидистая|Syringa pubescens subsp. patula
Сирень «Мейера Палибин»|Syringa meyeri
Сирень Мейера|Syringa meyeri
Скумпия коженная|Cotinus coggygria
Спирея Билларда|Spiraea × billardii
Спирея Вангутта|Spiraea × vanhouttei
Спирея трехлопастная|Spiraea trilobata
Спирея японская|Spiraea japonica
Спирея берёзолистная|Spiraea betulifolia
Спирея серая|Spiraea × cinerea
Снежноягодник белый|Symphoricarpos albus
Снежноягодник розовоплодный|Symphoricarpos
Стефанандра надрезалистная|Neillia incisa
Падуб|Ilex
Пахизандра верхушечная|Pachysandra terminalis
Пузыреплодник|Physocarpus opulifolius
Родедендрон|Rhododendron
Роза морщинистая|Rosa rugosa
Роза в ассортименте|Rosa
Рябинник рябинолистный|Sorbaria sorbifolia
Форзиция промежуточная|Forsythia × intermedia
Чубушник венечный|Philadelphus coronarius
Чубушник|Philadelphus
Черешня|Prunus avium
Яблоня|Malus domestica
Голубика садовая|Vaccinium
Крыжовник|Ribes uva-crispa
Смородина черная|Ribes nigrum
Смородина красная|Ribes rubrum
Смородина белая|Ribes rubrum
Смородина|Ribes
Малина|Rubus idaeus
Земляника ремонтантная|Fragaria
Земляника садовая|Fragaria × ananassa
Георгины|Dahlia
Гвоздика серовато-голубая|Dianthus gratianopolitanus
Гвоздика травянка|Dianthus deltoides
Гвоздика|Dianthus
Герань кровава красная|Geranium sanguineum
Дельфиниум|Delphinium
Бузульник зубчатый|Ligularia dentata
Бузульник Предевальского|Ligularia przewalskii
Душица обыкновенная|Origanum vulgare
Ирис болотный|Iris pseudacorus
Ирис желтый|Iris pseudacorus
Ирис бородатый|Iris
Ирис сибирский|Iris sibirica
Котовник Фассена|Nepeta × faassenii
Колокольчик «Пожарского»|Campanula poscharskyana
Кровохлебка лекарственная|Sanguisorba officinalis
Лаванда узколистная|Lavandula angustifolia
Лиатрис колосковый|Liatris spicata
Лилейник|Hemerocallis
Лилия|Lilium
Мята перечная|Mentha × piperita
Мята|Mentha
Нивянник|Leucanthemum
Очиток, седум белый|Sedum album
Очиток, седум ложный|Phedimus spurius
Очиток, седум видный|Hylotelephium spectabile
Очиток|Hylotelephium
Седум ложный|Phedimus spurius
Седум отогнутый|Petrosedum rupestre
Пион|Paeonia
Рудбекия блестящая|Rudbeckia fulgida
Рудбекия ХИРТА|Rudbeckia hirta
Тимьян Дрофлера|Thymus doerfleri
Тимьян ранний|Thymus praecox
Тимьян|Thymus
Фиалка|Viola
Флокс метельчатый|Phlox paniculata
Флокс шиловидный|Phlox subulata
Эхинацея пурпурная|Echinacea purpurea
Шнитт — лук|Allium schoenoprasum
Шалфей дубравный|Salvia nemorosa
Аквилегия|Aquilegia
Астильба Аренса|Astilbe × arendsii
Астильба японская|Astilbe japonica
Астильба Тунберга|Astilbe thunbergii
Астильба|Astilbe
Бальзамин|Impatiens
Бадан|Bergenia
Бруннера крупнолистная|Brunnera macrophylla
Вереск обыкновенный|Calluna vulgaris
Волжанка двудомная|Aruncus dioicus
Волжанка петрушколистная|Aruncus
Гейхера|Heuchera
Драцена великолепная|Dracaena
Дармера щитовидная|Darmera peltata
Живучка ползучая|Ajuga reptans
Зеленчук|Lamium galeobdolon
Купена многоцветная|Polygonatum multiflorum
Ландыш майский|Convallaria majalis
Манжетка мягкая|Alchemilla mollis
Манжетка обыкновенная|Alchemilla vulgaris
Медуница лекарственная|Pulmonaria officinalis
Примула|Primula
Роджерсия КОНСКОКАШТАНОЛИСТНАЯ|Rodgersia aesculifolia
Роджерсия подофилловая|Rodgersia podophylla
Хоста|Hosta
Овсяница сизая|Festuca glauca
Пеннисетум|Cenchrus
Колосняк песчаный|Leymus arenarius
Луговик дернистый|Deschampsia cespitosa
Молиния голубая|Molinia caerulea
Фалярис тростниковый|Phalaris arundinacea
Холкус|Holcus
'''
pairs=sorted([line.split('|') for line in taxonomy.strip().splitlines()],key=lambda x:-len(x[0]))
fixes={'BARRIE':'Barryi','BLU DIAMOND':'Blue Diamond','GLAUKA GLOBOSA':'Glauca Globosa','GLAUKA PENDULA':'Glauca Pendula','SANDERS BLUE':"Sander’s Blue",'GRIN CARPIT':'Green Carpet','HIBERNIKA':'Hibernica','ANDORRA COMPACT':'Andorra Compacta','GOLD KISSEN':'Goldkissen','BRILLLANT':'Brillant','BENJAIMIN':'Benjamin','VAREIIA':'Varella','Nigishi':'Negishi','KLEINER TURN':'Kleiner Turm','GRUNE TOWER':'Green Tower','TINY-TIM':'Tiny Tim','DEGROOT s SPIRE':"Degroot’s Spire",'HICKSI':'Hicksii','Hilli':'Hillii','Cole s Prostrate':"Cole’s Prostrate",'Younge':'Youngii','Camperdown':'Camperdownii','Faassens Black':"Faassen’s Black",'Shubert':'Schubert','Wim s Red':"Wim’s Red",'Pink Qween':'Pink Queen','Kelsi':'Kelseyi','Grefshаeim':'Grefsheim','Sparkling Shampane':'Sparkling Champagne','Candybeiie Bubblegum':'Candybelle Bubblegum','Briliancy':'Brilliancy','Dawson s White':"Dawson’s White",'ТAMARISCIFOLIA':'Tamariscifolia'}
russian={'Smaragd':'Смарагд','Brabant':'Брабант','Danica':'Даника','Mops':'Мопс','Gnom':'Гном','Acrocona':'Акрокона','Inversa':'Инверса','Blue Arrow':'Блю Эрроу','Moonglow':'Мунглоу','Barryi':'Барри','Conica':'Коника','Globosa':'Глобоза','Nidiformis':'Нидиформис','Hoopsii':'Хупси','Edith':'Эдит','Ophir':'Офир','Varella':'Варелла','Negishi':'Негиши','Little Gem':'Литл Джем','Frohburg':'Фробург','Winter Gold':'Винтер Голд','Pusch':'Пуш','Whipcord':'Випкорд','Blue Alps':'Блю Альпс','Hicksii':'Хикси','Hillii':'Хилли','Golden Globe':'Голден Глоб','Annabelle':'Анабель','Limelight':'Лаймлайт','Bobo':'Бобо','Phantom':'Фантом','Royal Red':'Роял Ред','Royalty':'Роялти'}
ru_latin={'Анабель':'Annabelle','Аурея':'Aurea','Нана':'Nana','Roseum':'Roseum','Дартс Голд':'Dart’s Gold','Литтл Девил':'Little Devil','Литтл Джокер':'Little Joker','Фастигиата':'Fastigiata','Пауль Скарлет':"Paul’s Scarlet",'Бюффон':'Buffon','Ами Шотт':'Ami Schott','Сенсация':'Sensation','Катерина Хавемейер':'Katherine Havemeyer','Моник Лемуан':'Monique Lemoine','Миссис Эдвард Хардинг':'Mrs Edward Harding','Альба':'Alba','Бартзелла':'Bartzella','Корал Сансет':'Coral Sunset','Дюшес де Немур':'Duchesse de Nemours'}
uncertain={'PERVANA','KAZEK','BLAUE KISSEN','HETS','PENDWICK','WATNONG','AGNTS','CABANENSIS NANA','CHENTRY BLUE','Eck Sensed','Бейберрри Кэндл','Вита Фаер','Orange Alf','Torch dor','Доктор Мурланд','Максимович','Миссис Жеве Эдлунд','Кенигин Вильгельмена'}
conflicts={'October Glory','Red Sanset','Eck Sensed','Dodong','Белый Марс','Титан','Гранатная','MINT TRUFFLE','MALINKI'}
extra={'Ель колючая Кейбаб':'Kaibab','Ель колючая глаука':'Glauca','Ель ситхинская Silberzwerg':'Silberzwerg','Можжевельник Спартан':'Spartan','Бересклет крылатый Compactus':'Compactus','Клен остролистный Друммонди':'Drummondii','Клен остролистный Глобозум':'Globosum','Рябина Ария Магнифика':'Magnifica','Рябина Невежинкая':'Nevezhinskaya','Вейгела цветущая Eva Rathke':'Eva Rathke','Вейгела цветущая Tango':'Tango','Жимолость Гекрота Голдфлейм':'Goldflame','Жимолость приморская Серотина':'Serotina','Сирень «Мейера Палибин»':'Palibin','Стефанандра надрезалистная Криспа':'Crispa','Ива «Хакуро — Нишики»':'Hakuro-nishiki','Герань кровава красная АЛЬБУМ':'Album','Герань кровава красная ВИЖН':'Vision','Ирис сибирский Fancy me This':'Fancy Me This','Седум ложный Dragons blood':"Dragon’s Blood",'Роджерсия подофилловая БРАУНЛАУБ':'Braunlaub','Луговик дернистый (Щучка) ГОЛДТАУ':'Goldtau','Фалярис тростниковый ПИКТА':'Picta','Молиния голубая (Molina caerulea Edith Dudzsus)':'Edith Dudszus'}
def norm(s):return s.casefold().replace('ё','е')
result={}
for raw,v in index.items():
 pair=next((p for p in pairs if norm(raw).startswith(norm(p[0]))),None)
 if not pair: print('UNMAPPED',raw);continue
 prefix,latin=pair
 name=raw
 for a,b in [('Береза','Берёза'),('Клен','Клён'),('Черемуха','Черёмуха'),(' черная',' чёрная'),(' черный',' чёрный'),('черноплодная','черноплодная'),('Дерен','Дёрен'),('густо цветковая','густоцветковая'),('Тисс','Тис'),('Нордмана','Нордмана'),('коженная','кожевенная'),('Родедендрон','Рододендрон'),('кровава красная','кроваво-красная'),('Предевальского','Пржевальского'),('Кровохлебка','Кровохлёбка'),('Невежинкая','Невежинская'),(' повисла',' повислая'),('Европейский','европейский'),('Маньчжурский','маньчжурский'),('тунберга','Тунберга'),('Коломикта','коломикта'),('Морденский','морденский'),('трехлопастная','трёхлопастная'),('КОНСКОКАШТАНОЛИСТНАЯ','конскокаштанолистная'),('АКЦИЯ!!!','(по прайсу — акция)'),('  ',' '),('глаука','Глаука')]:
  name=name.replace(a,b)
 name=name.replace('повислаяя','повислая')
 name=re.sub(r'[PpРр][aа]\s*(?=-?\d|$)', 'штамб ',name).strip()
 name=re.sub(r'\s+(СТРИЖАННАЯ|ШАР)(?=\s|$)',lambda m:' '+m[1].lower(),name)
 match=re.search('«([^»]+)»',raw)
 cv=match[1].strip() if match else ''
 special=next((v for k,v in extra.items() if raw.startswith(k)),None)
 note=''
 if cv in conflicts:
  latin=latin.split()[0];note='В прайсе обозначение вида и сорта требует сверки с этикеткой питомника.'
 if any(x in raw for x in ['Орех Маньчжурский (серый)','Сосна кедровая']):note='Вид необходимо уточнить у питомника.'
 # Use Latin cultivar epithet when exact photo metadata independently confirms it.
 label=photos[v[0]]['label']
 exact=re.search(r'‘([^’]+)’',label) if label.startswith(('Фото сорта','Хвоя сорта')) else None
 if exact and 'Spartan' not in raw and cv not in conflicts:
  candidate=exact[1]
  # Normalize names confirmed by the existing verified sources.
  if raw.startswith('Сосна белокорая') and 'MALINKI' in raw:
   candidate='Malinki'
  cvlat=candidate
 elif special:cvlat=special
 elif cv in ru_latin:cvlat=ru_latin[cv]
 elif cv and re.fullmatch(r"[A-Za-zÀ-ž0-9 .’'/-]+",fixes.get(cv,cv)) and cv not in uncertain:cvlat=fixes.get(cv,cv)
 else:cvlat=''
 if cvlat and cvlat.isupper():cvlat=cvlat.title()
 if cvlat in ['Blue Diamond','Glauca Globosa','Glauca Pendula','Winter Gold','Green Carpet','Goldkissen','Blue Arrow','Sander’s Blue']:pass
 if cv in uncertain or cv in conflicts:cvlat='';note=note or 'Написание сорта сохранено по прайсу; требуется подтверждение питомника.'
 if cv in ['ЧУПА-ЧУПС','ШАРОВИДНАЯ','Сине — фиолетовый','Кроваво-Красный','BARBATA NANA']:cvlat=''
 if 'BRABANT ЧУПА-ЧУПС' in raw:cvlat='Brabant'
 if 'Спартан' in raw:cvlat='Spartan'
 if cv in ['PUMILIO','UNCINATA']:
  if cv=='PUMILIO':latin='Pinus mugo var. pumilio'
  else:latin='Pinus uncinata'
  cvlat=''
 if raw.startswith('Ель колючая Кейбаб'):cvlat='';note='Кейбаб — обозначение происхождения посадочного материала.'
 if raw.startswith('Ель колючая глаука'):cvlat='';latin='Picea pungens Glauca Group'
 if raw.startswith('Молиния голубая'):name='Молиния голубая «Эдит Дудзус»'
 if raw.startswith('Сосна белокорая') and 'MALINKI' in raw:latin='Pinus heldreichii';name='Сосна Гельдрейха «Малинки»';cvlat='Malinki';note='В исходном прайсе — «сосна белокорая».'
 if raw.startswith('Сосна белокорая') and 'MINT TRUFFLE' in raw:latin='Pinus';note='Вид сорта необходимо уточнить у питомника.'
 if cv and cvlat and match and cv not in conflicts:
  display=russian.get(cvlat,cvlat)
  if 'ЧУПА' not in match[1] and cv not in ('Кроваво-Красный','ШАРОВИДНАЯ'):name=name.replace(match[0],'«'+display+'»',1)
 if len(latin.split())==1 and not note:note='В прайсе указан род или ассортимент; точный вид уточняется.'
 if cv and not cvlat and not note and not re.search('[а-яА-ЯёЁ]',cv):note='Обозначение сорта в прайсе требует уточнения.'
 if cvlat and not note or (cvlat and cv not in conflicts and 'В исходном' in note):latin+=f' ‘{cvlat}’'
 result[raw]={'ru':name,'latin':latin}
 if note:result[raw]['note']=note
 if v[0] not in photos:raise RuntimeError(raw)
assert len(result)==len(index),(len(result),len(index))
(root/'plant-names.js').write_text('const plantNames = '+json.dumps(result,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
print('names',len(result),'notes',sum('note' in v for v in result.values()))
