"""Collect concise factual growing-condition fields from exact-title NC State
Extension profiles. Cultivar matches are explicit; species facts never imply
the adult dimensions or hardiness of a particular cultivar."""
import concurrent.futures as cf, json, re, subprocess, pathlib, unicodedata, time
from lxml import html
ROOT=pathlib.Path(__file__).resolve().parents[1]
NAMES=json.loads((ROOT/'plant-names.js').read_text().split('=',1)[1].strip().rstrip(';'))
BASE='https://plants.ces.ncsu.edu/plants/'
def key(x):
 return re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',x).casefold().replace('×',' ').replace('’',"'")).strip()
def slug(x):return '-'.join(key(x).split())
def clean(x):return ' '.join(x.split())
def lookup(name):
 url=BASE+slug(name)+'/'
 try:
  p=subprocess.run(['curl','-fLsS','--max-time','11','--retry','0',url],capture_output=True,check=True)
  root=html.fromstring(p.stdout); heading=root.xpath('//h1[1]')[0]
  for small in heading.xpath('.//small'):small.drop_tree()
  title=clean(heading.text_content())
  if key(name)!=key(title):return name,None
  fields={}
  for dt in root.xpath('//dt'):
   label=clean(dt.text_content()).rstrip(':')
   if label not in ['Light','Soil Texture','Soil pH','Soil Drainage','Habit/Form','Growth Rate','Flower Bloom Time','Woody Plant Leaf Characteristics','Plant Type']:continue
   values=[];cur=dt.getnext()
   while cur is not None and cur.tag=='dd':
    values.append(clean(cur.text_content()));cur=cur.getnext()
   if values:fields[label]=list(dict.fromkeys(values))
  if not fields.get('Light') and not fields.get('Soil Drainage'):return name,None
  return name,{'title':title,'source':url,'fields':fields}
 except Exception:return name,None
species=sorted({v['latin'].split(' ‘')[0] for v in NAMES.values() if v['latin']!='Вид уточняется'})
cultivars=sorted({v['latin'] for v in NAMES.values() if '‘' in v['latin']})
# Source pages can fail or have different headings; only exact heading matches are retained.
# Start with all species/genus names, then the 80 most represented cultivar names.
from collections import Counter
pop=Counter(v['latin'] for v in NAMES.values())
todo=species+sorted(cultivars,key=lambda x:(-pop[x],x))[:80]
out={}
for i in range(0,len(todo),12):
 with cf.ThreadPoolExecutor(max_workers=6) as pool:
  for name,value in pool.map(lookup,todo[i:i+12]):
   if value:out[name]=value
 print(f'{min(i+12,len(todo))}/{len(todo)} checked; {len(out)} exact matches',flush=True)
 (ROOT/'care-evidence.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
