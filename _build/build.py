# -*- coding: utf-8 -*-
"""
Gerador do novo site 1000Medic.
  python build.py preview   -> ../site            (links relativos, abre direto no navegador e no artifact)
  python build.py prod      -> ../site-producao   (URLs limpas /produto/slug, para publicar no domínio)
Textos de produtos, títulos, descrições e JSON-LD vêm do site atual (data.json) sem alteração.
"""
import hashlib, json, os, re, sys, shutil, posixpath, html as H, datetime
from PIL import Image, ImageChops

MODE = sys.argv[1] if len(sys.argv) > 1 else 'preview'
B = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(B), 'site' if MODE == 'preview' else 'site-producao')
DOMAIN = 'https://lp.1000medic.com.br'
D = json.load(open(os.path.join(B, 'data.json'), encoding='utf-8'))
P = D['products']; L = D['lists']; HEADS = D['heads']

# Galeria: só as fotos do próprio produto. A extração do site atual pegou também as fotos da seção
# "Na mesma categoria" (os produtos vizinhos) e, no RT12200, as fotos de outros extensores que o site
# atual mostra na galeria (incluindo o RT12020, que não está no catálogo). As fotos valem pelo nome do
# arquivo, que começa pelo nome do produto; abaixo, os produtos cujo arquivo tem outro nome.
FOTO_DE = {'bomba-injetora-contraste-sinomri-bp': ('bomba-injetora-contraste-sinomri-ap-bp',),
           'bomba-infusao-veterinaria-sn-50c6': ('bomba-infusao-veterinaria-sn-50c6vet',),
           'extensor-de-alta-pressao': ('cap120_extensor_de_alta_pressao',)}
for _slug, _prod in P.items():
    _prod['images'] = [im for im in _prod['images'] if im['view'].startswith((_slug,) + FOTO_DE.get(_slug, ()))]
TODAY = datetime.date.today().isoformat()
WA = '5546999091114'
# Contato desligado na versão de apresentação: formulários não enviam e WhatsApp, e-mail e
# telefone aparecem sem link. Para religar (no lançamento, com o CRM ligado), troque para True.
CONTATO_ATIVO = False
OFF_TIP = 'Desativado nesta versão de apresentação'

# Títulos e descrições do site atual que chegaram cortados no meio da palavra, com "…" ou com
# palavra solta no fim ("Confiabilidade e"). Aqui vão completos, com as mesmas palavras-chave.
SEO_TITLE = {
 '/especialidade/anestesia-e-ventilacao': 'Anestesia e Ventilação: aparelhos de anestesia e capnografia',
 '/especialidade/hemodinamica-e-angiografia': 'Hemodinâmica e Angiografia: injetoras, seringas e extensores',
 '/especialidade/imagem-e-diagnostico': 'Imagem e Diagnóstico: injetoras, contrastes e ultrassom',
 '/especialidade/nutricao-e-terapia-enteral': 'Nutrição e Terapia Enteral: bomba de infusão | 1000Medic',
 '/especialidade/terapia-intensiva-e-monitorizacao': 'Terapia Intensiva e Monitorização: monitores e bombas',
 '/operacao/clinicas-de-imagem-e-radiologia': 'Clínicas de Imagem e Radiologia: injetoras e contrastes',
 '/operacao/consultorios-e-clinicas-medicas': 'Consultórios e Clínicas Médicas: monitores multiparâmetros',
 '/operacao/utis-e-terapia-intensiva': 'UTIs e Terapia Intensiva: monitores, bombas e capnografia',
 '/marcas/1000medic': 'Produtos da marca 1000Medic com assistência técnica',
 '/marcas/ge-healthcare': 'Produtos GE HealthCare com distribuição | 1000Medic',
 '/produto/monitor-multiparametro-n1012': 'Monitor Multiparâmetro N1012 | 1000Medic',
 '/produto/protetor-auricular': 'Protetor Auricular 1000Medic: proteção auditiva confortável',
 '/produto/sensor-de-capnografia-mainstream': 'Sensor de Capnografia Mainstream para EtCO₂ | 1000Medic',
 '/produto/seringa-angiografica-injetora-de-contrastes-tomografia': 'Seringa Angiográfica para Tomografia Sino MDT | 1000Medic',
 '/produto/seringa-angiografica-para-ressonancia-rm': 'Seringa Angiográfica RM Sino MDT para injetoras | 1000Medic',
 '/blog/a-importancia-da-bomba-injetora-de-contraste-em-exames-de-diagnostico-por-imagem': 'A Importância da Bomba Injetora de Contraste em Exames de Imagem',
 '/blog/ciclo-de-vida-dos-equipamentos-medicos-guia-completo-para-clinicas-e-hospitais': 'Ciclo de Vida dos Equipamentos Médicos: Guia para Clínicas',
 '/blog/como-as-bombas-de-infusao-aumentam-o-padrao-de-cuidados-ao-paciente': 'Como as Bombas de Infusão aumentam o padrão de cuidados ao paciente',
 '/blog/como-economizar-contraste-em-exames-de-tomografia-e-ressonancia': 'Como Economizar Contraste em Exames de Tomografia e Ressonância',
 '/blog/como-escolher-o-monitor-multiparametrico-ideal-para-sua-clinica': 'Como Escolher o Monitor Multiparamétrico Ideal para Sua Clínica',
 '/blog/comodato-de-bombas-injetoras-de-contraste-como-funciona-e-seus-beneficios': 'Comodato de bombas injetoras de contraste: como funciona',
 '/blog/planejamento-de-compras-hospitalares-2026': 'Planejamento de compras hospitalares 2026: como reduzir custos',
 '/blog/tendencias-em-tecnologia-medica-para-2026': 'Tendências em tecnologia médica para 2026 | 1000Medic',
}
SEO_DESC = {
 '/especialidade/imagem-e-diagnostico': 'Injetoras de contraste, ultrassons, contrastes, seringas, extensores e filmes para radiologia, tomografia, ressonância e hemodinâmica.',
 '/operacao/hospitais': 'Aparelhos de anestesia, monitores, capnografia e bombas de infusão para hospitais, com instalação, suporte técnico e treinamentos da 1000Medic.',
 '/produtos': 'Catálogo 1000Medic: injetoras de contraste, contrastes, seringas, extensores, monitores, anestesia, bombas de infusão, ultrassom, raio-X e EPI.',
 '/produto/aparelho-de-ultrassom-apogee-6300': 'Ultrassom Apogee 6300 da SIUI com monitor de 23", tela touch de 13,3", cinco conectores de sonda, plataforma Realview e cardíaco especializado.',
}
# Categorias sem produto publicado: saem do Google e levam o visitante à categoria mais próxima.
EMPTY_TO = {'monitores-medicos': '/produtos/monitores-multiparametros', 'impressoras': '/produtos/filmes-radiologicos', 'materiais-hospitalares': '/produtos'}
# Título da seção "outros produtos" na página de produto, por categoria.
OUTROS = {'injetoras-de-contraste': 'Outras injetoras de contraste', 'monitores-multiparametros': 'Outros monitores multiparâmetros',
          'aparelho-de-anestesia': 'Outros aparelhos de anestesia', 'bomba-de-infusao': 'Outras bombas de infusão',
          'ultrassom': 'Outros aparelhos de ultrassom', 'caixa-aquecedora': 'Outras caixas aquecedoras', 'raio-x': 'Outros aparelhos de raio-X',
          'capnografias': 'Outros sensores de capnografia', 'contrastes': 'Outros contrastes', 'extensores': 'Outros extensores',
          'seringas': 'Outras seringas angiográficas', 'protetor-de-sonda': 'Outros protetores de sonda', 'epi': 'Outros EPIs',
          'filmes-radiologicos': 'Outros filmes radiológicos'}
# especialidades e operações: a descrição do site atual para no meio da palavra; usa a frase de abertura da página
for _path, _d in L.items():
    _desc = (HEADS.get(_path, {}).get('description') or '').strip()
    if _d['kind'] in ('especialidade', 'operacao') and _path not in SEO_DESC and not re.search(r'[.!?]$', _desc):
        _s = ' Orçamento e assistência técnica com a 1000Medic.'
        SEO_DESC[_path] = _d['intro'] + (_s if len(_d['intro'] + _s) <= 158 else '')

esc =lambda s: H.escape(str(s or ''), quote=True)

# ------------------------------------------------------------------ caminhos
def file_of(path):
    path = path.split('#')[0]
    return 'index.html' if path in ('', '/') else path.strip('/') + '/index.html'

CUR = {'file': 'index.html'}
def u(path):
    """link interno"""
    frag = ''
    if '#' in path: path, frag = path.split('#', 1); frag = '#' + frag
    if path == '' : return frag
    if MODE == 'prod': return (path or '/') + frag
    rel = posixpath.relpath(file_of(path), posixpath.dirname(CUR['file']) or '.')
    return rel + frag
VER = {}  # versão (hash) de site.css, site.js e search.js: o navegador baixa de novo quando o arquivo muda
def a(path):
    """asset"""
    v = '?v=' + VER[path] if path in VER else ''
    if MODE == 'prod': return '/assets/' + path + v
    return posixpath.relpath('assets/' + path, posixpath.dirname(CUR['file']) or '.') + v
def root_prefix():
    if MODE == 'prod': return '/'
    d = posixpath.dirname(CUR['file'])
    return '' if not d else '../' * (d.count('/') + 1)

def fix_links(html):
    """reescreve href="/..." internos do conteúdo extraído"""
    def rep(m):
        h = m.group(1)
        if h.startswith('/') and not h.startswith('//'): return f'href="{u(h)}"'
        return m.group(0)
    return re.sub(r'href="([^"]+)"', rep, html)

# ------------------------------------------------------------------ imagens
IMG_OUT = os.path.join(OUT, 'assets', 'img')
def clean_name(src):
    b = os.path.basename(src)
    b = re.sub(r'-[A-Za-z0-9_-]{8}\.(webp|png|jpg)$', '', b)
    return b
_done = {}
def prod_img(src, size=1000):
    """produto recortado: corta margem transparente e reduz"""
    key = (src, size)
    if key in _done: return _done[key]
    name = clean_name(src) + ('' if size >= 1000 else f'-{size}') + '.webp'
    dst = os.path.join(IMG_OUT, 'p', name)
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        im = Image.open(os.path.join(B, 'src_img', 'site', os.path.basename(src)))
        im = im.convert('RGBA')
        bb = im.split()[-1].point(lambda v: 255 if v > 8 else 0).getbbox()
        if bb: im = im.crop(bb)
        # foto em fundo branco (sem transparência): corta a margem branca para o produto ocupar o quadro como os recortados
        flat = im.convert('RGB')
        bb = ImageChops.difference(flat, Image.new('RGB', im.size, (255, 255, 255))).convert('L').point(lambda v: 255 if v > 18 else 0).getbbox()
        if im.split()[-1].getextrema()[0] >= 250 and bb and (bb[2] - bb[0]) * (bb[3] - bb[1]) < im.size[0] * im.size[1] * 0.97:
            m = round(max(bb[2] - bb[0], bb[3] - bb[1]) * 0.02)
            im = im.crop((max(bb[0] - m, 0), max(bb[1] - m, 0), min(bb[2] + m, im.size[0]), min(bb[3] + m, im.size[1])))
        im.thumbnail((size, size), Image.LANCZOS)
        im.save(dst, 'WEBP', quality=84, method=6)
    w, h = Image.open(dst).size
    _done[key] = ('img/p/' + name, w, h)
    return _done[key]
def blog_img(src):
    name = clean_name(src) + '.webp'
    dst = os.path.join(IMG_OUT, 'blog', name)
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        im = Image.open(os.path.join(B, 'src_img', 'site', os.path.basename(src))).convert('RGB')
        im.thumbnail((1400, 1400), Image.LANCZOS)
        im.save(dst, 'WEBP', quality=78, method=6)
    w, h = Image.open(dst).size
    return ('img/blog/' + name, w, h)
INST = {}
def inst(name, big=True):
    fn = name + ('' if big else '-900') + '.webp'
    dst = os.path.join(IMG_OUT, 'inst', fn)
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy(os.path.join(B, 'src_img', 'inst', fn), dst)
    w, h = Image.open(dst).size
    return ('img/inst/' + fn, w, h)
def img_tag(info, alt, cls='', lazy=True, sizes=None, extra=''):
    p, w, h = info
    return (f'<img src="{a(p)}" width="{w}" height="{h}" alt="{esc(alt)}"'
            + (f' class="{cls}"' if cls else '') + (' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"')
            + (f' {extra}' if extra else '') + '>')
def photo(name, alt, cls='', lazy=True):
    big = inst(name, True); small = inst(name, False)
    return (f'<img src="{a(big[0])}" srcset="{a(small[0])} 900w, {a(big[0])} 1800w" sizes="(min-width: 900px) 50vw, 100vw" '
            f'width="{big[1]}" height="{big[2]}" alt="{esc(alt)}"' + (f' class="{cls}"' if cls else '')
            + (' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"') + '>')

