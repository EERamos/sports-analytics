"""¿El líder en Navidad sale campeón? Premier League 1992-93 a 2025-26 y Bundesliga 2010-11 a 2025-26.

Uso: python calculo.py [CARPETA]   (sin carpeta, descarga a una temporal). Solo biblioteca estándar.
Fuente: openfootball (CC0), fijada por commit. La tabla se rehace partido por partido hasta el 24 de diciembre.
"""
import datetime as dt
import io
import json
import re
import sys
import tarfile
import tempfile
import urllib.request
from collections import defaultdict
from pathlib import Path

REPOS = {"england": "6e4993ec11ef5f5951ad0d6406f2c98eafa57c34", "deutschland": "c34532ab6950aa0089ef1c736ffdb8c818c3356f"}
LIGAS = {"Premier League": ("england", "1-premierleague.txt", 1992), "Bundesliga": ("deutschland", "1-bundesliga.txt", 2010)}
RAIZ = Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp())
MES = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
FECHA = re.compile(r"^\s*(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)\s+([A-Z][a-z]{2})[ /]+(\d{1,2})(?:\s+(\d{4}))?\s*$")
HORA = re.compile(r"^\s*\d{1,2}[:.]\d{2}\s+")
FORMA_A = re.compile(r"^(.+?)\s+v\s+(.+?)\s{2,}(\d+)-(\d+).*$")
FORMA_B = re.compile(r"^(.+?)\s{2,}(\d+)-(\d+)(?:\s*\([^)]*\))?\s{2,}(\S.*)$")
# El mismo club cambia de grafía entre temporadas
QUITA = re.compile(r"\b(FC|AFC|SC|1\.|1909|1913|1919|1907|1899|1846|05|04|98|07|SV|SpVgg|Spvgg|VfL|VfB|TSG|Bor\.|Borussia)\b")
ALIAS = {"Bradford": "Bradford City", "Coventry": "Coventry City", "Derby": "Derby County", "Leeds": "Leeds United", "Leicester": "Leicester City",
         "Newcastle Utd": "Newcastle United", "Sheffield Wed": "Sheffield Wednesday", "Tottenham": "Tottenham Hotspur", "West Ham": "West Ham United",
         "1 Union Berlin": "Union Berlin", "1 Heidenheim": "Heidenheim", "1 Köln": "Köln", "M gladbach": "Mönchengladbach"}


def club(t):
    n = re.sub(r"[^\w]+", " ", QUITA.sub("", t)).strip()
    return ALIAS.get(n, n)


def baja(r):
    d = RAIZ / f"{r}-{REPOS[r][:8]}"
    if not d.exists():
        b = urllib.request.urlopen(f"https://codeload.github.com/openfootball/{r}/tar.gz/{REPOS[r]}", timeout=120).read()
        with tarfile.open(fileobj=io.BytesIO(b)) as t:
            for m in t.getmembers():
                nombre = m.name.split("/", 1)[-1]
                if m.isfile() and nombre.endswith(".txt") and ".." not in nombre:
                    p = d / nombre
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_bytes(t.extractfile(m).read())
    return d


def lee(p, anio):
    out, f = [], None
    for l in p.read_text(encoding="utf-8").splitlines():
        if l.startswith(("#", "=", "▪")) or not l.strip():
            continue
        if m := FECHA.match(l):
            mes = MES[m[1]]
            y = int(m[3]) if m[3] else anio + (mes < 7)
            f = dt.date(y, mes, int(m[2]))
            continue
        s = HORA.sub("", l).strip()
        if m := FORMA_A.match(s):
            out.append((f, club(m[1]), club(m[2]), int(m[3]), int(m[4])))
        elif m := FORMA_B.match(s):
            out.append((f, club(m[1]), club(m[4]), int(m[2]), int(m[3])))
    return out


def tabla(P, hasta=None):
    T = defaultdict(lambda: [0, 0, 0])
    for f, a, b, x, y in P:
        if hasta and f > hasta:
            continue
        for e, i, j in ((a, x, y), (b, y, x)):
            T[e][0] += 3 * (i > j) + (i == j)
            T[e][1] += i - j
            T[e][2] += i
    return [e for e, _ in sorted(T.items(), key=lambda kv: tuple(-v for v in kv[1]))]


sal = dict(pieza="El líder en Navidad", fuente="openfootball", licencia="CC0 (dominio público)", versiones=REPOS, corte="24 de diciembre de cada temporada", ligas={})
for liga, (r, archivo, ini) in LIGAS.items():
    d, filas, equipos = baja(r), [], {}
    datos = {}
    for y in range(ini, 2027):
        s = f"{y}-{(y + 1) % 100:02d}"
        p = d / s / archivo
        datos[y] = lee(p if p.exists() else d / "archive/1990s" / s / archivo, y)
        equipos[y] = {e for x in datos[y] for e in x[1:3]}
    for y in range(ini, 2026):  # 2026-27 solo sirve para saber quién siguió en primera
        nav, fin = tabla(datos[y], dt.date(y, 12, 24)), tabla(datos[y])
        filas.append(dict(temporada=f"{y}-{(y + 1) % 100:02d}", lider=nav[0], campeon=fin[0], ultimo=nav[-1], ultimo_descendio=nav[-1] not in equipos[y + 1]))
    sal["ligas"][liga] = dict(temporadas=len(filas), lider_campeon=sum(x["lider"] == x["campeon"] for x in filas),
                              ultimo_descendio=sum(x["ultimo_descendio"] for x in filas), detalle=filas)
Path(__file__).with_name("resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")

# Lo que dice el video
pl, bl = sal["ligas"]["Premier League"], sal["ligas"]["Bundesliga"]
assert (pl["temporadas"], pl["lider_campeon"], pl["ultimo_descendio"]) == (34, 18, 30), (pl["temporadas"], pl["lider_campeon"], pl["ultimo_descendio"])
assert (bl["temporadas"], bl["lider_campeon"]) == (16, 13), (bl["temporadas"], bl["lider_campeon"])
print("Todas las cifras del video coinciden:", pl["lider_campeon"], "de", pl["temporadas"])
