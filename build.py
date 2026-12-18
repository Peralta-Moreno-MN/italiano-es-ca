"""Genera las páginas HTML a partir de contenido/.  Uso: pip install markdown && python3 build.py

Marcas propias:
  {texto}            italiano que se puede escuchar
  [=] [CA] [ES] [!] [N]   señales del curso
  ~~texto~~          error que hay que evitar
  columna IT de una tabla   se escucha y se puede tapar
  :::drill id Título ... :::   líneas "enunciado => respuesta | alternativa"
  :::dialogo Título ... :::    líneas "Inicial | frase"
  :::pares ... :::             pares mínimos "pala palla"
  :::lista id ... :::          casillas que se recuerdan
"""
import html, pathlib, re
import markdown

AQUI = pathlib.Path(__file__).parent
PAGINAS = [("index.html", "index", "Mapa"), ("modulo-1.md", "modulo-1", "Módulo 1")]
TAGS = {"=": ("igual", "Igual"), "CA": ("ca", "Puente catalán"), "ES": ("es", "Puente español"),
        "!": ("trampa", "Trampa"), "N": ("nuevo", "Nuevo")}
esc = html.escape


def marcas(s):
    s = re.sub(r"\{([^{}#\n][^{}\n]*)\}", r'<i lang="it">\1</i>', s)
    s = re.sub(r"~~(.+?)~~", r"<s>\1</s>", s)
    return re.sub(r"\[(=|CA|ES|!|N)\](?!\()", lambda m: '<span class="tag %s">%s</span>' % TAGS[m[1]], s)


def bloque(m):
    tipo, resto, cuerpo = m[1], m[2].strip(), [l for l in m[3].strip().split("\n") if l.strip()]
    if tipo == "drill":
        id_, titulo = resto.split(" ", 1)
        filas = ""
        for n, l in enumerate(cuerpo):
            q, a = l.split("=>")
            filas += (f'<li><label for="{id_}-{n}">{esc(q.strip())}</label>'
                      f'<input id="{id_}-{n}" data-a="{esc(a.strip())}" lang="it" autocomplete="off" autocapitalize="off" spellcheck="false">'
                      f'<p class="fb" aria-live="polite"></p></li>')
        return (f'\n<form class="drill" id="{id_}"><h4>{esc(titulo)}</h4><ol>{filas}</ol>'
                f'<p class="botones"><button type="submit">Corregir</button><button type="button" class="ver">Ver respuestas</button>'
                f'<strong class="nota-drill" aria-live="polite"></strong></p></form>\n')
    if tipo == "dialogo":
        filas = "".join('<p><b>%s</b><i lang="it">%s</i></p>' % tuple(esc(x.strip(), quote=False) for x in l.split("|")) for l in cuerpo)
        return f'\n<div class="dialogo"><h4>{esc(resto)}</h4>{filas}<p class="botones"><button type="button" class="todo">Escuchar entero</button></p></div>\n'
    if tipo == "pares":
        return (f'\n<div class="pares" data-p="{esc(";".join(cuerpo))}"><h4>Entrena el oído: ¿cuál suena?</h4>'
                '<p class="botones"><button type="button" class="play">Escuchar</button><button type="button" class="op"></button><button type="button" class="op"></button></p>'
                '<p class="fb" aria-live="polite">Pulsa Escuchar y elige una de las dos.</p></div>\n')
    if tipo == "lista":
        filas = "".join(f'<li><input type="checkbox" id="{resto}-{n}"><label for="{resto}-{n}">{re.sub(r"[*](.+?)[*]", r"<em>\1</em>", esc(l))}</label></li>' for n, l in enumerate(cuerpo))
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
    tapar = '<button type="button" class="tapar" aria-pressed="false">Tapar el italiano</button>' if "IT" in nombres and filas >= 7 else ""
    return f'<div class="tabla{" ancha" if ancha else ""}">{tapar}<div class="scroll">{t}</div></div>'