# ------------------------------------------------------------------ ícones
I = {
 'arr': '<svg class="arr" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
 'search': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
 'menu': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
 'x': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>',
 'down': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>',
 'left': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m15 6-6 6 6 6"/></svg>',
 'right': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 6 6 6-6 6"/></svg>',
 'plus': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>',
 'phone': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>',
 'mail': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>',
 'pin': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
 'wa': '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.17-.17.2-.35.22-.64.07-.3-.15-1.26-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.6-.91-2.2-.24-.58-.49-.5-.67-.5h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48s1.06 2.88 1.21 3.08c.15.2 2.1 3.2 5.08 4.48.71.31 1.26.49 1.69.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35M12.05 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 0 1-1.51-5.26c0-5.45 4.44-9.88 9.89-9.88 2.64 0 5.12 1.03 6.99 2.9a9.82 9.82 0 0 1 2.89 6.99c0 5.45-4.44 9.88-9.88 9.88m8.41-18.3A11.82 11.82 0 0 0 12.05 0C5.5 0 .16 5.34.16 11.89c0 2.1.55 4.14 1.59 5.95L.06 24l6.3-1.65a11.88 11.88 0 0 0 5.68 1.45h.01c6.55 0 11.89-5.34 11.89-11.89 0-3.18-1.24-6.17-3.48-8.41"/></svg>',
 'wrench': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-7.9 7.9l-6.9 6.9a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-7.9z"/></svg>',
 'headset': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 14v-3a9 9 0 0 1 18 0v3"/><path d="M21 15a2 2 0 0 1-2 2h-1v-6h1a2 2 0 0 1 2 2zM3 15a2 2 0 0 0 2 2h1v-6H5a2 2 0 0 0-2 2z"/><path d="M19 17v1a3 3 0 0 1-3 3h-3"/></svg>',
 'cap': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 10 12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 2 9 2 12 0v-5"/></svg>',
 'shield': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>',
 'badge': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="9" r="6"/><path d="m8.5 14 -1.5 8 5-3 5 3-1.5-8"/></svg>',
 'heart': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 14c1.5-1.5 3-3.2 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.8 0-3 .5-4.5 2-1.5-1.5-2.7-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4 3 5.5l7 7z"/><path d="M3.5 12h4l1.5-3 3 6 1.5-3h7"/></svg>',
 'users': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/></svg>',
 'leaf': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.5 19 2c1 2 2 4.2 2 8 0 5.5-4.8 10-10 10z"/><path d="M2 21c0-3 1.9-5.4 5.1-6C9.5 14.5 12 13 13 12"/></svg>',
 'scale': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v18M7 21h10M3 7h3c2 0 4.5-1 6-2 1.5 1 4 2 6 2h3"/><path d="m3 16 3-8 3 8a4.2 4.2 0 0 1-6 0zM15 16l3-8 3 8a4.2 4.2 0 0 1-6 0z"/></svg>',
 'bulb': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 14c.2-1 .7-1.7 1.5-2.5A6 6 0 1 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6M10 22h4"/></svg>',
 'globe': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20M2 12h20"/></svg>',
 'check': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12 5 5 9-10"/></svg>',
}

LOGO_COR = open(os.path.join(B, 'src_img', 'logo-cor.inner.svg'), encoding='utf-8').read()
LOGO_BRANCO = open(os.path.join(B, 'src_img', 'logo-branco.inner.svg'), encoding='utf-8').read()
def logo(white=False, label='1000Medic'):
    return f'<svg viewBox="250 247 1234 602" role="img" aria-label="{label}">{LOGO_BRANCO if white else LOGO_COR}</svg>'
def seal(uid='s'):
    return (f'<svg class="seal" viewBox="0 0 200 200" role="img" aria-label="Soluções que salvam vidas. 2003 a 2026">'
            f'<defs><path id="{uid}t" d="M30,100 a70,70 0 0,1 140,0"/><path id="{uid}b" d="M22,100 a78,78 0 0,0 156,0"/></defs>'
            '<circle cx="100" cy="100" r="99" fill="#097AD0"/><circle cx="100" cy="100" r="88" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="1.5"/>'
            '<circle cx="100" cy="100" r="54" fill="#39A4F6"/>'
            f'<g class="seal__ring"><text fill="#fff" font-family="Inter,sans-serif" font-size="15" font-weight="600" letter-spacing=".4"><textPath href="#{uid}t" startOffset="50%" text-anchor="middle">Soluções que salvam vidas.</textPath></text>'
            f'<text fill="#fff" font-family="Inter,sans-serif" font-size="15" font-weight="700" letter-spacing="1"><textPath href="#{uid}b" startOffset="50%" text-anchor="middle">2003–2026</textPath></text></g>'
            f'<svg x="60" y="76" width="80" height="48" viewBox="250 247 1234 602">{LOGO_BRANCO}</svg></svg>')
PILLS = '<div class="pills" aria-hidden="true"><i></i><i></i><i></i><i></i></div>'
PILLS_L = '<div class="pills pills--light" aria-hidden="true"><i></i><i></i><i></i><i></i></div>'

# ------------------------------------------------------------------ dados derivados
GROUPS = {'Equipamentos médicos': [], 'Insumos médicos': []}
LINHA = {}
for i, c in enumerate(D['home_categories']['cats']):
    g = 'Equipamentos médicos' if i < 8 else 'Insumos médicos'
    if c['slug'] not in [x['slug'] for x in GROUPS[g]]:
        GROUPS[g].append({'slug': c['slug'], 'name': c['parts'][0]})
        LINHA[c['slug']] = c['parts'][1]
CAT_NAME = {k.split('/')[-1]: v['heading'] for k, v in L.items() if v['kind'] == 'produtos'}
def cat_products(slug): return [s for s in L.get('/produtos/' + slug, {}).get('products', []) if s in P]
BRANDS = [(k.split('/')[-1], v['heading'].replace('Produtos', '').strip(), [s for s in v['products'] if s in P]) for k, v in L.items() if v['kind'] == 'marcas']
BRAND_ORDER = ['ge-healthcare', 'sino-mdt', 'northern-meditec', 'siui', 'biolight', 'agfa-healthcare', 'gabmed', 'fanem', '1000medic']
BRANDS.sort(key=lambda b: BRAND_ORDER.index(b[0]) if b[0] in BRAND_ORDER else 99)
BRAND_LOGO = {'ge-healthcare': 'ge', 'sino-mdt': 'sinomdt', 'siui': 'siui', 'biolight': 'biolight', 'agfa-healthcare': 'agfa', 'gabmed': 'gabmed', 'fanem': 'fanem', '1000medic': '1000medic'}
N_PROD = len(P)
N_CATS = sum(len(v) for v in GROUPS.values())
# Fabricação própria (informado pela 1000Medic): todas as injetoras de contraste e todos os aparelhos de raio-X da marca.
OWN_CATS = ('injetoras-de-contraste', 'raio-x')
OWN_MADE = {s for c in OWN_CATS for s in L.get('/produtos/' + c, {}).get('products', []) if s in P and P[s].get('brand_slug') == '1000medic'}
# fabricados pela 1000Medic fora dessas categorias (a categoria tem produtos de outras marcas): monitor N1012, desde 2024
OWN_EXTRA = [s for s in ('monitor-multiparametro-n1012',) if s in P and P[s].get('brand_slug') == '1000medic']
OWN_MADE |= set(OWN_EXTRA)
MADE = '<span class="made">Fabricação própria</span>'

def card_info(slug, size=640):
    p = P[slug]
    src = p.get('card_img') or (p['images'][0]['src'] if p['images'] else None)
    return prod_img(src, size) if src else None
def card_alt(p):
    """produto da própria marca não é "distribuído pela 1000Medic" (texto do site atual)"""
    alt = p.get('card_alt') or p['name']
    return alt.replace(' — produto distribuído pela 1000Medic', '') if p.get('brand_slug') == '1000medic' else alt
def pcard(slug):
    p = P[slug]; ci = card_info(slug)
    alt = card_alt(p)
    return (f'<a class="pcard" href="{u("/produto/" + slug)}"><div class="pcard__img">{MADE if slug in OWN_MADE else ""}{img_tag(ci, alt) if ci else ""}</div>'
            f'<div class="pcard__body"><span class="pcard__brand">{esc(p.get("brand_name", ""))}</span><span class="pcard__name">{esc(p["name"])}</span>'
            f'<span class="pcard__cat">{esc(p["category_name"])}</span></div></a>')
def hcard(slug):
    """cartão grande da linha 1000Medic na home (passa de lado com a rolagem)"""
    p = P[slug]; s, b = card_info(slug, 640), card_info(slug, 1000)
    alt = card_alt(p)
    img = (f'<img src="{a(s[0])}" srcset="{a(s[0])} {s[1]}w, {a(b[0])} {b[1]}w" sizes="(min-width: 900px) 360px, 70vw" '
           f'width="{b[1]}" height="{b[2]}" alt="{esc(alt)}" loading="lazy" decoding="async">')
    return (f'<a class="hcard" href="{u("/produto/" + slug)}"><div class="hcard__top">{MADE if slug in OWN_MADE else ""}<span class="hcard__cat">{esc(p["category_name"])}</span></div>'
            f'<div class="hcard__img">{img}</div>'
            f'<div class="hcard__b"><span class="hcard__name">{esc(p["name"])}</span><span class="hcard__go">Ver produto {I["arr"]}</span></div></a>')

# ------------------------------------------------------------------ head / header / footer
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400..800&display=swap" rel="stylesheet">'

def head(path, title=None, desc=None, jsonld=None, extra='', robots=None, refresh=None):
    h = HEADS.get(path, {})
    old_t, old_d = h.get('title') or '', h.get('description') or ''
    title = title or SEO_TITLE.get(path) or h.get('title') or '1000Medic'
    desc = desc or SEO_DESC.get(path) or h.get('description') or ''
    canon = DOMAIN + (path if path != '/' else '/')
    og_t = title if path in SEO_TITLE else (h.get('og_title') or title)
    og_d = desc if path in SEO_DESC else (h.get('og_description') or desc)
    og_img = h.get('og_image') or DOMAIN + '/share/logo.jpg'
    lds = list(jsonld if jsonld is not None else h.get('jsonld', []))
    # o JSON-LD do site atual repete o título e a descrição cortados: troca pelos completos
    for old, new in ((old_t, title if path in SEO_TITLE else None), (old_d, desc if path in SEO_DESC else None)):
        if old and new:
            for enc in (json.dumps(old, ensure_ascii=False)[1:-1], json.dumps(old)[1:-1]):
                lds = [x.replace(enc, json.dumps(new, ensure_ascii=False)[1:-1]) for x in lds]
    ld = ''.join(f'<script type="application/ld+json">{x}</script>' for x in lds)
    if refresh: extra += f'<meta http-equiv="refresh" content="0; url={esc(refresh)}">'
    # a versão de apresentação (site/, publicada no GitHub Pages) fica fora do Google; só a de produção é indexada
    robots = 'noindex, nofollow' if MODE == 'preview' else (robots or h.get('robots'))
    return f'''<!DOCTYPE html>
<html lang="pt-BR" data-root="{root_prefix()}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{f'<meta name="robots" content="{esc(robots)}">' if robots else ''}
<link rel="canonical" href="{esc(canon)}">
<meta property="og:locale" content="pt_BR">
<meta property="og:type" content="{esc(h.get('og_type') or 'website')}">
<meta property="og:site_name" content="1000Medic">
<meta property="og:title" content="{esc(og_t)}">
<meta property="og:description" content="{esc(og_d)}">
<meta property="og:url" content="{esc(canon)}">
<meta property="og:image" content="{esc(og_img)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(og_t)}">
<meta name="twitter:description" content="{esc(og_d)}">
<meta name="twitter:image" content="{esc(og_img)}">
<meta name="theme-color" content="#0873C6">
<link rel="icon" href="{a('favicon.png')}">
<link rel="apple-touch-icon" href="{a('apple-touch-icon.png')}">
{FONTS}
<link rel="stylesheet" href="{a('site.css')}">
{extra}{ld}
</head>
<body>
<a class="skip" href="#conteudo">Pular para o conteúdo</a>
'''

def header(active=''):
    mega_cols = ''
    for g, cats in GROUPS.items():
        lis = ''.join(f'<li><a href="{u("/produtos/" + c["slug"])}">{esc(c["name"])} <small>{len(cat_products(c["slug"]))}</small></a></li>' for c in cats)
        mega_cols += f'<div><h4>{g}</h4><ul>{lis}</ul></div>'
    def nav_a(path, label, key):
        cur = ' aria-current="page"' if active == key else ''
        return f'<a href="{u(path)}"{cur}>{label}</a>'
    m_cats = ''.join(f'<li><a href="{u("/produtos/" + c["slug"])}">{esc(c["name"])}</a></li>' for cats in GROUPS.values() for c in cats)
    return f'''<header class="hd">
 <div class="wrap hd__in">
  <a class="logo" href="{u('/')}" aria-label="1000Medic, página inicial">{logo()}</a>
  <nav class="nav" aria-label="Principal">
   <div class="dd"><button type="button" aria-expanded="false" aria-controls="mega">Produtos {I['down']}</button>
    <div class="mega" id="mega">{mega_cols}<div class="mega__foot"><span class="muted">{N_PROD} produtos em {N_CATS} categorias</span><a class="link" href="{u('/produtos')}">Ver catálogo completo</a></div></div>
   </div>
   {nav_a('/marcas', 'Marcas', 'marcas')}
   {nav_a('/assistencia-tecnica', 'Assistência técnica', 'assistencia')}
   {nav_a('/quem-somos', 'Sobre nós', 'sobre')}
   {nav_a('/blog', 'Blog', 'blog')}
   {nav_a('/contato', 'Contato', 'contato')}
  </nav>
  <div class="hd__act">
   <button class="icon-btn" type="button" data-search-open aria-label="Buscar produto">{I['search']}</button>
   <a class="btn" href="{u('/contato')}">Solicitar orçamento</a>
   <button class="icon-btn menu-btn" type="button" data-menu-open aria-expanded="false" aria-controls="mnav" aria-label="Abrir menu">{I['menu']}</button>
  </div>
 </div>
</header>
<div class="mnav" id="mnav" role="dialog" aria-modal="true" aria-label="Menu">
 <div class="mnav__top"><a class="logo" href="{u('/')}" aria-label="1000Medic, página inicial">{logo()}</a><button class="icon-btn" type="button" data-menu-close aria-label="Fechar menu">{I['x']}</button></div>
 <details><summary>Produtos {I['down']}</summary><ul>{m_cats}<li><a href="{u('/produtos')}"><b>Catálogo completo</b></a></li></ul></details>
 <a class="big" href="{u('/marcas')}">Marcas</a>
 <a class="big" href="{u('/assistencia-tecnica')}">Assistência técnica</a>
 <a class="big" href="{u('/quem-somos')}">Sobre nós</a>
 <a class="big" href="{u('/blog')}">Blog</a>
 <a class="big" href="{u('/contato')}">Contato</a>
 <div class="btns"><a class="btn" href="{u('/contato')}">Solicitar orçamento</a><button class="btn btn--ghost" type="button" data-search-open>{I['search']} Buscar produto</button></div>
</div>
<div class="search" role="dialog" aria-modal="true" aria-label="Buscar produto">
 <div class="search__box"><label for="q">{I['search']}<span class="sr">Nome do produto</span><input id="q" type="search" placeholder="Busque por produto, categoria ou marca" autocomplete="off"></label><div class="search__res" aria-live="polite"></div></div>
</div>
'''

