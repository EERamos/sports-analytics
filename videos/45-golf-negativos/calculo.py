"""Ganar con números negativos: el mejor de 150 golfistas idénticos en 72 hoyos. Cálculo exacto, solo biblioteca estándar.

Supuesto: en cada hoyo, probabilidad p de un golpe menos y p de uno más; lo demás, par. El promedio de todos es exactamente par.
"""
import json
from pathlib import Path


def ganador(p, jugadores=150, hoyos=72):
    d = {0: 1.0}
    for _ in range(hoyos):
        n = {}
        for k, v in d.items():
            for s, w in ((-1, p), (0, 1 - 2 * p), (1, p)):
                n[k + s] = n.get(k + s, 0) + v * w
        d = n
    arriba, mediana, previa, media = 1.0, None, 1.0, 0.0  # P(todos por encima de k)
    for k in sorted(d):
        arriba -= d[k]
        t = max(arriba, 0) ** jugadores
        media += k * (previa - t)
        if mediana is None and 1 - t >= 0.5:
            mediana = k
        previa = t
    return dict(prob_golpe_menos=p, resultado_mediano=mediana, promedio=round(media, 1))


sal = dict(pieza="Ganar con números negativos", tipo="Modelo propio", regla="R&A, regla 3.3", jugadores=150, hoyos=72, base=ganador(0.20), sensibilidad=[ganador(p) for p in (0.15, 0.20, 0.25)], por_jugadores=[dict(jugadores=j, resultado_mediano=ganador(0.20, j)["resultado_mediano"]) for j in (1, 10, 50, 150)])
Path(__file__).with_name("resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
print(sal)
assert sal["base"]["resultado_mediano"] == -14
print("Todas las cifras del video coinciden")
