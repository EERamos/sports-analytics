#!/usr/bin/env python3
"""
Residuos head-to-head vs Elo (ATP 2015-2026, Sackmann CC BY-NC-SA 4.0).

Verificación de campos: winner/loser id+name, tourney_date, surface,
score en el espejo (corte 2026-05-25). Solo agregados por pareja.

Método (propio, declarado)
--------------------------
- Elo general secuencial pieza 6/45 (inicio 1500, K=32, orden
  tourney_date/tourney_id/match_num; fuera W/O y DEF; RET cuenta).
  2015 = burn-in: actualiza ratings, no acumula residuos.
- Por pareja ordenada A vs B (2016+): residuo = victorias de A −
  victorias esperadas por Elo previo a cada partido, por partido y
  por 100. Positivo = A le gana a B más de lo que su nivel general
  predice (matchup de estilo, si existe).
- Ruido esperado: varianza binomial Σ p(1−p) por pareja → z del
  residuo; dispersión observada del residuo/partido (parejas ≥8)
  contra la esperada solo por azar.
- Persistencia split-half: reuniones alternas (impares vs pares en
  orden cronológico) en parejas con ≥10 reuniones; correlación del
  residuo/partido entre mitades. Si r≈0, el «tiene su número» es
  narrativa post-hoc.
- Tabla parejas ≥8 reuniones, residuo encogido prior 8 partidos.
Límites: el Elo se actualiza tras cada reunión y absorbe parte del
efecto (cota inferior); superficie/edad no separadas en el residuo
(se reporta superficie dominante); calendario no aleatorio.

Uso: python3 tennis/src/atp_h2h_residuals.py
Salida: docs/data/atp_h2h_residuals.json · Caché: tennis/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "tennis" / "cache"
K, START = 32.0, 1500.0


def corr(pairs):
    if len(pairs) < 3:
        return None
    xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x-mx)**2 for x in xs) * sum((y-my)**2 for y in ys))
    return round(sum((x-mx)*(y-my) for x, y in pairs)/den, 3) if den else None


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
    cutoff = max(m["tourney_date"] for m in matches)
    elo = defaultdict(lambda: START)
    names = {}
    # pareja no ordenada -> lista cronológica (residuo orientado al id menor, superficie)
    pair_meetings = defaultdict(list)
    pair_wins = defaultdict(Counter)
    counted = 0
    for m in matches:
        w, l = m["winner_id"], m["loser_id"]
        names[w], names[l] = m["winner_name"], m["loser_name"]
        ew = 1 / (1 + 10 ** (-(elo[w] - elo[l]) / 400))
        if int(m["tourney_date"][:4]) >= 2016:
            counted += 1
            key = tuple(sorted((w, l)))
            # residuo orientado a key[0]: ganó key[0] menos su esperado
            if w == key[0]:
                resid, exp0 = 1 - ew, ew
            else:
                resid, exp0 = 0 - (1 - ew), 1 - ew
            pair_meetings[key].append({"resid": resid, "p0": exp0,
                                       "surface": m["surface"],
                                       "date": m["tourney_date"]})
            pair_wins[key][w] += 1
        elo[w] += K * (1 - ew)
        elo[l] += K * (0 - (1 - ew))

    pairs = []
    for key, ms in pair_meetings.items():
        n = len(ms)
        if n < 8:
            continue
        resid = sum(x["resid"] for x in ms)
        var = sum(x["p0"] * (1 - x["p0"]) for x in ms)
        surf = Counter(x["surface"] for x in ms).most_common(1)[0]
        a, b = key
        # orientar tabla hacia quien tiene residuo positivo
        if resid >= 0:
            p1, p2, r_ = names[a], names[b], resid
            w1, w2 = pair_wins[key][a], pair_wins[key][b]
        else:
            p1, p2, r_ = names[b], names[a], -resid
            w1, w2 = pair_wins[key][b], pair_wins[key][a]
        pairs.append({"player": p1, "rival": p2, "meetings": n,
                      "wins": w1, "losses": w2,
                      "resid_per100": round(100 * r_ / n, 1),
                      "resid_shrunk_per100": round(100 * r_ / (n + 8), 1),
                      "z": round(abs(resid) / math.sqrt(var), 2) if var else None,
                      "dominant_surface": surf[0],
                      "dominant_share": round(surf[1] / n, 2),
                      "expected_wins": round(w1 - r_, 1)})
    pairs.sort(key=lambda r: -r["resid_shrunk_per100"])

    # dispersión observada vs ruido (parejas >=8, residuo/partido orientado fijo)
    obs, noise = [], []
    for key, ms in pair_meetings.items():
        n = len(ms)
        if n < 8:
            continue
        obs.append(sum(x["resid"] for x in ms) / n)
        noise.append(math.sqrt(sum(x["p0"]*(1-x["p0"]) for x in ms)) / n)
    sd_obs = statistics.pstdev(obs)
    sd_noise = math.sqrt(statistics.mean(v*v for v in noise))

    # split-half reuniones alternas, parejas >=10
    split_pairs, split_pairs8 = [], []
    for key, ms in pair_meetings.items():
        if len(ms) >= 8:
            odd = [x["resid"] for i, x in enumerate(ms) if i % 2 == 0]
            even = [x["resid"] for i, x in enumerate(ms) if i % 2 == 1]
            split_pairs8.append((statistics.mean(odd), statistics.mean(even)))
        if len(ms) >= 10:
            odd = [x["resid"] for i, x in enumerate(ms) if i % 2 == 0]
            even = [x["resid"] for i, x in enumerate(ms) if i % 2 == 1]
            split_pairs.append((statistics.mean(odd), statistics.mean(even)))

    by_meetings = []
    for lab, lo, hi in (("8–9 reuniones", 8, 9), ("10–14", 10, 14),
                        ("15+", 15, 999)):
        sub = [p for p in pairs if lo <= p["meetings"] <= hi]
        by_meetings.append({"group": lab, "n": len(sub),
                            "mean_abs_resid_per100": round(
                                statistics.mean(p["resid_per100"] for p in sub), 1) if sub else None,
                            "share_z2": round(statistics.mean(p["z"] >= 2 for p in sub), 4) if sub else None})
    meta = {"matches_total": len(matches), "matches_counted": counted,
            "cutoff": cutoff, "pairs_ge8": len(pairs),
            "pairs_ge10": sum(1 for ms in pair_meetings.values() if len(ms) >= 10),
            "sd_resid_observed": round(sd_obs, 4),
            "sd_resid_noise_only": round(sd_noise, 4),
            "excess_sd": round(math.sqrt(max(sd_obs**2 - sd_noise**2, 0)), 4),
            "split_half_ge10": {"pairs": len(split_pairs), "r": corr(split_pairs)},
            "split_half_ge8": {"pairs": len(split_pairs8), "r": corr(split_pairs8)},
            "source": "Jeff Sackmann / Tennis Abstract vía espejo de archivo, CC BY-NC-SA 4.0, agregados",
            "limit_label": "Elo general absorbe parte del matchup tras cada reunión (cota inferior); superficie/edad no separadas; espejo corte 2026-05-25, agregados."}
    out = {"meta": meta, "by_meetings": by_meetings, "pairs": pairs}
    dest = REPO / "docs" / "data" / "atp_h2h_residuals.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(meta); print(by_meetings); print("top", pairs[:10])


if __name__ == "__main__":
    main()
