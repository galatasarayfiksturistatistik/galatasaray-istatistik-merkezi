import urllib.request, urllib.parse, xml.etree.ElementTree as ET, json, pathlib, datetime
# Public news index: only official Galatasaray article links are displayed.
queries=['futbol','kadın futbol','erkek voleybol','kadın voleybol','erkek basketbol','kadın basketbol','tekerlekli sandalye basketbol']
out=[]
for q in queries:
    url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':'site:galatasaray.org '+q+' maç','hl':'tr','gl':'TR','ceid':'TR:tr'})
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=25) as r: root=ET.fromstring(r.read())
        for item in root.findall('.//item')[:12]:
            title=item.findtext('title','')
            source=item.find('source')
            if source is None or not (source.get('url','').rstrip('/') in ['https://www.galatasaray.org','https://galatasaray.org']): continue
            link=item.findtext('link','')
            if title and link.startswith('https://news.google.com/'):
                out.append({'branch':q,'title':title,'url':link,'date':item.findtext('pubDate','')})
    except Exception as e: print(q,str(e))
if not out: raise SystemExit('No results; keep existing news')
pathlib.Path('news.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
