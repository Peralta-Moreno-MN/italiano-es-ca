"""Genera las páginas HTML a partir de contenido/.  Uso: pip install markdown && python3 build.py

Cada página tiene una sola fuente con las dos lenguas: ⟦castellano¦català⟧.
La versión en castellano sale en docs/ y la catalana en docs/ca/.

Marcas propias:
  {texto}            italiano que se puede escuchar
  [=] [CA] [ES] [!] [N]   señales del curso
  ~~texto~~          error que hay que evitar
  columna IT de una tabla   se escucha y se puede tapar
  :::drill id Título ... :::   líneas "enunciado => respuesta | alternativa"
  :::dialogo Título ... :::    líneas "Inicial | frase"
  :::pares ... :::             pares mínimos "pala palla"
  :::curio Título ... :::      curiosidad: la historia y, en la última línea, qué te llevas
  :::tip FR ... :::  (o EN)  consejo para quien sabe francés o inglés
  :::lista id ... :::          casillas que se recuerdan
"""
import html, pathlib, re
import markdown

AQUI = pathlib.Path(__file__).parent
PAGINAS = [("index.html", "index", "⟦Mapa¦Mapa⟧")] + [(f"modulo-{n}.md", f"modulo-{n}", l) for n, l in enumerate(("A1", "A2", "B1", "B2", "C1", "C2"), 1)] + [
    ("manual.md", "manual", "Manual"), ("rutina.md", "rutina", "Rutina"), ("curiosidades.md", "curiosidades", "⟦Curiosidades¦Curiositats⟧")]
TAGS = {"=": ("igual", "Igual"), "CA": ("ca", "⟦Puente catalán¦Pont català⟧"), "ES": ("es", "⟦Puente español¦Pont castellà⟧"),
        "!": ("trampa", "⟦Trampa¦Parany⟧"), "N": ("nuevo", "⟦Nuevo¦Nou⟧")}
esc = html.escape


def lengua(s, l):
    """Se queda con una de las dos lenguas."""
    return re.sub(r"⟦([^⟦¦⟧]*)¦([^⟦¦⟧]*)⟧", lambda m: m[1 if l == "es" else 2], s)


def marcas(s):
    s = re.sub(r"\{([^{}#\n][^{}\n]*)\}", r'<i lang="it">\1</i>', s)
    s = re.sub(r"~~(.+?)~~", r"<s>\1</s>", s)
    return re.sub(r"\[(=|CA|ES|!|N)\](?!\()", lambda m: '<span class="tag %s">%s</span>' % TAGS[m[1]], s)


def enf(t):
    return re.sub(r"[*](.+?)[*]", r"<em>\1</em>", esc(t.strip()))


