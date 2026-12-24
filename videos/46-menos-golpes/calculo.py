"""Ganar la pelea con menos golpes. Cálculo exacto, solo biblioteca estándar.

Modelo: dos peleadores iguales, 12 asaltos, 15 golpes limpios en promedio por asalto cada uno (Poisson). Gana el asalto quien conecta más (10-9); si empatan, 10-10.
"""
import json
import math
from collections import defaultdict
from pathlib import Path

ej = dict(gana=dict(asaltos=7, tu=12, rival=10), pierde=dict(asaltos=5, tu=8, rival=16))
golpes = [7 * 12 + 5 * 8, 7 * 10 + 5 * 16]
tarjeta = [7 * 10 + 5 * 9, 7 * 9 + 5 * 10]
P = [math.exp(-15 + k * math.log(15) - math.lgamma(k + 1)) for k in range(50)]
D = defaultdict(float)
for i, a in enumerate(P):
    for j, b in enumerate(P):
        if a * b > 1e-9:
            D[i - j] += a * b
E = {(0, 0): 1.0}  # (asaltos de ventaja, golpes de ventaja)
for _ in range(12):
    N = defaultdict(float)
    for (r, g), v in E.items():
        if v < 1e-10:
            continue
        for d, w in D.items():
            N[(r + (d > 0) - (d < 0), g + d)] += v * w
    E = N
con_ganador = sum(v for (r, g), v in E.items() if r)
menos = sum(v for (r, g), v in E.items() if r * g < 0)
sal = dict(pieza="Ganar la pelea con menos golpes", tipo="Modelo propio", regla="Manual del juez de la ABC, junio de 2024", ejemplo=ej, golpes=dict(tu=golpes[0], rival=golpes[1]), tarjeta=dict(tu=tarjeta[0], rival=tarjeta[1]),
           gana_con_menos_pct=dict(de_las_que_tienen_ganador=round(100 * menos / con_ganador, 1), de_todas=round(100 * menos, 1)))
Path(__file__).with_name("resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
print(sal["gana_con_menos_pct"], golpes, tarjeta)
assert golpes == [124, 150] and tarjeta == [115, 113] and 11 < 100 * menos and 100 * menos / con_ganador < 14
print("Todas las cifras del video coinciden")
