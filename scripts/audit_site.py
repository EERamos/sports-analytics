#!/usr/bin/env python3
"""
Auditoría estática del sitio (enlaces + accesibilidad básica), sin red.

Estructura de URLs (wave 95): páginas canónicas en docs/index.html (raíz)
y docs/<deporte>/*.html (futbol/nfl/mlb/tenis/f1/nba/ufc, con index.html de
sección); las URLs planas viejas docs/*.html quedan como stubs de
redirección (meta refresh + canonical + enlace) a su canónica.

Comprueba en las canónicas:
- lang="es", <title> y meta description no vacíos, un solo <h1>.
- Enlaces internos resueltos relativos a la página que existen en disco;
  anclas #id que existen en la misma página.
- IDs duplicados; imágenes con alt; inputs con etiqueta asociada;
  svg con role="img" y aria-label.
- Navegación: cada canónica enlaza a todas las demás canónicas (grafo
  completo) y marca aria-current="page" exactamente una vez, en sí misma.
Páginas sueltas (STANDALONE: actualizacion.html y videos/*.html): las
mismas comprobaciones que una canónica salvo la nav completa y
aria-current; deben enlazar al inicio.
Comprueba en los stubs: lang, title, meta refresh y rel=canonical al
mismo destino canónico existente, y enlace visible a ese destino.
- Scripts referenciados existen; los fetch(...) de cada JS (recursivo)
  apuntan a JSON existentes y parseables, resueltos relativos al JS;
  los IDs que el JS busca existen en la página que lo carga (o en common).
- Tablas con <caption> o aria-label (aviso, no error, para legado).

Uso: python3 scripts/audit_site.py [--strict]   (exit 1 si hay errores;
--strict convierte avisos en errores). Solo biblioteca estándar.
"""
from __future__ import annotations
import json, posixpath, re, sys
from html.parser import HTMLParser
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DOCS = REPO / "docs"
SPORTS = ("futbol", "nfl", "mlb", "tenis", "f1", "nba", "ufc")
# Páginas reales en la raíz que no son stubs ni forman parte del grafo de
# navegación completo (se enlazan desde el inicio): reciben todas las
# comprobaciones de página canónica salvo nav completa y aria-current.
STANDALONE = ("actualizacion.html", *sorted(f"videos/{p.name}" for p in (DOCS / "videos").glob("*.html")))


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None; self.title = ""; self._in_title = False
        self.meta_desc = ""; self.h1 = 0; self.ids = []; self.links = []
        self.imgs_no_alt = 0; self.inputs = []; self.labels_for = set()
        self.svgs = []; self.scripts = []; self.tables = 0
        self.tables_caption = 0; self.aria_current = []
        self.refresh = None; self.canonical = None
        self._label_depth = 0; self._in_caption = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "title":
            self._in_title = True
        elif tag == "meta" and a.get("name") == "description":
            self.meta_desc = a.get("content", "")
        elif tag == "meta" and (a.get("http-equiv") or "").lower() == "refresh":
            m = re.search(r"url=(.+)$", a.get("content", ""), re.I)
            self.refresh = m.group(1).strip() if m else ""
        elif tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href", "")
        elif tag == "h1":
            self.h1 += 1
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
            if a.get("aria-current") == "page":
                self.aria_current.append(a["href"])
        elif tag == "img" and "alt" not in a:
            self.imgs_no_alt += 1
        elif tag == "label":
            self._label_depth += 1
            if a.get("for"):
                self.labels_for.add(a["for"])
        elif tag == "input":
            self.inputs.append((a.get("id"), a.get("type", "text"),
                                self._label_depth > 0, a.get("aria-label")))
        elif tag == "svg":
            self.svgs.append((a.get("role"), a.get("aria-label")))
        elif tag == "script" and a.get("src"):
            self.scripts.append(a["src"])
        elif tag == "link" and a.get("href"):
            self.links.append(a["href"])
        elif tag == "table":
            self.tables += 1
            if a.get("aria-label"):
                self.tables_caption += 1
        elif tag == "caption":
            self._in_caption = True; self.tables_caption += 1
        if a.get("id"):
            self.ids.append(a["id"])

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "label":
            self._label_depth = max(0, self._label_depth - 1)
        elif tag == "caption":
            self._in_caption = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def resolve(page_rel, href):
    """Resuelve href relativo a la página; devuelve ruta posix en docs/."""
    target = href.split("#")[0]
    if not target:
        return page_rel
    return posixpath.normpath(posixpath.join(posixpath.dirname(page_rel), target))


