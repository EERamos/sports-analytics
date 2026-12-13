#!/usr/bin/env python3
"""
Break points ATP: salvar/convertir contra tu propio nivel (2015-2026).

Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0 (espejo de
archivo; corte 2026-05-25). Caché en tennis/cache/.

Verificación de campos (declarada): el espejo trae, por partido,
w/l_bpSaved y w/l_bpFaced agregados, más svpt/1stIn/1stWon/2ndWon.
NO trae punto a punto ni estado del marcador del juego (15-40, 30-40,
ventaja): no se puede separar break point con segundo saque, ni
break point para set/partido. Cero afirmaciones de ese tipo.

Método (propio, declarado)
--------------------------
- Partidos completados tour-level 2015-2026 con estadísticas de saque
  (svpt>0 en ambos); fuera W/O, DEF y retiros (RET: marcador parcial).
- Esperado honesto, sin modelo externo: el % de puntos ganados al
  saque del propio jugador FUERA de break points,
  (pts saque ganados - bpSaved) / (svpt - bpFaced). Residuo de
  salvamento = bpSaved/bpFaced - ese esperado (pp). Análogo al resto:
  conversión = 1 - bpSaved_rival/bpFaced_rival contra su % de puntos
  ganados al resto fuera de break points.
- Liga: salvamento y conversión totales, por superficie y era, y la
  brecha media contra el nivel fuera de break point (¿el break point
  se juega distinto o es el mismo punto con otro nombre?).
- Jugadores: mínimo 300 break points enfrentados (salvamento) y 300
  oportunidades (conversión); residuo encogido hacia 0 con prior de
  200 break points (residuo * n/(n+200)).
- Persistencia split-half: residuo 2015-2020 vs 2021-2026 para quien
  cualifica con 150+ en ambas mitades; correlación de Pearson.

Límites: agregado por partido (sin estado del juego, arriba); el
esperado propio mezcla rivales y superficies; quien enfrenta muchos
break points ya está perdiendo su saque (selección declarada).

Uso: python3 tennis/src/atp_break_points.py
Salida: docs/data/atp_break_points.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, math, statistics
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "tennis" / "cache"
YEARS = list(range(2015, 2027))


def num(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return 0


def corr(xs, ys):
    if len(xs) < 3:
        return None
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 3) if den else None


def blank():
    return {"bp_faced": 0, "bp_saved": 0, "svpt": 0, "sv_won": 0,
            "bp_chances": 0, "bp_converted": 0, "ret_pts": 0, "ret_won": 0,
            "matches": 0}


def add_player(P, name, svpt, sv_won, bp_faced, bp_saved,
               opp_svpt, opp_sv_won, opp_bp_faced, opp_bp_saved):
    d = P[name]
    d["matches"] += 1
    d["svpt"] += svpt; d["sv_won"] += sv_won
    d["bp_faced"] += bp_faced; d["bp_saved"] += bp_saved
    d["ret_pts"] += opp_svpt; d["ret_won"] += opp_svpt - opp_sv_won
    d["bp_chances"] += opp_bp_faced; d["bp_converted"] += opp_bp_faced - opp_bp_saved


def resid(d, kind):
    if kind == "save":
        n, k = d["bp_faced"], d["bp_saved"]
        base_n, base_k = d["svpt"] - n, d["sv_won"] - k
    else:
        n, k = d["bp_chances"], d["bp_converted"]
        base_n, base_k = d["ret_pts"] - n, d["ret_won"] - k
    if not n or base_n <= 0:
        return None
    obs, exp = k / n, base_k / base_n
    return {"n": n, "obs": round(obs, 4), "exp_nonbp": round(exp, 4),
            "resid_pp": round(100 * (obs - exp), 2),
            "resid_shrunk_pp": round(100 * (obs - exp) * n / (n + 200), 2)}


def main():
    players, halves = defaultdict(blank), {0: defaultdict(blank), 1: defaultdict(blank)}
    surf, era = defaultdict(blank), defaultdict(blank)
    total = defaultdict(blank); matches = used = 0; max_date = ""
    sources = set()
    for y in YEARS:
        rows = list(csv.DictReader(open(CACHE / f"atp_matches_{y}.csv", encoding="utf-8")))
        sources.add((CACHE / f"atp_matches_{y}.source.txt").read_text().strip())
        for r in rows:
            matches += 1
            max_date = max(max_date, r["tourney_date"])
            score = r["score"] or ""
            if any(t in score for t in ("RET", "W/O", "DEF")):
                continue
            w_sv, l_sv = num(r["w_svpt"]), num(r["l_svpt"])
            if not w_sv or not l_sv:
                continue
            used += 1
            w_won = num(r["w_1stWon"]) + num(r["w_2ndWon"])
            l_won = num(r["l_1stWon"]) + num(r["l_2ndWon"])
            w_bf, w_bs = num(r["w_bpFaced"]), num(r["w_bpSaved"])
            l_bf, l_bs = num(r["l_bpFaced"]), num(r["l_bpSaved"])
            half = 0 if r["tourney_date"] < "20210101" else 1
            for P in (players, halves[half]):
                add_player(P, r["winner_name"], w_sv, w_won, w_bf, w_bs, l_sv, l_won, l_bf, l_bs)
                add_player(P, r["loser_name"], l_sv, l_won, l_bf, l_bs, w_sv, w_won, w_bf, w_bs)
            for P in (total,):
                add_player(P, "_liga", w_sv, w_won, w_bf, w_bs, l_sv, l_won, l_bf, l_bs)
                add_player(P, "_liga", l_sv, l_won, l_bf, l_bs, w_sv, w_won, w_bf, w_bs)
            for agg, key in ((surf, r["surface"] or "Desconocida"),
                             (era, "2015–2020" if half == 0 else "2021–2026")):
                add_player(agg, key, w_sv, w_won, w_bf, w_bs, l_sv, l_won, l_bf, l_bs)
                add_player(agg, key, l_sv, l_won, l_bf, l_bs, w_sv, w_won, w_bf, w_bs)
    liga = total["_liga"]
    def group_rows(agg):
        out = []
        for k, d in agg.items():
            s, c = resid(d, "save"), resid(d, "convert")
            out.append({"group": k, "bp_faced": d["bp_faced"],
                        "save_rate": s["obs"], "save_exp_nonbp": s["exp_nonbp"],
                        "save_resid_pp": s["resid_pp"],
                        "convert_rate": c["obs"], "convert_exp_nonbp": c["exp_nonbp"],
                        "convert_resid_pp": c["resid_pp"]})
        return sorted(out, key=lambda r: -r["bp_faced"])
    def player_rows(kind, minimum=300):
        out = []
        for name, d in players.items():
            r = resid(d, kind)
            if r and r["n"] >= minimum:
                out.append({"player": name, "matches": d["matches"], **r})
        return sorted(out, key=lambda r: -r["resid_shrunk_pp"])
    persist = {}
    for kind in ("save", "convert"):
        xs, ys, names = [], [], []
        for name in players:
            a = resid(halves[0][name], kind) if name in halves[0] else None
            b = resid(halves[1][name], kind) if name in halves[1] else None
            if a and b and a["n"] >= 150 and b["n"] >= 150:
                xs.append(a["resid_pp"]); ys.append(b["resid_pp"]); names.append(name)
        persist[kind] = {"players": len(xs), "corr": corr(xs, ys)}
    out = {
        "meta": {"source": "Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0",
                 "sources_used": sorted(sources), "cutoff": max_date,
                 "matches_total": matches, "matches_used": used,
                 "bp_faced": liga["bp_faced"], "bp_saved": liga["bp_saved"],
                 "save_rate": round(liga["bp_saved"] / liga["bp_faced"], 4),
                 "convert_rate": round(1 - liga["bp_saved"] / liga["bp_faced"], 4),
                 "serve_win_nonbp": resid(liga, "save")["exp_nonbp"],
                 "return_win_nonbp": resid(liga, "convert")["exp_nonbp"],
                 "save_resid_pp": resid(liga, "save")["resid_pp"],
                 "convert_resid_pp": resid(liga, "convert")["resid_pp"],
                 "fields_note": "bpSaved/bpFaced agregados por partido; sin punto a punto ni estado del juego (15-40/30-40) en el espejo.",
                 "persistence": persist},
        "by_surface": group_rows(surf), "by_era": group_rows(era),
        "savers_min300": player_rows("save"), "converters_min300": player_rows("convert"),
    }
    dest = REPO / "docs" / "data" / "atp_break_points.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["meta"], ensure_ascii=False))
    print("surface", out["by_surface"]); print("era", out["by_era"])
    print("savers top/bottom", out["savers_min300"][:3], out["savers_min300"][-3:])
    print("conv top/bottom", out["converters_min300"][:3], out["converters_min300"][-3:])


if __name__ == "__main__":
    main()