def footer():
    return f'''<footer class="ft">
 <div class="wrap">
  <div class="ft__top">
   <div class="ft__brand"><a class="logo" href="{u('/')}" aria-label="1000Medic, página inicial">{logo()}</a>
    <p>Distribuidora e fabricante de equipamentos médicos e insumos para a saúde. Pato Branco (PR), Sumaré (SP) e Palhoça (SC).</p>{PILLS}</div>
   <div><h4>Produtos</h4><ul>
    <li><a href="{u('/produtos')}">Catálogo completo</a></li>
    <li><a href="{u('/produtos/injetoras-de-contraste')}">Injetoras de contraste</a></li>
    <li><a href="{u('/produtos/contrastes')}">Contrastes</a></li>
    <li><a href="{u('/produtos/monitores-multiparametros')}">Monitores multiparâmetros</a></li>
    <li><a href="{u('/produtos/bomba-de-infusao')}">Bombas de infusão</a></li>
    <li><a href="{u('/marcas')}">Marcas</a></li></ul></div>
   <div><h4>Institucional</h4><ul>
    <li><a href="{u('/quem-somos')}">Sobre nós</a></li>
    <li><a href="{u('/assistencia-tecnica')}">Assistência técnica</a></li>
    <li><a href="{u('/blog')}">Blog</a></li>
    <li><a href="{u('/trabalhe-conosco')}">Trabalhe conosco</a></li>
    <li><a href="{u('/parceiro-distribuidor')}">Parceiro distribuidor</a></li>
    <li><a href="{u('/contato')}">Contato</a></li></ul></div>
   <div><h4>Atendimento</h4><ul>
    <li><a href="tel:+554632247700">Telefone +55 46 3224-7700</a></li>
    <li><a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp +55 46 99909-1114</a></li>
    <li><a href="tel:+554630258704">SAC +55 46 3025-8704</a></li>
    <li><a href="mailto:contato@1000medic.com.br">contato@1000medic.com.br</a></li>
    <li><a href="mailto:sac@1000medic.com.br">sac@1000medic.com.br</a></li>
    <li><a href="https://contatoseguro.com.br/1000medic" target="_blank" rel="noopener">Canal de denúncia (Contato Seguro)</a></li></ul></div>
  </div>
  <div class="ft__legal">
   <span>© {datetime.date.today().year} 1000Medic Distribuidora Importadora Exportadora de Medicamentos Ltda. · CNPJ 05.993.698/0001-07 · R. Lídio Oltramari, 1796, Fraron, Pato Branco (PR)</span>
   <span><a href="{u('/codigo-de-conduta')}">Código de conduta</a> · <a href="{u('/politica-privacidade')}">Privacidade</a> · <a href="{u('/termos-condicoes')}">Termos</a></span>
  </div>
 </div>
</footer>
<a class="wa-float" href="https://wa.me/{WA}" target="_blank" rel="noopener" aria-label="Conversar no WhatsApp">{I['wa']}</a>
<script src="{a('search.js')}"></script>
<script src="{a('site.js')}"></script>
</body>
</html>'''

def crumbs(items):
    lis = ''.join((f'<li><a href="{u(p)}">{esc(t)}</a></li>' if p else f'<li aria-current="page">{esc(t)}</li>') for t, p in items)
    return f'<nav aria-label="Trilha"><ol class="crumbs">{lis}</ol></nav>'

def field(name, label, kind='text', req=True, full=False, value='', err=None, opts=None, auto=None):
    req_a = ' required' if req else ''
    ac = f' autocomplete="{auto}"' if auto else ''
    lab = label + ('' if req else ' (opcional)')
    if kind == 'textarea':
        ctl = f'<textarea id="f-{name}" name="{name}"{req_a}>{esc(value)}</textarea>'
    elif kind == 'select':
        ctl = f'<select id="f-{name}" name="{name}"{req_a}><option value="">Selecione</option>' + ''.join(f'<option>{esc(o)}</option>' for o in opts) + '</select>'
    else:
        ctl = f'<input id="f-{name}" name="{name}" type="{kind}" value="{esc(value)}"{req_a}{ac}>'
    e = f'<span class="err">{esc(err)}</span>' if err else ''
    return f'<div class="field{" field--full" if full else ""}"><label for="f-{name}">{esc(lab)}</label>{ctl}{e}</div>'

def lead_form(kind='orcamento', product=''):
    if kind == 'assistencia':
        title, intro, lead, btn = 'Abrir chamado técnico', 'Informe o equipamento e o tipo de atendimento. A equipe técnica retorna o contato.', 'Chamado de assistência técnica', 'Enviar chamado'
        fs = (field('nome', 'Nome', err='Escreva seu nome.', auto='name') + field('instituicao', 'Hospital, clínica ou empresa', err='Escreva o nome da instituição.', auto='organization')
              + field('telefone', 'Telefone ou WhatsApp', 'tel', err='Escreva um telefone com DDD.', auto='tel') + field('email', 'E-mail', 'email', err='Escreva um e-mail válido, como nome@hospital.com.br.', auto='email')
              + field('equipamento', 'Equipamento e modelo', err='Diga qual é o equipamento.') + field('tipo', 'Tipo de atendimento', 'select', err='Escolha o tipo de atendimento.', opts=['Instalação', 'Manutenção', 'Suporte técnico', 'Aplicação e treinamento', 'Troca ou garantia'])
              + field('mensagem', 'O que está acontecendo', 'textarea', req=False, full=True))
    elif kind == 'parceiro':
        title, intro, lead, btn = 'Quero ser parceiro', 'Preencha os dados e nossa equipe comercial entra em contato.', 'Interesse em ser distribuidor parceiro', 'Enviar interesse'
        fs = (field('nome', 'Nome', err='Escreva seu nome.', auto='name') + field('empresa', 'Empresa', err='Escreva o nome da empresa.', auto='organization')
              + field('telefone', 'Telefone ou WhatsApp', 'tel', err='Escreva um telefone com DDD.', auto='tel') + field('email', 'E-mail', 'email', err='Escreva um e-mail válido.', auto='email')
              + field('regiao', 'Cidades ou estados onde atua', full=True, err='Diga onde a empresa atua.') + field('mensagem', 'Mensagem', 'textarea', req=False, full=True))
    else:
        title = 'Solicitar orçamento'
        intro = 'Deixe seus dados e um especialista da 1000Medic entra em contato.'
        lead = 'Pedido de orçamento' + (f' — {product}' if product else '')
        btn = 'Enviar pedido'
        fs = (field('nome', 'Nome', err='Escreva seu nome.', auto='name') + field('instituicao', 'Hospital, clínica ou empresa', err='Escreva o nome da instituição.', auto='organization')
              + field('telefone', 'Telefone ou WhatsApp', 'tel', err='Escreva um telefone com DDD.', auto='tel') + field('email', 'E-mail', 'email', err='Escreva um e-mail válido, como nome@hospital.com.br.', auto='email')
              + field('cidade', 'Cidade e estado', err='Escreva cidade e estado.', auto='address-level2') + field('produto', 'Produto de interesse', value=product, req=False)
              + field('mensagem', 'Mensagem', 'textarea', req=False, full=True))
    off = '' if CONTATO_ATIVO else '<p class="form__off">Versão de apresentação: o envio deste formulário está desligado.</p>'
    return f'''<div class="form"><h3>{title}</h3><p>{intro}</p>{off}
<form data-lead="{esc(lead)}" novalidate><div class="fields">{fs}</div>
<div class="form__foot"><small>Usamos seus dados só para este atendimento. <a class="link" href="{u('/politica-privacidade')}">Política de privacidade</a></small><button class="btn" type="submit">{btn} {I['arr']}</button></div></form>
<div class="form__ok" role="status" aria-live="polite"></div></div>'''

def channels(light=False):
    return f'''<ul class="channels">
 <li><a href="https://wa.me/{WA}" target="_blank" rel="noopener">{I['wa']}<span><small>WhatsApp</small><b>+55 46 99909-1114</b></span></a></li>
 <li><a href="tel:+554632247700">{I['phone']}<span><small>Telefone</small><b>+55 46 3224-7700</b></span></a></li>
 <li><a href="mailto:contato@1000medic.com.br">{I['mail']}<span><small>E-mail comercial</small><b>contato@1000medic.com.br</b></span></a></li>
 <li><a href="tel:+554630258704">{I['headset']}<span><small>SAC · sac@1000medic.com.br</small><b>+55 46 3025-8704</b></span></a></li>
</ul>'''

def close_section(title='Fale com um especialista da 1000Medic', text='Conte o que sua instituição precisa: equipamento, insumo ou assistência. Respondemos com proposta, prazo e condições.', product='', sid='orcamento'):
    return f'''<section class="sec sec--sky" id="{sid}"><div class="wrap close">
 <div><p class="eyebrow">Orçamento</p><h2>{title}</h2><p class="lede" style="margin-top:18px">{text}</p>{channels()}</div>
 {lead_form('orcamento', product)}
</div></section>'''

def sem_contato(html):
    """versão de apresentação: tira o link de WhatsApp, e-mail e telefone e trava os formulários"""
    if CONTATO_ATIVO:
        return html
    def off(m):
        tag = re.sub(r'\s(?:href|target|rel)="[^"]*"', '', m.group(0))
        return tag[:-1] + f' aria-disabled="true" data-off title="{OFF_TIP}">'
    # o botão flutuante do WhatsApp não faz nada nesta versão e cobre conteúdo no celular: sai da página
    html = re.sub(r'<a class="wa-float"[^>]*>.*?</a>\n?', '', html, flags=re.S)
    html = re.sub(r'<a\b[^>]*\shref="(?:https://wa\.me/|mailto:|tel:)[^"]*"[^>]*>', off, html)
    return html.replace('<form data-lead=', '<form data-off data-lead=')

# Palavra com hífen (raio-X, SinoPower-D, SN-A2T, telefones) não quebra no hífen, e "Sino MDT" não se
# separa. Só no texto visível: fora de atributos, <head>, <script>, <svg>, <option> e <textarea>.
NB_SKIP = ('head', 'script', 'style', 'title', 'textarea', 'option', 'svg')
NB_TOKEN = re.compile(r'(?<![\w&#;-])([0-9A-Za-zÀ-ÖØ-öø-ÿ]+(?:-[0-9A-Za-zÀ-ÖØ-öø-ÿ]+)+)(?![\w-])')
def nobreak(html):
    out = []; skip = 0
    for part in re.split(r'(<[^>]*>)', html):
        if part.startswith('<'):
            m = re.match(r'<(/?)([a-zA-Z][a-zA-Z0-9]*)', part)
            if m and m.group(2).lower() in NB_SKIP and not part.endswith('/>'):
                skip = max(0, skip - 1) if m.group(1) else skip + 1
            out.append(part)
        elif skip or not part.strip():
            out.append(part)
        else:
            t = NB_TOKEN.sub(lambda m: f'<span class="nw">{m.group(1)}</span>' if len(m.group(1)) <= 24 else m.group(1), part)
            out.append(t.replace('Sino MDT', 'Sino MDT').replace('Pato Branco (', 'Pato Branco ('))
    return ''.join(out)

def write(path, html):
    fn = os.path.join(OUT, file_of(path))
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    open(fn, 'w', encoding='utf-8').write(nobreak(sem_contato(html)))

RV = ('sec__head', 'grid-p', 'posts', 'gallery3', 'units', 'mvv', 'values', 'tiles', 'feature', 'nums', 'band', 'list-close', 'story', 'duo', 'trio', 'team', 'brands', 'svc__list', 'close', 'spec', 'pp-split')
def page(path, body, active='', **kw):
    CUR['file'] = file_of(path)
    html = body()
    for c in RV: html = html.replace(f'class="{c}"', f'class="{c} rv"').replace(f'class="wrap {c}"', f'class="wrap {c} rv"')
    return head(path, **kw) + header(active) + '<main id="conteudo">' + html + '</main>' + footer()

def split_words(text):
    """título que sobe palavra por palavra na entrada (sem JS)"""
    return ' '.join(f'<span class="w"><span style="--i:{i}">{esc(w)}</span></span>' for i, w in enumerate(text.split()))

# frase da home que acende palavra por palavra com a rolagem (propósito e missão, da cultura organizacional)
SAY = 'Entregamos soluções que ajudam a *salvar *vidas. Nossa missão é oferecer soluções inteligentes, que impactam na vida das pessoas no cuidado com a saúde.'
def say_words(text):
    """palavra marcada com * fica azul quando acende"""
    return ' '.join(f'<span class="sw sw--b">{esc(w[1:])}</span>' if w.startswith('*') else f'<span class="sw">{esc(w)}</span>' for w in text.split())

def cover_media(desk, mob, alt, pos='60% 50%', pos_m='55% 50%'):
    d, d9, m, m9 = inst(desk), inst(desk, False), inst(mob), inst(mob, False)
    return (f'<div class="cover__media" style="--pos:{pos};--pos-m:{pos_m}"><picture>'
            f'<source media="(max-width:760px)" srcset="{a(m9[0])} 900w, {a(m[0])} {m[1]}w" sizes="100vw">'
            f'<img src="{a(d[0])}" srcset="{a(d9[0])} 900w, {a(d[0])} {d[1]}w" sizes="100vw" width="{d[1]}" height="{d[2]}" alt="{esc(alt)}" fetchpriority="high"></picture></div>')

