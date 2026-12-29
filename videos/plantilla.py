"""Piezas de las páginas del sitio: las usan construir.py y scripts/ligamx_publicar.py."""
import html
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
SITIO = "https://eeramos.github.io/sports-analytics/"
e = lambda s: html.escape(str(s), quote=False)


def tabla(titulo, cab, filas, num=()):
    th = "".join(f'<th scope="col"{" class=\"num\"" if i in num else ""}>{e(c)}</th>' for i, c in enumerate(cab))
    tr = "".join("<tr>" + "".join(f'<td{" class=\"num\"" if i in num else ""}>{e(c)}</td>' for i, c in enumerate(f)) + "</tr>\n" for f in filas)
    return f'<div class="table-scroll" tabindex="0"><table><caption class="chart-note">{e(titulo)}</caption><thead><tr>{th}</tr></thead><tbody>\n{tr}</tbody></table></div>'


def kpis(items):
    return '<dl class="kpi-strip" aria-label="Cifras clave">' + "".join(f'<div class="kpi"><dt>{e(a)}</dt><dd>{e(b)}</dd><p class="kpi-note">{e(c)}</p></div>' for a, b, c in items) + "</dl>"


def pagina(archivo, titulo, desc, linea, cuerpo, carpeta="videos", docs=DOCS):
    inicio = "" if archivo == "index.html" else ' · <a href="../videos/index.html">Lo del video</a>' if carpeta != "videos" else ' · <a href="index.html">Lo del video</a>'
    (docs / carpeta / archivo).write_text(f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)} · Deporte con Datos</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="theme-color" content="#4A22C9">
<meta property="og:title" content="{html.escape(titulo)} · Deporte con Datos">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:type" content="article">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,700;0,800;1,800&amp;family=Barlow:ital,wght@0,500;0,600;1,500&amp;display=swap" rel="stylesheet">
<link rel="canonical" href="{SITIO}{carpeta}/{"" if archivo == "index.html" else archivo}">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="../style.css">
</head>
<body>
<a class="skip-link" href="#contenido">Saltar al contenido</a>
<header class="masthead">
  <div class="mast-row"><p class="mast-name"><img class="mast-logo" src="../logo-simbolo.svg" alt="" aria-hidden="true">Deporte con Datos</p>
  <p class="mast-meta">Datos reproducibles</p></div>
  <div class="rule-double" aria-hidden="true"></div>
  <p class="dateline">{e(linea)} · <a href="../index.html">Inicio</a>{inicio}</p>
</header>
<main id="contenido">
{cuerpo}
</main>
<footer>
  <div class="rule-double" aria-hidden="true"></div>
  <p class="foot-name">Deporte con Datos</p>
  <p class="foot-note">Análisis con fines educativos; no recomendamos apuestas.</p>
</footer>
</body>
</html>
''', encoding="utf-8", newline="\n")


def lede(h1, texto, veredicto):
    return f'''<section class="lede"><h1 class="small">{e(h1)}</h1><div class="lede-grid"><p class="standfirst">{e(texto)}</p>
<aside class="verdict" aria-label="En corto"><h2>En corto</h2><p>{e(veredicto)}</p></aside></div></section>'''


def bloque(h2, texto, resto=""):
    return f'<section><div class="section-head"><h2>{e(h2)}</h2><p>{e(texto)}</p></div>{resto}</section>'


def metodo(items):
    return '<section class="method"><h2>Cómo se hizo y qué no prueba</h2><ul>' + "".join(f"<li>{x}</li>" for x in items) + "</ul></section>"