def svg(ancho):
    """Plano de líneas: español y catalán se funden en el italiano y adelgazan."""
    est = [("A1", 25), ("A2", 70), ("B1", 150), ("B2", 300), ("C1", 550), ("C2", 950)]
    if ancho:
        x = [330, 480, 640, 800, 970, 1150]
        p = ['<svg class="plano w" viewBox="0 0 1220 330" role="img" aria-label="Plano de líneas. El español y el catalán se unen al italiano en A1 y su ayuda adelgaza hasta C2.">',
             '<path class="es" d="M0 34H130C215 34 215 132 300 132H560C760 132 900 150 1060 158H560 300C190 158 190 62 130 62H0Z"/>',
             '<path class="ca" d="M0 296H130C215 296 215 198 300 198H560C760 198 900 180 1060 172H560 300C190 172 190 268 130 268H0Z"/>',
             '<path class="it" d="M300 165H1150"/>',
             '<text x="0" y="22" class="l">Español</text><text x="0" y="322" class="l">Català</text>']
        for (n, h), X in zip(est, x):
            p.append(f'<circle cx="{X}" cy="165" r="17"/><text x="{X}" y="104" class="n">{n}</text><text x="{X}" y="246" class="h">{h} h</text>')
        for a, b, t in ((330, 480, "Activar"), (640, 800, "Automatizar"), (970, 1150, "Afinar")):
            p.append(f'<path class="f" d="M{a-22} 268H{b+22}"/><text x="{(a+b)//2}" y="298" class="h">{t}</text>')
    else:
        y = [150, 220, 290, 360, 430, 500]
        p = ['<svg class="plano m" viewBox="0 0 340 530" role="img" aria-label="Plano de líneas. El español y el catalán se unen al italiano en A1 y su ayuda adelgaza hasta C2.">',
             '<path class="es" d="M50 30V50C50 100 139 80 139 130V260C139 340 150 400 156 460V130C156 60 72 90 72 50V30Z"/>',
             '<path class="ca" d="M290 30V50C290 100 201 80 201 130V260C201 340 190 400 184 460V130C184 60 268 90 268 50V30Z"/>',
             '<path class="it" d="M170 130V500"/>',
             '<text x="61" y="20" class="l c">Español</text><text x="279" y="20" class="l c">Català</text>']
        for (n, h), Y in zip(est, y):
            p.append(f'<circle cx="170" cy="{Y}" r="13"/><text x="118" y="{Y+9}" class="n e">{n}</text><text x="222" y="{Y+7}" class="h s">{h} h</text>')
    return "".join(p) + "</svg>"


def construir(fuente, nombre):
    cab, cuerpo = (AQUI / "contenido" / fuente).read_text("utf8").split("\n\n", 1)
    meta = dict(l.split(": ", 1) for l in cab.split("\n"))
    if fuente.endswith(".md"):
        cuerpo = re.sub(r"^:::(\w+)(.*)\n([\s\S]*?)^:::$", bloque, cuerpo, flags=re.M)
        cuerpo = markdown.markdown(marcas(cuerpo), extensions=["tables", "attr_list", "sane_lists"])
        toc = re.findall(r'<h2 id="([\w-]+)">(.*?)</h2>', cuerpo)
        cuerpo = re.sub(r"(?=<h2 )", "</section><section>", cuerpo).replace("</section>", "", 1) + "</section>"
    else:
        cuerpo, toc = marcas(cuerpo), []
    cuerpo = re.sub(r"<table>.*?</table>", tabla, cuerpo, flags=re.S)
    nav = "".join(f'<a href="{"./" if s == "index" else s + ".html"}"{" aria-current=page" if s == nombre else ""}>{t}</a>' for _, s, t in PAGINAS)
    indice = '<nav class="toc" aria-label="Secciones"><div>' + "".join(f'<a href="#{i}">{t.split(":")[0] if t.startswith(("Sonido","Conversor","Vocabulario")) else t}</a>' for i, t in toc) + "</div></nav>" if toc else ""
    es_index = nombre == "index"
    plano = f'<div class="dibujo">{svg(True)}{svg(False)}<p>Horas acumuladas. El grosor de cada línea es la ayuda que te da esa lengua.</p></div><p><a class="cta" href="modulo-1.html">Empezar el módulo 1</a></p>' if es_index else ""
    titulo = meta["h1"] if es_index else f'{meta["titulo"]} | Italiano desde el español y el catalán'
    doc = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{meta['descripcion']}">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{meta['descripcion']}">
<link rel="icon" href="assets/icono.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/estilo.css">
</head>
<body class="{nombre}">
<div class="cabecera"><nav class="menu" aria-label="Páginas">{nav}</nav>
<header><h1>{meta['h1']}</h1><p class="entrada">{meta['entrada']}</p>{plano}</header></div>
{indice}
<main>
{cuerpo}
</main>
<footer><p>Curso abierto y gratuito. El audio lo genera la voz italiana de tu dispositivo: sirve para practicar, pero para una duda fina consulta el <a href="https://www.dizionario.rai.it/">DOP de la Rai</a>.</p></footer>
<p id="aviso" role="status" hidden></p>
<script src="assets/curso.js"></script>
</body>
</html>
"""
    (AQUI / f"{nombre}.html").write_text(doc, "utf8")
    print(nombre, len(doc) // 1024, "KB")


for f, n, _ in PAGINAS:
    construir(f, n)