def marquee(items, cls='marquee', label=''):
    one = ''.join(items)
    return (f'<div class="{cls}"' + (f' role="region" aria-label="{esc(label)}"' if label else '') + '><div class="marquee__track">'
            f'<div class="marquee__set">{one}</div><div class="marquee__set" aria-hidden="true">{one.replace("<a ", "<a tabindex=\"-1\" ")}</div></div></div>')

# ------------------------------------------------------------------ HOME
def home():
    # vitrine de categorias (Bayer): abas Equipamentos / Insumos
    tabs = ''; panels = ''
    for gi, (g, cats) in enumerate(GROUPS.items()):
        cards = ''
        for c in cats:
            ps = cat_products(c['slug']); ci = card_info(ps[0], 480) if ps else None
            n = len(ps)
            cards += (f'<a class="pcat" href="{u("/produtos/" + c["slug"])}"><div><b>{esc(c["name"])}</b><small>{n} {"produto" if n == 1 else "produtos"}</small>{MADE if c["slug"] in OWN_CATS else ""}</div>'
                      f'<div class="pcat__img">{img_tag(ci, "") if ci else ""}</div>'
                      f'<div class="pcat__foot"><span>{esc(LINHA.get(c["slug"], ""))}</span><span class="pcat__go">{I["arr"]}</span></div></a>')
        tid = 'eq' if gi == 0 else 'in'
        tabs += f'<button type="button" role="tab" id="tab-{tid}" aria-controls="painel-{tid}" aria-selected="{"true" if gi == 0 else "false"}"{" tabindex=\"-1\"" if gi else ""}>{g} <small>{len(cats)}</small></button>'
        panels += f'<div role="tabpanel" id="painel-{tid}" aria-labelledby="tab-{tid}" tabindex="0"><div class="pcats">{cards}</div></div>'
    # linha 1000Medic: todas as injetoras de contraste e todos os raios-X (fabricação própria) + o restante da marca
    own = [x for c in OWN_CATS for x in L.get('/produtos/' + c, {}).get('products', []) if x in OWN_MADE] + OWN_EXTRA
    rest = [x for x in L.get('/marcas/1000medic', {}).get('products', []) if x in P and x not in OWN_MADE]
    rest_names = [P[x]['name'] for x in rest]
    rest_txt = (', '.join(rest_names[:-1]) + ' e ' + rest_names[-1]) if len(rest_names) > 1 else ''.join(rest_names)
    n_marca = len(L.get('/marcas/1000medic', {}).get('products', []))
    line_cards = ''.join(hcard(x) for x in own)
    if rest:
        line_cards += (f'<a class="hcard hcard--more" href="{u("/marcas/1000medic")}"><div class="hcard__b">'
                       f'<p class="eyebrow">Também com a marca 1000Medic</p><span class="hcard__name">{esc(rest_txt)}</span>'
                       f'<span class="hcard__go">Ver os {n_marca} produtos da marca {I["arr"]}</span></div></a>')
    # fabricação contada com a rolagem: a foto ao lado troca a cada ano e a linha se desenha
    fab_pins = ''.join(tl_img(k, pin=True) for k in dict.fromkeys(k for x in FAB_TL for k in x[3]))
    fab_bar = ''.join(f'<li><a href="#fab-{y.lower()}" data-year="{y}">{y}</a></li>' for y, *_ in FAB_TL)
    fab_steps = ''.join(f'<li class="tl__step" id="fab-{y.lower()}" data-year="{y}" data-img="{" ".join(ims)}">{tl_m(y, ims)}<p class="y">{y}</p><h3>{t}</h3>'
                        + (f'<p>{txt}</p>' if txt else '') + '</li>' for y, t, txt, ims in FAB_TL)
    # marcas em carrossel (2GV)
    logos = []
    for slug, name, ps in BRANDS:
        lg = BRAND_LOGO.get(slug)
        mark = f'<img src="{a("img/marcas/" + lg + ".svg")}" alt="{esc(name)}" loading="lazy">' if lg else f'<span class="wm">{esc(name)}</span>'
        logos.append(f'<a class="brand" href="{u("/marcas/" + slug)}">{mark}<small>{len(ps)} {"produto" if len(ps) == 1 else "produtos"}</small></a>')
    posts = ''
    for bp in D['blog']['index'][:3]:
        bi = blog_img(bp['img'])
        posts += f'<a class="post" href="{u("/blog/" + bp["slug"])}"><div class="post__img">{img_tag(bi, "")}</div><div class="post__b"><time>{esc(bp["date"])}</time><b>{esc(bp["title"])}</b></div></a>'
    svc = [('wrench', 'Instalação e manutenção', 'Entregamos, instalamos e mantemos os equipamentos adquiridos pelos nossos clientes.'),
           ('cap', 'Aplicação e treinamentos', 'Treinamentos online e presenciais para operar os produtos com segurança.'),
           ('headset', 'Suporte técnico', 'Equipe especializada que cuida dos seus equipamentos de forma eficaz e ágil.'),
           ('shield', 'Trocas e garantia', 'Abra um chamado e a equipe orienta todo o processo de troca ou garantia.')]
    path = ''.join(f'<li><span class="path__dot" style="--i:{i}">{I[ic]}</span><div><b>{t}</b><p>{d}</p></div></li>' for i, (ic, t, d) in enumerate(svc))
    return f'''
<section class="cover" data-enter>
 {cover_media('fachada-matriz', 'fachada-vertical-2', 'Fábrica e matriz da 1000Medic em Pato Branco, Paraná, com o letreiro da marca na fachada', '62% 50%', '62% 60%')}
 <div class="wrap cover__in cover__in--end">
  <p class="cover__years en"><b data-count="23">23</b><span>anos ajudando<br>a salvar vidas</span></p>
  <h1>{split_words('Equipamentos médicos e insumos para hospitais e clínicas')}</h1>
  <p class="lede en" style="--d:.55s">Desde 2003 em Pato Branco (PR). Fabricamos injetoras de contraste, aparelhos de raio-X e monitores, distribuímos GE HealthCare, Sino MDT e Biolight e cuidamos da assistência técnica.</p>
  <div class="btns en" style="--d:.7s"><a class="btn btn--white" href="{u('/produtos')}">Ver produtos {I['arr']}</a><a class="btn btn--line-light" href="{u('/contato')}">Solicitar orçamento</a></div>
 </div>
 {seal('hs')}
</section>

<section class="say" aria-labelledby="say-t">
 <div class="wrap">
  <p class="eyebrow" id="say-t">Propósito e missão</p>
  <p class="say__txt">{say_words(SAY)}</p>
 </div>
</section>

<section class="sec showcase" id="catalogo">
 <div class="wrap">
  <div class="sec__head"><div><p class="eyebrow">Produtos</p><h2>Catálogo para <span class="grad">diagnóstico por imagem, centro cirúrgico e UTI</span></h2></div><p class="lede">Injetoras, contrastes, monitores, aparelhos de anestesia, bombas de infusão, ultrassom e raio-X, além dos insumos que acompanham cada exame.</p></div>
  <div class="showcase__bar"><div class="seg" role="tablist" aria-label="Tipo de produto" data-tabs>{tabs}</div><a class="more" href="{u('/produtos')}">Ver catálogo completo {I['right']}</a></div>
  {panels}
 </div>
</section>

<section class="hs" id="linha-1000medic" aria-labelledby="hs-t">
 <div class="hs__pin">
  <div class="wrap sec__head hs__head"><div><p class="eyebrow">Linha própria</p><h2 id="hs-t">Produtos com a marca <span class="grad">1000Medic</span></h2></div><p class="lede">{n_marca} produtos com a nossa marca: injetoras de contraste, aparelhos de raio-X, monitor multiparâmetro, extensor de alta pressão e protetores de sonda e auricular.</p></div>
  <div class="hs__view"><div class="hs__track">{line_cards}</div></div>
  <div class="wrap hs__foot"><div class="hs__ctl"><span class="hs__prog" aria-hidden="true"><i></i></span><div class="hs__nav"><button type="button" data-hs="-1" aria-label="Produtos anteriores">{I['left']}</button><button type="button" data-hs="1" aria-label="Próximos produtos">{I['right']}</button></div></div></div>
 </div>
</section>

<section class="sec" id="fabricacao"><div class="wrap">
 <div class="sec__head"><div><p class="eyebrow">Fabricação própria</p><h2>Injetoras de contraste e <span class="nw">raio-X</span> <span class="grad">fabricados em Pato Branco</span></h2></div><p class="lede">Todas as injetoras de contraste e todos os aparelhos de raio-X com a marca 1000Medic saem da nossa fábrica. Veja como a produção começou, ano a ano. <a class="more" href="{u('/quem-somos')}">Conhecer a 1000Medic {I['right']}</a></p></div>
 <div class="tl tl--draw">
  <div class="tl__pin"><div class="tl__media">{fab_pins}<span class="tl__year" aria-hidden="true">{FAB_TL[0][0]}</span><div class="tl__ctrl"><button type="button" class="tl__nav" data-dir="-1" aria-label="Foto anterior">{CHEV(-1)}</button><span class="tl__dots" aria-hidden="true"></span><button type="button" class="tl__nav" data-dir="1" aria-label="Próxima foto">{CHEV(1)}</button></div></div><nav aria-label="Anos da fabricação"><ol class="tl__bar">{fab_bar}</ol></nav></div>
  <ol class="tl__steps">{fab_steps}</ol>
 </div>
</div></section>

<section class="sec sec--blue on-dark" id="numeros">
 <div class="wrap">
  <div class="sec__head"><h2>A 1000Medic em números</h2><p class="lede">Da distribuidora regional fundada em 2003 à operação com fábrica, centro de distribuição e filial.</p></div>
  <div class="nums">
   <div class="num"><b data-count="23">23</b><span>anos de história na saúde</span></div>
   <div class="num"><b data-count="{N_PROD}">{N_PROD}</b><span>produtos em {N_CATS} categorias</span></div>
   <div class="num"><b data-count="{len(BRANDS)}">{len(BRANDS)}</b><span>marcas, incluindo a linha 1000Medic</span></div>
   <div class="num"><b data-count="3">3</b><span>unidades: Pato Branco, Sumaré e Palhoça</span></div>
  </div>
 </div>
</section>

<section class="sec" id="assistencia">
 <div class="wrap svc">
  <div class="svc__photo rv">{photo('instalacao-tc-limpa', 'Bomba injetora instalada em sala de tomografia de cliente')}</div>
  <div>
   <p class="eyebrow">Assistência técnica</p>
   <h2>Instalação, manutenção e treinamento depois da compra</h2>
   <ol class="path rv">{path}</ol>
   <div class="callout">{I['badge']}<span>Única empresa do Brasil habilitada a prestar serviços nos equipamentos da marca Sino MDT.</span></div>
   <a class="btn" href="{u('/assistencia-tecnica#solicitar')}">Solicitar assistência {I['arr']}</a>
  </div>
 </div>
</section>

<section class="sec sec--soft" id="marcas">
 <div class="wrap">
  <div class="sec__head"><div><p class="eyebrow">Marcas</p><h2>Marcas do catálogo</h2></div><p class="lede">GE HealthCare, Sino MDT, Northern Meditec, SIUI, Biolight, AGFA HealthCare, GaBmed e FANEM, além da nossa linha 1000Medic. <a class="more" href="{u('/marcas')}">Ver todas as marcas {I['right']}</a></p></div>
 </div>
 {marquee(logos, 'logos', 'Marcas do catálogo')}
</section>

<section class="sec" id="equipe">
 <div class="wrap">
  <div class="team">
   <div class="team__card"><p class="eyebrow">Equipe</p><h2>Quem faz a 1000Medic</h2><p>Esta é a equipe inteira: comercial, fábrica, logística e assistência técnica, do orçamento à manutenção do equipamento.</p>
    <div class="btns"><a class="btn" href="{u('/quem-somos')}">Nossa história {I['arr']}</a><a class="btn btn--ghost" href="{u('/trabalhe-conosco')}">Trabalhe conosco</a></div></div>
   <div class="team__img">{photo('equipe-trofeu', 'Todos os colaboradores da 1000Medic com a taça dos Jogos dos Trabalhadores de Pato Branco, em frente à fábrica')}</div>
  </div>
 </div>
</section>

<section class="sec sec--soft" id="blog">
 <div class="wrap">
  <div class="sec__head"><div><p class="eyebrow">Blog</p><h2>Artigos sobre equipamentos e compras hospitalares</h2></div><p class="lede"><a class="more" href="{u('/blog')}">Ver todos os artigos {I['right']}</a></p></div>
  <div class="posts">{posts}</div>
 </div>
</section>
''' + close_section()

