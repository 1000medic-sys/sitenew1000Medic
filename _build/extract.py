# Extrai conteúdo do site atual (cache HTML) para data.json, sem alterar textos.
import os, re, json, sys
from bs4 import BeautifulSoup, NavigableString, Tag
CACHE = sys.argv[1]
OUT = sys.argv[2]
BASE = 'https://lp.1000medic.com.br'
ALLOWED = {'p','ul','ol','li','a','strong','b','em','i','br','h2','h3','h4','table','thead','tbody','tr','th','td','sup','sub','blockquote','dl','dt','dd','span'}

def load(name):
    with open(os.path.join(CACHE, name + '.html'), encoding='utf-8') as f:
        return BeautifulSoup(f.read(), 'html.parser')

def norm_href(h):
    if not h: return h
    if h.startswith(BASE): h = h[len(BASE):] or '/'
    return h

def clean(el):
    """HTML limpo com tags permitidas; preserva texto exatamente."""
    if isinstance(el, NavigableString):
        s = str(el)
        return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
    if not isinstance(el, Tag): return ''
    if el.name in ('script','style','svg','button','img','noscript'): return ''
    inner = ''.join(clean(c) for c in el.children)
    if el.name in ALLOWED and el.name != 'span':
        if el.name == 'a':
            href = norm_href(el.get('href'))
            return f'<a href="{href}">{inner}</a>' if href else inner
        if el.name in ('h2','h3','h4') : return f'<{el.name}>{inner.strip()}</{el.name}>'
        return f'<{el.name}>{inner}</{el.name}>'
    return inner

def text(el):
    return re.sub(r'\s+', ' ', el.get_text(' ', strip=True)).strip() if el else ''

def head(soup):
    h = {}
    h['title'] = soup.title.get_text() if soup.title else ''
    def meta(**kw):
        m = soup.find('meta', attrs=kw); return m.get('content') if m else None
    h['description'] = meta(name='description')
    h['og_title'] = meta(property='og:title'); h['og_description'] = meta(property='og:description')
    h['og_type'] = meta(property='og:type'); h['og_image'] = meta(property='og:image')
    h['og_image_alt'] = meta(property='og:image:alt')
    c = soup.find('link', rel='canonical'); h['canonical'] = c.get('href') if c else None
    r = soup.find('meta', attrs={'name':'robots'}); h['robots'] = r.get('content') if r else None
    h['jsonld'] = [s.string for s in soup.find_all('script', type='application/ld+json') if s.string]
    return h

def view_from(src, slug):
    b = os.path.basename(src)
    b = re.sub(r'-[A-Za-z0-9_-]{8}\.webp$', '', b)
    b = b[2:] if b.startswith('p-') else b
    return b

data = {'products':{}, 'lists':{}, 'blog':{}, 'pages':{}, 'heads':{}}

files = sorted(f[:-5] for f in os.listdir(CACHE) if f.endswith('.html'))
for name in files:
    soup = load(name)
    path = '/' + name.replace('__','/') if name != 'index' else '/'
    data['heads'][path] = head(soup)

# ---------- produtos ----------
for name in files:
    if not name.startswith('produto__'): continue
    slug = name.split('__',1)[1]
    soup = load(name); main = soup.find('main')
    hero = main.find('section', class_=lambda c: c and 'ficha-hero' in c)
    p = {'slug': slug}
    crumbs = [a for a in hero.find('nav').find_all('a')]
    p['category_slug'] = crumbs[-1]['href'].rsplit('/',1)[-1]; p['category_name'] = text(crumbs[-1])
    p['name'] = text(hero.find('h1')).split(' · ')[0].strip()
    for a in hero.find_all('a'):
        href = a.get('href','')
        if href.startswith('/marcas/'):
            p['brand_slug'] = href.split('/')[-1]; p['brand_name'] = text(a).replace('Marca ','',1).strip()
        if href.startswith('/especialidade/') or href.startswith('/operacao/'):
            p.setdefault('indicado', []).append({'href': href, 'label': text(a).replace('Indicado para ','',1).strip()})
    lead = hero.find('div', class_=lambda c: c and 'max-w-xl' in c)
    p['lead_html'] = clean(lead) if lead else ''
    # imagens
    imgs = []
    for im in main.find_all('img'):
        s = im.get('src','')
        if s.startswith('/assets/p-') and '-640-' not in s and s not in imgs: imgs.append(s)
    p['images'] = [{'src': s, 'view': view_from(s, slug)} for s in imgs]
    # seções
    def blocks(sec):
        out = []; h2 = sec.find('h2'); seen = set()
        for el in sec.find_all(['p','ul','ol','table','dl','h3','details']):
            if any(par in seen for par in el.parents): continue
            if el.find_parent('details') is not None and el.name != 'details': continue
            seen.add(el)
            t = text(el)
            if not t or t in ('Solicitar orçamento',): continue
            if el.name == 'p':
                out.append({'t':'p', 'html': clean(el).strip()[3:-4] if clean(el).strip().startswith('<p>') else clean(el), 'text': t})
            elif el.name in ('ul','ol'):
                out.append({'t':el.name, 'items':[clean(li)[4:-5] for li in el.find_all('li', recursive=False)]})
            elif el.name == 'details':
                q = text(el.find('summary'))
                ans = ''.join(clean(c) for c in el.children if not (isinstance(c, Tag) and c.name == 'summary'))
                out.append({'t':'faq','q':q,'a':ans.strip()})
            else:
                out.append({'t':el.name, 'html': clean(el)})
        return {'h2': text(h2), 'blocks': out}
    for sid in ('visao','ficha','perguntas'):
        sec = main.find('section', id=sid)
        p[sid] = blocks(sec) if sec else None
    # outras seções inesperadas
    p['other_ids'] = [s.get('id') for s in main.find_all('section') if s.get('id') not in (None,'visao','ficha','perguntas','assistencia')]
    data['products'][slug] = p

