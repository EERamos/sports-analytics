#!/usr/bin/env python3
"""
Tenis ATP: curva de edad y especialistas por superficie.

Datos: Jeff Sackmann / Tennis Abstract, dataset ATP, CC BY-NC-SA 4.0
(atribución, no comercial, compartir igual). Mismo origen y caché que
atp_elo_serve_return.py (original 404 al ejecutar en wave 3; espejo
Aneeshers/tennis-sackmann-archive). La fuente usada queda en el JSON.

Método (propio, declarado)
--------------------------
- Elo general y por superficie como en la pieza 6 (inicio 1500, K=32,
  walkovers fuera, orden tourney_date/tourney_id/match_num).
- Curva de edad: por edad cumplida (winner_age/loser_age del dataset,
  edad al torneo) se agregan, con el Elo PREVIO al partido:
  Elo medio previo, % de victorias, victoria menos esperado Elo
  (residuo: >0 = rinde por encima de lo que su rating anticipa, típico
  de quien mejora rápido; <0 = declive que el rating aún no captura),
  y % puntos ganados al saque / al resto (partidos con estadísticas).
  Sesgo de supervivencia declarado: a los 35 solo quedan los buenos.
- Edad del pico: edad en el Elo máximo de cada jugador con 200+
  partidos en la ventana; distribución (mediana, cuartiles). La ventana
  empieza en 2015: quien ya era veterano en 2015 tiene el pico truncado.
- Especialistas: sobre-rendimiento en la superficie = media de
  (victoria - probabilidad según Elo GENERAL previo) en esa superficie
  MENOS la misma media en todos sus partidos (así un joven que mejora
  en todo no parece especialista de todo), mínimo 40 partidos en la
  superficie y activo en los últimos 365 días. Se usa esto y
  no Elo_superficie - Elo_general porque el rating por superficie se
  actualiza solo en esa superficie y arrastra rezago (un jugador que
  sube rápido parece "malo" en la superficie que menos juega).
  Hierba: muestras chicas, declarado.

Uso: python3 tennis/src/atp_age_surface.py [--refresh]
Salida: docs/data/atp_age_surface.json · Caché: tennis/cache/ (gitignored)
Solo biblioteca estándar.
"""
from __future__ import annotations
import argparse, csv, io, json, math, statistics, sys, urllib.request
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "tennis" / "cache"
ORIGINAL = "https://raw.githubusercontent.com/JeffSackmann/tennis_atp/master"
ARCHIVE = "https://raw.githubusercontent.com/Aneeshers/tennis-sackmann-archive/main/atp"
YEARS = list(range(2015, 2027))
K, START = 32.0, 1500.0
SURFACES = ("Hard", "Clay", "Grass")
SURF_ES = {"Hard": "Dura", "Clay": "Arcilla", "Grass": "Hierba"}


def fetch_year(year: int, refresh: bool) -> tuple[str, str]:
    dest = CACHE / f"atp_matches_{year}.csv"
    src_file = CACHE / f"atp_matches_{year}.source.txt"
    if dest.exists() and src_file.exists() and not refresh:
        return dest.read_text(encoding="utf-8"), src_file.read_text().strip()
    CACHE.mkdir(parents=True, exist_ok=True)
    errors = []
    for base, label in ((ORIGINAL, "original JeffSackmann/tennis_atp"),
                        (ARCHIVE, "espejo Aneeshers/tennis-sackmann-archive")):
        try:
            req = urllib.request.Request(f"{base}/atp_matches_{year}.csv",
                                         headers={"User-Agent": "sports-analytics/0.1"})
            with urllib.request.urlopen(req, timeout=60) as r:
                text = r.read().decode("utf-8")
            dest.write_text(text, encoding="utf-8")
            src_file.write_text(label, encoding="utf-8")
            return text, label
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{label}: {exc}")
    raise RuntimeError(f"Sin datos {year}: " + "; ".join(errors))