# ------------------------------------------------------------------ PRODUTO
def product(slug):
    p = P[slug]
    imgs = [prod_img(im['src'], 1000) for im in p['images']] or ([card_info(slug, 1000)] if card_info(slug) else [])
    thumbs = [prod_img(im['src'], 240) for im in p['images']] or imgs
    # vista da foto a partir do nome do arquivo (frente, lateral...), sem o nome do produto nem palavras de arquivo
    def view_of(v):
        for pre in (slug,) + FOTO_DE.get(slug, ()): v = v.replace(pre, '')
        w = [x for x in re.split(r'[-_\s]+', v) if x and x not in ('vitrine', 'recorte', 'vet') and not re.match(r'^\d+(cm|psi)$', x)]
        v = ' '.join(w)
        for a_, b_ in (('frente verso', 'frente e verso'), ('frente tras', 'frente e trás'), ('cabecote', 'cabeçote')): v = v.replace(a_, b_)
        return v
    views = [view_of(im['view']) for im in p['images']] or ['']
    def alt_of(i):
        v = views[i] if i < len(views) else ''
        return p['name'] + (f' — {v}' if v and v != p['name'].lower() else '')
    slides = ''.join(f'<div class="gal__slide">{img_tag(im, alt_of(i), lazy=(i > 0))}</div>' for i, im in enumerate(imgs))
    tb = ''.join(f'<button type="button" aria-label="Ver foto {i + 1} de {len(imgs)}" aria-current="{"true" if i == 0 else "false"}">{img_tag(t, "")}</button>' for i, t in enumerate(thumbs))
    nav = f'<div class="gal__nav"><button type="button" data-gal="-1" aria-label="Foto anterior">{I["left"]}</button><button type="button" data-gal="1" aria-label="Próxima foto">{I["right"]}</button></div>' if len(imgs) > 1 else ''
    gal = f'<div class="gal" tabindex="-1" aria-label="Fotos do produto"><div class="gal__stage">{PILLS}{nav}<div class="gal__track">{slides}</div></div>' + (f'<div class="gal__thumbs">{tb}</div>' if len(imgs) > 1 else '') + '</div>'
    chips = ''
    if p.get('brand_slug'): chips += f'<a class="chip" href="{u("/marcas/" + p["brand_slug"])}">Marca {esc(p["brand_name"])}</a>'
    if slug in OWN_MADE: chips += f'<span class="chip chip--made">{I["badge"]}Fabricado pela 1000Medic em Pato Branco (PR)</span>'
    for ind in p.get('indicado', []): chips += f'<a class="chip" href="{u(ind["href"])}">Indicado para {esc(ind["label"])}</a>'
    wa = f'https://wa.me/{WA}?text=' + H.escape(re.sub(' ', '%20', 'Olá! Quero informações sobre ' + p['name'] + '.'))
    # visão
    def render_blocks(blocks, skip_kicker=True):
        out = ''; kicker = ''
        bl = list(blocks)
        if skip_kicker and bl and bl[0]['t'] == 'p' and len(bl[0]['text']) < 110 and not bl[0]['text'].endswith('.'):
            kicker = bl[0]['html']; bl = bl[1:]
        for b in bl:
            if b['t'] == 'p': out += f'<p>{fix_links(b["html"])}</p>'
            elif b['t'] in ('ul', 'ol'): out += f'<{b["t"]}>' + ''.join(f'<li>{fix_links(x)}</li>' for x in b['items']) + f'</{b["t"]}>'
            elif b['t'] == 'h3': out += fix_links(b['html']).replace('<h3>', '<h3>')
            elif b['t'] in ('table', 'dl'): out += fix_links(b['html'])
        return kicker, out
    vis = p.get('visao') or {'h2': '', 'blocks': []}
    vk, vhtml = render_blocks(vis['blocks'])
    vk = re.sub(r'^Para que serve (d)(a|o)s ', lambda m: f'Para que servem {m.group(2)}s ', vk)
    vk = re.sub(r'^Para que serve d(a|o) ', r'Para que serve \1 ', vk)
    side = imgs[2] if len(imgs) > 2 else (imgs[1] if len(imgs) > 1 else (imgs[0] if imgs else None))
    side_alt = alt_of(2 if len(imgs) > 2 else (1 if len(imgs) > 1 else 0))
    visao = f'''<section class="pp-sec" id="visao"><div class="wrap pp-split">
 <div><h2>{esc(vis['h2'] or 'Visão geral')}</h2>{f'<p class="kicker">{vk}</p>' if vk else ''}<div class="prose">{vhtml}</div>
 <div class="btns" style="margin-top:26px"><a class="btn" href="#orcamento">Solicitar orçamento {I['arr']}</a></div></div>
 <div class="stage-sm">{img_tag(side, side_alt) if side else ''}</div>
</div></section>''' if vis['blocks'] else ''
    # ficha
    fi = p.get('ficha')
    ficha = ''
    if fi and fi['blocks']:
        bl = list(fi['blocks']); fk = ''
        if bl and bl[0]['t'] == 'p' and len(bl[0]['text']) < 120 and not bl[0]['text'].endswith('.'):
            fk = bl[0]['html']; bl = bl[1:]
        groups = ''; cur = None; loose = ''
        def flush():
            nonlocal groups, cur
            if cur: groups += f'<div class="spec__group">{cur["h"]}{cur["body"]}</div>'
            cur = None
        for b in bl:
            if b['t'] == 'p' and len(b['text']) < 60 and not b['text'].endswith('.'):
                flush(); cur = {'h': f'<h3>{esc(b["text"])}</h3>', 'body': ''}
            elif b['t'] in ('ul', 'ol'):
                lst = '<ul class="checks">' + ''.join(f'<li>{fix_links(x)}</li>' for x in b['items']) + '</ul>'
                if cur is None: cur = {'h': '', 'body': ''}
                cur['body'] += lst
            else:
                htmlb = f'<p>{fix_links(b["html"])}</p>' if b['t'] == 'p' else fix_links(b.get('html', ''))
                if cur is None: cur = {'h': '', 'body': ''}
                cur['body'] += f'<div class="prose">{htmlb}</div>'
        flush()
        ficha = f'''<section class="pp-sec sec--sky" id="ficha"><div class="wrap spec">
 <div class="spec__aside"><h2>{esc(fi['h2'] or 'Ficha técnica')}</h2>{f'<p class="kicker">{fk}</p>' if fk else ''}<p class="muted" style="font-size:15.5px">Precisa de uma configuração específica ou do registro na Anvisa? Peça ao consultor junto com o orçamento.</p>
 <div class="btns"><a class="btn" href="#orcamento">Solicitar orçamento {I['arr']}</a></div></div>
 <div>{groups}</div>
</div></section>'''
    # perguntas
    pe = p.get('perguntas')
    faq = ''
    if pe and pe['blocks']:
        items = ''.join(f'<details><summary><h3>{esc(b["q"])}</h3><span class="pm">{I["plus"]}</span></summary><div class="ans">{fix_links(b["a"])}</div></details>' for b in pe['blocks'] if b['t'] == 'faq')
        sub = next((b['text'] for b in pe['blocks'] if b['t'] == 'p'), '')
        faq = f'''<section class="pp-sec" id="perguntas"><div class="wrap spec">
 <div class="spec__aside"><h2>{esc(pe['h2'] or 'Perguntas frequentes')}</h2>{f'<p class="kicker">{esc(sub)}</p>' if sub else ''}<p class="muted" style="font-size:15.5px">Não encontrou a sua dúvida? Pergunte direto a um consultor pelo WhatsApp.</p>
 <div class="btns"><a class="btn btn--ghost btn--wa" href="{wa}" target="_blank" rel="noopener">{I['wa']} Perguntar no WhatsApp</a></div></div>
 <div class="faq">{items}</div></div></section>'''
    # relacionados
    rel = [s for s in cat_products(p['category_slug']) if s != slug]
    if len(rel) < 3 and p.get('brand_slug'):
        rel += [s for s in L.get('/marcas/' + p['brand_slug'], {}).get('products', []) if s != slug and s not in rel and s in P]
    rel = rel[:3]
    same = all(P[s]['category_slug'] == p['category_slug'] for s in rel)
    rel_t = OUTROS.get(p['category_slug'], 'Produtos relacionados') if same else 'Produtos relacionados'
    related = f'''<section class="pp-sec sec--sky"><div class="wrap">
 <div class="sec__head"><h2>{esc(rel_t)}</h2><p class="lede"><a class="link" href="{u('/produtos/' + p['category_slug'])}">Ver a categoria completa</a></p></div>
 <div class="grid-p">{''.join(pcard(s) for s in rel)}</div></div></section>''' if rel else ''
    is_eq = p['category_slug'] in [c['slug'] for c in GROUPS['Equipamentos médicos']]
    band_txt = ('A assistência técnica da 1000Medic instala o equipamento, faz a manutenção e treina sua equipe para operar com segurança.' if is_eq
                else 'A equipe da 1000Medic orienta o uso, acompanha a entrega e cuida de trocas e garantia.')
    subnav = ''.join(f'<a href="#{i}">{t}</a>' for i, t, ok in (('visao', 'Visão geral', visao), ('ficha', 'Ficha técnica', ficha), ('perguntas', 'Perguntas', faq), ('assistencia', 'Assistência', True)) if ok)
    return f'''
<section class="pp-hero" data-enter><div class="wrap">
 {crumbs([('Início', '/'), ('Produtos', '/produtos'), (p['category_name'], '/produtos/' + p['category_slug']), (p['name'], None)])}
 <div class="pp-hero__grid">
  <div>
   <p class="eyebrow en">{esc(p['category_name'])}{' · ' + esc(LINHA.get(p['category_slug'], '')) if LINHA.get(p['category_slug']) else ''}</p>
   <h1 class="en">{esc(p['name'])}</h1>
   <div class="pp-meta en">{chips}</div>
   <div class="pp-lead en">{fix_links(p['lead_html'])}</div>
   <div class="btns en"><a class="btn" href="#orcamento">Solicitar orçamento {I['arr']}</a><a class="btn btn--ghost btn--wa" href="{wa}" target="_blank" rel="noopener">{I['wa']} Conversar no WhatsApp</a></div>
  </div>
  {gal}
 </div>
</div></section>
<nav class="subnav" aria-label="Seções do produto"><div class="wrap subnav__in">{subnav}<a class="btn" href="#orcamento">Solicitar orçamento</a></div></nav>
{visao}{ficha}{faq}
<section class="pp-sec" id="assistencia" style="padding-top:0"><div class="wrap"><div class="band">
 <div><h2>Suporte do começo ao fim</h2><p>{band_txt}</p>
 <div class="band__svcs"><span>Instalação e manutenção</span><span>Suporte técnico</span><span>Aplicação e treinamentos</span><span>Trocas e garantia</span></div></div>
 <a class="btn btn--white" href="{u('/assistencia-tecnica#solicitar')}">Solicitar assistência {I['arr']}</a>
</div></div></section>
{related}
''' + close_section(f'Orçamento para {esc(p["name"])}', 'Informe a quantidade e a cidade de entrega. Um consultor responde com proposta e prazo.', p['name'])

# ------------------------------------------------------------------ LISTAS
def list_page(path):
    d = L[path]; kind = d['kind']; slug = d['slug']
    ps = [s for s in d['products'] if s in P]
    n = len(ps)
    if kind == 'produtos':
        group = next((g for g, cs in GROUPS.items() if slug in [c['slug'] for c in cs]), 'Produtos')
        eyebrow = group + (' · ' + LINHA[slug] if slug in LINHA else '')
        title = d['heading']; lede = (f'{n} produtos nesta categoria, todos fabricados pela 1000Medic em Pato Branco (PR), com orçamento, entrega e assistência técnica.' if slug in OWN_CATS else f'{n} {"produto" if n == 1 else "produtos"} nesta categoria, com orçamento, entrega e assistência técnica da 1000Medic.') if n else 'Fale com um consultor para conhecer as opções disponíveis nesta categoria.'
        cr = [('Início', '/'), ('Produtos', '/produtos'), (title, None)]
        sibl = ''.join(f'<a class="chip" href="{u("/produtos/" + c["slug"])}"{" aria-current=\"page\"" if c["slug"] == slug else ""}>{esc(c["name"])}</a>' for cs in GROUPS.values() for c in cs)
    elif kind == 'marcas':
        name = d['heading'].replace('Produtos', '').strip()
        eyebrow = 'Marca'; title = f'Produtos {name}'
        lede = f'{n} {"produto" if n == 1 else "produtos"} {esc(name)} no catálogo da 1000Medic.' if name != '1000Medic' else f'{n} produtos com a marca 1000Medic. As injetoras de contraste e os aparelhos de raio-X são fabricados por nós em Pato Branco (PR).'
        cr = [('Início', '/'), ('Marcas', '/marcas'), (name, None)]
        sibl = ''.join(f'<a class="chip" href="{u("/marcas/" + s)}"{" aria-current=\"page\"" if s == slug else ""}>{esc(nm)}</a>' for s, nm, _ in BRANDS)
    else:
        eyebrow = 'Por especialidade' if kind == 'especialidade' else 'Por operação'
        title = d['heading']; lede = esc(d['intro'])
        cr = [('Início', '/'), (eyebrow, None), (title, None)]
        same = [(k.split('/')[-1], v['heading']) for k, v in L.items() if v['kind'] == kind]
        sibl = ''.join(f'<a class="chip" href="{u("/" + kind + "/" + s)}"{" aria-current=\"page\"" if s == slug else ""}>{esc(nm)}</a>' for s, nm in same)
    if ps:
        grid = f'<div class="grid-p">{"".join(pcard(s) for s in ps)}</div>'
    else:
        # categoria vazia: a página redireciona (ver build) e, se o navegador não seguir, mostra o caminho
        to = EMPTY_TO.get(slug, '/produtos'); to_name = CAT_NAME.get(to.split('/')[-1], 'Catálogo completo') if to != '/produtos' else 'Catálogo completo'
        grid = f'<div class="empty"><p>Os produtos desta linha estão em {esc(to_name)}.</p><a class="btn" href="{u(to)}">Ver {esc(to_name.lower() if to != "/produtos" else "o catálogo completo")}</a></div>'
    sec_title = d.get('section_title') or 'Produtos'
    sec_title = re.sub(r'^(\d+) produtos indicados para', r'\1 produtos indicados para', sec_title)
    closing = d.get('closing_html', '')
    close_box = f'''<div class="list-close"><div>{f'<p class="q">{esc(d.get("closing_eyebrow"))}</p>' if d.get('closing_eyebrow') else ''}<p class="txt">{fix_links(closing)}</p></div><a class="btn" href="{u('/contato')}">Falar com um consultor {I['arr']}</a></div>''' if closing else ''
    return f'''
<section class="phero" data-enter><div class="wrap">
 {crumbs(cr)}
 <div class="phero__grid"><div><p class="eyebrow en">{esc(eyebrow)}</p><h1 class="en">{esc(title)}</h1><p class="lede en">{lede}</p></div></div>
</div>{PILLS}</section>
<section class="sec--tight" style="padding-top:36px"><div class="wrap"><div class="chips" style="margin-bottom:44px">{sibl}</div>
 <h2 style="font-size:clamp(24px,2.4vw,32px);margin-bottom:26px">{esc(sec_title)}</h2>
 {grid}{close_box}
</div></section>'''

