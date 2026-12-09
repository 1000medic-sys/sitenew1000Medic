# Fotos novas enviadas pelo marketing (fachada da fábrica, matriz e equipe) e do Instagram @somos1000medic -> src_img/inst
import os
from PIL import Image, ImageOps
B = os.path.dirname(os.path.abspath(__file__))
SRCS = [os.path.join(B, 'src_img', d) for d in ('novas', 'instagram')]; OUT = os.path.join(B, 'src_img', 'inst')
CROP = {'matriz-2025': (860, 0, 2000, 1125)}  # corta os carros estacionados (placas)
BIG = {'fachada-matriz': 2000, 'fachada-mural': 2000, 'fachada-mural-2': 2000}
for SRC, f in sorted((d, f) for d in SRCS for f in os.listdir(d)):
    k = f.rsplit('.', 1)[0]
    im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, f))).convert('RGB')
    if k in CROP: im = im.crop(CROP[k])
    for w, suf in ((BIG.get(k, 1800), ''), (900, '-900')):
        c = im.copy(); c.thumbnail((w, w * 2), Image.LANCZOS)
        c.save(os.path.join(OUT, f'{k}{suf}.webp'), 'WEBP', quality=80, method=6)
    print(k, im.size)
