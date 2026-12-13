#!/usr/bin/env python3
"""
Tercera vuelta al orden / fatiga del lanzador (MLB 2026, caché BIP).

Datos: Baseball Savant / Statcast, caché de bolas en juego en
mlb/cache/ (temporada regular 2026).

Verificación de campos (declarada): la caché trae n_thruorder_pitcher
(1ª/2ª/3ª/4ª vez que el bateador enfrenta a ese lanzador en el
partido), inning, release_speed y pitch_name por bola en juego.
NO trae lanzamientos tomados ni ponches/bases: es SOLO bolas en
juego (description=hit_into_play). Por tanto esto es fatiga
CONDICIONAL A CONTACTO: si el lanzador cansado poncha menos, eso no
se ve aquí y el efecto total queda subestimado/seleccionado. Tampoco
hay conteo de lanzamientos del partido (pitch_number es del turno).

Método (propio, declarado)
--------------------------
- Solo game_type R, sin sac bunts, con launch_speed/ángulo para xwOBA.
- Por n_thruorder (1, 2, 3, 4+): BIP, xwOBA (estimated_woba_using_
  speedangle), EV media, % EV>=95, % barrel (launch_speed_angle=6),
  HR/100 BIP y velocidad media del lanzamiento que acabó en contacto.
- Pareado lanzador-partido: salidas con BIP en 1ª y en 3ª vuelta;
  diferencia de xwOBA/EV/velocidad dentro de la misma salida
  (controla lanzador, día y parque; no el bateador concreto).
- Cortes: por inning (1-3/4-6/7+), por mano del bateador y mezcla de
  lanzamientos al contacto por vuelta. Lanzadores (id, sin nombre en
  la caché: player_name es el bateador) con 300+ BIP: xwOBA 3ª-1ª
  encogido hacia la media de liga con prior de 200 BIP en 3ª.

Límites: condicional a contacto (arriba); quien llega a la 3ª vuelta
es un abridor que iba bien (selección: el efecto observado mezcla
fatiga con supervivencia); una temporada.

Uso: python3 mlb/src/mlb_times_through_order.py
Salida: docs/data/mlb_tto.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "mlb" / "cache"


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def summ(rs):
    n = len(rs)
    if not n:
        return {"bip": 0}
    xw = [r["xwoba"] for r in rs if r["xwoba"] is not None]
    return {"bip": n, "xwoba": round(statistics.mean(xw), 3) if xw else None,
            "ev": round(statistics.mean(r["ev"] for r in rs), 1),
            "ev95_rate": round(sum(r["ev"] >= 95 for r in rs) / n, 4),
            "barrel_rate": round(sum(r["barrel"] for r in rs) / n, 4),
            "hr_per100": round(100 * sum(r["hr"] for r in rs) / n, 2),
            "velo": round(statistics.mean([r["velo"] for r in rs if r["velo"]]), 1) if any(r["velo"] for r in rs) else None}


def main():
    rows, dates = [], []
    for p in sorted(glob.glob(str(CACHE / "statcast_2026-*.csv.gz"))):
        with gzip.open(p, "rt", encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                if r["game_type"] != "R" or r["events"] == "sac_bunt":
                    continue
                ev, tto = fnum(r["launch_speed"]), fnum(r["n_thruorder_pitcher"])
                if ev is None or tto is None:
                    continue
                rows.append({"tto": min(int(tto), 4), "ev": ev,
                             "xwoba": fnum(r["estimated_woba_using_speedangle"]),
                             "barrel": r["launch_speed_angle"] == "6",
                             "hr": r["events"] == "home_run",
                             "velo": fnum(r["release_speed"]),
                             "inning": int(float(r["inning"] or 0)),
                             "stand": r["stand"], "pitch": r["pitch_name"],
                             "pitcher": r["pitcher"], "game": r["game_pk"],
                             "date": r["game_date"]})
                dates.append(r["game_date"])
    by_tto = [{"group": f"{t}ª vuelta" if t < 4 else "4ª+ vuelta",
               **summ([r for r in rows if r["tto"] == t])} for t in (1, 2, 3, 4)]
    # pareado lanzador-partido 1ª vs 3ª
    outings = defaultdict(lambda: defaultdict(list))
    for r in rows:
        outings[(r["game"], r["pitcher"])][r["tto"]].append(r)
    diffs = {"xwoba": [], "ev": [], "velo": []}
    for o in outings.values():
        if o.get(1) and o.get(3):
            a, b = summ(o[1]), summ(o[3])
            if a["xwoba"] is not None and b["xwoba"] is not None:
                diffs["xwoba"].append(b["xwoba"] - a["xwoba"])
                diffs["ev"].append(b["ev"] - a["ev"])
                diffs["velo"].append(b["velo"] - a["velo"])
    paired = {"outings": len(diffs["xwoba"]),
              **{k: {"mean_diff": round(statistics.mean(v), 3),
                     "se": round(statistics.stdev(v) / math.sqrt(len(v)), 3)}
                 for k, v in diffs.items()}}
    innings = []
    for lo, hi, lab in [(1, 3, "Innings 1–3"), (4, 6, "4–6"), (7, 99, "7+")]:
        innings.append({"group": lab, **summ([r for r in rows if lo <= r["inning"] <= hi])})
    stands = [{"group": f"Bateador {'zurdo' if s == 'L' else 'diestro'} · {t}ª",
               **summ([r for r in rows if r["stand"] == s and r["tto"] == t])}
              for s in ("L", "R") for t in (1, 3)]
    mix = []
    top_pitches = [p for p, _ in Counter(r["pitch"] for r in rows).most_common(6)]
    for t in (1, 2, 3):
        rs = [r for r in rows if r["tto"] == t]
        mix.append({"group": f"{t}ª vuelta",
                    **{p: round(sum(r["pitch"] == p for r in rs) / len(rs), 4)
                       for p in top_pitches}})
    league_diff = by_tto[2]["xwoba"] - by_tto[0]["xwoba"]
    pitchers = []
    by_p = defaultdict(list)
    for r in rows:
        by_p[r["pitcher"]].append(r)
    for pid, rs in by_p.items():
        a = [r for r in rs if r["tto"] == 1]; b = [r for r in rs if r["tto"] == 3]
        if len(rs) >= 300 and len(b) >= 50 and a:
            sa, sb = summ(a), summ(b)
            raw = sb["xwoba"] - sa["xwoba"]
            pitchers.append({"pitcher_id": pid, "bip": len(rs), "bip_1st": len(a),
                             "bip_3rd": len(b), "xwoba_1st": sa["xwoba"],
                             "xwoba_3rd": sb["xwoba"], "diff": round(raw, 3),
                             "diff_shrunk": round(league_diff + (raw - league_diff)
                                                  * len(b) / (len(b) + 200), 3)})
    pitchers.sort(key=lambda r: -r["diff_shrunk"])
    out = {
        "meta": {"source": "Baseball Savant / Statcast (caché BIP, condicional a contacto)",
                 "season": 2026, "date_min": min(dates), "date_max": max(dates),
                 "bip": len(rows), "by_tto_counts": dict(Counter(r["tto"] for r in rows)),
                 "league_diff_xwoba_3rd_1st": round(league_diff, 3),
                 "paired": paired,
                 "limits": "Solo bolas en juego: sin ponches/bases/tomados; pitch_number es del turno, no del partido; player_name es el bateador (lanzador por id)."},
        "by_tto": by_tto, "by_inning": innings, "by_stand_tto": stands,
        "pitch_mix": mix, "pitchers_min300": pitchers,
    }
    dest = REPO / "docs" / "data" / "mlb_tto.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["meta"], ensure_ascii=False))
    print("by_tto", by_tto); print("innings", innings); print("stands", stands)
    print("mix", mix); print("pitchers", pitchers[:3], pitchers[-3:], len(pitchers))


if __name__ == "__main__":
    main()
