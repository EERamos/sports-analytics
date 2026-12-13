#!/usr/bin/env python3
"""
Retiros y walkovers ATP 2015-2026 (Sackmann).

Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0 (caché en
tennis/cache/, con .source.txt por año). Corte = último tourney_date.

Método (propio, declarado)
--------------------------
- Código en el marcador: RET = retiro durante el partido (el perdedor
  registrado es quien se retira; el ganador avanza), W/O = walkover
  (no se juega; el perdedor registrado es quien no se presenta),
  DEF = default (descalificación; se cuenta aparte, n mínimo).
- Denominadores honestos: tasa RET sobre partidos empezados
  (total - W/O); tasa W/O sobre partidos programados (total).
  Exposición por jugador: cada partido empezado aporta 2
  jugador-partidos; el retiro se atribuye al perdedor.
- Marcador al retirarse: sets completos parseados del score
  (formato ganador primero); se clasifica si el que se retira iba
  ganando/empatando/perdiendo en sets y en juegos. El último set
  parcial cuenta en juegos, no en sets.
- Edad/ranking: bandas de edad del jugador expuesto (tasa por 100
  jugador-partidos) y diferencia perdedor-ganador en RET/W/O.
- Beneficiario: siguiente partido del ganador dentro del mismo torneo
  (por match_num) y su resultado; retorno del que se retira: días
  hasta su siguiente tourney_date (aproximación declarada: la fecha
  es la del lunes del torneo, no la del partido).
- Jugadores con más retiros: conteo y tasa con encogimiento hacia la
  media (prior 100 jugador-partidos) para no coronar muestras cortas.

Límites: Sackmann no trae causa médica ni parte de lesión; RET mezcla
lesión, enfermedad y abandono. Sin fecha exacta de partido. 2026 es
parcial (corte en meta). No se afirma nada sobre salud de nadie: solo
conteos del registro público.

Uso: python3 tennis/src/atp_retirements_walkovers.py
Salida: docs/data/atp_retirements.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, re, statistics
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "tennis" / "cache"
SET_RE = re.compile(r"(\d+)-(\d+)(?:\(\d+\))?")


def parse_date(s):
    return date(int(s[:4]), int(s[4:6]), int(s[6:8]))


def code_of(score):
    s = (score or "").upper()
    if "RET" in s:
        return "RET"
    if "W/O" in s:
        return "WO"
    if "DEF" in s:
        return "DEF"
    return None


def score_state(score):
    """Sets/juegos desde la perspectiva del ganador registrado."""
    sets = [(int(a), int(b)) for a, b in SET_RE.findall(score or "")]
    if not sets:
        return None
    # Set completo: 6+ juegos y diferencia >=2, o 7-6 / 6-7, o super tiebreak 10+
    complete = [(a, b) for a, b in sets
                if (max(a, b) >= 6 and abs(a - b) >= 2) or (a, b) in ((7, 6), (6, 7))
                or max(a, b) >= 10]
    w_sets = sum(1 for a, b in complete if a > b)
    l_sets = sum(1 for a, b in complete if b > a)
    w_games = sum(a for a, b in sets); l_games = sum(b for a, b in sets)
    return {"sets_recorded": len(sets), "winner_sets": w_sets, "loser_sets": l_sets,
            "winner_games": w_games, "loser_games": l_games}


def rate_table(rows, keyfn, started_only=True):
    agg = defaultdict(Counter)
    for r in rows:
        k = keyfn(r)
        if k is None:
            continue
        agg[k]["scheduled"] += 1
        if r["_code"] != "WO":
            agg[k]["started"] += 1
        if r["_code"] == "RET":
            agg[k]["ret"] += 1
        if r["_code"] == "WO":
            agg[k]["wo"] += 1
    out = []
    for k, c in agg.items():
        out.append({"group": k, "scheduled": c["scheduled"], "started": c["started"],
                    "ret": c["ret"], "wo": c["wo"],
                    "ret_rate_started": round(c["ret"] / c["started"], 4) if c["started"] else None,
                    "wo_rate_scheduled": round(c["wo"] / c["scheduled"], 4) if c["scheduled"] else None})
    return out


def main():
    rows = []
    sources = []
    for p in sorted(CACHE.glob("atp_matches_*.csv")):
        src = p.with_suffix(".source.txt")
        sources.append(src.read_text(encoding="utf-8").strip() if src.exists() else p.name)
        with p.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                r["_code"] = code_of(r["score"])
                rows.append(r)
    rows.sort(key=lambda r: (r["tourney_date"], r["tourney_id"], int(r["match_num"] or 0)))
    total = len(rows)
    codes = Counter(r["_code"] for r in rows)
    started = total - codes["WO"]
    cutoff = max(r["tourney_date"] for r in rows)

    # Estado del marcador al retirarse
    state_sets = Counter(); state_games = Counter(); sets_recorded = Counter()
    for r in rows:
        if r["_code"] != "RET":
            continue
        st = score_state(r["score"])
        if not st:
            state_sets["sin_marcador"] += 1; continue
        sets_recorded[st["sets_recorded"]] += 1
        d = st["loser_sets"] - st["winner_sets"]
        state_sets["retirado_ganando_sets" if d > 0 else ("retirado_perdiendo_sets" if d < 0 else "empatado_sets")] += 1
        g = st["loser_games"] - st["winner_games"]
        state_games["retirado_ganando_juegos" if g > 0 else ("retirado_perdiendo_juegos" if g < 0 else "empatado_juegos")] += 1

    # Edad: exposición jugador-partido (empezados) y retiros del perdedor
    age_bands = [(None, 21, "<21"), (21, 25, "21-24"), (25, 29, "25-28"),
                 (29, 33, "29-32"), (33, None, "33+")]
    def band(age):
        for lo, hi, lab in age_bands:
            if (lo is None or age >= lo) and (hi is None or age < hi):
                return lab
        return None
    age_agg = defaultdict(Counter)
    for r in rows:
        if r["_code"] == "WO":
            continue
        for side in ("winner", "loser"):
            try:
                age = float(r[f"{side}_age"])
            except (TypeError, ValueError):
                continue
            b = band(age)
            age_agg[b]["exposure"] += 1
            if side == "loser" and r["_code"] == "RET":
                age_agg[b]["ret"] += 1
    age_table = [{"band": lab, "exposure": age_agg[lab]["exposure"], "ret": age_agg[lab]["ret"],
                  "ret_per_100_player_matches": round(100 * age_agg[lab]["ret"] / age_agg[lab]["exposure"], 3)}
                 for _, _, lab in age_bands]

    def mean_diff(code, field):
        vals = []
        for r in rows:
            if r["_code"] != code:
                continue
            try:
                vals.append(float(r[f"loser_{field}"]) - float(r[f"winner_{field}"]))
            except (TypeError, ValueError):
                pass
        return {"n": len(vals), "mean_loser_minus_winner": round(statistics.mean(vals), 2) if vals else None,
                "median": round(statistics.median(vals), 2) if vals else None}

    # Jugadores: exposición, retiros, walkovers concedidos
    players = defaultdict(Counter); names = {}
    for r in rows:
        for side in ("winner", "loser"):
            pid, name = r[f"{side}_id"], r[f"{side}_name"]
            names[pid] = name
            players[pid]["scheduled"] += 1
            if r["_code"] != "WO":
                players[pid]["started"] += 1
            if side == "loser" and r["_code"] == "RET":
                players[pid]["ret"] += 1
            if side == "loser" and r["_code"] == "WO":
                players[pid]["wo_conceded"] += 1
            if side == "winner" and r["_code"] == "RET":
                players[pid]["ret_beneficiary"] += 1
    base_rate = codes["RET"] / started  # por partido; por jugador-partido = /2 aprox vía exposición
    base_player = codes["RET"] / sum(c["started"] for c in players.values())
    prior = 100.0
    player_rows = []
    for pid, c in players.items():
        if c["started"] < 100:
            continue
        player_rows.append({
            "player": names[pid], "started": c["started"], "retirements": c["ret"],
            "walkovers_conceded": c["wo_conceded"], "ret_beneficiary": c["ret_beneficiary"],
            "ret_per_100": round(100 * c["ret"] / c["started"], 2),
            "ret_per_100_shrunk": round(100 * (c["ret"] + prior * base_player) / (c["started"] + prior), 2),
        })
    player_rows.sort(key=lambda r: -r["ret_per_100_shrunk"])

    # Beneficiario: siguiente partido en el mismo torneo
    by_tourney = defaultdict(list)
    for r in rows:
        by_tourney[r["tourney_id"]].append(r)
    benef = Counter()
    for tid, ms in by_tourney.items():
        ms.sort(key=lambda r: int(r["match_num"] or 0))
        for i, r in enumerate(ms):
            if r["_code"] != "RET":
                continue
            nxt = [x for x in ms[i + 1:] if r["winner_id"] in (x["winner_id"], x["loser_id"])]
            if not nxt:
                benef["sin_siguiente_en_torneo"] += 1
            elif nxt[0]["winner_id"] == r["winner_id"]:
                benef["gana_siguiente"] += 1
            else:
                benef["pierde_siguiente"] += 1
    # Retorno del retirado: días al siguiente tourney_date (aprox.)
    appearances = defaultdict(list)
    for r in rows:
        appearances[r["winner_id"]].append(r["tourney_date"])
        appearances[r["loser_id"]].append(r["tourney_date"])
    return_days = []
    for r in rows:
        if r["_code"] != "RET":
            continue
        later = [d for d in appearances[r["loser_id"]] if d > r["tourney_date"]]
        if later:
            return_days.append((parse_date(min(later)) - parse_date(r["tourney_date"])).days)
    return_days.sort()

    by_year = rate_table(rows, lambda r: r["tourney_date"][:4])
    by_year.sort(key=lambda r: r["group"])
    out = {
        "meta": {
            "piece": 33, "sport": "tennis",
            "source": "Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0",
            "sources_used": sorted(set(sources)),
            "matches_scheduled": total, "matches_started": started,
            "retirements": codes["RET"], "walkovers": codes["WO"], "defaults": codes["DEF"],
            "ret_rate_started": round(codes["RET"] / started, 4),
            "wo_rate_scheduled": round(codes["WO"] / total, 4),
            "cutoff_tourney_date": cutoff,
            "method": "RET/W/O/DEF del score; RET sobre empezados, W/O sobre programados; retirado = perdedor registrado; shrinkage prior 100 jugador-partidos.",
            "limits": "Sin causa médica en la fuente; tourney_date es lunes del torneo (retorno aproximado); 2026 parcial.",
        },
        "by_year": by_year,
        "by_surface": sorted(rate_table(rows, lambda r: r["surface"] or "sin_dato"),
                             key=lambda r: -r["scheduled"]),
        "by_level": sorted(rate_table(rows, lambda r: r["tourney_level"]),
                           key=lambda r: -r["scheduled"]),
        "by_round": sorted(rate_table(rows, lambda r: r["round"]),
                           key=lambda r: -r["scheduled"]),
        "by_best_of": rate_table(rows, lambda r: r["best_of"]),
        "score_state_at_retirement": {"sets": dict(state_sets), "games": dict(state_games),
                                      "sets_recorded": {str(k): v for k, v in sorted(sets_recorded.items())}},
        "age_exposure": age_table,
        "loser_minus_winner": {
            "RET_age": mean_diff("RET", "age"), "WO_age": mean_diff("WO", "age"),
            "RET_rank": mean_diff("RET", "rank"), "WO_rank": mean_diff("WO", "rank"),
        },
        "beneficiary_next_match_same_tournament": dict(benef),
        "return_days_approx": {
            "n": len(return_days),
            "median": statistics.median(return_days) if return_days else None,
            "p25": return_days[len(return_days) // 4] if return_days else None,
            "p75": return_days[3 * len(return_days) // 4] if return_days else None,
            "share_within_14d": round(sum(1 for d in return_days if d <= 14) / len(return_days), 4) if return_days else None,
            "share_over_60d": round(sum(1 for d in return_days if d > 60) / len(return_days), 4) if return_days else None,
        },
        "players_min100_started": player_rows[:40],
    }
    dest = REPO / "docs" / "data" / "atp_retirements.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{dest}: {total} programados, {started} empezados, RET {codes['RET']} "
          f"({100*codes['RET']/started:.2f}%), W/O {codes['WO']} ({100*codes['WO']/total:.2f}%), corte {cutoff}")
    print(" estado sets:", dict(state_sets), "beneficiario:", dict(benef))
    print(" edad:", [(a["band"], a["ret_per_100_player_matches"]) for a in age_table])
    for p in player_rows[:5]:
        print(" ", p)


if __name__ == "__main__":
    main()
