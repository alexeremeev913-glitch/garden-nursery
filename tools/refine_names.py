"""Targeted catalog-name review, retaining original strings as lookup keys.
Conflicting price-list labels remain explicitly unconfirmed."""
import json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
p=root/'plant-names.js'
d=json.loads(p.read_text().split('=',1)[1].strip().rstrip(';'))
changes={
 'Сосна белокорая «MALINKI»':('Сосна Гельдрейха «Малинк»','Pinus heldreichii ‘Malink’','В прайсе — «сосна белокорая Malinki». RHS приводит Malinki как синоним; принятое название Malink.','https://www.rhs.org.uk/plants/60494/pinus-heldreichii-malink/details'),
 'Сосна белокорая «MINT TRUFFLE»':('Сосна Гельдрейха «Минт Трафл»','Pinus heldreichii ‘Mint Truffle’','В исходном прайсе — «сосна белокорая». Сорт и название сверены с American Conifer Society.','https://conifersociety.org/conifers/pinus-heldreichii-mint-truffle'),
 'Ель Энгельмана «PERVANA»':('Ель Энгельмана «Перванa»','Picea engelmannii ‘Pervana’','Сорт традиционно относят к P. engelmannii; ботанический справочник также рассматривает его как P. mexicana. Сохранена идентификация из прайса.','https://www.treesandshrubsonline.org/articles/picea/picea-mexicana'),
 'Сосна обыкновенная «CHENTRY BLUE»':('Сосна обыкновенная «Чантри Блю»','Pinus sylvestris ‘Chantry Blue’','В прайсе написано Chentry Blue; справочник RHS использует Chantry Blue. Сверьте с этикеткой питомника.','https://www.rhs.org.uk/plants/84553/pinus-sylvestris-chantry-blue/details'),
 'Клен остролистный «October Glory»':('Клён остролистный «October Glory»','Acer','RHS указывает сорт October Glory у клёна красного (Acer rubrum), а прайс относит его к остролистному. Вид и этикетку необходимо подтвердить.','https://www.rhs.org.uk/plants/97324/acer-rubrum-october-glory/details'),
 'Клен остролистный «Red Sanset»':('Клён остролистный «Red Sanset»','Acer','Возможная идентификация — Acer rubrum Red Sunset (Franksred). В прайсе другое видовое название; подтвердите этикетку.','https://www.rhs.org.uk/plants/acer/larger'),
 'Клен ложноплатановый «Eck Sensed»':('Клён ложноплатановый «Eck Sensed»','Acer','Вероятный вариант названия — Acer pseudoplatanus f. variegatum Esk Sunset. Нужна сверка этикетки; название из прайса пока сохранено.','https://www.rhs.org.uk/plants/175032/acer-pseudoplatanus-f-variegatum-esk-sunset-v/details'),
 'Можжевельник казацкий «HETS»':('Можжевельник казацкий «HETS»','Juniperus','Возможная идентификация — Juniperus × pfitzeriana Hetzii. В прайсе указан казацкий можжевельник, поэтому вид требует сверки.','https://hgic.clemson.edu/factsheet/juniper/'),
 'Рябина обыкновенная «Dodong»':('Рябина обыкновенная «Dodong»','Sorbus','RHS относит Dodong к Sorbus ulleungensis (синоним Sorbus commixta Dodong). В прайсе указана рябина обыкновенная; уточнить этикетку.','https://www.rhs.org.uk/plants/354867/sorbus-ulleungensis-dodong/details')
}
for raw,(ru,latin,note,source) in changes.items():
 if raw in d:d[raw]={'ru':ru.replace('Перванa','Первана'),'latin':latin,'note':note,'source':source}
for raw,reviewed in json.loads((root/'name-evidence.json').read_text()).items():
 if raw in d:d[raw]=reviewed
p.write_text('const plantNames = '+json.dumps(d,ensure_ascii=False,separators=(',',':'))+';\n')
print('Refined',sum(k in d for k in changes),'names')
profile=root/'plant-profiles.js';s=profile.read_text()
m=re.search(r'const plantIndex = (.*?);\n',s,re.S);i=json.loads(m[1])
for raw,desc,source in [
 ('Сосна белокорая «MALINKI»','Компактная сосна с плотным ветвлением, тёмно-зелёной хвоей и пирамидальным силуэтом. В справочниках встречается название Malink.','https://conifersociety.org/conifers/pinus-heldreichii-malink/'),
 ('Сосна белокорая «MINT TRUFFLE»','Густая зелёная хвоя покрывает побеги; ветви слегка загибаются внутрь, формируя широкий каплевидный силуэт. Подходит для выразительного хвойного акцента.','https://conifersociety.org/conifers/pinus-heldreichii-mint-truffle'),
 ('Ель Энгельмана «PERVANA»','Вертикальная форма с отчётливо голубоватой хвоей. Принадлежность к виду обсуждается ботаническими источниками; название из прайса сохранено с пояснением.','https://www.treesandshrubsonline.org/articles/picea/picea-mexicana')]:
 if raw in i:i[raw]=[i[raw][0],desc,source]
s=s[:m.start(1)]+json.dumps(i,ensure_ascii=False,separators=(',',':'))+s[m.end(1):];profile.write_text(s)
