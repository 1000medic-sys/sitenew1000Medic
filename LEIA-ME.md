# Novo site 1000Medic: proposta

## Pastas

- `site/`: versão para apresentar. Abra `site/index.html` no navegador (funciona sem servidor).
- `site-producao/`: versão para publicar em https://lp.1000medic.com.br, com URLs limpas (`/produto/...`), `sitemap.xml` e `robots.txt`.
- `_build/`: o gerador. Os textos de produto vêm de `_build/data.json`, extraídos do site atual sem alteração.

## Como gerar de novo

Dentro de `_build/`:

```
python build.py preview   # gera site/
python build.py prod      # gera site-producao/
```

Precisa de Python 3 com Pillow e BeautifulSoup.

## GitHub e endereço de apresentação

- Repositório público: https://github.com/1000medic-sys/sitenew1000Medic (branch `main`).
- A pasta `site/` fica no ar em https://1000medic-sys.github.io/sitenew1000Medic/, pelo GitHub Pages, a partir da branch `gh-pages`.
- As páginas de `site/` levam `noindex`, para o Google não indexar essa cópia; só `site-producao/` é feita para o domínio.
- Para atualizar o endereço depois de gerar de novo: faça o commit em `main` e rode, na raiz do projeto:

```
git push origin main
git push origin "$(git subtree split --prefix site main):refs/heads/gh-pages" --force
```

O `--force` vale só para a branch `gh-pages`, que é sempre recriada a partir de `site/`.

## O que mudou na versão 2

- Visual mais claro: azul principal #0873C6 no lugar do marinho, fundos brancos e azul bem claro, fonte Inter.
- Capa da home com a fachada da fábrica e o logo, "23 anos ajudando a salvar vidas" contando ao abrir a página (a frase vem do propósito da empresa).
- Vitrine de produtos em abas (Equipamentos e Insumos) e destaque da linha 1000Medic.
- Animações: entrada da capa, revelação ao rolar, contadores, faixa de marcas em movimento. Ficam desligadas para quem pede menos movimento no sistema.
- Linha do tempo de Sobre nós: o ano ativo é escolhido pela posição na rolagem (funciona também dentro de iframe, como no link do Claude), o primeiro ano já aparece ao chegar na seção, e a barra de anos permite pular direto para um ano.
- Fotos novas da fábrica, da matriz e da equipe. Os originais ficam em `_build/src_img/novas/`; `python prep_novas.py` converte de novo.
- A versão 1 está guardada em `_build/build.v1.py.bak`, `_build/static/site.v1.css.bak` e `_build/static/site.v1.js.bak`.

## SEO mantido do site atual

- Todas as URLs, títulos, meta descriptions, canonical, Open Graph e JSON-LD (Organization, Product, FAQPage, BreadcrumbList, ItemList).
- Os mesmos ids de seção nas páginas de produto (`#visao`, `#ficha`, `#perguntas`, `#assistencia`).
- Agora cada produto tem um único h1 com o nome dele, e cada artigo do blog tem o título como h1.
- A página `/busca` está marcada como `noindex` e fica fora do sitemap.

## Para a agência ou TI ligar no CRM

Na versão de apresentação o contato está desligado: `CONTATO_ATIVO = False` no começo de `_build/build.py`. Assim os formulários só validam os campos e avisam que o envio está desativado, e WhatsApp, e-mail e telefone aparecem sem link.
Para religar, troque para `True` e gere o site de novo. Com o contato ligado, os formulários montam a mensagem para envio por WhatsApp ou e-mail.
Para enviar direto ao CRM, coloque `data-endpoint="https://..."` no `<form data-lead>`, na função `lead_form` de `_build/build.py`.
O `site.js` faz um POST em JSON para esse endereço e, se ele falhar, volta ao envio por WhatsApp ou e-mail.

## Conferir antes de publicar

- Afirmação mantida do site atual: "Única empresa do Brasil habilitada a prestar serviços nos equipamentos da marca Sino MDT".
- Northern Meditec não tem arquivo de logo e aparece escrita por extenso.
- A linha do tempo de Sobre nós foi reescrita (ex.: 2016 virou "Sede nova 1000Medic"; 2025 é a inauguração da nova fábrica ao lado da sede; 2026 é o início da fabricação dos raios-X Fóton1000R). As datas e as fotos de cada ano estão no `TIMELINE` de `build.py`.
- Fotos da linha do tempo: os originais enviados estão em `_build/src_img/timeline/`; `python prep_timeline.py` gera as versões do site (grupo dos 4 contrastes, produtos recortados no fundo branco, fundo desfocado da foto de 2024).
- A foto de 2003 (primeira sede, fachada verde) é uma captura do Google Street View, com a marca d'água do Google. Antes de publicar no domínio, trocar por uma foto própria ou confirmar que o uso com o crédito do Google atende ao que a empresa quer.
- 2023 (linha de ultrassons) mostra os ultrassons Apogee, porque a foto anterior era a fábrica nova, que só ficou pronta em 2025.
- 2024 tem duas fotos (equipe com a primeira injetora e o monitor N1012): no computador troca pelas setas ou arrastando a foto; no celular, deslizando para o lado.
- A foto da matriz de vidro (`matriz-2025`) foi cortada para tirar as placas dos carros.
- As fotos da equipe (`equipe-copa`, `equipe-natal`) aparecem na home, em Sobre nós e em Trabalhe conosco: confirmar que todos autorizam o uso.
- Fabricação própria: as 4 injetoras de contraste e os 3 aparelhos de raio-X da marca 1000Medic levam o selo "Fabricação própria", e a página de cada um informa o fabricante para o Google. A lista sai de `OWN_CATS` no `build.py`; para marcar outra categoria, acrescente o nome dela ali.
- Fotos da equipe: a foto da taça dos Jogos dos Trabalhadores 2026 (`equipe-trofeu`), em frente à fábrica, é o time inteiro e abre a seção Equipe da home, com o texto ao lado (sem cobrir ninguém). Ela veio do post de 4/12/2026 do Instagram @somos1000medic; o original está em `_build/src_img/instagram/`.
- Fotos de tomógrafo sem marca: `instalacao-tc-limpa` (SIEMENS e SOMATOM Scope apagados), `instalacao-tc1-limpa` (logo GE) e `instalacao-tc4-limpa` (TOSHIBA e Alexion). Saem de `python prep_v4.py`, que lê os originais em `G:/Meu Drive/MARKETING/BANCO DE IMAGENS/Clientes/Instalações de bombas injetoras/`.
- Fabricação (home e Sobre nós): a foto da injetora completa com console (`producao-injetora`) vem do ensaio de estúdio `BANCO DE IMAGENS/Produtos/1000medic_Prod_0109.jpg`, também gerada por `prep_v4.py`.
- Cultura organizacional (Sobre nós): propósito, missão, visão e valores copiados do documento "Cultura Organizacional" da 1000Medic, sem alteração.
- Fotos do raio-X Fóton1000R montado na fábrica (21/10/2026): originais em `_build/src_img/fabrica/`, vindos de `BANCO CERTO/FOTON1000R PRO/` no Drive; `python prep_v5.py` gera `raio-x-fabrica`, `raio-x-console` e a injetora em fundo branco do ano de 2024 da linha do tempo.
- Números da capa: 23 anos, 38 produtos em 14 categorias, 9 marcas, 3 unidades. Os de produtos e marcas saem do catálogo; os 23 anos estão fixos no `build.py`.
