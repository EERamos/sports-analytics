#!/usr/bin/env python3
"""
Tiebreak del set final: la moneda más cara del tenis — ATP.

Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo con
corte 2026-05-25. Solo agregados.

Verificación de campos: el score trae cada set y, en el tiebreak, los
puntos del perdedor entre paréntesis (7-6(5)). SÍ se puede aislar el
set decisivo que termina en tiebreak (último set 7-6/6-7). El super
tiebreak entre corchetes [10-8] existe pero SOLO en Laver Cup y Davis
Cup (68 partidos 2015-2026, algunos [1-0]/[0-1] de walkover): no es
formato del tour y se excluye del análisis principal, contándolo.
Tampoco hay secuencia de puntos: sin mini-breaks ni orden de saque.

Método (propio, declarado)
--------------------------
- Elo general secuencial piezas 6/57/61/65/69/73/77 (1500, K=32;
  fuera W/O y DEF). 2015 burn-in; evaluación 2016+, retiros fuera.
- Set decisivo = sets jugados == best_of. Final: tiebreak (7-6),
  ventaja (>7 juegos, formato antiguo de Slam/Davis) o normal.
- Favorito = mayor Elo previo. Por tipo de final: % que gana el
  favorito contra su probabilidad Elo previa (residuo/100). OJO
  selección: llegar al decisivo ya dice que el no favorito ganó sets,
  así que el residuo es negativo por construcción; la comparación
  válida es ENTRE tipos de final y por nivel (Masters M vs Slam G
  vs resto A), superficie, era y brecha Elo.
- Margen del tiebreak final desde el paréntesis; jugadores con 15+
  tiebreaks decisivos (ganados vs esperado Elo, encogido n/(n+20)).
Límites: residuo condicionado a llegar al decisivo (selección
declarada); Elo general; sin fecha exacta; agregados CC BY-NC-SA,
corte 2026-05-25; asociación, no causalidad.
Uso: python3 tennis/src/atp_final_set_tiebreak.py
Salida: docs/data/atp_final_tiebreak.json · Caché: tennis/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, re, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "tennis" / "cache"
K, START = 32.0, 1500.0
SET_RE = re.compile(r"^(\d+)-(\d+)(?:\((\d+)\))?$")


def parse(score):
    sets = []
    for tok in (score or "").split():
        m = SET_RE.match(tok)
        if not m:
            return None
        sets.append((int(m.group(1)), int(m.group(2)),
                     int(m.group(3)) if m.group(3) is not None else None))
    return sets or None


def main():
    matches = []
    bracket = Counter(); bracket_levels = Counter()
    for year in range(2015, 2027):
        with open(CACHE / f"atp_matches_{year}.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if "[" in (r["score"] or ""):
                    bracket[year] += 1
                    bracket_levels[r["tourney_level"]] += 1
                if "W/O" in (r["score"] or "") or "DEF" in (r["score"] or ""):
                    continue
                matches.append(r)
    matches.sort(key=lambda r: (r["tourney_date"], r["tourney_id"],
                                int(r["match_num"] or 0)))
    elo = defaultdict(lambda: START)
    names = {}
    rows = []       # solo sets decisivos evaluados
    all_eval = 0
    retired = 0
    for m in matches:
        w, l = m["winner_id"], m["loser_id"]
        names[w] = m["winner_name"]; names[l] = m["loser_name"]
        ew = 1 / (1 + 10 ** (-(elo[w] - elo[l]) / 400))
        if int(m["tourney_date"][:4]) >= 2016:
            if "RET" in (m["score"] or ""):
                retired += 1
            elif m["best_of"] in ("3", "5"):
                sets = parse(m["score"])
                if sets:
                    all_eval += 1
                    if len(sets) == int(m["best_of"]):
                        a, b, paren = sets[-1]
                        if sorted((a, b)) == [6, 7]:
                            kind = "Tiebreak final"
                        elif max(a, b) > 7:
                            kind = "Ventaja (>7 juegos)"
                        else:
                            kind = "Normal"
                        fav_is_w = elo[w] >= elo[l]
                        rows.append({
                            "kind": kind, "fmt": m["best_of"],
                            "level": m["tourney_level"] or "?",
                            "surface": m["surface"] or "?",
                            "year": int(m["tourney_date"][:4]),
                            "fav_won": 1 if fav_is_w else 0,
                            "p_fav": ew if fav_is_w else 1 - ew,
                            "gap": abs(elo[w] - elo[l]),
                            "paren": paren,
                            "winner": w, "loser": l,
                            "p_winner": ew})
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

    total_dec = len(rows)
    by_kind = []
    for kind in ("Tiebreak final", "Normal", "Ventaja (>7 juegos)"):
        sel = [r for r in rows if r["kind"] == kind]
        r = {"group": kind, **summarise(sel)}
        r["share_deciding"] = round(len(sel) / total_dec, 4)
        by_kind.append(r)
    by_level = []
    for level, label in (("G", "Grand Slam"), ("M", "Masters 1000"),
                         ("A", "Resto tour (A)"), ("D", "Davis Cup")):
        for kind in ("Tiebreak final", "Normal"):
            sel = [r for r in rows if r["level"] == level
                   and r["kind"] == kind]
            if len(sel) >= 30:
                by_level.append({"group": f"{label} · {kind.lower()}",
                                 **summarise(sel)})
    by_format = []
    for fmt in ("3", "5"):
        for kind in ("Tiebreak final", "Normal", "Ventaja (>7 juegos)"):
            sel = [r for r in rows if r["fmt"] == fmt and r["kind"] == kind]
            if len(sel) >= 20:
                by_format.append({"group": f"Bo{fmt} · {kind.lower()}",
                                  **summarise(sel)})
    by_surface = []
    for surf in ("Hard", "Clay", "Grass"):
        for kind in ("Tiebreak final", "Normal"):
            sel = [r for r in rows if r["surface"] == surf
                   and r["kind"] == kind]
            if len(sel) >= 50:
                by_surface.append({"group": f"{surf} · {kind.lower()}",
                                   **summarise(sel)})
    by_era = []
    for lo, hi, label in ((2016, 2019, "2016–2019"), (2020, 2022, "2020–2022"),
                          (2023, 2026, "2023–2026")):
        sel_all = [r for r in rows if lo <= r["year"] <= hi]
        sel = [r for r in sel_all if r["kind"] == "Tiebreak final"]
        r = {"group": label, **summarise(sel)}
        r["deciding_n"] = len(sel_all)
        r["tb_share_deciding"] = round(len(sel) / len(sel_all), 4) \
            if sel_all else None
        by_era.append(r)
    # Slam: era reciente (2023+) vs antes, solo tiebreak final Bo5
    slam_era = []
    for lo, hi, label in ((2016, 2022, "Slam TB final 2016–2022"),
                          (2023, 2026, "Slam TB final 2023–2026")):
        sel = [r for r in rows if r["level"] == "G"
               and r["kind"] == "Tiebreak final" and lo <= r["year"] <= hi]
        r = {"group": label, **summarise(sel)}
        parens = [x["paren"] for x in sel if x["paren"] is not None]
        r["loser_pts_mean"] = round(statistics.mean(parens), 2) if parens else None
        r["extended_share"] = round(
            sum(p >= 8 for p in parens) / len(parens), 4) if parens else None
        slam_era.append(r)
    # margen del tiebreak final (puntos del perdedor)
    tb = [r for r in rows if r["kind"] == "Tiebreak final"
          and r["paren"] is not None]
    margin = []
    for lo, hi, label in ((0, 2, "Perdedor 0–2 pts"), (3, 4, "Perdedor 3–4"),
                          (5, 5, "Perdedor 5"), (6, 6, "Perdedor 6"),
                          (7, 99, "Perdedor 7+ (extendido)")):
        sel = [r for r in tb if lo <= r["paren"] <= hi]
        if sel:
            margin.append({"group": label, **summarise(sel)})
    # jugadores en tiebreak decisivo
    pl = defaultdict(list)
    for r in tb:
        pl[r["winner"]].append((1, r["p_winner"]))
        pl[r["loser"]].append((0, 1 - r["p_winner"]))
    players = []
    for pid, sel in pl.items():
        if len(sel) < 15:
            continue
        won = sum(x[0] for x in sel)
        exp = sum(x[1] for x in sel)
        resid = 100 * (won - exp) / len(sel)
        players.append({"player": names.get(pid, pid), "n": len(sel),
                        "won": won, "win_pct": round(won / len(sel), 4),
                        "expected_pct": round(exp / len(sel), 4),
                        "resid_per100": round(resid, 2),
                        "resid_shrunk": round(resid * len(sel)
                                              / (len(sel) + 20), 2)})
    players.sort(key=lambda r: -r["resid_shrunk"])
    out = {"meta": {"source": "Jeff Sackmann / Tennis Abstract ATP, CC BY-NC-SA 4.0",
                    "cutoff": "2026-05-25", "eval_from": 2016,
                    "matches_eval": all_eval, "deciding_sets": total_dec,
                    "retired_excluded": retired,
                    "super_tiebreak_bracket_matches": sum(bracket.values()),
                    "super_tiebreak_levels": dict(bracket_levels),
                    "limit_label": "Super tiebreak [10-x] solo en Laver/Davis (68 partidos, excluidos y contados); residuo condicionado a llegar al set decisivo (selección declarada: comparar entre tipos de final, no contra cero); sin secuencia de puntos; Elo general; agregados, corte 2026-05-25.",
                    "method": "Elo secuencial K=32 (2015 burn-in); set decisivo por best_of; final tiebreak 7-6 vs normal vs ventaja; favorito vs esperado Elo por nivel/formato/superficie/era."},
           "by_kind": by_kind, "by_level": by_level, "by_format": by_format,
           "by_surface": by_surface, "by_era": by_era, "slam_era": slam_era,
           "margin": margin, "players": players}
    dest = REPO / "docs/data/atp_final_tiebreak.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1),
                    encoding="utf-8")
    print("eval", all_eval, "deciding", total_dec, "retired", retired,
          "bracket", sum(bracket.values()), dict(bracket_levels))
    print("by_kind", by_kind)
    print("by_level", by_level)
    print("by_format", by_format)
    print("by_surface", by_surface)
    print("by_era", by_era)
    print("slam_era", slam_era)
    print("margin", margin)
    print("players top", players[:6], "bottom", players[-6:])
    print("->", dest)


if __name__ == "__main__":
    main()
