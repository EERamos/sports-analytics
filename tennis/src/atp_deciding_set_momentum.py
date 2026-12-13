#!/usr/bin/env python3
"""
Momentum en el set decisivo (ATP 2015-2026, Sackmann).

Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0; caché en
tennis/cache/ (corte 2026-05-25, 2026 parcial).

Método (propio, declarado)
--------------------------
- Set decisivo = partido completado que llega al último set posible
  (3º en mejor de 3, 5º en mejor de 5). Se excluyen RET/W/O/DEF y
  marcadores no parseables. El score de Sackmann viene en perspectiva
  del ganador del partido.
- Pregunta: quien ganó el set anterior al decisivo, ¿gana el decisivo
  más de lo que predice su ranking? Orientación: A = ganador del set
  previo; resultado = A gana el decisivo.
- Expectativa: logística propia de ranking ajustada por Newton sobre
  TODOS los partidos completados con ranking (orientación por id de
  jugador, x = log(rank_B) - log(rank_A)); residuo = observado -
  esperado en puntos porcentuales por 100 sets decisivos.
- Cortes: margen del set previo (tiebreak 7-6, 7-5, 6-4, 6-3, 6-2,
  6-0/1), mejor de 3/5, superficie, nivel, era, favorito por ranking,
  camino en mejor de 5 (orden G/P de A: GPPG/PGPG/PPGG),
  jugadores con 50+ decisivos como ganador del set previo.

Límites: ganar el set previo también señala forma/fatiga del día
(selección): el residuo es "momentum + señal", no causal puro. Sin
datos punto a punto en esta caché. Ranking es proxy de fuerza.

Uso: python3 tennis/src/atp_deciding_set_momentum.py
Salida: docs/data/atp_deciding_momentum.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, json, math, re, statistics
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "tennis" / "cache"
SET_RE = re.compile(r"^(\d+)-(\d+)(?:\((\d+)\))?$")


def parse(score):
    sets = []
    for tok in score.split():
        m = SET_RE.match(tok)
        if not m:
            return None
        sets.append((int(m.group(1)), int(m.group(2))))
    return sets


def fit_logistic(xs, ys):
    """Newton 1 parámetro: intercepto 0 por simetría (la orientación
    de ajuste es por id, arbitraria; un intercepto libre capturaría
    ese artefacto y no debe aplicarse al ganador del set previo)."""
    b = 0.0
    for _ in range(50):
        g = h = 0.0
        for x, y in zip(xs, ys):
            p = 1 / (1 + math.exp(-b * x)); w = p * (1 - p)
            g += x * (y - p); h += x * x * w
        db = g / h; b += db
        if abs(db) < 1e-12:
            break
    return 0.0, b


def summ(rows):
    n = len(rows)
    if not n:
        return {"n": 0}
    obs = statistics.mean(r["y"] for r in rows)
    exp = statistics.mean(r["exp"] for r in rows)
    return {"n": n, "obs": round(obs, 4), "exp": round(exp, 4),
            "resid_pp": round(100 * (obs - exp), 2),
            "se_pp": round(100 * math.sqrt(obs * (1 - obs) / n), 2)}


def margin_label(s):
    a, b = sorted(s, reverse=True)
    if (a, b) == (7, 6): return "7-6 (tiebreak)"
    if (a, b) == (7, 5): return "7-5"
    if b <= 1: return "6-0/6-1"
    if a < 6: return "set corto (4-x)"
    if a > 7: return "otro (8-6+)"
    return f"{a}-{b}"


def main():
    fit_x, fit_y, deciding = [], [], []
    total = completed = 0; max_date = ""
    for p in sorted(glob.glob(str(CACHE / "atp_matches_*.csv"))):
        for r in csv.DictReader(open(p, encoding="utf-8")):
            total += 1; max_date = max(max_date, r["tourney_date"])
            if any(k in r["score"] for k in ("RET", "W/O", "DEF")):
                continue
            sets = parse(r["score"])
            if not sets:
                continue
            completed += 1
            try:
                wr, lr = int(r["winner_rank"]), int(r["loser_rank"])
            except (TypeError, ValueError):
                wr = lr = None
            if wr and lr:
                # Orientación por id para no sesgar el ajuste
                if int(r["winner_id"]) < int(r["loser_id"]):
                    fit_x.append(math.log(lr) - math.log(wr)); fit_y.append(1)
                else:
                    fit_x.append(math.log(wr) - math.log(lr)); fit_y.append(0)
            bo = int(r["best_of"])
            if len(sets) != bo:
                continue
            # Antes del decisivo el marcador debe ir empatado; 93
            # partidos (Davis, best_of mal registrado) llegan 2-0 al
            # "tercer" set y no son set decisivo: fuera, declarado.
            w_sets = sum(1 for x in sets[:-1] if x[0] > x[1])
            if w_sets * 2 != bo - 1:
                continue
            prev = sets[-2]
            a_is_winner = prev[0] > prev[1]  # A ganó el set previo y el partido
            ra, rb = (wr, lr) if a_is_winner else (lr, wr)
            if not (ra and rb):
                continue
            # Camino de A: secuencia G/P de A en los sets previos
            # (en mejor de 5 el marcador antes del 5º es siempre 2-2;
            # lo que varía es el orden: GPPG, PGPG o PPGG remontada)
            path = "".join("G" if (s[0] > s[1]) == a_is_winner else "P"
                           for s in sets[:-1])
            deciding.append({
                "y": 1 if a_is_winner else 0, "x": math.log(rb) - math.log(ra),
                "best_of": bo, "surface": r["surface"] or "?", "level": r["tourney_level"],
                "year": int(r["tourney_date"][:4]), "margin": margin_label(prev),
                "fav": "favorito" if ra < rb else "no favorito",
                "path": path,
                "first_set_a": (sets[0][0] > sets[0][1]) == a_is_winner,
                "decider_tb": sorted(sets[-1], reverse=True) == [7, 6],
                "a_name": r["winner_name"] if a_is_winner else r["loser_name"]})
    a0, b0 = fit_logistic(fit_x, fit_y)
    for r in deciding:
        r["exp"] = 1 / (1 + math.exp(-(a0 + b0 * r["x"])))
    def by(key, order=None):
        g = defaultdict(list)
        for r in deciding: g[r[key]].append(r)
        keys = order or sorted(g, key=lambda k: -len(g[k]))
        return [{"group": str(k), **summ(g[k])} for k in keys if k in g]
    players = []
    g = defaultdict(list)
    for r in deciding: g[r["a_name"]].append(r)
    for name, v in g.items():
        if len(v) >= 50:
            players.append({"player": name, **summ(v)})
    players.sort(key=lambda r: -r["resid_pp"])
    bo5 = [r for r in deciding if r["best_of"] == 5]
    out = {
        "meta": {"source": "Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0",
                 "cutoff": max_date, "scheduled": total, "completed_parsed": completed,
                 "deciding": len(deciding), "fit_n": len(fit_x),
                 "rank_logistic": {"intercept": round(a0, 4), "coef_log_rank_ratio": round(b0, 4)},
                 "overall": summ(deciding),
                 "decider_tb_rate": round(statistics.mean(r["decider_tb"] for r in deciding), 4),
                 # En mejor de 3 el ganador del 1er set es el rival de
                 # A (ganador del 2º): gana el decisivo si y=0.
                 "first_set_winner_wins_decider_bo3": round(
                     statistics.mean(1 - r["y"] for r in deciding
                                     if r["best_of"] == 3), 4)},
        "by_margin": by("margin", ["6-0/6-1", "6-2", "6-3", "6-4", "7-5", "7-6 (tiebreak)", "set corto (4-x)", "otro (8-6+)"]),
        "by_best_of": by("best_of", [3, 5]),
        "by_surface": by("surface"), "by_level": by("level"),
        "by_fav": by("fav"),
        "by_era": [{"group": lab, **summ([r for r in deciding if lo <= r["year"] <= hi])}
                   for lo, hi, lab in [(2015, 2018, "2015-18"), (2019, 2022, "2019-22"), (2023, 2026, "2023-26")]],
        "bo5_path": [{"group": lab, **summ([r for r in bo5 if r["path"] == k])}
                     for k, lab in (("GPPG", "lideró 2-0, le empataron (GPPG)"),
                                    ("PGPG", "alternando (PGPG)"),
                                    ("PPGG", "remontó 0-2 (PPGG)"))],
        "players_min50": players,
    }
    dest = REPO / "docs" / "data" / "atp_deciding_momentum.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["meta"], ensure_ascii=False))
    print("margin", out["by_margin"]); print("bo5path", out["bo5_path"])
    print("top players", players[:3], players[-3:])


if __name__ == "__main__":
    main()
