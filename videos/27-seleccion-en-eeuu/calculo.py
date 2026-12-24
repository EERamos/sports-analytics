"""¿Dónde juega más la Selección varonil: en México o en Estados Unidos? Solo biblioteca estándar.

Uso: python calculo.py [ARCHIVO results.csv]   (sin archivo, descarga). Fuente: martj42/international_results (CC0), fijada por commit.
"""
import csv
import io
import json
import sys
import urllib.request
from pathlib import Path

V = "ca84241bb3eed854a1956a2fab442fe4daad40dd"
b = Path(sys.argv[1]).read_bytes() if len(sys.argv) > 1 else urllib.request.urlopen(f"https://raw.githubusercontent.com/martj42/international_results/{V}/results.csv", timeout=60).read()
P = [x for x in csv.DictReader(io.StringIO(b.decode("utf-8"))) if "Mexico" in (x["home_team"], x["away_team"]) and x["home_score"].isdigit()]
anio = lambda x: int(x["date"][:4])


def cuenta(L):
    r = dict(partidos=len(L), gana=0, empata=0, pierde=0)
    for x in L:
        a, c = int(x["home_score"]), int(x["away_score"])
        a, c = (a, c) if x["home_team"] == "Mexico" else (c, a)
        r["gana" if a > c else "empata" if a == c else "pierde"] += 1
    return r


en = lambda pais, desde=1990: [x for x in P if x["country"] == pais and anio(x) >= desde]
eu = en("United States")
sal = dict(pieza="La Selección juega de visita en su casa", fuente="martj42/international_results", licencia="CC0 (dominio público)", version=V, corte=max(x["date"] for x in P),
           desde_1990=dict(estados_unidos=cuenta(eu), mexico=cuenta(en("Mexico"))), estados_unidos_amistosos=sum(x["tournament"] == "Friendly" for x in eu), estados_unidos_oficiales=sum(x["tournament"] != "Friendly" for x in eu),
           decadas=[dict(decada=d, estados_unidos=sum(x["country"] == "United States" and anio(x) // 10 * 10 == d for x in P), mexico=sum(x["country"] == "Mexico" and anio(x) // 10 * 10 == d for x in P)) for d in range(1960, 2030, 10)])
Path(__file__).with_name("resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(sal, ensure_ascii=False)[:700])
assert (sal["desde_1990"]["estados_unidos"]["partidos"], sal["desde_1990"]["mexico"]["partidos"]) == (303, 148)
s = next(x for x in sal["decadas"] if x["decada"] == 1970)
assert (s["estados_unidos"], s["mexico"]) == (7, 46)
print("Todas las cifras del video coinciden")
