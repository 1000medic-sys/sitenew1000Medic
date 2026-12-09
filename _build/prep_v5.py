# Fotos da rodada 5 -> src_img/inst
#  - raio-x-fabrica: Fóton1000R Pro montado na fábrica de Pato Branco (foto de 21/10/2026, BANCO CERTO/FOTON1000R PRO)
#  - raio-x-console: painel do Fóton1000R Pro com o logo 1000Medic na coluna (mesma pasta)
#  - tl-injetora-1000medic: injetora SinoPower-D com a marca 1000Medic, em fundo branco, para o ano de 2024 da linha do tempo
# Os originais ficam em src_img/fabrica/.
import os
from PIL import Image, ImageOps

B = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(B, 'src_img', 'fabrica'); SITE = os.path.join(B, 'src_img', 'site'); OUT = os.path.join(B, 'src_img', 'inst')


def save(k, im, big=1800):
    for w, suf in ((big, ''), (900, '-900')):
        c = im.copy(); c.thumbnail((w, w * 2), Image.LANCZOS)
        c.save(os.path.join(OUT, f'{k}{suf}.webp'), 'WEBP', quality=82, method=6)
    print(k, im.size)


def photo(fn):
    return ImageOps.exif_transpose(Image.open(os.path.join(SRC, fn))).convert('RGB')   # recodifica: sai sem EXIF


save('raio-x-fabrica', photo('raio-x-fabrica.jpg'))
save('raio-x-console', photo('raio-x-console.jpg'))

im = Image.open(os.path.join(SITE, 'p-bomba-injetora-contraste-sinopower-d-vista-geral-C-uKkD6q.webp')).convert('RGBA')
im = im.crop(im.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox())
bg = Image.new('RGB', im.size, (255, 255, 255)); bg.paste(im, mask=im.split()[3])
m = round(max(bg.size) * 0.03)
save('tl-injetora-1000medic', ImageOps.expand(bg, border=m, fill=(255, 255, 255)))
