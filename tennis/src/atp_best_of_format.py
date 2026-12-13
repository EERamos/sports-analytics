#!/usr/bin/env python3
"""
Formato al mejor de 5 vs al mejor de 3: ¿protege al favorito? — ATP.

Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo con
corte 2026-05-25. Solo agregados.

Verificación de campos: NO hay altitud ni sede en la fuente (sin
venue), así que altitud es imposible y no se afirma. SÍ hay best_of
(3/5) por partido, tourney_level, surface, score y round. El Bo5 es
casi todo Grand Slam (level G) + alguna final: el formato está
confundido con el torneo, y se declara.

Método (propio, declarado)
--------------------------
- Elo general secuencial piezas 6/57/61/65/69/73 (inicio 1500, K=32;
  fuera W/O y DEF). 2015 = burn-in; evaluación 2016+.
- Para el efecto formato se excluyen además los retiros (RET: el
  formato no se completó); se cuenta cuántos son.
- Favorito = mayor Elo previo. Por formato: % victorias del favorito
  contra lo esperado por Elo (residuo por 100), por banda de brecha
  Elo (0-50/50-100/100-200/200+) y por superficie.
- Amplificación teórica: si la prob. Elo p fuese la de un Bo3, la
  prob. por set s resuelve p = s^2(3-2s) y la Bo5 sería
  s^3(1+3(1-s)+6(1-s)^2). Se compara la Bo5 teórica media con la
  observada: ¿el formato extra protege tanto como dice la teoría
  de sets i.i.d.?
- Sets decisivos: cuota de partidos que llegan al último set y %
  que gana el favorito ahí, por formato (desde el score).
- Jugadores: residuo del favorito en Bo5 vs Bo3 (30+ Bo5 como
  favorito), encogido n/(n+30).
Límites: Bo5 ≈ Grand Slam (confusión formato-torneo-campo-ronda,
declarada; el Elo controla fuerza, no motivación ni fatiga);
sin fecha exacta de partido; Elo general; agregados CC BY-NC-SA,
corte 2026-05-25; asociación, no causalidad.
Uso: python3 tennis/src/atp_best_of_format.py
Salida: docs/data/atp_format.json · Caché: tennis/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "tennis" / "cache"
K, START = 32.0, 1500.0


def bo5_theory(p):
    """p = prob. Bo3 -> prob. Bo5 con sets i.i.d. (bisección para s)."""
    lo, hi = 0.5, 0.999
    for _ in range(60):
        s = (lo + hi) / 2
        if s * s * (3 - 2 * s) < p:
            lo = s
        else:
            hi = s
    s = (lo + hi) / 2
    q = 1 - s
    return s ** 3 * (1 + 3 * q + 6 * q * q)


def sets_played(score):
    return sum(1 for tok in (score or "").split()
               if "-" in tok and tok[0].isdigit())


def main():
    matches = []
    for year in range(2015, 2027):
        with open(CACHE / f"atp_matches_{year}.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if "W/O" in (r["score"] or "") or "DEF" in (r["score"] or ""):
                    continue
                matches.append(r)
    matches.sort(key=lambda r: (r["tourney_date"], r["tourney_id"],
                                int(r["match_num"] or 0)))
    elo = defaultdict(lambda: START)
    names = {}
    rows = []       # evaluación: formato, favorito ganó, esperado, brecha
    retired = Counter()
    for m in matches:
        w, l = m["winner_id"], m["loser_id"]
        names[w] = m["winner_name"]; names[l] = m["loser_name"]
        ew = 1 / (1 + 10 ** (-(elo[w] - elo[l]) / 400))
        if int(m["tourney_date"][:4]) >= 2016:
            fmt = m["best_of"]
            if "RET" in (m["score"] or ""):
                retired[fmt] += 1
            elif fmt in ("3", "5"):
                fav_is_w = elo[w] >= elo[l]
                p_fav = ew if fav_is_w else 1 - ew
                rows.append({
                    "fmt": fmt, "fav_won": 1 if fav_is_w else 0,
                    "p_fav": p_fav, "gap": abs(elo[w] - elo[l]),
                    "surface": m["surface"] or "?",
                    "level": m["tourney_level"] or "?",
                    "fav_id": w if fav_is_w else l,
                    "sets": sets_played(m["score"]),
                    "theory5": bo5_theory(p_fav) if fmt == "5" else None,
                })
        elo[w] += K * (1 - ew)
        elo[l] += K * (0 - (1 - ew))

    def summarise(sel):
        n = len(sel)
        if not n:
            return {"n": 0}
        obs = statistics.mean(r["fav_won"] for r in sel)
        exp = statistics.mean(r["p_fav"] for r in sel)
        return {"n": n, "fav_win_pct": round(obs, 4),
                "expected_pct": round(exp, 4),
                "resid_per100": round(100 * (obs - exp), 2),
                "gap_mean": round(statistics.mean(r["gap"] for r in sel), 1)}

    by_format = [{"group": f"Al mejor de {f}",
                  **summarise([r for r in rows if r["fmt"] == f])}
                 for f in ("3", "5")]
    bands = [(0, 50, "0–50"), (50, 100, "50–100"), (100, 200, "100–200"),
             (200, 9999, "200+")]
    by_gap = []
    for lo, hi, label in bands:
        for f in ("3", "5"):
            sel = [r for r in rows if r["fmt"] == f and lo <= r["gap"] < hi]
            by_gap.append({"group": f"Brecha {label} · Bo{f}",
                           **summarise(sel)})
    by_surface = []
    for surf in ("Hard", "Clay", "Grass"):
        for f in ("3", "5"):
            sel = [r for r in rows if r["fmt"] == f and r["surface"] == surf]
            if len(sel) >= 100:
                by_surface.append({"group": f"{surf} · Bo{f}",
                                   **summarise(sel)})
    bo5 = [r for r in rows if r["fmt"] == "5"]
    theory = {"n": len(bo5),
              "observed_pct": round(statistics.mean(r["fav_won"] for r in bo5), 4),
              "elo_expected_pct": round(statistics.mean(r["p_fav"] for r in bo5), 4),
              "theory_bo5_pct": round(statistics.mean(r["theory5"] for r in bo5), 4)}
    # sets decisivos
    deciding = []
    for f, full in (("3", 3), ("5", 5)):
        sel = [r for r in rows if r["fmt"] == f]
        dec = [r for r in sel if r["sets"] == full]
        deciding.append({"group": f"Bo{f}", "n": len(sel),
                         "deciding_share": round(len(dec) / len(sel), 4),
                         "fav_win_deciding_pct": round(
                             statistics.mean(r["fav_won"] for r in dec), 4)
                         if dec else None,
                         "fav_expected_deciding_pct": round(
                             statistics.mean(r["p_fav"] for r in dec), 4)
                         if dec else None,
                         "straight_share": round(
                             sum(r["sets"] == (2 if f == "3" else 3)
                                 for r in sel) / len(sel), 4)})
    # jugadores como favorito
    pl = defaultdict(lambda: {"3": [], "5": []})
    for r in rows:
        pl[r["fav_id"]][r["fmt"]].append(r["fav_won"] - r["p_fav"])
    players = []
    for pid, d in pl.items():
        if len(d["5"]) >= 30 and len(d["3"]) >= 50:
            r5 = 100 * statistics.mean(d["5"])
            r3 = 100 * statistics.mean(d["3"])
            players.append({"player": names.get(pid, pid),
                            "n_bo5": len(d["5"]), "n_bo3": len(d["3"]),
                            "resid_bo5_per100": round(r5, 2),
                            "resid_bo3_per100": round(r3, 2),
                            "diff_shrunk": round(
                                (r5 - r3) * len(d["5"]) / (len(d["5"]) + 30), 2)})
    players.sort(key=lambda r: -r["diff_shrunk"])
    out = {"meta": {"source": "Jeff Sackmann / Tennis Abstract ATP, CC BY-NC-SA 4.0",
                    "cutoff": "2026-05-25", "eval_from": 2016,
                    "matches_eval": len(rows),
                    "retired_excluded": dict(retired),
                    "bo5_levels": dict(Counter(r["level"] for r in bo5)),
                    "limit_label": "Sin campo de sede/altitud en la fuente (altitud imposible, no se afirma); Bo5 casi todo Grand Slam: formato confundido con torneo/campo/ronda, declarado; retiros excluidos del efecto formato; sin fecha exacta; Elo general; agregados, corte 2026-05-25.",
                    "method": "Elo secuencial K=32 (2015 burn-in); favorito vs esperado por formato y brecha; amplificación teórica Bo3->Bo5 con sets i.i.d."},
           "by_format": by_format, "by_gap": by_gap,
           "by_surface": by_surface, "theory": theory,
           "deciding": deciding, "players": players}
    dest = REPO / "docs/data/atp_format.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1),
                    encoding="utf-8")
    print("eval", len(rows), "retired", dict(retired),
          "bo5 levels", out["meta"]["bo5_levels"])
    print("by_format", by_format)
    print("by_gap", by_gap)
    print("by_surface", by_surface)
    print("theory", theory)
    print("deciding", deciding)
    print("players top", players[:6], "bottom", players[-6:])
    print("->", dest)


if __name__ == "__main__":
    main()