def produtos_index():
    secs = ''
    chips = ''.join(f'<a class="chip" href="#{c["slug"]}">{esc(c["name"])}</a>' for cs in GROUPS.values() for c in cs)
    for g, cats in GROUPS.items():
        secs += f'<h2 style="margin:64px 0 8px">{g}</h2>'
        for c in cats:
            ps = cat_products(c['slug'])
            secs += f'''<div id="{c['slug']}" style="scroll-margin-top:110px;margin-top:40px"><div class="cats__label"><h3><a class="link" style="color:var(--navy)" href="{u('/produtos/' + c['slug'])}">{esc(c['name'])}</a></h3><span class="muted">{len(ps)} {"produto" if len(ps) == 1 else "produtos"} · {esc(LINHA.get(c['slug'], ''))}</span></div><div class="grid-p">{''.join(pcard(s) for s in ps)}</div></div>'''
    return f'''
<section class="phero" data-enter><div class="wrap">
 {crumbs([('Início', '/'), ('Produtos', None)])}
 <div class="phero__grid"><div><p class="eyebrow en">Catálogo</p><h1 class="en">Catálogo de produtos para a saúde</h1><p class="lede en">{N_PROD} produtos em {N_CATS} categorias: equipamentos médicos e insumos para diagnóstico por imagem, centro cirúrgico, UTI e veterinária.</p></div>
 <div class="phero__meta en"><button class="btn btn--ghost" type="button" data-search-open>{I['search']} Buscar produto</button></div></div>
</div>{PILLS}</section>
<section class="sec--tight" style="padding-top:36px"><div class="wrap"><div class="chips">{chips}</div>{secs}</div></section>
''' + close_section()

def marcas_index():
    cards = ''
    for slug, name, ps in BRANDS:
        lg = BRAND_LOGO.get(slug)
        mark = f'<img src="{a("img/marcas/" + lg + ".svg")}" alt="{esc(name)}" loading="lazy">' if lg else f'<span class="wm">{esc(name)}</span>'
        cards += f'<a class="brand" href="{u("/marcas/" + slug)}">{mark}<small>{len(ps)} {"produto" if len(ps) == 1 else "produtos"}</small></a>'
    return f'''
<section class="phero" data-enter><div class="wrap">
 {crumbs([('Início', '/'), ('Marcas', None)])}
 <div class="phero__grid"><div><p class="eyebrow en">Marcas</p><h1 class="en">Marcas distribuídas pela 1000Medic</h1><p class="lede en">Encontre os produtos pela marca do fabricante. Todos com venda, entrega e assistência técnica da 1000Medic.</p></div></div>
</div>{PILLS}</section>
<section class="sec--tight"><div class="wrap"><div class="brands">{cards}</div></div></section>
''' + close_section()

# ------------------------------------------------------------------ SOBRE NÓS
TIMELINE = [
 ('2003', 'Fundação em Pato Branco', 'A 1000Medic começa a operar em novembro de 2003, atendendo hospitais e clínicas do sudoeste do Paraná.', ('tl-sede-2003',)),
 ('2012', 'Meios de contraste da GE HealthCare', 'Começa a parceria com a GE HealthCare e a distribuição de meios de contraste, até hoje uma das principais linhas da empresa.', ('tl-contrastes',)),
 ('2013', '10 anos e as primeiras injetoras SinoPower', 'No aniversário de 10 anos chegam ao catálogo as primeiras injetoras de contraste SinoPower.', ('tl-injetora-2013',)),
 ('2016', 'Sede nova 1000Medic', 'A matriz passa a funcionar em novas instalações em Pato Branco, com as equipes comercial e técnica ampliadas.', ('matriz-lateral',)),
 ('2018', 'Fabricação do Probe Cover', 'Fomos pioneiros na fabricação do Probe Cover, protetor de sonda, e ampliamos a rede logística para todo o país.', ('tl-probe-cover',)),
 ('2019', 'Equipamentos médico-hospitalares', 'Entram no catálogo bombas de infusão, aparelhos de anestesia, monitores e eletrocardiógrafos.', ('tl-anestesia',)),
 ('2020', 'Fábrica própria', 'Inauguramos a fábrica em plena pandemia de Covid-19 e colocamos a produção a serviço da vida: fabricamos máscaras para proteger profissionais de saúde e a população quando o país mais precisava.', ('fabrica-interna',)),
 ('2022', 'Bioimpressora Dr. Invivo 4D', 'Trouxemos ao mercado brasileiro a bioimpressora Dr. Invivo 4D.', ('tl-dr-invivo',)),
 ('2023', '20 anos e a linha de ultrassons', 'Completamos 20 anos e lançamos no Brasil a linha de aparelhos de ultrassom.', ('tl-ultrassom',)),
 ('2024', 'Equipamentos fabricados no Brasil', 'Saem da fábrica os primeiros monitores multiparâmetro e injetoras de contraste produzidos pela 1000Medic. No mesmo ano começam as obras da nova fábrica.', ('tl-injetora-1000medic', 'tl-n1012')),
 ('2025', 'Inauguração da nova fábrica', 'A nova fábrica da 1000Medic é inaugurada em Pato Branco (PR), ao lado da sede.', ('fachada-matriz',)),
 ('2026', 'Raios-X Fóton1000R, SinoMRI e SinoAngio', 'Começa a fabricação dos aparelhos de raio-X Fóton1000R e das injetoras de contraste SinoMRI-BP e SinoAngio-1200 em Pato Branco. São 23 anos de operação, com centro de distribuição em Sumaré (SP), filial em Palhoça (SC) e clientes em todo o Brasil.', ('tl-foton1000r', 'tl-sinomri', 'tl-sinoangio')),
]
TL_ALT = {
 'tl-sede-2003': 'Primeira sede da 1000Medic em Pato Branco, com a fachada verde',
 'tl-contrastes': 'Meios de contraste da GE HealthCare: macrocíclicos, isosmolares, paramagnéticos e não-iônicos',
 'tl-injetora-2013': 'Primeira injetora de contraste do catálogo da 1000Medic',
 'matriz-lateral': 'Prédio da matriz da 1000Medic em Pato Branco',
 'tl-probe-cover': 'Caixa do Probe Cover 1000Medic, protetor de sonda para ultrassonografia',
 'tl-anestesia': 'Aparelho de anestesia, monitor multiparâmetro e bomba de infusão',
 'fabrica-interna': 'Área interna da fábrica da 1000Medic',
 'tl-dr-invivo': 'Bioimpressora Dr. Invivo 4D',
 'tl-ultrassom': 'Aparelhos de ultrassom Apogee 5300 e Apogee 6300',
 'tl-injetora-1000medic': 'Injetora de contraste SinoPower-D, fabricada pela 1000Medic em Pato Branco',
 'tl-n1012': 'Monitor multiparâmetro N1012, fabricado pela 1000Medic, visto de frente e de trás',
 'fachada-matriz': 'Nova fábrica da 1000Medic ao lado da sede, em Pato Branco',
 'tl-foton1000r': 'Aparelho de raio-X Fóton1000R Pro, fabricado pela 1000Medic',
 'tl-sinomri': 'Injetora de contraste SinoMRI-BP para ressonância magnética, fabricada pela 1000Medic',
 'tl-sinoangio': 'Injetora de contraste SinoAngio-1200 para hemodinâmica, fabricada pela 1000Medic',
 'fachada-mural-2': 'Fachada da nova fábrica da 1000Medic em Pato Branco, com o letreiro e o mural',
 'raio-x-fabrica': 'Aparelho de raio-X Fóton1000R montado na fábrica da 1000Medic em Pato Branco',
 'producao-injetora': 'Injetora de contraste 1000Medic completa, com o console de comando',
}
# home: fabricação ano a ano (os textos vêm da linha do tempo de Sobre nós)
FAB_TL = [
 ('2018', 'Começa a fabricação do Probe Cover', 'Fomos pioneiros na fabricação do Probe Cover, protetor de sonda para ultrassonografia.', ('tl-probe-cover',)),
 ('2020', 'Fábrica própria em Pato Branco (PR)', 'Inauguramos a fábrica em plena pandemia de Covid-19 e fabricamos máscaras para proteger profissionais de saúde e a população.', ('fabrica-interna',)),
 ('2024', 'Primeiros monitores e injetoras produzidos pela 1000Medic', 'No mesmo ano começam as obras da nova fábrica.', ('tl-injetora-1000medic', 'tl-n1012')),
 ('2025', 'Nova fábrica inaugurada ao lado da sede', '', ('fachada-mural-2',)),
 ('2026', 'Raio-X Fóton1000R, SinoMRI e SinoAngio em produção', 'A fábrica passa a produzir também os aparelhos de raio-X Fóton1000R e as injetoras de contraste SinoMRI-BP, para ressonância magnética, e SinoAngio-1200, para hemodinâmica.', ('raio-x-fabrica', 'tl-sinomri', 'tl-sinoangio', 'producao-injetora')),
]
# Produto em fundo claro: aparece inteiro (sem corte), com respiro, e o ano em azul.
TL_FIT = {'tl-contrastes': '#fff', 'tl-injetora-2013': '#fff', 'tl-probe-cover': '#fff', 'tl-anestesia': '#fff',
          'tl-dr-invivo': '#ebebeb', 'tl-ultrassom': '#fff', 'tl-injetora-1000medic': '#fff', 'tl-n1012': '#fff', 'tl-foton1000r': '#fff',
          'tl-sinomri': '#fff', 'tl-sinoangio': '#fff'}
# Foto que precisa aparecer inteira (todo mundo na foto): sem corte, com a própria foto desfocada no fundo.
TL_BLUR = {'primeira-injetora': 'tl-primeira-injetora-blur'}
TL_POS = {'tl-sede-2003': '50% 50%', 'matriz-lateral': '50% 50%'}
def tl_img(k, pin=False):
    big = inst(k, True); small = inst(k, False)
    cls, style, extra = [], [], ''
    if k in TL_FIT: cls += ['fit', 'fit--prod']; style.append(f'background-color:{TL_FIT[k]}'); extra = ' data-light="1"'
    if k in TL_BLUR: cls += ['fit', 'fit--blur']; style.append(f"background-image:url('{a(inst(TL_BLUR[k])[0])}')")
    if k in TL_POS: style.append(f'object-position:{TL_POS[k]}')
    if pin: extra += f' data-img="{k}" aria-hidden="true" draggable="false"'
    return (f'<img src="{a(big[0])}" srcset="{a(small[0])} 900w, {a(big[0])} {big[1]}w" sizes="(min-width: 900px) 45vw, 100vw" '
            f'width="{big[1]}" height="{big[2]}" alt="{"" if pin else esc(TL_ALT[k])}"' + (f' class="{" ".join(cls)}"' if cls else '')
            + (f' style="{";".join(style)}"' if style else '') + extra + ' loading="lazy" decoding="async">')
def tl_m(y, ims):
    if len(ims) == 1: return f'<div class="m">{tl_img(ims[0])}</div>'
    dots = ''.join(f'<button type="button" aria-label="Foto {i + 1} de {len(ims)}"></button>' for i in range(len(ims)))
    return (f'<div class="m m--rail"><div class="m__track" tabindex="0" aria-label="Fotos de {y}, deslize para o lado">{"".join(tl_img(k) for k in ims)}</div>'
            f'<div class="m__dots">{dots}</div></div>')
