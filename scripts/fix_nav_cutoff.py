#!/usr/bin/env python3
"""Auditoría 2026-12-13 (medios): nav UFC huérfano + sello de corte.

- Añade el grupo UFC (index + elo) y el enlace a futbol/elo-selecciones
  a la nav de cada canónica que no los tenga; a las páginas UFC les da la
  nav completa adaptada de una canónica de fútbol.
- Corrige el aria-current de elo-selecciones (apuntaba a primer-gol).
- Añade sello de corte de publicación a las canónicas sin fecha de corte
  explícita (el rango de datos de cada análisis va en su dateline).
Idempotente. Uso: python3 scripts/fix_nav_cutoff.py
"""
import re
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
SPORTS = ("futbol", "nfl", "mlb", "tenis", "f1", "nba", "ufc")
CUTOFF = ('<p class="foot-cutoff">Corte de publicación: 2026-12-13. '
          'Los datos de cada análisis llegan hasta el rango indicado en su '
          'dateline; fuentes y licencias, en el pie de página.</p>\n')
CUTOFF_RE = re.compile(r'corte|cut-off|actualizado|datos al', re.I)

def canonical():
    return [DOCS / "index.html", DOCS / "elo-registro.html"] + [
        p for s in SPORTS for p in sorted((DOCS / s).glob("*.html"))]

def prefix(page):
    return "" if page.parent == DOCS else "../"

def ufc_group(page):
    pre = prefix(page)
    cur = ' class="nav-group nav-current"' if page.parent.name == "ufc" else ' class="nav-group"'
    links = []
    for href, label in (("ufc/index.html", "★ Sección UFC · catálogo"),
                        ("ufc/elo.html", "Elo UFC")):
        aria = ' aria-current="page"' if page == DOCS / href else ""
        links.append(f'        <a href="{pre}{href}"{aria}>{label}</a>')
    return (f'    <details{cur}>\n      <summary>UFC</summary>\n'
            f'      <div class="nav-panel">\n' + "\n".join(links) +
            '\n      </div>\n    </details>\n  ')

def full_nav_for_ufc(page):
    """Nav completa desde futbol/xg-final.html, rutas adaptadas a ufc/."""
    src = (DOCS / "futbol" / "xg-final.html").read_text()
    nav = re.search(r'<nav class="site-nav".*?</nav>', src, re.S).group(0)
    nav = nav.replace(' aria-current="page"', "")
    # enlaces de fútbol (sin prefijo) -> ../futbol/ ; resto ya trae ../
    nav = re.sub(r'href="(?!https?://|\.\./|#)([^"]+)"', r'href="../futbol/\1"', nav)
    nav = nav.replace('class="nav-group nav-current"', 'class="nav-group"', 1)
    own = "index.html" if page.name == "index.html" else "elo.html"
    nav = nav.replace(f'href="{own}"', f'href="{own}" aria-current="page"', 1)
    return nav

def main():
    changed = []
    for page in canonical():
        t = page.read_text()
        orig = t
        if page.parent.name == "ufc" and 'aria-current="page"' not in t:
            # normaliza enlaces propios ../ufc/x -> x y marca aria-current
            t = t.replace('href="../ufc/', 'href="')
            t = t.replace(f'href="{page.name}">',
                          f'href="{page.name}" aria-current="page">', 1)
        if page.parent.name == "ufc" and t.count('href="../') < 50:
            t = re.sub(r'<nav class="site-nav".*?</nav>',
                       lambda m: full_nav_for_ufc(page), t, count=1, flags=re.S)
        if page.name == "elo-selecciones.html":
            t = t.replace('href="primer-gol.html" aria-current="page"',
                          'href="primer-gol.html"')
            if 'href="elo-selecciones.html"' not in t:
                t = t.replace('<a href="primer-gol.html">',
                              '<a href="elo-selecciones.html" aria-current="page">'
                              'Elo de selecciones</a>\n        '
                              '<a href="primer-gol.html">', 1)
        pre = prefix(page)
        if f'href="{pre}ufc/index.html"' not in t and 'href="index.html"' not in t.split('summary>UFC')[0][-200:]:
            if page.parent.name != "ufc":
                t = t.replace('</nav>', ufc_group(page) + '</nav>', 1) \
                    if '<nav class="site-nav"' in t else t
        if page.parent.name != "futbol" and f'href="{pre}futbol/elo-selecciones.html"' not in t:
            anchor = f'href="{pre}futbol/primer-gol.html"'
            if anchor in t:
                t = t.replace(f'<a {anchor}>',
                              f'<a href="{pre}futbol/elo-selecciones.html">'
                              f'Elo de selecciones</a>\n        <a {anchor}>', 1)
        elif page.parent.name == "futbol" and page.name != "elo-selecciones.html" \
                and 'href="elo-selecciones.html"' not in t:
            for anchor in ('<a href="primer-gol.html">',
                           '<a href="primer-gol.html" aria-current="page">'):
                if anchor in t:
                    t = t.replace(anchor,
                                  '<a href="elo-selecciones.html">Elo de selecciones</a>\n        '
                                  + anchor, 1)
                    break
        if not CUTOFF_RE.search(t) and 'foot-cutoff' not in t:
            if '</footer>' in t:
                t = t.replace('</footer>', CUTOFF + '</footer>', 1)
        if t != orig:
            page.write_text(t)
            changed.append(str(page.relative_to(DOCS)))
    print(f"{len(changed)} páginas modificadas")
    for c in changed[:5]:
        print(" ", c)

if __name__ == "__main__":
    main()
