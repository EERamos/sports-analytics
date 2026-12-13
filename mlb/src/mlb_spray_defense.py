#!/usr/bin/env python3
"""
Spray y posicionamiento defensivo MLB 2026 (caché BIP, condicional a
contacto): ángulo de salida horizontal, pull rate y alineación.

Datos: Baseball Savant / Statcast, caché de bolas en juego 2026.

Verificación de campos (declarada): la caché trae hc_x/hc_y (punto de
contacto en el gráfico Statcast), stand, bb_type, xwOBA de contacto y
—sorpresa útil— if_fielding_alignment (Standard / Infield shade /
Strategic) y of_fielding_alignment. NO trae temporadas anteriores a
2026: no hay comparación pre/post prohibición del shift (2023) en la
caché, y no se afirma ninguna. NO trae ponches/bases/tomados: todo es
CONDICIONAL A CONTACTO, rotulado. La alineación es la categoría que
registra Statcast, no coordenadas de fildeadores.

Método (propio, declarado)
--------------------------
- Ángulo spray = atan2(hc_x-125.42, 198.27-hc_y) en grados (0 = centro
  del campo; negativo = jardín izquierdo). Ángulo hacia pull: diestro
  = -ángulo, zurdo = +ángulo. Pull >15°, centro -15..15, opuesto <-15.
- Por mano: pull rate, xwOBA y AVG en juego por sector; por bb_type.
- Alineación infield x mano (todo BIP y solo roletazos): cuota de uso,
  pull rate, xwOBA, AVG. La selección manda: a los que jalan se les
  carga el lado pull, así que la comparación cruda está confundida;
  se añade el corte pareado por bateador (mismo bateador, roletazo
  pull, Standard vs Strategic/shade, mín. 20 por celda agregada).
- Equipos defensivos: uso de shade/strategic y xwOBA permitido en
  roletazo pull (equipo = el que fildea según inning_topbot).

Límites: condicional a contacto; una temporada (2026); alineación
categórica sin coordenadas; xwOBA de contacto no es wOBA; el ángulo
desde hc_x/hc_y es aproximación estándar declarada.

Uso: python3 mlb/src/mlb_spray_defense.py
Salida: docs/data/mlb_spray_defense.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "mlb" / "cache"
HITS = {"single", "double", "triple", "home_run"}


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def summ(rs):
    n = len(rs)
    if not n:
        return {"bip": 0}
    return {"bip": n, "xwoba": round(statistics.mean(r["xwoba"] for r in rs), 3),
            "avg_bip": round(statistics.mean(r["hit"] for r in rs), 3),
            "ev": round(statistics.mean(r["ev"] for r in rs), 1),
            "pull_rate": round(statistics.mean(r["sector"] == "Pull" for r in rs), 3),
            "gb_rate": round(statistics.mean(r["bb"] == "ground_ball" for r in rs), 3),
            "hr_per100": round(100 * statistics.mean(r["hr"] for r in rs), 2)}


def main():
    rows, dates = [], []
    for p in sorted(glob.glob(str(CACHE / "statcast_2026-*.csv.gz"))):
        with gzip.open(p, "rt", encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                if r["game_type"] != "R" or r["events"] == "sac_bunt":
                    continue
                ev, xw = fnum(r["launch_speed"]), fnum(r["estimated_woba_using_speedangle"])
                hx, hy = fnum(r["hc_x"]), fnum(r["hc_y"])
                if None in (ev, xw, hx, hy) or r["stand"] not in "LR":
                    continue
                angle = math.degrees(math.atan2(hx - 125.42, 198.27 - hy))
                pull_angle = -angle if r["stand"] == "R" else angle
                sector = "Pull" if pull_angle > 15 else \
                         "Opuesto" if pull_angle < -15 else "Centro"
                rows.append({"stand": r["stand"], "ev": ev, "xwoba": xw,
                             "angle": angle, "pull_angle": pull_angle,
                             "sector": sector, "bb": r["bb_type"],
                             "hit": r["events"] in HITS, "hr": r["events"] == "home_run",
                             "if_align": r["if_fielding_alignment"] or "Sin dato",
                             "of_align": r["of_fielding_alignment"] or "Sin dato",
                             "batter": r["batter"], "name": r["player_name"],
                             "def_team": r["away_team"] if r["inning_topbot"] == "Top"
                                         else r["home_team"]})
                dates.append(r["game_date"])
    def by(rs, key, order):
        return [{"group": k, **summ([r for r in rs if r[key] == k])}
                for k in order if any(r[key] == k for r in rs)]
    by_stand_sector = []
    for stand, label in (("R", "Diestro"), ("L", "Zurdo")):
        for sector in ("Pull", "Centro", "Opuesto"):
            rs = [r for r in rows if r["stand"] == stand and r["sector"] == sector]
            by_stand_sector.append({"group": f"{label} · {sector}", "stand": stand,
                                    "sector": sector, **summ(rs)})
    gb = [r for r in rows if r["bb"] == "ground_ball"]
    align_order = ["Standard", "Infield shade", "Strategic"]
    align_all = by(rows, "if_align", align_order)
    total_align = sum(r["bip"] for r in align_all)
    for r in align_all:
        r["usage_share"] = round(r["bip"] / total_align, 3)
    align_gb_by_stand = []
    for stand, label in (("R", "Diestro"), ("L", "Zurdo")):
        for al in align_order:
            rs = [r for r in gb if r["stand"] == stand and r["if_align"] == al]
            align_gb_by_stand.append({"group": f"{label} · {al}", "stand": stand,
                                      "alignment": al, **summ(rs)})
    # roletazo pull por alineación (donde el posicionamiento muerde)
    gb_pull = [r for r in gb if r["sector"] == "Pull"]
    align_gb_pull = []
    for stand, label in (("R", "Diestro"), ("L", "Zurdo")):
        for al in align_order:
            rs = [r for r in gb_pull if r["stand"] == stand and r["if_align"] == al]
            align_gb_pull.append({"group": f"{label} · {al}", "stand": stand,
                                  "alignment": al, **summ(rs)})
    # pareado por bateador: roletazo pull, Standard vs no-Standard
    by_batter = defaultdict(list)
    for r in gb_pull:
        by_batter[(r["batter"], r["name"], r["stand"])].append(r)
    paired = []
    for (bid, name, stand), rs in by_batter.items():
        std = [r for r in rs if r["if_align"] == "Standard"]
        non = [r for r in rs if r["if_align"] in ("Infield shade", "Strategic")]
        if len(std) >= 20 and len(non) >= 20:
            paired.append({"player": name, "stand": stand,
                           "n_standard": len(std), "n_nonstandard": len(non),
                           "xwoba_standard": round(statistics.mean(r["xwoba"] for r in std), 3),
                           "xwoba_nonstandard": round(statistics.mean(r["xwoba"] for r in non), 3),
                           "avg_standard": round(statistics.mean(r["hit"] for r in std), 3),
                           "avg_nonstandard": round(statistics.mean(r["hit"] for r in non), 3)})
    paired.sort(key=lambda r: -(r["n_standard"] + r["n_nonstandard"]))
    if paired:
        w = lambda k, nk: sum(r[k] * r[nk] for r in paired) / sum(r[nk] for r in paired)
        paired_summary = {"batters": len(paired),
                          "xwoba_standard": round(w("xwoba_standard", "n_standard"), 3),
                          "xwoba_nonstandard": round(w("xwoba_nonstandard", "n_nonstandard"), 3),
                          "avg_standard": round(w("avg_standard", "n_standard"), 3),
                          "avg_nonstandard": round(w("avg_nonstandard", "n_nonstandard"), 3)}
    else:
        paired_summary = {"batters": 0}
    # equipos defensivos
    teams = []
    for team in sorted({r["def_team"] for r in rows}):
        rs = [r for r in rows if r["def_team"] == team]
        gp = [r for r in gb_pull if r["def_team"] == team]
        teams.append({"team": team, "bip": len(rs),
                      "nonstandard_share": round(statistics.mean(
                          r["if_align"] in ("Infield shade", "Strategic") for r in rs), 3),
                      "xwoba_allowed": round(statistics.mean(r["xwoba"] for r in rs), 3),
                      "gb_pull_bip": len(gp),
                      "gb_pull_xwoba_allowed": round(statistics.mean(r["xwoba"] for r in gp), 3) if gp else None,
                      "gb_pull_avg_allowed": round(statistics.mean(r["hit"] for r in gp), 3) if gp else None})
    teams.sort(key=lambda r: -r["nonstandard_share"])
    # pull rate líderes (mín 250 BIP)
    by_b = defaultdict(list)
    for r in rows:
        by_b[(r["batter"], r["name"], r["stand"])].append(r)
    pull_leaders = []
    for (bid, name, stand), rs in by_b.items():
        if len(rs) >= 250:
            pull_leaders.append({"player": name, "stand": stand, **summ(rs),
                                 "mean_pull_angle": round(statistics.mean(
                                     r["pull_angle"] for r in rs), 1)})
    pull_leaders.sort(key=lambda r: -r["pull_rate"])
    out = {"meta": {"source": "Baseball Savant / Statcast (MLB), caché BIP 2026",
                    "date_range": [min(dates), max(dates)], "bip": len(rows),
                    "contact_conditional": True,
                    "seasons_in_cache": [2026],
                    "shift_ban_comparison": "No posible: la caché solo trae 2026 (post-prohibición); no se afirma comparación pre/post.",
                    "definition": "spray atan2(hc_x-125.42, 198.27-hc_y); pull>15° hacia el lado de pull; alineación categórica Statcast",
                    "overall": summ(rows),
                    "paired_summary": paired_summary},
           "by_stand_sector": by_stand_sector,
           "by_bb_type": by(rows, "bb", ["ground_ball", "line_drive", "fly_ball", "popup"]),
           "alignment_usage": align_all,
           "alignment_gb_by_stand": align_gb_by_stand,
           "alignment_gb_pull_by_stand": align_gb_pull,
           "paired_batters": paired[:25],
           "defensive_teams": teams,
           "pull_leaders_min250": pull_leaders[:30],
           "pull_lowest_min250": pull_leaders[-15:][::-1]}
    dest = REPO / "docs/data/mlb_spray_defense.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("bip", len(rows), out["meta"]["overall"])
    print("stand_sector", by_stand_sector)
    print("align", align_all)
    print("gb_pull align", align_gb_pull)
    print("paired", paired_summary, paired[:3])
    print("teams top usage", teams[:3], "bottom", teams[-3:])
    print("pull leaders", pull_leaders[:3])
    print("->", dest.relative_to(REPO))


if __name__ == "__main__":
    main()