def bloque(m):
    tipo, resto, cuerpo = m[1], m[2].strip(), [l for l in m[3].strip().split("\n") if l.strip()]
    if tipo == "drill":
        id_, titulo = resto.split(" ", 1)
        filas = ""
        for n, l in enumerate(cuerpo):
            q, a = l.split("=>")
            filas += (f'<li><label for="{id_}-{n}">{enf(q)}</label>'
                      f'<input id="{id_}-{n}" data-a="{esc(a.strip())}" lang="it" autocomplete="off" autocapitalize="off" spellcheck="false">'
                      f'<p class="fb" aria-live="polite"></p></li>')
        return (f'\n<form class="drill" id="{id_}"><h4>{esc(titulo)}</h4><ol>{filas}</ol>'
                f'<p class="botones"><button type="submit">⟦Corregir¦Corregeix⟧</button><button type="button" class="ver">⟦Ver respuestas¦Mostra les respostes⟧</button>'
                f'<strong class="nota-drill" aria-live="polite"></strong></p></form>\n')
    if tipo == "dialogo":
        filas = "".join('<p><b>%s</b><i lang="it">%s</i></p>' % tuple(esc(x.strip(), quote=False) for x in l.split("|")) for l in cuerpo)
        return f'\n<div class="dialogo"><h4>{esc(resto)}</h4>{filas}<p class="botones"><button type="button" class="todo">⟦Escuchar entero¦Escolta-ho tot⟧</button></p></div>\n'
    if tipo == "pares":
        return (f'\n<div class="pares" data-p="{esc(";".join(cuerpo))}"><h4>⟦Entrena el oído: ¿cuál suena?¦Entrena l’oïda: quina sona?⟧</h4>'
                '<p class="botones"><button type="button" class="play">⟦Escuchar¦Escolta⟧</button><button type="button" class="op"></button><button type="button" class="op"></button></p>'
                '<p class="fb" aria-live="polite">⟦Pulsa Escuchar y elige una de las dos.¦Prem Escolta i tria una de les dues.⟧</p></div>\n')
    if tipo == "curio":
        cur = lambda t: re.sub(r"[*](.+?)[*]", r"<em>\1</em>", esc(t, quote=False))
        return f'\n<article class="curio"><h3>{cur(resto)}</h3>' + "".join(f"<p>{cur(x)}</p>" for x in cuerpo) + "</article>\n"
    if tipo == "tip":
        quien = {"FR": "⟦Si sabes francés¦Si saps francès⟧", "EN": "⟦Si sabes inglés¦Si saps anglès⟧"}[resto]
        txt = re.sub(r"[*](.+?)[*]", r'<em lang="%s">\1</em>' % resto.lower(), esc(" ".join(cuerpo), quote=False))
        return f'\n<aside class="tip"><b>{lengua(quien, idioma)}</b><p>{txt}</p></aside>\n'
    if tipo == "lista":
        filas = "".join(f'<li><input type="checkbox" id="{resto}-{n}"><label for="{resto}-{n}">{enf(l)}</label></li>' for n, l in enumerate(cuerpo))
        return f'\n<ul class="lista">{filas}</ul>\n'
    raise ValueError(tipo)


def tabla(m):
    t = m[0]
    ths = re.findall(r"<th[^>]*>(.*?)</th>", t, re.S)
    nombres = [re.sub("<[^>]+>", "", h).strip() for h in ths]
    filas = t.count("<tr>") - 1

    def fila(f):
        n = -1

        def celda(c):
            nonlocal n
            n += 1
            txt, lab = c[1], esc(nombres[n])
            if nombres[n] == "IT" and txt.strip():
                txt = f'<i lang="it">{txt}</i>' if "lang=" not in txt else txt
                return f'<td data-l="{lab}" class="it">{txt}</td>'
            return f'<td data-l="{lab}">{txt}</td>'
        return re.sub(r"<td[^>]*>(.*?)</td>", celda, f[0], flags=re.S)
    t = re.sub(r"<tr>.*?</tr>", fila, t, flags=re.S)
    for k in ("IT", "ES", "CA"):
        t = t.replace(f"<th>{k}</th>", f'<th class="h-{k.lower()}">{k}</th>')
    ancha = len(nombres) > 4
    tapar = '<button type="button" class="tapar" aria-pressed="false">⟦Tapar el italiano¦Tapa l’italià⟧</button>' if "IT" in nombres and filas >= 7 else ""
    return f'<div class="tabla{" ancha" if ancha else ""}">{tapar}<div class="scroll">{t}</div></div>'