def expected(ra: float, rb: float) -> float:
    return 1.0 / (1.0 + 10 ** (-(ra - rb) / 400.0))


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    matches, sources = [], set()
    for y in YEARS:
        text, src = fetch_year(y, args.refresh)
        sources.add(src)
        matches.extend(csv.DictReader(io.StringIO(text)))
    matches.sort(key=lambda r: (r["tourney_date"], r["tourney_id"],
                                int(r["match_num"] or 0)))
    cutoff = max(r["tourney_date"] for r in matches)
    cutoff_d = date(int(cutoff[:4]), int(cutoff[4:6]), int(cutoff[6:8]))
    window_start = cutoff_d - timedelta(days=365)

    elo = defaultdict(lambda: START)
    elo_surf = defaultdict(lambda: START)
    played, played_surf = defaultdict(int), defaultdict(int)
    names, last_played = {}, {}
    peak = {}  # pid -> (elo, edad, fecha)
    age = defaultdict(lambda: {"n": 0, "elo_sum": 0.0, "wins": 0,
                               "resid": 0.0, "sv_won": 0, "sv_pts": 0,
                               "ret_won": 0, "ret_pts": 0, "players": set()})
    age_surf = defaultdict(lambda: {"n": 0, "wins": 0, "resid": 0.0})
    surf_resid = defaultdict(lambda: [0, 0.0])  # (pid,surf)->[n, suma residuo vs Elo general]
    all_resid = defaultdict(lambda: [0, 0.0])   # pid->[n, suma residuo]
    n_used = n_walkover = 0

    for r in matches:
        score = (r["score"] or "").upper()
        if "W/O" in score or "DEF" in score:
            n_walkover += 1; continue
        w, l = r["winner_id"], r["loser_id"]
        if not w or not l:
            continue
        d = date(int(r["tourney_date"][:4]), int(r["tourney_date"][4:6]),
                 int(r["tourney_date"][6:8]))
        surf = r["surface"]
        names[w], names[l] = r["winner_name"], r["loser_name"]
        ew = expected(elo[w], elo[l])

        def stats(prefix):
            try:
                return int(r[f"{prefix}_svpt"]), int(r[f"{prefix}_1stWon"]) + int(r[f"{prefix}_2ndWon"])
            except (TypeError, ValueError):
                return 0, 0
        w_svpt, w_won = stats("w"); l_svpt, l_won = stats("l")

        for pid, age_v, won, exp_p, sv, ret in (
                (w, fnum(r["winner_age"]), 1, ew, (w_won, w_svpt), (l_svpt - l_won, l_svpt)),
                (l, fnum(r["loser_age"]), 0, 1 - ew, (l_won, l_svpt), (w_svpt - w_won, w_svpt))):
            if age_v is None or not (15 <= age_v <= 50):
                continue
            a = int(age_v)
            # solo con historial mínimo: el arranque en 1500 no es nivel
            if played[pid] >= 10:
                b = age[a]
                b["n"] += 1; b["elo_sum"] += elo[pid]; b["wins"] += won
                b["resid"] += won - exp_p; b["players"].add(pid)
                if sv[1] > 0 and ret[1] > 0:
                    b["sv_won"] += sv[0]; b["sv_pts"] += sv[1]
                    b["ret_won"] += ret[0]; b["ret_pts"] += ret[1]
                if surf in SURFACES:
                    s = age_surf[(surf, a)]
                    s["n"] += 1; s["wins"] += won; s["resid"] += won - exp_p

        if played[w] >= 10 and played[l] >= 10:
            all_resid[w][0] += 1; all_resid[w][1] += 1 - ew
            all_resid[l][0] += 1; all_resid[l][1] += 0 - (1 - ew)
            if surf in SURFACES:
                surf_resid[(w, surf)][0] += 1; surf_resid[(w, surf)][1] += 1 - ew
                surf_resid[(l, surf)][0] += 1; surf_resid[(l, surf)][1] += 0 - (1 - ew)
        elo[w] += K * (1 - ew); elo[l] += K * (0 - (1 - ew))
        if surf in SURFACES:
            es = expected(elo_surf[(w, surf)], elo_surf[(l, surf)])
            elo_surf[(w, surf)] += K * (1 - es)
            elo_surf[(l, surf)] += K * (0 - (1 - es))
            played_surf[(w, surf)] += 1; played_surf[(l, surf)] += 1
        played[w] += 1; played[l] += 1
        last_played[w] = max(last_played.get(w, d), d)
        last_played[l] = max(last_played.get(l, d), d)
        for pid, age_v in ((w, fnum(r["winner_age"])), (l, fnum(r["loser_age"]))):
            if age_v is not None and (pid not in peak or elo[pid] > peak[pid][0]):
                peak[pid] = (elo[pid], age_v, d.isoformat())
        n_used += 1

    curve = []
    for a in sorted(age):
        b = age[a]
        if b["n"] < 100:
            continue
        curve.append({
            "age": a, "player_matches": b["n"], "players": len(b["players"]),
            "mean_pre_elo": round(b["elo_sum"] / b["n"], 1),
            "win_pct": round(100 * b["wins"] / b["n"], 1),
            "residual_per_match": round(b["resid"] / b["n"], 4),
            "serve_pct": round(100 * b["sv_won"] / b["sv_pts"], 2) if b["sv_pts"] else None,
            "return_pct": round(100 * b["ret_won"] / b["ret_pts"], 2) if b["ret_pts"] else None,
        })
    peak_ages = sorted(v[1] for pid, v in peak.items() if played[pid] >= 200)
    def pct(data, q):
        return round(data[min(len(data) - 1, int(q * len(data)))], 1) if data else None
    peak_dist = {"players_200plus": len(peak_ages),
                 "median_age": round(statistics.median(peak_ages), 1) if peak_ages else None,
                 "q1_age": pct(peak_ages, 0.25), "q3_age": pct(peak_ages, 0.75),
                 "share_peak_23_28": round(100 * sum(1 for x in peak_ages if 23 <= x < 29) / len(peak_ages), 1) if peak_ages else None}
    peak_players = sorted(
        ({"name": names[pid], "peak_elo": round(v[0]), "peak_age": round(v[1], 1),
          "peak_date": v[2], "matches": played[pid]}
         for pid, v in peak.items() if played[pid] >= 200),
        key=lambda r: -r["peak_elo"])[:15]

    specialists = {}
    for surf in SURFACES:
        rows = []
        for pid in elo:
            n_s, resid_s = surf_resid[(pid, surf)]
            if (n_s >= 40 and played[pid] >= 60
                    and last_played.get(pid, date.min) >= window_start):
                rows.append({
                    "name": names[pid], "elo": round(elo[pid]),
                    "elo_surface": round(elo_surf[(pid, surf)]),
                    "overperf_per_100": round(100 * (resid_s / n_s - all_resid[pid][1] / max(1, all_resid[pid][0])), 1),
                    "matches_surface": n_s,
                    "matches": played[pid]})
        rows.sort(key=lambda r: -r["overperf_per_100"])
        specialists[surf] = {"label": SURF_ES[surf], "top": rows[:10],
                             "bottom": rows[-5:][::-1], "qualified": len(rows)}

    out = {
        "meta": {
            "source": "Jeff Sackmann / Tennis Abstract, dataset ATP",
            "source_used": sorted(sources),
            "license": "CC BY-NC-SA 4.0 (atribución, no comercial, compartir igual)",
            "years": [YEARS[0], YEARS[-1]], "matches_used": n_used,
            "walkovers_excluded": n_walkover,
            "cutoff_tourney_date": cutoff_d.isoformat(),
            "method": "Elo 1500/K=32 como pieza 6; curva por edad cumplida con Elo previo (mín. 10 partidos previos, mín. 100 observaciones por edad); residuo = victoria - probabilidad Elo previa.",
            "survivorship": "A edades altas solo permanecen los mejores: el Elo medio por edad mezcla envejecimiento y selección. El residuo y la edad del pico lo corrigen en parte.",
        },
        "age_curve": curve,
        "peak_age": peak_dist,
        "peak_players": peak_players,
        "specialists": specialists,
    }
    dest = REPO / "docs" / "data" / "atp_age_surface.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Corte {cutoff_d} · partidos {n_used}")
    for c in curve:
        print(f"  {c['age']} años n={c['player_matches']} jug={c['players']} EloPre {c['mean_pre_elo']} "
              f"win {c['win_pct']}% resid {c['residual_per_match']:+.4f} saque {c['serve_pct']} resto {c['return_pct']}")
    print("Pico:", peak_dist)
    for surf in SURFACES:
        print(surf, [(r["name"], r["overperf_per_100"], r["matches_surface"]) for r in specialists[surf]["top"][:5]], "bottom", [(r["name"], r["overperf_per_100"]) for r in specialists[surf]["bottom"]])
    print(f"Escrito {dest.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