def main():
    strict = "--strict" in sys.argv
    canonical = ["index.html", "elo-registro.html"] + sorted(
        f"{s}/{p.name}" for s in SPORTS for p in (DOCS / s).glob("*.html"))
    standalone = [p for p in STANDALONE if (DOCS / p).exists()]
    stubs = sorted(p.name for p in DOCS.glob("*.html")
                   if p.name not in ("index.html", "elo-registro.html", *standalone))
    errors, warnings = [], []
    parsed = {}
    for rel in canonical + standalone + stubs:
        pg = Page(); pg.feed((DOCS / rel).read_text(encoding="utf-8"))
        parsed[rel] = pg
        if pg.lang != "es":
            errors.append(f"{rel}: lang={pg.lang!r}, esperado 'es'")
        if not pg.title.strip():
            errors.append(f"{rel}: <title> vacío")
        if not pg.meta_desc.strip():
            errors.append(f"{rel}: meta description vacía")
        if pg.h1 != 1:
            errors.append(f"{rel}: {pg.h1} <h1>, esperado 1")
    canon_set = set(canonical)
    for rel in canonical + standalone:
        pg = parsed[rel]
        dup = {i for i in pg.ids if pg.ids.count(i) > 1}
        if dup:
            errors.append(f"{rel}: IDs duplicados {sorted(dup)}")
        if pg.imgs_no_alt:
            errors.append(f"{rel}: {pg.imgs_no_alt} <img> sin alt")
        for iid, itype, wrapped, aria in pg.inputs:
            if itype in ("hidden", "submit") or wrapped or aria or (iid and iid in pg.labels_for):
                continue
            errors.append(f"{rel}: input id={iid} type={itype} sin etiqueta")
        for role, label in pg.svgs:
            if role != "img" or not (label or "").strip():
                errors.append(f"{rel}: svg sin role=img/aria-label ({role!r})")
        current = [resolve(rel, h) for h in pg.aria_current]
        if rel in canon_set and current != [rel]:
            errors.append(f"{rel}: aria-current={current}, esperado [{rel!r}]")
        if pg.tables > pg.tables_caption:
            warnings.append(f"{rel}: {pg.tables - pg.tables_caption} tabla(s) sin caption/aria-label")
        for href in pg.links + pg.scripts:
            if href.startswith(("http://", "https://", "mailto:")):
                continue
            target, _, frag = href.partition("#")
            if target and not (DOCS / resolve(rel, href)).exists():
                errors.append(f"{rel}: enlace roto -> {href}")
            if frag and (not target or resolve(rel, href) == rel) and frag not in pg.ids:
                errors.append(f"{rel}: ancla sin destino -> {href}")
        linked = {resolve(rel, h) for h in pg.links
                  if not h.startswith(("http://", "https://", "mailto:", "#"))}
        if rel not in canon_set:
            if "index.html" not in linked:
                errors.append(f"{rel}: página suelta sin enlace al inicio")
            continue
        missing = [q for q in canonical if q not in linked]
        if missing:
            errors.append(f"{rel}: nav no enlaza a {missing}")
    for rel in stubs:
        pg = parsed[rel]
        if not pg.refresh:
            errors.append(f"{rel}: stub sin meta refresh")
            continue
        target = resolve(rel, pg.refresh)
        if target not in canon_set:
            errors.append(f"{rel}: stub redirige a no canónica {target}")
        expected = f"https://eeramos.github.io/sports-analytics/{target}"
        if pg.canonical != expected:
            errors.append(f"{rel}: canonical={pg.canonical!r}, esperado {expected!r}")
        if target not in {resolve(rel, h) for h in pg.links}:
            errors.append(f"{rel}: stub sin enlace visible a {target}")
    # JS recursivo: fetch JSON + IDs buscados
    js_files = sorted(p.relative_to(DOCS).as_posix()
                       for p in DOCS.rglob("*.js") if "data" not in p.parts)
    for js_rel in js_files:
        text = (DOCS / js_rel).read_text(encoding="utf-8")
        for rel_url in re.findall(r'fetch\("([^"]+)"\)', text):
            dest = DOCS / resolve(js_rel, rel_url)
            if not dest.exists():
                errors.append(f"{js_rel}: fetch a JSON inexistente {rel_url}")
            else:
                try:
                    json.loads(dest.read_text(encoding="utf-8"))
                except Exception as exc:  # noqa: BLE001
                    errors.append(f"{js_rel}: JSON inválido {rel_url}: {exc}")
        wanted = set(re.findall(r'querySelector\("#([a-z][a-z0-9-]*)"\)', text))
        wanted |= set(re.findall(r'getElementById\("([a-z][a-z0-9-]*)"\)', text))
        wanted |= set(re.findall(r'(?:bars|scatter|sortable)\("#([a-z][a-z0-9-]*)"', text))
        created = set(re.findall(r'id="([a-z][a-z0-9-]*)"', text))
        wanted -= created
        loaders = [rel for rel in canonical + standalone
                   if js_rel in {resolve(rel, s) for s in parsed[rel].scripts}]
        for rel in loaders:
            have = set(parsed[rel].ids)
            missing = sorted(w for w in wanted if w not in have)
            if missing:
                warnings.append(f"{js_rel} en {rel}: IDs buscados no presentes {missing}")
    for w in warnings:
        print("AVISO:", w)
    for e in errors:
        print("ERROR:", e)
    print(f"{len(canonical)} páginas canónicas + {len(standalone)} sueltas + {len(stubs)} stubs, "
          f"{len(errors)} errores, {len(warnings)} avisos"
          + (" (strict)" if strict else ""))
    return 1 if errors or (strict and warnings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
