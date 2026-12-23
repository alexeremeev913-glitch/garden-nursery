"""Translate verified structured attributes into concise store guidance."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
e=json.load(open(root/'care-evidence.json'))
fields={
 'Soil Texture':('soil',{'Loam (Silt)':'суглинок','Sand':'песчаная','Clay':'глинистая','High Organic Matter':'богатая органикой','Shallow Rocky':'каменистая'}),
 'Soil pH':('ph',{'Neutral (6.0-8.0)':'вблизи нейтральной','Acid (<6.0)':'кислая','Alkaline (>8.0)':'щелочная'}),
 'Soil Drainage':('drainage',{'Good Drainage':'хороший дренаж','Moist':'умеренно влажная','Occasionally Dry':'периодически сухая','Occasionally Wet':'периодически влажная','Very Dry':'очень сухая','Occasional Flooding':'переносит временное затопление','Frequent Standing Water':'переносит стоячую воду'}),
 'Habit/Form':('habit',{'Erect':'прямостоячая','Spreading':'раскидистая','Dense':'плотная','Rounded':'округлая','Clumping':'куртинная','Pyramidal':'пирамидальная','Mounding':'подушковидная','Multi-stemmed':'многоствольная','Horizontal':'горизонтальная','Arching':'дуговидная','Conical':'коническая','Open':'ажурная','Creeping':'стелющаяся','Columnar':'колонновидная','Irregular':'неправильная','Broad':'широкая','Prostrate':'стелющаяся','Oval':'овальная','Climbing':'вьющаяся','Multi-trunked':'многоствольная','Weeping':'плакучая','Ascending':'восходящая','Cascading':'каскадная','Vase':'вазовидная'}),
 'Growth Rate':('growth',{'Medium':'умеренный','Rapid':'быстрый','Slow':'медленный'}),
 'Flower Bloom Time':('bloom',{'Spring':'весна','Summer':'лето','Fall':'осень','Winter':'зима'})
}
d={}
for key,v in e.items():
 f=v['fields'];r={'source':v['source'],'sourceLabel':'NC State Extension','name':v['title']}
 light=f.get('Light',[]);k=[]
 if any(s.startswith('Full sun') for s in light):k.append('sun')
 if any(s.startswith(('Partial Shade','Dappled Sunlight')) for s in light):k.append('part')
 if any(s.startswith('Deep shade') for s in light):k.append('shade')
 if k:r['lightKeys']=k;r['light']=' / '.join({'sun':'Солнце','part':'полутень','shade':'тень'}[x] for x in k)
 for name,(target,mapping) in fields.items():
  values=list(dict.fromkeys(mapping[x] for x in f.get(name,[]) if x in mapping))
  if target=='bloom' and key.startswith(('Abies','Picea','Pinus','Juniperus','Thuja','Taxus','Larix','Tsuga','Chamaecyparis','Microbiota','Pseudotsuga','Callitropsis')):continue
  if values:r[target]=', '.join(values).capitalize()
 if len(r)>3:d[key]=r
# Checked cultivar profiles from Royal Horticultural Society and American Conifer Society.
d['Thuja occidentalis ‘Smaragd’']={'name':'Thuja occidentalis ‘Smaragd’','source':'https://www.rhs.org.uk/plants/75683/thuja-occidentalis-smaragd/details','sourceLabel':'Royal Horticultural Society','light':'Солнце','lightKeys':['sun'],'drainage':'Влажная, хорошо дренированная','habit':'Коническая','growth':'Медленный'}
d['Thuja occidentalis ‘Danica’']={'name':'Thuja occidentalis ‘Danica’','source':'https://www.rhs.org.uk/plants/68725/thuja-occidentalis-danica/details','sourceLabel':'Royal Horticultural Society','habit':'Плотная, шаровидная','growth':'Медленный'}
d['Pinus heldreichii ‘Mint Truffle’']={'name':'Pinus heldreichii ‘Mint Truffle’','source':'https://conifersociety.org/conifers/pinus-heldreichii-mint-truffle','sourceLabel':'American Conifer Society','habit':'Широкая вертикальная, овальная','growth':'Умеренный'}
d['Pinus heldreichii ‘Malink’']={'name':'Pinus heldreichii ‘Malink’','source':'https://conifersociety.org/conifers/pinus-heldreichii-malink/','sourceLabel':'American Conifer Society','habit':'Плотная, пирамидальная'}
for latin, entry in json.loads((root/'cultivar-evidence.json').read_text()).items():
 d[latin]=entry['care']
(root/'plant-care.js').write_text('const plantCareData = '+json.dumps(d,ensure_ascii=False,separators=(',',':'))+';\n')
names=json.loads((root/'plant-names.js').read_text().split('=',1)[1].strip().rstrip(';'))
print('verified care profiles',len(d),'covered plant names',sum(v['latin'] in d or v['latin'].split(' ‘')[0] in d for v in names.values()),'exact cultivar records',sum('‘' in n for n in d))