CHEV = lambda d: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{"M15 6l-6 6 6 6" if d < 0 else "M9 6l6 6-6 6"}"/></svg>'
def sobre():
    pins = ''.join(tl_img(k, pin=True) for k in dict.fromkeys(k for x in TIMELINE for k in x[3]))
    bar = ''.join(f'<li><a href="#ano-{y}" data-year="{y}">{y}</a></li>' for y, *_ in TIMELINE)
    steps = ''.join(f'''<li class="tl__step" id="ano-{y}" data-year="{y}" data-img="{' '.join(ims)}">{tl_m(y, ims)}<p class="y">{y}</p><h3>{t}</h3><p>{txt}</p></li>''' for y, t, txt, ims in TIMELINE)
    return f'''
<section class="cover" data-enter>
 {cover_media('fachada-mural', 'fachada-vertical', 'Fábrica da 1000Medic em Pato Branco, Paraná, com o letreiro e os murais na fachada', '58% 45%', '66% 62%')}
 <div class="wrap cover__in">
  {crumbs([('Início', '/'), ('Sobre nós', None)])}
  <p class="eyebrow en">Sobre a 1000Medic</p>
  <h1>{split_words('Fabricante e distribuidora de equipamentos médicos desde 2003')}</h1>
  <p class="lede en" style="--d:.6s">Nascemos em Pato Branco (PR) para atender o sudoeste do Paraná. Hoje fabricamos as nossas injetoras de contraste e aparelhos de raio-X e fornecemos equipamentos, insumos e assistência técnica para hospitais e clínicas de todo o país.</p>
  <div class="btns en" style="--d:.75s"><a class="btn btn--white" href="#historia">Ver a linha do tempo {I['arr']}</a><a class="btn btn--line-light" href="{u('/contato')}">Falar com a equipe</a></div>
 </div>
 <div class="wrap cover__facts en" style="--d:.9s"><span><b>Fábrica própria</b> desde 2020</span><span><b>Desde 2003</b> em Pato Branco (PR)</span><span><b>CD</b> em Sumaré (SP)</span><span><b>Filial</b> em Palhoça (SC)</span></div>
 {seal('ab')}
</section>

<section class="sec"><div class="wrap story">
 <div><p class="eyebrow">Nossa história</p><p class="story__big">De distribuidora regional a fabricante, com <span class="grad">fábrica própria</span> em Pato Branco, centro de distribuição em São Paulo e filial em Santa Catarina.</p>
  <figure class="story__img">{photo('letreiro', 'Letreiro da 1000Medic na fachada da fábrica em Pato Branco')}</figure></div>
 <div>
  <p>A 1000Medic começou em novembro de 2003, em Pato Branco, no Paraná, atendendo hospitais e clínicas do sudoeste do estado. Com o planejamento estratégico, a operação cresceu e passou a atender todo o território nacional.</p>
  <p>A fabricação começou em 2018, com o Probe Cover, protetor de sonda. Em 2020 inauguramos a fábrica própria e, em 2024, saíram dela as primeiras injetoras de contraste e os primeiros monitores multiparâmetro com a marca 1000Medic.</p>
  <p>Em 2025 inauguramos a nova fábrica, ao lado da sede, e em 2026 começamos a fabricar os aparelhos de raio-X Fóton1000R.</p>
  <p>Junto com a fabricação, seguimos distribuindo marcas como GE HealthCare, Sino MDT e Biolight, com centro de distribuição em Sumaré (SP), filial em Palhoça (SC) e assistência técnica própria.</p>
  <div class="facts">
   <div class="fact"><b>2003</b><span>Fundação em Pato Branco (PR)</span></div>
   <div class="fact"><b>2020</b><span>Fábrica própria em Pato Branco</span></div>
   <div class="fact"><b>3 unidades</b><span>Pato Branco, Sumaré e Palhoça</span></div>
  </div>
 </div>
</div></section>

<section class="sec sec--soft" id="historia" style="scroll-margin-top:var(--head-h)"><div class="wrap">
 <div class="sec__head"><div><p class="eyebrow">Linha do tempo</p><h2>De 2003 a 2026</h2></div><p class="lede">Os marcos que levaram a 1000Medic de distribuidora regional a fabricante com atuação nacional. Role a página ou escolha um ano.</p></div>
 <div class="tl">
  <div class="tl__pin"><div class="tl__media">{pins}<span class="tl__year" aria-hidden="true">2003</span><div class="tl__ctrl"><button type="button" class="tl__nav" data-dir="-1" aria-label="Foto anterior">{CHEV(-1)}</button><span class="tl__dots" aria-hidden="true"></span><button type="button" class="tl__nav" data-dir="1" aria-label="Próxima foto">{CHEV(1)}</button></div></div><nav aria-label="Anos da linha do tempo"><ol class="tl__bar">{bar}</ol></nav></div>
  <ol class="tl__steps">{steps}</ol>
 </div>
</div></section>

<section class="sec"><div class="wrap">
 <div class="sec__head"><div><p class="eyebrow">Fabricação</p><h2>Fabricação no Brasil, em Pato Branco</h2></div><p class="lede">Todas as injetoras de contraste e todos os aparelhos de raio-X com a marca 1000Medic são fabricados aqui.</p></div>
 <div class="gallery3">
  <figure>{photo('producao-injetora', 'Injetora de contraste 1000Medic completa, com o console de comando')}</figure>
  <figure>{photo('raio-x-fabrica', 'Aparelho de raio-X Fóton1000R montado na fábrica da 1000Medic em Pato Branco')}</figure>
  <figure>{photo('raio-x-console', 'Painel de comando do raio-X Fóton1000R, com o logo da 1000Medic na coluna')}</figure>
 </div>
</div></section>

<section class="sec sec--soft" id="equipe"><div class="wrap">
 <div class="sec__head"><div><p class="eyebrow">Pessoas</p><h2>Uma equipe nota 1000!</h2></div><p class="lede">Temos uma equipe de profissionais dedicados e competentes, que diariamente fazem a diferença no dia a dia, levando produtos de qualidade, um atendimento ágil, serviços de excelência e comprometimento com nossos clientes e com as vidas que são impactadas com nossos produtos. <a class="more" href="{u('/trabalhe-conosco')}">Trabalhe conosco {I['right']}</a></p></div>
 <div class="trio">
  <figure>{photo('equipe-copa', 'Equipe da 1000Medic reunida na matriz, com a camisa amarela da empresa')}</figure>
  <figure>{photo('equipe-trofeu', 'Equipe da 1000Medic com o troféu dos Jogos dos Trabalhadores de Pato Branco, em frente à fábrica')}</figure>
  <figure>{photo('equipe-natal', 'Equipe da 1000Medic na recepção da matriz decorada para o Natal')}</figure>
 </div>
</div></section>

<section class="sec"><div class="wrap">
 <div class="sec__head"><div><p class="eyebrow">Cultura organizacional</p><h2>Propósito, missão, visão e valores</h2></div><p class="lede">O que orienta as decisões da 1000Medic com clientes, fornecedores e equipe.</p></div>
 <div class="purpose"><span class="tag">Propósito</span><p>Entregamos soluções que ajudam a salvar vidas!</p></div>
 <div class="mvv">
  <div class="mvv__card"><span class="tag">Missão</span><p>Oferecer soluções inteligentes, que impactam na vida das pessoas no cuidado com a saúde.</p></div>
  <div class="mvv__card"><span class="tag">Visão</span><p>Ser a melhor empresa que oferece soluções inteligentes para a saúde no Brasil.</p></div>
 </div>
 <div class="mvv__card mvv__card--vals"><span class="tag">Valores</span>
  <ul class="vals">
   <li>{I['users']}<span>Respeito</span></li>
   <li>{I['scale']}<span>Ética</span></li>
   <li>{I['bulb']}<span>Inovação</span></li>
   <li>{I['badge']}<span>Comprometimento</span></li>
   <li>{I['heart']}<span>Valorização da Vida</span></li>
   <li>{I['globe']}<span>Responsabilidade Social</span></li>
  </ul>
 </div>
</div></section>

<section class="sec sec--soft" id="unidades"><div class="wrap">
 <div class="sec__head"><div><p class="eyebrow">Unidades</p><h2>Três unidades para atender o Brasil</h2></div><p class="lede">A matriz concentra a fábrica e a administração. Sumaré e Palhoça encurtam o caminho até os clientes do Sudeste e do Sul.</p></div>
 <div class="units">
  <article class="unit">{photo('fachada-matriz', 'Fábrica e matriz da 1000Medic em Pato Branco')}<div class="unit__t"><span>Matriz e fábrica</span><b>Pato Branco (PR)</b><p>R. Lídio Oltramari, Fraron</p></div></article>
  <article class="unit">{photo('cd-sumare', 'Centro de distribuição da 1000Medic em Sumaré')}<div class="unit__t"><span>Centro de distribuição</span><b>Sumaré (SP)</b></div></article>
  <article class="unit">{photo('filial-palhoca', 'Filial da 1000Medic em Palhoça')}<div class="unit__t"><span>Filial</span><b>Palhoça (SC)</b></div></article>
 </div>
</div></section>

<section class="sec--tight"><div class="wrap"><div class="band">
 <div><h2>Trabalhe na 1000Medic</h2><p>Vagas na matriz, na fábrica e nas filiais. Veja as oportunidades abertas e candidate-se.</p></div>
 <a class="btn btn--white" href="{u('/trabalhe-conosco')}">Ver vagas abertas {I['arr']}</a>
</div></div></section>
''' + close_section()

def product_jsonld(slug):
    out = []
    for raw in HEADS.get('/produto/' + slug, {}).get('jsonld', []):
        if slug not in OWN_MADE: out.append(raw); continue
        o = json.loads(raw); hit = False
        for x in (o.get('@graph') if isinstance(o, dict) and '@graph' in o else [o]):
            if isinstance(x, dict) and x.get('@type') == 'Product':
                x['manufacturer'] = {'@type': 'Organization', 'name': '1000Medic', 'url': DOMAIN + '/'}; hit = True
        out.append(json.dumps(o, ensure_ascii=False) if hit else raw)
    return out

def sobre_jsonld():
    org = json.loads(HEADS['/quem-somos']['jsonld'][0])['@graph']
    items = [{"@type": "ListItem", "position": i + 1, "item": {"@type": "Event", "name": f"{y} · {t}", "description": txt, "startDate": y, "organizer": {"@id": "/#organizacao"}}} for i, (y, t, txt, _) in enumerate(TIMELINE)]
    graph = [g for g in org if g.get('@type') != 'ItemList'] + [{"@type": "ItemList", "name": "Linha do tempo da 1000Medic", "itemListElement": items}]
    out = [json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)]
    out += HEADS['/quem-somos']['jsonld'][1:]
    return out

# ------------------------------------------------------------------ ASSISTÊNCIA
def assistencia():
    return f'''
<section class="hero hero--soft" data-enter><div class="wrap hero__grid">
 <div>
  {crumbs([('Início', '/'), ('Assistência técnica', None)])}
  <p class="eyebrow en">Assistência técnica</p>
  <h1 class="en">Assistência técnica em equipamentos médicos</h1>
  <p class="lede en">Instalação, manutenção, suporte técnico e treinamentos para equipamentos médicos, com atendimento às necessidades e particularidades de cada cliente.</p>
  <div class="callout en">{I['badge']}<span>Única empresa do Brasil habilitada a prestar serviços nos equipamentos da marca Sino MDT.</span></div>
  <div class="btns en"><a class="btn" href="#solicitar">Abrir chamado técnico {I['arr']}</a><a class="btn btn--ghost btn--wa" href="https://wa.me/{WA}" target="_blank" rel="noopener">{I['wa']} Conversar no WhatsApp</a></div>
 </div>
 <div class="hero__media">{photo('instalacao-tc-limpa', 'Injetora de contraste instalada pela equipe técnica da 1000Medic', 'en-img', lazy=False)}</div>
</div>{PILLS}</section>

<section class="sec"><div class="wrap">
 <div class="sec__head"><h2>Quatro serviços para o equipamento seguir funcionando</h2><p class="lede">Da instalação à manutenção, a equipe técnica da 1000Medic acompanha o equipamento.</p></div>
 <div class="svc__list svc__list--4">
  <div class="svc__item">{I['wrench']}<b>Instalação e manutenção</b><p>Entregamos, instalamos e mantemos os equipamentos adquiridos pelos nossos clientes.</p></div>
  <div class="svc__item">{I['headset']}<b>Suporte técnico</b><p>Equipe especializada que cuida dos seus equipamentos de forma eficaz e ágil.</p></div>
  <div class="svc__item">{I['cap']}<b>Aplicação e treinamentos</b><p>Treinamentos online e presenciais para operar os produtos com segurança.</p></div>
  <div class="svc__item">{I['shield']}<b>Trocas e garantia</b><p>Abra um chamado e nossa equipe orienta todo o processo de troca ou garantia.</p></div>
 </div>
</div></section>

<section class="sec sec--sky"><div class="wrap">
 <div class="sec__head"><h2>Injetoras instaladas em salas de tomografia e ressonância</h2><p class="lede">Algumas das instalações feitas pela equipe técnica da 1000Medic em hospitais e clínicas de imagem.</p></div>
 <div class="gallery3">
  <figure>{photo('instalacao-tc1-limpa', 'Injetora de contraste ao lado de tomógrafo')}</figure>
  <figure>{photo('instalacao-tc4-limpa', 'Injetora de contraste instalada em hospital')}</figure>
  <figure>{photo('instalacao-rm', 'Sala de ressonância magnética com injetora')}</figure>
 </div>
</div></section>

<section class="sec sec--sky" id="solicitar"><div class="wrap close">
 <div><p class="eyebrow">Chamado técnico</p><h2>Solicitar assistência</h2><p class="lede" style="margin-top:18px">Informe o equipamento e o tipo de atendimento. Nossa equipe técnica retorna o contato.</p>{channels()}</div>
 {lead_form('assistencia')}
</div></section>'''

# ------------------------------------------------------------------ CONTATO / TRABALHE / PARCEIRO
def contato():
    return f'''
<section class="phero" data-enter><div class="wrap">
 {crumbs([('Início', '/'), ('Fale Conosco', None)])}
 <div class="phero__grid"><div><p class="eyebrow en">Contato</p><h1 class="en">Fale Conosco 1000Medic</h1><p class="lede en">Dúvida sobre produtos, serviços ou compras? Fale com a equipe pelo canal que preferir ou deixe sua mensagem no formulário.</p></div></div>
</div>{PILLS}</section>
<section class="sec light"><div class="wrap close">
 <div><h2>Canais de atendimento</h2>{channels(True)}
  <div class="callout" style="margin-top:22px;background:var(--sky-50)">{I['pin']}<span>1000Medic Distribuidora Importadora Exportadora de Medicamentos Ltda.<br>R. Lídio Oltramari, 1796, Fraron – CEP 85503-381, Pato Branco / PR</span></div>
 </div>
 {lead_form('orcamento')}
</div></section>'''

def trabalhe():
    return f'''
<section class="hero hero--soft" data-enter><div class="wrap hero__grid">
 <div>
  {crumbs([('Início', '/'), ('Trabalhe conosco', None)])}
  <p class="eyebrow en">Carreiras na 1000Medic</p>
  <h1 class="en">Trabalhe na 1000Medic</h1>
  <p class="lede en">Faça parte de uma equipe que atua com o propósito de ajudar a salvar vidas em todo o Brasil. As vagas abertas ficam no nosso portal de recrutamento.</p>
  <div class="btns en"><a class="btn" href="https://oportunidades.mindsight.com.br/1000medic?country=BR&amp;page=1" target="_blank" rel="noopener">Ver vagas abertas {I['arr']}</a></div>
 </div>
 <div class="hero__media">{photo('equipe-trofeu', 'Equipe da 1000Medic com o troféu dos Jogos dos Trabalhadores de Pato Branco, em frente à fábrica', 'en-img', lazy=False)}</div>
</div>{PILLS}</section>
<section class="sec"><div class="wrap">
 <div class="sec__head"><h2>Por que trabalhar na 1000Medic</h2><p class="lede">Equipamentos que saem daqui estão em uso em hospitais e clínicas do país inteiro.</p></div>
 <div class="svc__list svc__list--4">
  <div class="svc__item">{I['heart']}<b>Propósito ligado à saúde</b><p>O trabalho de cada área chega ao paciente: venda, fábrica, logística e assistência técnica.</p></div>
  <div class="svc__item">{I['leaf']}<b>Inovação com responsabilidade</b><p>Inovação e sustentabilidade fazem parte do dia a dia, com coerência e integridade.</p></div>
  <div class="svc__item">{I['users']}<b>Espaço para aprender</b><p>Um ambiente que dá oportunidades de aprendizado e evolução.</p></div>
  <div class="svc__item">{I['badge']}<b>Excelência em cada entrega</b><p>Qualidade, segurança e agilidade orientam os resultados, todos os dias.</p></div>
 </div>
</div></section>
<section class="sec--tight" style="padding-top:0"><div class="wrap"><div class="band">
 <div><h2>O próximo passo da sua carreira</h2><p>Confira as oportunidades disponíveis e participe do processo seletivo que mais combina com o seu momento profissional.</p></div>
 <a class="btn btn--white" href="https://oportunidades.mindsight.com.br/1000medic?country=BR&amp;page=1" target="_blank" rel="noopener">Ver vagas abertas {I['arr']}</a>
</div></div></section>'''