# card image e alt do catálogo
soup = load('produtos')
for a in soup.find('main').find_all('a', href=re.compile(r'^/produto/')):
    slug = a['href'].split('/')[-1]; im = a.find('img')
    if slug in data['products'] and im:
        data['products'][slug]['card_img'] = im['src']; data['products'][slug]['card_alt'] = im.get('alt','')

# ---------- listas ----------
for name in files:
    kind = name.split('__')[0]
    if kind not in ('produtos','marcas','especialidade','operacao') or '__' not in name: continue
    slug = name.split('__',1)[1]; soup = load(name); main = soup.find('main')
    hero = main.find('section')
    h2 = hero.find('h2')
    after = []
    for s in h2.find_all_next(string=True):
        if hero not in s.parents: break
        if s.find_parent('h2') is not None: continue
        t = s.strip()
        if t: after.append(t)
    intro = ' '.join(after)
    prods = []
    for a in main.find_all('a', href=re.compile(r'^/produto/')):
        sl = a['href'].split('/')[-1]
        if sl not in prods: prods.append(sl)
    h2s = main.find_all('h2')
    closing = clean(h2s[-1])[4:-5] if h2s else ''
    eyebrow = h2s[-1].find_previous('p') if h2s else None
    lead_title = ''
    for h in h2s[1:-1]: lead_title = text(h)
    data['lists'][f'/{kind}/{slug}'] = {'kind':kind,'slug':slug,'heading':text(h2),'intro':intro,'products':prods,
        'section_title': lead_title, 'closing_html': closing, 'closing_eyebrow': text(eyebrow) if eyebrow else ''}

# categorias agrupadas (home)
soup = load('index'); main = soup.find('main')
groups = []
for h in main.find_all(string=re.compile(r'^(Equipamentos|Insumos) Médicos$')):
    groups.append(h.strip())
cats = []
for a in main.find_all('a', href=re.compile(r'^/produtos/[a-z]')):
    t = [x.strip() for x in a.stripped_strings]
    cats.append({'slug': a['href'].split('/')[-1], 'parts': t})
data['home_categories'] = {'groups': groups, 'cats': cats}

# ---------- blog ----------
soup = load('blog'); main = soup.find('main'); posts = []
for a in main.find_all('a', href=re.compile(r'^/blog/')):
    im = a.find('img'); ps = a.find_all('p'); hh = a.find(['h2','h3'])
    posts.append({'slug': a['href'].split('/')[-1], 'title': text(hh), 'date': text(ps[0]) if ps else '', 'img': im['src'] if im else None})
data['blog']['index'] = posts
for name in files:
    if not name.startswith('blog__'): continue
    slug = name.split('__',1)[1]; soup = load(name); art = soup.find('main').find('article')
    h2 = art.find('h2'); im = art.find('img')
    body = []
    start = im if im else h2
    for el in start.find_all_next():
        if art not in el.parents: break
        if el.name in ('h2','h3','h4','p','ul','ol','table','blockquote') and not any(par.name in ('ul','ol','table','blockquote','p') for par in el.parents if art in par.parents or par is art):
            body.append(el)
    html = []
    for el in body:
        t = text(el)
        if el.name == 'h4' and t.startswith('Publicado em'): continue
        c = clean(el)
        c = re.sub(r'🔹\s*', '', c)
        html.append(c)
    data['blog'][slug] = {'title': text(h2), 'img': im['src'] if im else None, 'img_alt': im.get('alt') if im else '', 'html': '\n'.join(html)}

# ---------- páginas genéricas (legais) ----------
for name in ('politica-privacidade','termos-condicoes','codigo-de-conduta'):
    soup = load(name); main = soup.find('main'); hero = main.find('section')
    els = []
    for el in hero.find_all_next(['h2','h3','p','ul','ol','table']):
        if main not in el.parents: break
        if any(par.name in ('ul','ol','table','p') for par in el.parents if main in par.parents): continue
        if not text(el): continue
        els.append(clean(el))
    data['pages'][name] = {'heading': text(hero.find('h2')), 'html': '\n'.join(els)}

json.dump(data, open(OUT,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('produtos', len(data['products']), 'listas', len(data['lists']), 'blog', len(data['blog'])-1, 'paginas', len(data['pages']))
