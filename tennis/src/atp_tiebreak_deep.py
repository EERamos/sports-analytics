#!/usr/bin/env python3
"""
Tiebreaks ATP a fondo: ¿ganas más tiebreaks de los que tu saque y tu
resto predicen? (2015-2026)

Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0 (espejo de
archivo declarado; original 404 en wave 3). Corte de la caché:
2026-05-25. Solo agregados: NO se republican filas del dataset.

Verificación de campos: el marcador trae los puntos del perdedor del
tiebreak entre paréntesis (7-6(5) = tiebreak 7-5; 7-6(8) = 10-8), así
que hay margen final. NO hay secuencia punto a punto: mini-breaks,
orden de saque dentro del tiebreak y quién sacó primero NO existen en
la fuente. Cero afirmaciones de dinámica interna; solo margen agregado.

Método (propio, declarado)
--------------------------
- Tiebreak = set 7-6/6-7 con paréntesis parseable (sin W/O/DEF).
  Margen, extendido (ganador >7 puntos), set decisivo, superficie, año.
- Nivel saque/resto por jugador sobre toda la ventana (in-sample,
  declarado): % puntos ganados al saque y al resto desde las
  estadísticas de partido, encogidos prior 2,000 puntos hacia la liga.
- Esperado por tiebreak: p(punto al saque de A) = media de su % saque
  y de (1 - % resto de B); simétrico para B. Probabilidad de ganar el
  tiebreak por programación dinámica exacta (a 7, diferencia de 2,
  rotación 1-2-2 de saque), promediada sobre quién saca primero
  (desconocido en la fuente).
- Residuo jugador = (tiebreaks ganados - esperados)/100, encogido
  prior 50. Mín. 40 tiebreaks. Calibración por deciles de probabilidad
  (orientación por id menor, arbitraria y declarada).
- Persistencia: split-half temporal del residuo (mín. 30 por mitad) y
  del % bruto.

Límites: nivel saque/resto incluye los propios tiebreaks y mezcla
superficies/rivales; el modelo supone puntos independientes; sin
secuencia no hay mini-breaks. Ventana desde 2015.

Uso: python3 tennis/src/atp_tiebreak_deep.py [--refresh]
Salida: docs/data/atp_tiebreak_deep.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import argparse, csv, io, json, math, re, statistics, urllib.request
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "tennis" / "cache"
ORIGINAL = "https://raw.githubusercontent.com/JeffSackmann/tennis_atp/master"
ARCHIVE = "https://raw.githubusercontent.com/Aneeshers/tennis-sackmann-archive/main/atp"
YEARS = list(range(2015, 2027))
SET_RE = re.compile(r"^(\d+)-(\d+)(?:\((\d+)\))?$")


def fetch_year(year, refresh):
    dest = CACHE / f"atp_matches_{year}.csv"
    src = CACHE / f"atp_matches_{year}.source.txt"
    if dest.exists() and src.exists() and not refresh:
        return dest.read_text(encoding="utf-8"), src.read_text().strip()
    errors = []
    for base, label in ((ORIGINAL, "original JeffSackmann/tennis_atp"),
                        (ARCHIVE, "espejo Aneeshers/tennis-sackmann-archive")):
        try:
            req = urllib.request.Request(f"{base}/atp_matches_{year}.csv",
                                         headers={"User-Agent": "sports-analytics/0.1"})
            with urllib.request.urlopen(req, timeout=60) as r:
                text = r.read().decode("utf-8")
            CACHE.mkdir(parents=True, exist_ok=True)
            dest.write_text(text, encoding="utf-8"); src.write_text(label, encoding="utf-8")
            return text, label
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{label}: {exc}")
    raise RuntimeError(f"Sin datos {year}: " + "; ".join(errors))


def num(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return 0


def corr(xs, ys):
    if len(xs) < 3:
        return None, len(xs)
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return (round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 3)
            if den else None), len(xs)


def tb_win_prob(pa, pb):
    """P(A gana el tiebreak); pa=P(A gana punto sacando A),
    pb=P(B gana punto sacando B). Promedia quién saca primero."""
    def prob(first_a):
        @lru_cache(maxsize=None)
        def f(a, b):
            if a >= 7 and a - b >= 2:
                return 1.0
            if b >= 7 and b - a >= 2:
                return 0.0
            if a >= 6 and b >= 6:
                # deuce extendido: resolver ciclo de 2 puntos por servidor
                # estado (a-b) en {-1,0,1}; usar DP con tope y cola analítica
                if a > 30 or b > 30:
                    return 0.5
            n = a + b
            # saque: punto 0 el primero; luego bloques de 2
            block = (n + 1) // 2
            a_serves = (block % 2 == 0) if first_a else (block % 2 == 1)
            p_a_point = pa if a_serves else 1 - pb
            return p_a_point * f(a + 1, b) + (1 - p_a_point) * f(a, b + 1)
        return f(0, 0)
    return (prob(True) + prob(False)) / 2


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    matches, sources = [], set()
    for year in YEARS:
        text, label = fetch_year(year, args.refresh)
        sources.add(label)
        for r in csv.DictReader(io.StringIO(text)):
            score = (r["score"] or "").upper()
            if "W/O" in score or "DEF" in score:
                continue
            r["_year"] = year
            matches.append(r)
    matches.sort(key=lambda r: (r["tourney_date"], r["tourney_id"], num(r["match_num"])))
    cutoff = max(r["tourney_date"] for r in matches)
    half_date = matches[len(matches) // 2]["tourney_date"]

    # nivel saque/resto por jugador (nombre como clave, como piezas previas)
    S = defaultdict(Counter)
    for r in matches:
        for side, opp in (("w", "l"), ("l", "w")):
            name = r["winner_name"] if side == "w" else r["loser_name"]
            svpt, won = num(r[f"{side}_svpt"]), num(r[f"{side}_1stWon"]) + num(r[f"{side}_2ndWon"])
            if svpt:
                S[name]["svpt"] += svpt; S[name]["sv_won"] += won
                opp_name = r["loser_name"] if side == "w" else r["winner_name"]
                S[opp_name]["ret_pt"] += svpt
                S[opp_name]["ret_won"] += svpt - won
    league_sv = sum(c["sv_won"] for c in S.values()) / sum(c["svpt"] for c in S.values())
    league_ret = 1 - league_sv
    def rates(name):
        c = S[name]
        sv = (c["sv_won"] + league_sv * 2000) / (c["svpt"] + 2000)
        ret = (c["ret_won"] + league_ret * 2000) / (c["ret_pt"] + 2000)
        return sv, ret, c["svpt"]

    tbs = []          # por tiebreak: ganador, perdedor, contexto, esperado
    no_paren = 0
    for r in matches:
        sets = []
        for tok in (r["score"] or "").split():
            m = SET_RE.match(tok)
            if m:
                sets.append((int(m.group(1)), int(m.group(2)),
                             int(m.group(3)) if m.group(3) is not None else None))
        for i, (wg, lg, paren) in enumerate(sets):
            if sorted((wg, lg)) != [6, 7]:
                continue
            if paren is None:
                no_paren += 1
                continue
            tb_winner_is_match_winner = wg == 7
            winner = r["winner_name"] if tb_winner_is_match_winner else r["loser_name"]
            loser = r["loser_name"] if tb_winner_is_match_winner else r["winner_name"]
            loser_pts = paren
            winner_pts = max(7, loser_pts + 2)
            # esperado para el ganador del partido (orientación fija)
            wsv, wret, _ = rates(r["winner_name"])
            lsv, lret, _ = rates(r["loser_name"])
            pa = min(0.85, max(0.35, (wsv + (1 - lret)) / 2))
            pb = min(0.85, max(0.35, (lsv + (1 - wret)) / 2))
            p_match_winner = tb_win_prob(pa, pb)
            tbs.append({"winner": winner, "loser": loser,
                        "match_winner": r["winner_name"], "match_loser": r["loser_name"],
                        "p_match_winner": p_match_winner,
                        "surface": r["surface"] or "Sin superficie",
                        "year": r["_year"], "date": r["tourney_date"],
                        "loser_pts": loser_pts, "winner_pts": winner_pts,
                        "extended": winner_pts > 7,
                        "deciding": i == len(sets) - 1 and len(sets) == num(r["best_of"]),
                        "set_index": i + 1})
    # agregados de margen/contexto
    def ctx(rows, label):
        n = len(rows)
        return {"group": label, "n": n,
                "extended_pct": round(statistics.mean(r["extended"] for r in rows), 3) if n else None,
                "mean_loser_pts": round(statistics.mean(r["loser_pts"] for r in rows), 2) if n else None,
                "close_7_5_or_more_pct": round(statistics.mean(r["loser_pts"] >= 5 for r in rows), 3) if n else None,
                "blowout_le2_pct": round(statistics.mean(r["loser_pts"] <= 2 for r in rows), 3) if n else None}
    margin_dist = [{"group": f"Perdedor {k} pts" if k < 6 else "Perdedor 6+ pts (extendido)",
                    "n": sum(1 for r in tbs if (r["loser_pts"] == k if k < 6 else r["loser_pts"] >= 6)),
                    "share": round(sum(1 for r in tbs if (r["loser_pts"] == k if k < 6 else r["loser_pts"] >= 6)) / len(tbs), 3)}
                   for k in range(7)]
    by_surface = [ctx([r for r in tbs if r["surface"] == s], s)
                  for s in ("Hard", "Clay", "Grass") if any(r["surface"] == s for r in tbs)]
    contexts = [ctx(tbs, "Todos"), ctx([r for r in tbs if r["deciding"]], "Set decisivo"),
                ctx([r for r in tbs if not r["deciding"]], "No decisivo"),
                ctx([r for r in tbs if r["set_index"] == 1], "Primer set")]
    # calibración: focal = nombre alfabéticamente primero (orientación
    # arbitraria; usar al ganador del partido sesgaría a ~79% porque
    # ganar el tiebreak ayuda a ganar el partido)
    def focal(r):
        f = min(r["match_winner"], r["match_loser"])
        p = r["p_match_winner"] if f == r["match_winner"] else 1 - r["p_match_winner"]
        return p, r["winner"] == f
    def calib(rows):
        rows = sorted(rows, key=lambda r: focal(r)[0])
        out = []
        for i in range(10):
            chunk = rows[i * len(rows) // 10:(i + 1) * len(rows) // 10]
            if chunk:
                out.append({"group": f"Decil {i + 1}", "n": len(chunk),
                            "expected": round(statistics.mean(focal(r)[0] for r in chunk), 3),
                            "observed": round(statistics.mean(focal(r)[1] for r in chunk), 3)})
        return out
    brier = statistics.mean((focal(r)[0] - focal(r)[1]) ** 2 for r in tbs)
    # jugadores: residuo vs esperado
    P = defaultdict(Counter); PH = [defaultdict(Counter), defaultdict(Counter)]
    for r in tbs:
        for name, won, exp in ((r["match_winner"], r["winner"] == r["match_winner"], r["p_match_winner"]),
                               (r["match_loser"], r["winner"] == r["match_loser"], 1 - r["p_match_winner"])):
            P[name]["n"] += 1; P[name]["won"] += won; P[name]["exp"] += exp
            h = 0 if r["date"] < half_date else 1
            PH[h][name]["n"] += 1; PH[h][name]["won"] += won; PH[h][name]["exp"] += exp
    players = []
    for name, c in P.items():
        if c["n"] < 40:
            continue
        sv, ret, svpt = rates(name)
        resid = c["won"] - c["exp"]
        players.append({"player": name, "tiebreaks": c["n"], "won": c["won"],
                        "win_pct": round(c["won"] / c["n"], 3),
                        "expected_pct": round(c["exp"] / c["n"], 3),
                        "residual_per100": round(100 * resid / c["n"], 2),
                        "residual_per100_shrunk": round(100 * resid / (c["n"] + 50), 2),
                        "serve_won_pct": round(sv, 3), "return_won_pct": round(ret, 3)})
    players.sort(key=lambda r: -r["residual_per100_shrunk"])
    xs, ys, xr, yr = [], [], [], []
    for name in set(PH[0]) & set(PH[1]):
        a, b = PH[0][name], PH[1][name]
        if a["n"] >= 30 and b["n"] >= 30:
            xs.append(100 * (a["won"] - a["exp"]) / a["n"])
            ys.append(100 * (b["won"] - b["exp"]) / b["n"])
            xr.append(a["won"] / a["n"]); yr.append(b["won"] / b["n"])
    r_resid, n_persist = corr(xs, ys)
    r_raw, _ = corr(xr, yr)
    out = {"meta": {"source": "Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0",
                    "sources_used": sorted(sources), "matches": len(matches),
                    "tiebreaks": len(tbs), "tiebreaks_no_paren_excluded": no_paren,
                    "cutoff_tourney_date": cutoff, "aggregate_only": True,
                    "league_serve_won_pct": round(league_sv, 3),
                    "brier_expected_model": round(brier, 4),
                    "brier_coin": 0.25,
                    "persistence": {"residual_split_half_r": r_resid,
                                    "raw_split_half_r": r_raw, "players": n_persist,
                                    "split_date": half_date},
                    "limits": "Sin secuencia punto a punto: no hay mini-breaks ni primer sacador; nivel saque/resto in-sample."},
           "margin_distribution": margin_dist, "contexts": contexts,
           "by_surface": by_surface, "calibration_deciles": calib(tbs),
           "calibration_non_deciding": calib([r for r in tbs if not r["deciding"]]),
           "players_min40": players}
    dest = REPO / "docs/data/atp_tiebreak_deep.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("matches", len(matches), "tbs", len(tbs), "no_paren", no_paren, "cutoff", cutoff)
    print("contexts", contexts); print("surface", by_surface)
    print("margin", margin_dist); print("brier", round(brier, 4))
    print("calib", out["calibration_deciles"])
    print("top resid", players[:5]); print("bottom", players[-5:])
    print("persist", out["meta"]["persistence"])
    print("->", dest.relative_to(REPO))


if __name__ == "__main__":
    main()
