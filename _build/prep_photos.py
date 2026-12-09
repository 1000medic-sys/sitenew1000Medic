import os, sys
from PIL import Image, ImageOps
M = 'G:/Meu Drive/MARKETING/'
B = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(B, 'src_img', 'inst'); os.makedirs(OUT, exist_ok=True)
pick = {
 'matriz-fachada': 'BANCO DE IMAGENS/Instalações/1000Medic Fachada v1.001_20240627.png',
 'matriz-lateral': 'Institucional/Linha do tempo/Compartilhar/anteriores/imagens/1000Medic timeline matriz.png',
 'fabrica': 'Institucional/Fotos e Videos/2025/fabrica-foto-2025.png',
 'fabrica-mural': 'Institucional/Fotos e Videos/2025/20250704_140034.jpg',
 'fabrica-interna': 'Institucional/Linha do tempo/Compartilhar/anteriores/imagens/1000Medic timeline fábrica.png',
 'primeira-injetora': 'Institucional/Fotos e Videos/2024/Compartilhar/2024 09 18 Primeira Injetora de contraste produzida pela 1000Medic.jpg',
 'filial-palhoca': 'Institucional/Linha do tempo/Compartilhar/anteriores/imagens/1000Medic timeline palhoça.png',
 'cd-sumare': 'Institucional/Linha do tempo/Compartilhar/anteriores/imagens/1000Medic timeline sumaré.png',
 'producao-linha': 'BANCO DE IMAGENS/Fotos Fábrica Antiga/20240918_165618.jpg',
 'producao-detalhe': 'BANCO DE IMAGENS/Fotos Fábrica Antiga/20240918_165923.jpg',
 'producao-expedicao': 'BANCO DE IMAGENS/Fotos Fábrica Antiga/20240918_170320.jpg',
 'instalacao-tc-1': 'BANCO DE IMAGENS/Clientes/Instalações de bombas injetoras/WhatsApp Image 2021-09-29 at 13.46.49.jpeg',
 'instalacao-tc-2': 'BANCO DE IMAGENS/Clientes/Instalações de bombas injetoras/WhatsApp Image 2023-06-13 at 09.56.50.jpeg',
 'instalacao-rm': 'BANCO DE IMAGENS/Clientes/Instalações de bombas injetoras/WhatsApp Image 2021-09-22 at 15.27.59.jpeg',
 'instalacao-tc-3': 'BANCO DE IMAGENS/Clientes/Instalações de bombas injetoras/WhatsApp Image 2022-02-08 at 13.13.00 (1).jpeg',
 'instalacao-tc-4': 'BANCO DE IMAGENS/Clientes/Instalações de bombas injetoras/Hosp. Sta Barbara Goiania - GO.jpeg',
}
for k, rel in pick.items():
    im = ImageOps.exif_transpose(Image.open(M + rel)).convert('RGB')
    for w, suf in ((1800, ''), (900, '-900')):
        c = im.copy(); c.thumbnail((w, w * 2))
        c.save(os.path.join(OUT, f'{k}{suf}.webp'), 'WEBP', quality=78, method=6)
    print(k, im.size)
