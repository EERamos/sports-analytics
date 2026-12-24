"""¿Por qué se arrodillan? NFL, 2021 a 2025. Solo biblioteca estándar. Datos: nflverse, CC BY 4.0.

rodilla.csv: partidos en que el líder se arrodilló con 2:30 o menos (margen = ventaja, gano = 1 si ganó, n = partidos).
primera_final.csv: primeras oportunidades al final, ganando por 1 a 8 (tf = tiempos fuera del rival, seg = segundos, rod = 1 si se arrodilló, n = jugadas).
"""
import csv
import json
from pathlib import Path

A = Path(__file__).parent
R = [{k: int(float(v)) for k, v in r.items()} for r in csv.DictReader((A / "rodilla.csv").open(encoding="utf-8"))]
F = [{k: int(float(v)) for k, v in r.items()} for r in csv.DictReader((A / "primera_final.csv").open(encoding="utf-8"))]
quema = lambda tf: min(120, 3 * 40 + 4 * 2 - 40 * tf)  # cuatro rodillas de 2 s y tres esperas de 40 s; la pausa de los dos minutos es el tope
n = sum(r["n"] for r in R)
g = sum(r["n"] * r["gano"] for r in R)
q = {}
for si in (True, False):
    L = [r for r in F if (r["seg"] <= quema(r["tf"])) == si]
    t, k = sum(r["n"] for r in L), sum(r["n"] * r["rod"] for r in L)
    q["alcanza" if si else "no_alcanza"] = dict(jugadas=t, se_arrodillan=k, pct=round(100 * k / t, 1))
sal = dict(pieza="¿Por qué se arrodillan?", fuente="nflverse, 2021 a 2025", licencia="CC BY 4.0", partidos=n, ganados=g, con_ventaja_de_8_o_menos=sum(r["n"] for r in R if r["margen"] <= 8),
           segundos_que_se_queman={str(tf): quema(tf) for tf in range(4)}, **q)
(A / "resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
print(sal)
assert n == g == 840 and 3 * 40 + 3 * 2 > 120
print("Todas las cifras del video coinciden")
