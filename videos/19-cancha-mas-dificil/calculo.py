"""¿Dónde gana más el equipo de casa? Once torneos con datos de dominio público.

Uso: python calculo.py [CARPETA]   (sin carpeta, descarga a una temporal). Solo biblioteca estándar.
Fuente: openfootball (CC0), fijada por commit. Solo temporadas terminadas.
"""
import io
import json
import re
import sys
import tarfile
import tempfile
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPOS = {"football.json": "d2e7f3a19cc33c927bc094a6206e6251475cfa20", "south-america": "87c56de7a684f1de9e907e22ea09e990284a3e93",
         "champions-league": "abfaeddc2ee3d14f99ecc163c9ddb46cb4d67cef", "world": "113452a16d2c081f4dc93a4e67385a5815cb1700"}
RAIZ = Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp())


def baja(r):
    d = RAIZ / r
    if not d.exists():
        b = urllib.request.urlopen(f"https://codeload.github.com/openfootball/{r}/tar.gz/{REPOS[r]}", timeout=90).read()
        with tarfile.open(fileobj=io.BytesIO(b)) as t:
            for m in t.getmembers():
                nombre = m.name.split("/", 1)[-1]
                if m.isfile() and nombre.endswith((".json", ".txt")) and ".." not in nombre:
                    p = d / nombre
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_bytes(t.extractfile(m).read())
    return d


with ThreadPoolExecutor(4) as ex:
    D = dict(zip(REPOS, ex.map(baja, REPOS)))

EUROPA = {"en.1": "Premier League", "es.1": "LaLiga", "it.1": "Serie A", "de.1": "Bundesliga", "fr.1": "Ligue 1"}
TEXTO = {"Copa Libertadores": ("south-america", "copa-libertadores/*_copal.txt"), "Champions League": ("champions-league", "*/cl.txt"),
         "Brasil": ("south-america", "brazil/*_br1.txt"), "Argentina": ("south-america", "argentina/*_ar1.txt"),
         "Colombia": ("south-america", "colombia/*_co1.txt"), "Liga MX": ("world", "north-america/mexico/*_mx1.txt")}
partidos, temporadas = defaultdict(list), defaultdict(set)
for k, n in EUROPA.items():
    for f in sorted(D["football.json"].glob(f"20*-*/{k}.json")):
        if f.parent.name > "2025-26":
            continue
        for x in json.loads(f.read_text(encoding="utf-8"))["matches"]:
            s = x.get("score") or {}
            ft = s if isinstance(s, list) else s.get("ft")
            if ft:
                partidos[n].append(tuple(ft))
                temporadas[n].add(f.parent.name)
LINEA = re.compile(r"^\s*(?:\d{1,2}[:.]\d{2}\s+)?(.+?)\s+v\s+(.+?)\s{2,}(\d+)-(\d+)(.*)$")
for n, (r, g) in TEXTO.items():
    for f in sorted(D[r].glob(g)):
        for l in f.read_text(encoding="utf-8").splitlines():
            # 90 minutos: fuera los decididos en prórroga o penales. «pen.» con punto: sin él se borraban los Independiente
            if " v " not in l or l.startswith("#") or "a.e.t" in l or "pen." in l:
                continue
            if m := LINEA.match(l):
                partidos[n].append((int(m[3]), int(m[4])))
                temporadas[n].add(f.parent.name if r == "champions-league" else f.name.split("_")[0])

pct = lambda a, b: round(100 * a / b, 1)
torneos = [dict(torneo=n, partidos=len(P), desde=min(temporadas[n]), hasta=max(temporadas[n]), gana_casa=pct(sum(a > b for a, b in P), len(P)),
                empate=pct(sum(a == b for a, b in P), len(P)), gana_visita=pct(sum(a < b for a, b in P), len(P))) for n, P in partidos.items()]
torneos.sort(key=lambda t: -t["gana_casa"])
sal = dict(pieza="La cancha más difícil", fuente="openfootball", licencia="CC0 (dominio público)", versiones=REPOS, partidos=sum(t["partidos"] for t in torneos), torneos=torneos)
Path(__file__).with_name("resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")

# Lo que dice el video
T = {t["torneo"]: t for t in torneos}
assert len(torneos) == 11 and sal["partidos"] > 40000
assert [round(T[n]["gana_casa"]) for n in ("Premier League", "Liga MX", "LaLiga", "Copa Libertadores")] == [45, 44, 46, 52]
assert [t["torneo"] for t in torneos if t["gana_casa"] > 50] == ["Copa Libertadores"]
assert T["Copa Libertadores"]["gana_visita"] < 25 and 30 < T["Premier League"]["gana_visita"] < 33.4
print("Todas las cifras del video coinciden:", sal["partidos"], "partidos")
