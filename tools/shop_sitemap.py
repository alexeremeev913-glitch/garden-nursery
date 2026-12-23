"""Build the search-engine sitemap and crawlable links with original IDs."""
import json, re, html
from pathlib import Path
root=Path(__file__).resolve().parents[1]
src=(root/'nursery-data.js').read_text()
rows=json.loads(re.search(r'const nurseryRows\s*=\s*(.*?);\n',src,re.S)[1])
names=json.loads(re.search(r'const plantNames\s*=\s*(.*?);\n',(root/'plant-names.js').read_text(),re.S)[1])
seen=set(); links=[]
for i,row in enumerate(rows):
 cat,name,*_=row
 if (cat,name) in seen:continue
 seen.add((cat,name))
 n=names[name];links.append((10001+i,n['ru']+' ('+n['latin']+')'))
base='https://alexeremeev913-glitch.github.io/garden-nursery/'
pages=['index','catalog','professional','services','landscape','buyers','supplies','offers','blog','certificates','projects','packaging','about','contacts','delivery','reviews']
articles=json.loads((root/'shop-content.js').read_text().split('=',1)[1].strip().rstrip(';'))['articles']
urls=[p+'.html' for p in pages]+['catalog.html?cat='+c for c in dict.fromkeys(row[0] for row in rows)]+['services.html?id='+s for s in ['consultation','care','sowing','storage','delivery']]+['product.html?id='+str(i) for i,_ in links]+['blog.html?id='+a['id'] for a in articles]
(root/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+html.escape(base+u)+'</loc></url>\n' for u in urls)+'</urlset>\n')
p=root/'catalog.html'
s=p.read_text()
categories=json.loads(re.search(r'const nurseryCategories\s*=\s*(.*?);\n',src,re.S)[1])
sections=[]
for label,key in categories:
 entries=[(i,n) for i,n in links if rows[i-10001][0]==key]
 sections.append('<section><h2><a href="catalog.html?cat='+key+'">'+html.escape(label)+'</a></h2><ul>'+''.join('<li><a href="product.html?id='+str(i)+'">'+html.escape(n)+'</a></li>' for i,n in entries)+'</ul></section>')
fallback='<div id="app"><main class="wrap section static-catalog"><h1>Каталог растений «Хвойный сад»</h1><p>Размеры и цены исходного прайса 2025. Наличие уточняйте у питомника.</p>'+''.join(sections)+'</main></div>'
s=re.sub(r'<div id="app">.*?</div>(?=<script)',lambda _:fallback,s,flags=re.S)
p.write_text(s)
print(len(links),'crawlable plant links,',len(urls),'sitemap entries')
