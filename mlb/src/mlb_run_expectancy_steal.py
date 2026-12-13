#!/usr/bin/env python3
"""
Run expectancy y break-even del robo — MLB 2026, caché Statcast (BIP).

BLOQUEO ROTULADO (verificado en la caché de la pieza 5): las 124,611
filas son TODAS bolas en juego (description=hit_into_play); hay 0
eventos de robo de base, 0 ponches, 0 bases por bolas y 0 lanzamientos
tomados. No se puede medir el robo observado ni la RE24 clásica desde
esta caché, y no se inventa: lo que sí se puede es estimar la matriz
de carreras esperadas CONDICIONAL a que el turno termina en bola en
juego, y derivar de ella el break-even teórico del robo.

Datos: Baseball Savant/Statcast, caché mlb/cache/ (gitignored).

Método (propio, declarado)
--------------------------
- Estado = bases ocupadas (on_1b/2b/3b) x outs (outs_when_up) al inicio
  del turno que termina en bola en juego (sac bunts fuera).
- Carreras restantes del medio inning = carreras totales del medio
  inning menos las ya anotadas antes del turno. El total del medio
  inning se reconstruye del marcador (bat_score/post_bat_score) de
  todas las bolas en juego de ese medio inning; carreras anotadas sin
  bola en juego (base por bolas con bases llenas, wild pitch, robo de
  home) quedan dentro del total pero su instante no se observa:
  aproximación declarada.
- RE condicional = media de carreras restantes por estado. Sesgo de
  selección declarado: condicionar a bola en juego excluye ponches
  (bajan la RE real) y bases por bolas (la suben); la matriz NO es la
  RE24 publicada y no debe citarse como tal.
- Break-even del robo de 2ª (corredor en 1ª, demás bases vacías) y de
  3ª (corredor en 2ª): p* tal que p*RE(avanza) + (1-p)*RE(out extra,
  bases vacías) = RE(estado actual). Con 2 outs, el fallo cierra el
  inning: RE=0. También valor en carreras de avanzar una base.
- Validación interna: RE debe bajar con outs y subir con corredores;
  delta_run_exp de Statcast (presente en la caché) se promedia por
  estado como contraste de signo/magnitud, sin usarlo como RE.

Uso: python3 mlb/src/mlb_run_expectancy_steal.py
Salida: docs/data/mlb_run_expectancy.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "mlb" / "cache"
BASES = ["---", "1--", "-2-", "--3", "12-", "1-3", "-23", "123"]


def bases_key(r):
    return "".join("1" if r["on_1b"] else "-") + "".join("2" if r["on_2b"] else "-") \
        + "".join("3" if r["on_3b"] else "-")


def main():
    rows = []
    steal_events = taken = 0
    for path in sorted(glob.glob(str(CACHE / "statcast_*.csv.gz"))):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if "steal" in (r["des"] or "").lower() or "stolen" in (r["events"] or ""):
                    steal_events += 1
                if r["description"] != "hit_into_play":
                    taken += 1
                if r["events"] == "sac_bunt":
                    continue
                rows.append(r)
    # total de carreras por medio inning desde el marcador
    half_total = {}
    half_start_score = {}
    for r in rows:
        key = (r["game_pk"], r["inning"], r["inning_topbot"])
        bat = int(float(r["bat_score"])); post = int(float(r["post_bat_score"]))
        if key not in half_start_score or bat < half_start_score[key]:
            half_start_score[key] = bat
        half_total[key] = max(half_total.get(key, 0), post)
    state = defaultdict(Counter)
    dates = []
    for r in rows:
        key = (r["game_pk"], r["inning"], r["inning_topbot"])
        runs_remaining = half_total[key] - int(float(r["bat_score"]))
        outs = int(float(r["outs_when_up"]))
        c = state[(bases_key(r), outs)]
        c["n"] += 1; c["runs"] += runs_remaining
        c["scored_any"] += runs_remaining > 0
        dre = r.get("delta_run_exp")
        if dre not in ("", None):
            c["dre"] += float(dre); c["dre_n"] += 1
        dates.append(r["game_date"])
    matrix = []
    re = {}
    for b in BASES:
        row = {"bases": b}
        for outs in range(3):
            c = state[(b, outs)]
            val = c["runs"] / c["n"] if c["n"] else None
            re[(b, outs)] = val
            row[f"re_{outs}out"] = round(val, 3) if val is not None else None
            row[f"n_{outs}out"] = int(c["n"])
            row[f"score_pct_{outs}out"] = round(c["scored_any"] / c["n"], 4) if c["n"] else None
            row[f"delta_run_exp_{outs}out"] = round(c["dre"] / c["dre_n"], 3) if c["dre_n"] else None
        matrix.append(row)
    def breakeven(cur, adv, outs):
        fail = 0.0 if outs == 2 else re[("---", outs + 1)]
        gain = re[(adv, outs)] - re[(cur, outs)]
        loss = re[(cur, outs)] - fail
        return {"from": cur, "to": adv, "outs": outs,
                "re_current": round(re[(cur, outs)], 3),
                "re_advance": round(re[(adv, outs)], 3),
                "re_caught": round(fail, 3),
                "gain_if_safe": round(gain, 3), "loss_if_caught": round(loss, 3),
                "breakeven_success_pct": round(100 * loss / (gain + loss), 1) if gain + loss else None}
    steals = [breakeven("1--", "-2-", o) for o in range(3)] + \
             [breakeven("-2-", "--3", o) for o in range(3)] + \
             [breakeven("--3", "---", o) for o in range(2)]  # robo de home: avanza = anota (+1)
    # robo de home: RE tras anotar = 1 + RE(bases vacías, mismos outs)
    for s in steals[-2:]:
        o = s["outs"]
        s["re_advance"] = round(1 + re[("---", o)], 3)
        s["gain_if_safe"] = round(s["re_advance"] - s["re_current"], 3)
        s["breakeven_success_pct"] = round(
            100 * s["loss_if_caught"] / (s["gain_if_safe"] + s["loss_if_caught"]), 1)
        s["to"] = "home"
    out = {
        "meta": {"source": "Baseball Savant/Statcast 2026, caché BIP de la pieza 5",
                 "balls_in_play": len(rows), "date_min": min(dates), "date_max": max(dates),
                 "half_innings": len(half_total),
                 "blocker": "0 eventos de robo, 0 ponches, 0 bases por bolas y 0 tomados en la caché: "
                            "RE condicional a bola en juego (NO es RE24 clásica) y break-even teórico del robo, "
                            "sin robo observado",
                 "steal_events_in_cache": steal_events, "non_bip_rows_in_cache": taken,
                 "method": "carreras restantes del medio inning reconstruidas del marcador; estado bases x outs al inicio del turno",
                 "limits": "sesgo de selección BIP; carreras sin BIP dentro del total sin instante observado"},
        "re_matrix_conditional_bip": matrix,
        "steal_breakeven": steals,
    }
    dest = REPO / "docs" / "data" / "mlb_run_expectancy.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK {dest} BIP={len(rows)} halves={len(half_total)} steal_events={steal_events} non_bip={taken}")
    for row in matrix:
        print(row["bases"], row["re_0out"], row["re_1out"], row["re_2out"],
              row["n_0out"], row["n_1out"], row["n_2out"])
    for s in steals:
        print(s)


if __name__ == "__main__":
    main()