def svg(ancho):
    """Plano de líneas: español y catalán se funden en el italiano y adelgazan."""
    est = [("A1", 25), ("A2", 70), ("B1", 150), ("B2", 300), ("C1", 550), ("C2", 950)]
    if ancho:
        x = [330, 480, 640, 800, 970, 1150]
        p = ['<svg class="plano w" viewBox="0 0 1220 330" role="img" aria-label="⟦Plano de líneas. El español y el catalán se unen al italiano en A1 y su ayuda adelgaza hasta C2.¦Plànol de línies. El castellà i el català s’uneixen a l’italià a A1 i la seva ajuda s’aprima fins a C2.⟧">',
             '<path class="es" d="M0 34H130C215 34 215 132 300 132H560C760 132 900 150 1060 158H560 300C190 158 190 62 130 62H0Z"/>',
             '<path class="ca" d="M0 296H130C215 296 215 198 300 198H560C760 198 900 180 1060 172H560 300C190 172 190 268 130 268H0Z"/>',
             '<path class="it" d="M300 165H1150"/>',
             '<text x="0" y="22" class="l">⟦Español¦Castellà⟧</text><text x="0" y="322" class="l">Català</text>']
        for (n, h), X in zip(est, x):
            p.append(f'<circle cx="{X}" cy="165" r="17"/><text x="{X}" y="104" class="n">{n}</text><text x="{X}" y="246" class="h">{h} h</text>')
        for a, b, t in ((330, 480, "Activar"), (640, 800, "⟦Automatizar¦Automatitzar⟧"), (970, 1150, "Afinar")):
            p.append(f'<path class="f" d="M{a-22} 268H{b+22}"/><text x="{(a+b)//2}" y="298" class="h">{t}</text>')
    else:
        y = [150, 220, 290, 360, 430, 500]
        p = ['<svg class="plano m" viewBox="0 0 340 530" role="img" aria-label="⟦Plano de líneas. El español y el catalán se unen al italiano en A1 y su ayuda adelgaza hasta C2.¦Plànol de línies. El castellà i el català s’uneixen a l’italià a A1 i la seva ajuda s’aprima fins a C2.⟧">',
             '<path class="es" d="M50 30V50C50 100 139 80 139 130V260C139 340 150 400 156 460V130C156 60 72 90 72 50V30Z"/>',
             '<path class="ca" d="M290 30V50C290 100 201 80 201 130V260C201 340 190 400 184 460V130C184 60 268 90 268 50V30Z"/>',
             '<path class="it" d="M170 130V500"/>',
             '<text x="61" y="20" class="l c">⟦Español¦Castellà⟧</text><text x="279" y="20" class="l c">Català</text>']
        for (n, h), Y in zip(est, y):
            p.append(f'<circle cx="170" cy="{Y}" r="13"/><text x="118" y="{Y+9}" class="n e">{n}</text><text x="222" y="{Y+7}" class="h s">{h} h</text>')
    return "".join(p) + "</svg>"


