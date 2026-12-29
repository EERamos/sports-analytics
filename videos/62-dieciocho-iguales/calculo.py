"""¿Y si los 18 equipos fueran iguales? Liga MX, Apertura 2010 a Apertura 2026, sin el Clausura 2020. Entrada: partidos.csv. Necesita numpy."""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

A = Path(__file__).parent
LIGAS = 40000
r = np.random.default_rng(20261229)
T: dict[str, list[tuple[str, str, int, int]]] = defaultdict(list)
with (A / "partidos.csv").open(encoding="utf-8") as f:
    for p in csv.DictReader(f):
        T[p["torneo"]].append((p["local"], p["visita"], int(p["goles_local"]), int(p["goles_visita"])))


def puntos(ps: list[tuple[str, str, int, int]]) -> Counter:
    c: Counter = Counter()
    for lo, vi, a, b in ps:
        c[lo] += 3 * (a > b) + (a == b)
        c[vi] += 3 * (b > a) + (a == b)
    return c


def tabla(ps: list[tuple[str, str, int, int]]) -> list[tuple[str, int]]:
    """Orden real: puntos, diferencia de goles y goles a favor."""
    favor, contra, pts = Counter(), Counter(), puntos(ps)
    for lo, vi, a, b in ps:
        favor.update({lo: a, vi: b})
        contra.update({lo: b, vi: a})
    return sorted(pts.items(), key=lambda x: (-x[1], contra[x[0]] - favor[x[0]], -favor[x[0]]))


def iguales(ps: list[tuple[str, str, int, int]], veces: int, gana: float, empata: float) -> np.ndarray:
    """Los mismos partidos, pero cada uno se sortea: ningún equipo es mejor que otro. Solo cuenta quién es local."""
    ix = {e: i for i, e in enumerate(sorted({e for p in ps for e in p[:2]}))}
    u, y = r.random((veces, len(ps))), np.zeros((veces, len(ix)))
    for g, p in enumerate(ps):
        lo, em = u[:, g] < gana, (u[:, g] >= gana) & (u[:, g] < gana + empata)
        y[:, ix[p[0]]] += 3 * lo + em
        y[:, ix[p[1]]] += 3 * ~(lo | em) + em
    return y


def tasas(ps: list[tuple[str, str, int, int]]) -> tuple[float, float]:
    return sum(p[2] > p[3] for p in ps) / len(ps), sum(p[2] == p[3] for p in ps) / len(ps)


y = np.sort(iguales(T["A2026"], LIGAS, *tasas([p for v in T.values() if len(v) == 153 for p in v])), axis=1)[:, ::-1]
filas = []
for t, ps in T.items():
    real = puntos(ps)
    filas.append((t, max(real.values()), np.var(list(real.values()), ddof=1), iguales(ps, 400, *tasas(ps)).var(axis=1, ddof=1).mean()))


def parte(fs: list[tuple]) -> dict:
    """Que tanto de las diferencias de puntos saldría igual con equipos idénticos."""
    o, z = np.array([f[2] for f in fs]), np.array([f[3] for f in fs])
    i = r.integers(0, len(fs), (10000, len(fs)))
    return dict(torneos=[fs[0][0], fs[-1][0]], cuantos=len(fs), suerte_pct=round(float(100 * z.mean() / o.mean())), margen_95=[round(float(q)) for q in np.percentile(100 * z[i].mean(1) / o[i].mean(1), [2.5, 97.5])],
                lider_promedio=round(float(np.mean([f[1] for f in fs])), 1))


primero = Counter(int(v) for v in y[:, 0])
sal = dict(pieza="Dieciocho equipos iguales", ligas_jugadas=LIGAS, torneos=len(T), partidos=sum(map(len, T.values())), lider_tipico=int(np.median(y[:, 0])), ultimo_tipico=int(np.median(y[:, -1])),
           lider_en_100={str(k): round(100 * primero[k] / LIGAS, 1) for k in sorted(primero) if primero[k] / LIGAS >= .005},
           puesto_tipico=[int(v) for v in np.median(y, axis=0)], tabla_apertura_2026=tabla(T["A2026"]), antes=parte(filas[:16]), ahora=parte(filas[-16:]))
(A / "resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
print({k: v for k, v in sal.items() if k != "tabla_apertura_2026"})
assert (sal["lider_tipico"], sal["tabla_apertura_2026"][0], sal["ahora"]["lider_promedio"]) == (33, ("Guadalajara", 33), 37.9)
assert abs(sal["ahora"]["suerte_pct"] - 50) <= 1 and abs(sal["antes"]["suerte_pct"] - 72) <= 1
print("Todas las cifras del video coinciden")
