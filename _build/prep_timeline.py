# Imagens da linha do tempo (Sobre nós) -> src_img/inst/tl-*.webp (+ -900)
# Fontes: src_img/timeline (fotos enviadas pelo marketing) e src_img/site (fotos dos produtos).
import os
from PIL import Image, ImageChops, ImageFilter, ImageOps

B = os.path.dirname(os.path.abspath(__file__))
TL = os.path.join(B, 'src_img', 'timeline'); SITE = os.path.join(B, 'src_img', 'site'); OUT = os.path.join(B, 'src_img', 'inst')


def load(path):
    return ImageOps.exif_transpose(Image.open(path))


def on_white(im):
    """RGBA -> RGB sobre branco."""
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGB', im.size, (255, 255, 255)); bg.paste(im, mask=im.split()[3]); return bg
    return im.convert('RGB')


def trim(im, margin=0.04, thr=242):
    """Corta a sobra de fundo branco em volta do produto e devolve com uma margem uniforme."""
    rgb = on_white(im)
    mask = ImageChops.invert(rgb.convert('L')).point(lambda v: 255 if v > 255 - thr else 0)
    box = mask.getbbox() or (0, 0, *rgb.size)
    rgb = rgb.crop(box); w, h = rgb.size; m = int(max(w, h) * margin)
    out = Image.new('RGB', (w + 2 * m, h + 2 * m), (255, 255, 255)); out.paste(rgb, (m, m)); return out


def upscale(im, k=2):
    im = im.resize((im.width * k, im.height * k), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2))


def row(ims, gap=0.06):
    """Produtos lado a lado, alinhados pela base, na mesma altura."""
    h = max(i.height for i in ims)
    ims = [i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in ims]
    g = int(h * gap); w = sum(i.width for i in ims) + g * (len(ims) - 1)
    out = Image.new('RGBA', (w, h), (255, 255, 255, 0)); x = 0
    for i in ims: out.paste(i, (x, 0), i if i.mode == 'RGBA' else None); x += i.width + g
    return out


def alpha_trim(im):
    im = im.convert('RGBA'); return im.crop(im.split()[3].getbbox())


def save(k, im, big=1800):
    for w, suf in ((big, ''), (900, '-900')):
        c = im.copy(); c.thumbnail((w, w * 2), Image.LANCZOS)
        c.save(os.path.join(OUT, f'{k}{suf}.webp'), 'WEBP', quality=82, method=6)
    print(k, im.size)


# 2003: primeira sede, fachada verde (captura do Google Street View: a marca d'água do Google fica)
im = load(os.path.join(TL, 'sede-2003-streetview.jpg')).convert('RGB')
g = im.convert('L'); w, h = im.size
bottom = h
while bottom > h - 40 and sum(g.crop((0, bottom - 1, w, bottom)).getdata()) / w < 40: bottom -= 1
save('tl-sede-2003', im.crop((0, 0, w, bottom)))

# 2012: os quatro meios de contraste da GE HealthCare numa imagem só (frascos lado a lado)
f = {k: alpha_trim(load(os.path.join(SITE, n))) for k, n in (
    ('clariscan', 'p-contraste-clariscan-frasco-DTLJzva1.webp'), ('omnipaque', 'p-contraste-omnipaque-frasco-xBKrf3IS.webp'),
    ('visipaque', 'p-contraste-visipaque-frasco-CEGyNuHF.webp'), ('omniscan', 'p-contraste-omniscan-frasco-C8cg4CP3.webp'))}
save('tl-contrastes', trim(row([f['clariscan'], f['visipaque'], f['omniscan'], f['omnipaque']], gap=0.05), margin=0.03))

# 2013: a primeira injetora de contraste (foto enviada, pequena: ampliada 2x)
save('tl-injetora-2013', trim(upscale(load(os.path.join(TL, 'primeira-injetora-2013.jpg')).convert('RGB')), margin=0.05))

# 2018: Probe Cover; 2019: anestesia + monitor + bomba de infusão
save('tl-probe-cover', trim(load(os.path.join(TL, 'probe-cover-caixa.webp')), margin=0.03))
save('tl-anestesia', trim(load(os.path.join(TL, 'anestesia-monitor-bomba.webp')), margin=0.03))

# 2022: Dr. Invivo 4D (fundo cinza: estende o fundo na mesma cor, com a borda esfumada)
im = upscale(load(os.path.join(TL, 'dr-invivo-4d.jpg')).convert('RGB')); w, h = im.size
edge = [im.getpixel((x, y)) for x in range(0, w, 8) for y in (2, h - 3)] + [im.getpixel((x, y)) for y in range(0, h, 8) for x in (2, w - 3)]
bg = tuple(round(sum(p[c] for p in edge) / len(edge)) for c in range(3))
W, H = int(w * 1.5), int(h * 1.12)
canvas = Image.new('RGB', (W, H), bg)
feather = Image.new('L', (w, h), 0); f_in = 36
feather.paste(255, (f_in, f_in, w - f_in, h - f_in)); feather = feather.filter(ImageFilter.GaussianBlur(f_in / 2))
canvas.paste(im, ((W - w) // 2, (H - h) // 2), feather)
save('tl-dr-invivo', canvas)
print('  fundo Dr. Invivo:', '#%02x%02x%02x' % bg)

# 2023: linha de ultrassom (Apogee 5300 e 6300)
u = [alpha_trim(load(os.path.join(SITE, n))) for n in ('p-aparelho-de-ultrassom-apogee-5300-CQ1N1ZHL.webp', 'p-aparelho-de-ultrassom-apogee-6300-9g_Wk9Ra.webp')]
save('tl-ultrassom', trim(row(u, gap=0.04), margin=0.03))

# 2024: monitor N1012 (2º quadro do carrossel) e fundo desfocado da foto da equipe com a primeira injetora
save('tl-n1012', trim(load(os.path.join(SITE, 'p-monitor-multiparametro-n1012-frente-verso-DNmWCc7w.webp')), margin=0.03))
im = load(os.path.join(OUT, 'primeira-injetora.webp')).convert('RGB')
im.thumbnail((120, 120)); im = im.filter(ImageFilter.GaussianBlur(6))
im = Image.blend(im, Image.new('RGB', im.size, (20, 60, 100)), 0.25)
im.save(os.path.join(OUT, 'tl-primeira-injetora-blur.webp'), 'WEBP', quality=70); print('tl-primeira-injetora-blur', im.size)

# 2026: raio-X Fóton1000R Pro
save('tl-foton1000r', trim(load(os.path.join(SITE, 'p-aparelho-de-raio-x-foton1000r-pro-cBJkdnXg.webp')), margin=0.03))
