"""¿Qué significa «primera y diez»? Con qué frecuencia se avanzan diez yardas con tres, cuatro o cinco intentos. Solo biblioteca estándar.

yardas.csv: reparto de yardas de las jugadas de primera y diez, a 30 yardas o más de la anotación (y = yardas, perdida = 1 si se perdió el balón).
primera_jugada.csv: series reales, según lo que avanzó la primera jugada (n = series, exito = las que renovaron).
Datos: nflverse, jugada por jugada, 2021 a 2025, CC BY 4.0. El cálculo es exacto: suma todas las combinaciones, sin sorteos.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

AQUI = Path(__file__).parent
Y = [(int(float(r["y"])), int(r["perdida"]), int(r["n"])) for r in csv.DictReader((AQUI / "yardas.csv").open(encoding="utf-8"))]
S = sum(n for *_, n in Y)
estado, logro, prob = {0: 1.0}, 0.0, {}
for intento in range(1, 6):
    nuevo = defaultdict(float)
    for llevo, p in estado.items():
        for y, perdida, n in Y:
            if perdida:
                continue  # balón perdido: la serie se acaba
            if llevo + y >= 10:
                logro += p * n / S
            else:
                nuevo[llevo + y] += p * n / S
    estado = nuevo
    prob[intento] = logro
R = [(int(r["n"]), int(r["exito"])) for r in csv.DictReader((AQUI / "primera_jugada.csv").open(encoding="utf-8"))]
real = sum(e for _, e in R) / sum(n for n, _ in R)
sal = dict(pieza="¿Qué significa «primera y diez»?", fuente="nflverse, 2021 a 2025", licencia="CC BY 4.0", jugadas=S, con_intentos={str(k): round(100 * v, 1) for k, v in prob.items()},
           cuatro_series_seguidas={k: round(100 * prob[int(k)] ** 4, 1) for k in ("3", "4")}, series_reales=sum(n for n, _ in R), renuevan_de_verdad=round(100 * real, 1))
(AQUI / "resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(sal, ensure_ascii=False))
assert [round(100 * prob[k]) for k in (3, 4)] == [68, 81] and round(100 * real) == 71
assert 1.8 < (prob[4] / prob[3]) ** 4 < 2
print("Todas las cifras del video coinciden")
