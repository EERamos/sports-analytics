"""La escalera del 15, 30, 40: de ganar un punto a ganar el partido. Fórmulas exactas, solo biblioteca estándar.

Supone la misma probabilidad en todos los puntos, al sacar y al recibir, y puntos independientes. Set con desempate a siete en 6-6.
"""
import json
from functools import lru_cache
from pathlib import Path


def carrera(p, meta):
    """Probabilidad de llegar primero a `meta` con dos de ventaja."""
    @lru_cache(None)
    def f(a, b):
        if a >= meta and a - b >= 2:
            return 1.0
        if b >= meta and b - a >= 2:
            return 0.0
        if a == b and a >= meta - 1:
            return p * p / (p * p + (1 - p) ** 2)
        return p * f(a + 1, b) + (1 - p) * f(a, b + 1)
    return f(0, 0)


def set_(p):
    g, tb = carrera(p, 4), carrera(p, 7)

    @lru_cache(None)
    def f(a, b):
        if (a, b) == (6, 6):
            return tb
        if a >= 6 and a - b >= 2:
            return 1.0
        if b >= 6 and b - a >= 2:
            return 0.0
        return g * f(a + 1, b) + (1 - g) * f(a, b + 1)
    return f(0, 0)


def partido(s, meta):
    @lru_cache(None)
    def f(a, b):
        return 1.0 if a == meta else 0.0 if b == meta else s * f(a + 1, b) + (1 - s) * f(a, b + 1)
    return f(0, 0)


filas = []
for q in (50, 51, 52, 53, 55, 60):
    p = q / 100
    s = set_(p)
    filas.append(dict(puntos=q, juegos=round(100 * carrera(p, 4), 1), sets=round(100 * s, 1), a_tres_sets=round(100 * partido(s, 2), 1), a_cinco_sets=round(100 * partido(s, 3), 1)))
sal = dict(pieza="La escalera del 15, 30, 40", tipo="Modelo propio", reglas="ITF, reglas 5 y 6", filas=filas)
Path(__file__).with_name("resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
x = next(f for f in filas if f["puntos"] == 53)
print(x)
assert abs(filas[0]["a_cinco_sets"] - 50) < 1e-9
assert 57 <= x["juegos"] < 58 and 70 <= x["sets"] < 71 and round(x["a_cinco_sets"]) == 84
print("Todas las cifras del video coinciden")