def parceiro():
    return f'''
<section class="phero" data-enter><div class="wrap">
 {crumbs([('Início', '/'), ('Parceiro distribuidor', None)])}
 <div class="phero__grid"><div><p class="eyebrow en">Parceiro distribuidor</p><h1 class="en">Seja um distribuidor parceiro da 1000Medic</h1><p class="lede en">Para empresas que vendem para hospitais e clínicas e querem incluir no portfólio os produtos que a 1000Medic distribui e fabrica.</p></div></div>
</div>{PILLS}</section>
<section class="sec light"><div class="wrap close">
 <div><h2>O que a parceria inclui</h2>
  <ul class="channels" style="margin-top:24px">
   <li><a href="{u('/produtos')}">{I['check']}<span><small>Catálogo</small><b>{N_PROD} produtos em {N_CATS} categorias</b></span></a></li>
   <li><a href="{u('/assistencia-tecnica')}">{I['wrench']}<span><small>Pós-venda</small><b>Assistência técnica 1000Medic</b></span></a></li>
   <li><a href="{u('/quem-somos#unidades')}">{I['pin']}<span><small>Logística</small><b>Unidades no PR, SP e SC</b></span></a></li>
  </ul></div>
 {lead_form('parceiro')}
</div></section>'''

def legal(name):
    d = D['pages'][name]
    title = d['heading']
    return f'''
<section class="phero"><div class="wrap">
 {crumbs([('Início', '/'), (title, None)])}
 <h1>{esc(title)}</h1>
</div>{PILLS}</section>
<section class="sec legal"><div class="wrap"><div class="prose">{fix_links(d['html'])}</div></div></section>'''

# ------------------------------------------------------------------ BLOG
def blog_index():
    cards = ''
    for bp in D['blog']['index']:
        bi = blog_img(bp['img'])
        cards += f'<a class="post" href="{u("/blog/" + bp["slug"])}"><div class="post__img">{img_tag(bi, "")}</div><div class="post__b"><time>{esc(bp["date"])}</time><b>{esc(bp["title"])}</b></div></a>'
    return f'''
<section class="phero" data-enter><div class="wrap">
 {crumbs([('Início', '/'), ('Blog', None)])}
 <div class="phero__grid"><div><p class="eyebrow en">Blog</p><h1 class="en">Blog da 1000Medic</h1><p class="lede en">Artigos sobre equipamentos médicos, contraste, manutenção e planejamento de compras para hospitais e clínicas.</p></div></div>
</div>{PILLS}</section>
<section class="sec--tight"><div class="wrap"><div class="posts">{cards}</div></div></section>'''

def _norm(s):
    import unicodedata
    s = unicodedata.normalize('NFD', H.unescape(re.sub(r'<[^>]+>', ' ', s))).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()
def blog_body(slug):
    """corpo do artigo sem o primeiro h2 quando ele repete o título da página (já no h1)"""
    d = D['blog'][slug]; body = d['html'].strip()
    m = re.match(r'<h2>(.*?)</h2>\s*', body, re.S)
    if m:
        h, t = _norm(m.group(1)), _norm(d['title'])
        if h and (h.startswith(t) or t.startswith(h)): body = body[m.end():]
    # parágrafo inteiro marcado como título no site atual (<h2><p>…</p>resto</h2>), com o mesmo
    # parágrafo repetido logo depois: volta a ser parágrafo e a cópia sai
    def unwrap(m):
        first, rest = m.group(1), m.group(2).strip()
        return f'<p>{first}</p>' + (f'<p>{rest}</p>' if rest else '')
    body = re.sub(r'<h2>\s*<p>(.*?)</p>(.*?)</h2>(\s*<p>\1</p>)?', unwrap, body, flags=re.S)
    return body
def blog_desc(slug):
    """descrição do Google: primeira frase completa do artigo (a do site atual começa com "Publicado em" e termina cortada)"""
    m = re.search(r'<p>(.*?)</p>', blog_body(slug), re.S)
    t = re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', m.group(1)))).strip() if m else ''
    if len(t) <= 158: return t
    cut = max(t.rfind('. ', 0, 158), t.rfind('? ', 0, 158))
    return t[:cut + 1] if cut > 60 else t[:t.rfind(' ', 0, 155)].rstrip(',;:') + '…'
for _s in D['blog']:
    _h = HEADS.get('/blog/' + _s, {}).get('description') or ''
    if _s != 'index' and (_h.startswith('Publicado em') or _h.endswith('…')): SEO_DESC['/blog/' + _s] = blog_desc(_s)

def blog_post(slug):
    d = D['blog'][slug]; meta = next((x for x in D['blog']['index'] if x['slug'] == slug), {})
    cover = blog_img(d['img']) if d.get('img') else None
    others = [x for x in D['blog']['index'] if x['slug'] != slug][:3]
    oth = ''.join(f'<li><a class="link" href="{u("/blog/" + x["slug"])}">{esc(x["title"])}</a></li>' for x in others)
    body = blog_body(slug)
    return f'''
<section class="phero" data-enter><div class="wrap">
 {crumbs([('Início', '/'), ('Blog', '/blog'), (d['title'], None)])}
 <p class="eyebrow en">Blog 1000Medic · {esc(meta.get('date', ''))}</p>
 <h1 class="en" style="max-width:22ch">{esc(d['title'])}</h1>
</div>{PILLS}</section>
<section class="sec--tight"><div class="wrap art">
 <article>{f'<div class="art__cover">{img_tag(cover, d.get("img_alt") or d["title"], lazy=False)}</div>' if cover else ''}<div class="prose">{fix_links(body)}</div></article>
 <aside>
  <div class="aside-card"><b>Precisa de um orçamento?</b><p>Fale com um consultor sobre os equipamentos e insumos citados no artigo.</p><a class="btn" href="{u('/contato')}">Solicitar orçamento</a></div>
  <div class="aside-card" style="background:#fff"><b>Leia também</b><ul style="list-style:none;padding:0;margin:0;display:grid;gap:10px">{oth}</ul></div>
 </aside>
</div></section>'''

# ------------------------------------------------------------------ BUSCA / 404
def busca():
    return f'''
<section class="phero"><div class="wrap">
 {crumbs([('Início', '/'), ('Busca', None)])}
 <h1>Buscar produtos</h1><p class="lede" style="margin-top:12px">Procure pelo nome do produto, pela categoria ou pela marca.</p>
 <div class="btns" style="margin-top:24px"><button class="btn" type="button" data-search-open>{I['search']} Abrir a busca</button><a class="btn btn--ghost" href="{u('/produtos')}">Ver catálogo completo</a></div>
</div>{PILLS}</section>'''

def nf():
    return f'''<section class="nf"><div class="wrap"><p class="eyebrow" style="justify-content:center">Erro 404</p><h1>Página não encontrada</h1><p class="lede" style="margin:16px auto 28px">O endereço pode ter mudado. Use a busca ou volte para o catálogo.</p><div class="btns" style="justify-content:center"><a class="btn" href="{u('/produtos')}">Ver catálogo</a><button class="btn btn--ghost" type="button" data-search-open>{I['search']} Buscar produto</button></div></div></section>'''

# ------------------------------------------------------------------ BUILD
def build():
    os.makedirs(OUT, exist_ok=True)  # arquivos são sobrescritos (pasta sincronizada pelo OneDrive)
    os.makedirs(os.path.join(OUT, 'assets', 'img', 'marcas'), exist_ok=True)
    for f in ('site.css', 'site.js'):
        shutil.copy(os.path.join(B, 'static', f), os.path.join(OUT, 'assets', f))
        VER[f] = hashlib.md5(open(os.path.join(B, 'static', f), 'rb').read()).hexdigest()[:8]
    VB = {'1000medic': (41.9, 69, 116, 56.6), 'agfa': (33.7, 89.8, 132.6, 50.6), 'biolight': (31.1, 78.2, 137.7, 38.6), 'fanem': (30.5, 71.1, 145, 69.8),
          'gabmed': (19.2, 77.5, 161.6, 53), 'ge': (32, 55.9, 138, 100.2), 'sinomdt': (52.5, 63.7, 95, 72.6), 'siui': (42.4, 90.5, 115.1, 27.5)}
    for f in os.listdir(os.path.join(B, 'src_img', 'brands')):
        sv = open(os.path.join(B, 'src_img', 'brands', f), encoding='utf-8').read()
        k = f[:-4]
        if k in VB:
            x, y, w, h = VB[k]; pd = 2
            sv = re.sub(r'viewBox="[^"]*"', f'viewBox="{x - pd} {y - pd} {w + 2 * pd} {h + 2 * pd}"', sv, count=1)
            sv = re.sub(r'<svg([^>]*?)\s(width|height)="[^"]*"', r'<svg\1', sv); sv = re.sub(r'<svg([^>]*?)\s(width|height)="[^"]*"', r'<svg\1', sv)
        open(os.path.join(OUT, 'assets', 'img', 'marcas', f), 'w', encoding='utf-8').write(sv)
    # favicon a partir do logo
    fav = os.path.join(B, 'src_img', 'site', 'logo-CfLPoetw.webp')
    im = Image.open(fav).convert('RGBA'); bb = im.getbbox(); im = im.crop(bb)
    s = max(im.size); sq = Image.new('RGBA', (s, s), (255, 255, 255, 0)); sq.paste(im, ((s - im.width) // 2, (s - im.height) // 2))
    sq.resize((64, 64), Image.LANCZOS).save(os.path.join(OUT, 'assets', 'favicon.png'))
    bg = Image.new('RGBA', (s + 40, s + 40), (255, 255, 255, 255)); bg.paste(sq, (20, 20), sq); bg.convert('RGB').resize((180, 180), Image.LANCZOS).save(os.path.join(OUT, 'assets', 'apple-touch-icon.png'))

    # índice de busca
    idx = []
    for slug, p in P.items():
        ci = card_info(slug, 240)
        uu = file_of('/produto/' + slug) if MODE == 'preview' else 'produto/' + slug
        idx.append({'n': p['name'], 'c': p['category_name'], 'b': p.get('brand_name', ''), 'u': uu, 'i': 'assets/' + ci[0] if ci else ''})
    js = 'window.__IDX=' + json.dumps(idx, ensure_ascii=False) + ';'
    open(os.path.join(OUT, 'assets', 'search.js'), 'w', encoding='utf-8').write(js)
    VER['search.js'] = hashlib.md5(js.encode('utf-8')).hexdigest()[:8]


    pages = []; hidden = {'/busca'}
    def emit(path, fn, active='', **kw):
        write(path, page(path, fn, active, **kw)); pages.append(path)
        if kw.get('robots', '').startswith('noindex'): hidden.add(path)
    claude = '<meta name="claude:search" content="Proposta de novo site da 1000Medic, distribuidora e fabricante de equipamentos médicos. Página inicial com catálogo de produtos, fabricação própria, assistência técnica, marcas e formulário de orçamento, em visual claro e minimalista com fotos reais da fábrica, da matriz e da equipe.">' if MODE == 'preview' else ''
    emit('/', home, extra=claude)
    emit('/quem-somos', sobre, 'sobre', jsonld=sobre_jsonld())
    emit('/assistencia-tecnica', assistencia, 'assistencia')
    emit('/produtos', produtos_index)
    emit('/marcas', marcas_index, 'marcas')
    for path in L:
        empty = not [s for s in L[path]['products'] if s in P]
        kw = {'robots': 'noindex, follow', 'refresh': None} if empty else {}
        if empty:
            CUR['file'] = file_of(path); kw['refresh'] = u(EMPTY_TO.get(L[path]['slug'], '/produtos'))
        emit(path, lambda p=path: list_page(p), 'marcas' if path.startswith('/marcas') else '', **kw)
    for slug in P: emit('/produto/' + slug, lambda s=slug: product(s), jsonld=product_jsonld(slug))
    emit('/blog', blog_index, 'blog')
    for slug in D['blog']:
        if slug != 'index': emit('/blog/' + slug, lambda s=slug: blog_post(s), 'blog')
    emit('/contato', contato, 'contato')
    emit('/trabalhe-conosco', trabalhe)
    emit('/parceiro-distribuidor', parceiro)
    for nm in D['pages']: emit('/' + nm, lambda n=nm: legal(n))
    emit('/busca', busca, title='Buscar produtos · 1000Medic', desc='Busque produtos da 1000Medic por nome, categoria ou marca.', jsonld=[], robots='noindex, follow')
    CUR['file'] = '404.html'
    open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(nobreak(sem_contato(head('/404', title='Página não encontrada · 1000Medic', desc='Página não encontrada.', jsonld=[]).replace('<link rel="canonical"', '<meta name="robots" content="noindex"><link rel="canonical"') + header() + '<main id="conteudo">' + nf() + '</main>' + footer())))

    if MODE == 'preview':
        # GitHub Pages (branch gh-pages) serve os arquivos como estão, sem passar pelo Jekyll
        open(os.path.join(OUT, '.nojekyll'), 'w').close()
    if MODE == 'prod':
        sm = ''.join(f'<url><loc>{DOMAIN}{p if p != "/" else "/"}</loc><lastmod>{TODAY}</lastmod></url>' for p in pages if p not in hidden)
        open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
        open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nDisallow: /manager\nDisallow: /api/\nSitemap: {DOMAIN}/sitemap.xml\n')
    print(MODE, 'páginas:', len(pages) + 1, '->', OUT)

build()
