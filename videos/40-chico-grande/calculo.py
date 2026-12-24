"""¿Por qué el chico le gana al grande? Modelo de Poisson con goles independientes. Solo biblioteca estándar.

goles_ligas.csv: cuántos partidos terminaron con cada marcador en cinco ligas de Europa (openfootball, CC0, temporadas terminadas de 2010-11 a 2025-26).
"""
import csv
import json
import math
from pathlib import Path

AQUI = Path(__file__).parent


def poisson(m, n=90):
    return [math.exp(-m + k * math.log(m) - math.lgamma(k + 1)) for k in range(n)]


def partido(fuerte, debil):
    a, b = poisson(fuerte), poisson(debil)
    g = sum(x * y for i, x in enumerate(a) for j, y in enumerate(b) if i > j)
    e = sum(x * y for x, y in zip(a, b))
    return dict(goles_fuerte=fuerte, goles_debil=debil, gana_fuerte=round(100 * g, 1), empate=round(100 * e, 1), gana_debil=round(100 * (1 - g - e), 1), debil_gana_o_empata=round(100 * (1 - g), 1))


n = t = cerca = 0
ligas = {}
for r in csv.DictReader((AQUI / "goles_ligas.csv").open(encoding="utf-8")):
    a, b, c = int(r["goles_local"]), int(r["goles_visita"]), int(r["partidos"])
    n, t, cerca = n + c, t + (a + b) * c, cerca + c * (abs(a - b) <= 1)
    x = ligas.setdefault(r["liga"], [0, 0])
    x[0] += c
    x[1] += (a + b) * c
sal = dict(pieza="Por qué el chico le gana al grande", fuente="openfootball", licencia="CC0 (dominio público)", partidos=n, goles_por_partido=round(t / n, 2),
           empate_o_por_un_gol_pct=round(100 * cerca / n, 1), ligas={k: dict(partidos=v[0], goles_por_partido=round(v[1] / v[0], 2)) for k, v in ligas.items()},
           modelo=dict(normal=partido(2, 1), diez_veces_mas_goles=partido(20, 10), cerrado=partido(1, 0.5)))
(AQUI / "resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
M = sal["modelo"]
assert n == 25473 and sal["goles_por_partido"] < 3
assert [round(M[k]["gana_debil"]) for k in ("normal", "diez_veces_mas_goles")] == [18, 3]
assert [round(M[k]["debil_gana_o_empata"]) for k in ("normal", "cerrado")] == [39, 53]
print("Todas las cifras del video coinciden")
