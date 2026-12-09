# Fotos da rodada 4 -> src_img/inst
#  - instalacao-tc-limpa, instalacao-tc1-limpa, instalacao-tc4-limpa: injetora instalada ao lado do tomógrafo,
#    com a marca do tomógrafo apagada (SIEMENS/SOMATOM Scope, logo GE, TOSHIBA/Alexion)
#  - producao-injetora: injetora completa com console (ensaio de estúdio do banco de imagens), para a fabricação
import os
import cv2
import numpy as np
from PIL import Image, ImageOps

M = 'G:/Meu Drive/MARKETING/BANCO DE IMAGENS/'
INST = M + 'Clientes/Instalações de bombas injetoras/'
B = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(B, 'src_img', 'inst')


def save(k, im, big=1800):
    for w, suf in ((big, ''), (900, '-900')):
        c = im.copy(); c.thumbnail((w, w * 2), Image.LANCZOS)
        c.save(os.path.join(OUT, f'{k}{suf}.webp'), 'WEBP', quality=80, method=6)
    print(k, im.size)


def sem_marca(path, texts=(), logos=()):
    """texts: caixas (x0,y0,x1,y1) com letras escuras sobre fundo claro; logos: elipses (cx,cy,rx,ry) apagadas inteiras."""
    im = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    a = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
    mask = np.zeros(g.shape, np.uint8)
    for x0, y0, x1, y1 in texts:
        roi = g[y0:y1, x0:x1]
        mask[y0:y1, x0:x1] = (roi < np.median(roi) - 18).astype(np.uint8) * 255
    mask = cv2.dilate(mask, np.ones((5, 5), np.uint8), iterations=2)
    for cx, cy, rx, ry in logos:
        cv2.ellipse(mask, (cx, cy), (rx, ry), 0, 0, 360, 255, -1)
        x0, y0, x1, y1 = cx - rx - 4, cy - ry - 3, cx + rx + 4, cy + ry + 3   # anel escuro em volta do logo
        roi = g[y0:y1, x0:x1]
        ring = cv2.dilate((roi < 135).astype(np.uint8) * 255, np.ones((3, 3), np.uint8))
        mask[y0:y1, x0:x1] = np.maximum(mask[y0:y1, x0:x1], ring)
    clean = cv2.inpaint(a, mask, 3 if logos else 7, cv2.INPAINT_TELEA)
    return Image.fromarray(cv2.cvtColor(clean, cv2.COLOR_BGR2RGB))


save('instalacao-tc-limpa', sem_marca(INST + 'WhatsApp Image 2023-06-13 at 09.56.50.jpeg',
                                      texts=((566, 60, 668, 96), (1034, 332, 1202, 380))), big=1600)  # SIEMENS, SOMATOM Scope
save('instalacao-tc1-limpa', sem_marca(INST + 'WhatsApp Image 2021-09-29 at 13.46.49.jpeg',
                                       logos=((869, 174, 13, 15),)), big=1600)  # logo GE (só o círculo: a borda do gantry e o painel escuro ficam de fora)
save('instalacao-tc4-limpa', sem_marca(INST + 'Hosp. Sta Barbara Goiania - GO.jpeg',
                                       texts=((414, 356, 501, 384), (146, 438, 214, 476))), big=1600)  # TOSHIBA, Alexion

# injetora completa (estúdio): corta as laterais vazias para o quadro de fabricação
im = Image.open(M + 'Produtos/1000medic_Prod_0109.jpg'); im.draft('RGB', (3360, 2240))
im = ImageOps.exif_transpose(im).convert('RGB'); w, h = im.size
save('producao-injetora', im.crop((int(w * 0.12), 0, int(w * 0.92), h)))