def construir(fuente, nombre, l):
    texto = lengua((AQUI / "contenido" / fuente).read_text("utf8"), l)
    cab, cuerpo = texto.split("\n\n", 1)
    meta = dict(x.split(": ", 1) for x in cab.split("\n"))
    if fuente.endswith(".md"):
        cuerpo = re.sub(r"^:::(\w+)(.*)\n([\s\S]*?)^:::$", bloque, cuerpo, flags=re.M)
        cuerpo = markdown.markdown(marcas(cuerpo), extensions=["tables", "attr_list", "sane_lists"])
        toc = re.findall(r'<h2 id="([\w-]+)">(.*?)</h2>', cuerpo)
        cuerpo = re.sub(r"(?=<h2 )", "</section><section>", cuerpo).replace("</section>", "", 1) + "</section>"
    else:
        cuerpo, toc = marcas(cuerpo), []
    cuerpo = re.sub(r"<table>.*?</table>", tabla, cuerpo, flags=re.S)
    raiz = "" if l == "es" else "../"
    nav = "".join(f'<a href="{n}.html"{" aria-current=page" if n == nombre else ""}>{t}</a>' for _, n, t in PAGINAS)
    otra = {"es": f"ca/{nombre}.html", "ca": f"../{nombre}.html"}[l]
    activo = lambda x, t: f'<span lang="{x}" aria-current="true">{t}</span>' if x == l else f'<a lang="{x}" hreflang="{x}" href="{otra}">{t}</a>'
    idiomas = f'<div class="idiomas" role="group" aria-label="⟦Idioma¦Idioma⟧">{activo("es", "Castellano")}{activo("ca", "Català")}</div>'
    indice = '<nav class="toc" aria-label="⟦Secciones¦Seccions⟧"><div>' + "".join(f'<a href="#{i}">{re.sub("<[^>]+>", "", t)}</a>' for i, t in toc) + f'</div><a class="cambia" lang="{"ca" if l == "es" else "es"}" href="{otra}">{"Català" if l == "es" else "Castellano"}</a></nav>' if toc else ""
    es_index = nombre == "index"
    plano = f'<div class="dibujo">{svg(True)}{svg(False)}<p>⟦Horas acumuladas. El grosor de cada línea es la ayuda que te da esa lengua.¦Hores acumulades. El gruix de cada línia és l\'ajuda que et dona aquella llengua.⟧</p></div><p><a class="cta" href="modulo-1.html">⟦Empezar el módulo 1¦Comença el mòdul 1⟧</a></p>' if es_index else ""
    sitio = "⟦Italiano desde el español y el catalán¦Italià des del català i el castellà⟧"
    titulo = meta["h1"] if es_index else f'{meta["titulo"]} | {sitio}'
    pos = [n for _, n, _ in PAGINAS].index(nombre)
    curio = f' <a href="curiosidades.html#{PAGINAS[pos][2].lower()}">⟦Descansa con las curiosidades de¦Descansa amb les curiositats de⟧ {PAGINAS[pos][2]}</a>' if 0 < pos < 7 else ""
    sigue = f'<p class="sigue"><a class="cta" href="{PAGINAS[pos + 1][1]}.html">⟦Siguiente¦Següent⟧: {PAGINAS[pos + 1][2]}</a>{curio}</p>' if 0 < pos < len(PAGINAS) - 1 else ""
    doc = f"""<!DOCTYPE html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{meta['descripcion']}">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{meta['descripcion']}">
<link rel="icon" href="{raiz}assets/icono.svg" type="image/svg+xml">
<link rel="stylesheet" href="{raiz}assets/estilo.css">
</head>
<body class="{nombre}">
<div class="cabecera"><div class="barra"><nav class="menu" aria-label="⟦Páginas¦Pàgines⟧">{nav}</nav>{idiomas}</div>
<header><h1>{meta['h1']}</h1><p class="entrada">{meta['entrada']}</p>{plano}</header></div>
{indice}
<main>
{cuerpo}
</main>
{sigue}
<footer><p>⟦Curso abierto y gratuito. El audio lo genera la voz italiana de tu dispositivo: sirve para practicar, pero para una duda fina consulta el¦Curs obert i gratuït. L'àudio el genera la veu italiana del teu dispositiu: serveix per practicar, però per a un dubte fi consulta el⟧ <a href="https://www.dizionario.rai.it/">DOP ⟦de¦de⟧ la Rai</a>.</p>
<p>⟦Puede contener errores y se ofrece sin garantías.¦Pot contenir errors i s'ofereix sense garanties.⟧ <a href="index.html#sobre">⟦Sobre este curso¦Sobre aquest curs⟧</a> · <a href="https://github.com/Peralta-Moreno-MN/italiano-es-ca/blob/main/REFERENCIAS.md">⟦Referencias¦Referències⟧</a> · <a href="https://github.com/Peralta-Moreno-MN/italiano-es-ca/issues">⟦Avisar de un error¦Avisar d'un error⟧</a></p>
<p>⟦Textos¦Textos⟧: <a rel="license" href="⟦https://creativecommons.org/licenses/by-sa/4.0/deed.es¦https://creativecommons.org/licenses/by-sa/4.0/deed.ca⟧">CC BY-SA 4.0</a>. ⟦Código¦Codi⟧: <a href="https://github.com/Peralta-Moreno-MN/italiano-es-ca/blob/main/LICENSE-CODE">MIT</a>.</p></footer>
<p id="aviso" role="status" hidden></p>
<script src="{raiz}assets/curso.js"></script>
</body>
</html>
"""
    doc = lengua(doc, l)
    assert not re.search("[⟦¦⟧]", doc), (nombre, l, re.search(".{40}[⟦¦⟧].{40}", doc))
    destino = AQUI / "docs" / ("" if l == "es" else "ca")
    destino.mkdir(parents=True, exist_ok=True)
    (destino / f"{nombre}.html").write_text(doc, "utf8")
    print(l, nombre, len(doc) // 1024, "KB")


for idioma in ("es", "ca"):
    for f, n, _ in PAGINAS:
        construir(f, n, idioma)
