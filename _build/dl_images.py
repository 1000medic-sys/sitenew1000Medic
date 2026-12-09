import json, os, sys, urllib.request, concurrent.futures as cf
B = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(B,'data.json'),encoding='utf-8'))
urls = set(['/assets/logo-CfLPoetw.webp','/__l5e/assets-v1/29444358-73b6-4f68-a014-dbac4b19d171/logo-1000medic-mono.png','/assets/sobre-CQXJJQeA.webp','/assets/servicos-DSJ9bfn9.webp','/__l5e/assets-v1/9e923acc-648f-4cee-9cfc-ad86af48fc46/fundo-vitrine-1.webp'])
for p in d['products'].values():
    for im in p['images']: urls.add(im['src'])
    if p.get('card_img'): urls.add(p['card_img'])
for k,v in d['blog'].items():
    if k!='index' and v.get('img'): urls.add(v['img'])
for v in d['blog']['index']:
    if v.get('img'): urls.add(v['img'])
def get(u):
    fn = os.path.join(B,'src_img','site',os.path.basename(u))
    if os.path.exists(fn): return 0
    r = urllib.request.Request('https://lp.1000medic.com.br'+u, headers={'User-Agent':'Mozilla/5.0'})
    open(fn,'wb').write(urllib.request.urlopen(r,timeout=60).read()); return 1
with cf.ThreadPoolExecutor(8) as ex: n = sum(ex.map(get, sorted(urls)))
print('baixadas', n, 'total', len(urls))
