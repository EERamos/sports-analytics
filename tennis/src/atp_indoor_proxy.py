#!/usr/bin/env python3
"""
Bajo techo vs aire libre (proxy por nombre de torneo) — ATP 2016-2026.

Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo con
corte 2026-05-25. Solo agregados.

Verificación de campos (clave): la fuente NO trae campo de sede ni
indoor/outdoor (columnas: tourney_name, surface, tourney_level,
tourney_date...; sin venue). Por tanto NO se afirma indoor partido a
partido: se clasifica por NOMBRE de torneo con listas declaradas y
conservadoras de eventos en dura bajo techo / al aire libre, y todo
lo no listado queda EXCLUIDO (no se llama «exterior» a lo desconocido).
Superficie ya se midió en la pieza 45; aquí solo dura, para no mezclar
techo con arcilla/césped.

Método (propio, declarado)
--------------------------
- Elo general secuencial piezas 6/57/61/65/69 (inicio 1500, K=32;
  fuera W/O y DEF; RET cuenta). 2015 = burn-in. Evaluación 2016+.
- Listas (dura): INDOOR = Paris Masters, Rotterdam, Vienna, Basel,
  Montpellier, Marseille, Metz, Antwerp, Stockholm, Sofia,
  Tour Finals, NextGen/Next Gen Finals. OUTDOOR = Australian Open,
  Indian Wells/Miami/Cincinnati/Canada Masters, US Open/Us Open,
  Washington, Winston-Salem, Dubai, Acapulco, Doha, Delray Beach,
  Tokyo, Beijing, Auckland, Los Cabos, Atlanta, Brisbane, Chengdu,
  Sydney, Pune, Hong Kong, Zhuhai, Hangzhou, San Diego, Adelaide(+1/2).
  Shanghai excluido (techo retráctil), Davis Cup excluida (sede varía),
  carpet excluida (19 partidos, otra superficie).
- El residuo de ambas filas jugador-partido suma cero por construcción:
  los cortes con sentido son (a) favorito vs esperado, (b) jugador
  (residuo indoor, outdoor y diferencia), (c) saque/resto agregado
  (ace%, DF%, 1º dentro, puntos ganados al saque y al resto).
- Jugadores: 30+ indoor y 50+ outdoor; diferencia encogida
  n_indoor/(n_indoor+30). Persistencia split-half del residuo indoor
  (partidos alternos) y correlación residuo indoor vs outdoor.
Límites: proxy por nombre (un torneo pudo cambiar de sede/techo en
2016-2026; listas en el código y en el JSON); sin fecha exacta de
partido en la fuente; Elo general, no indoor-específico; agregados
CC BY-NC-SA, corte 2026-05-25; asociación, no causalidad.
Uso: python3 tennis/src/atp_indoor_proxy.py
Salida: docs/data/atp_indoor.json · Caché: tennis/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "tennis" / "cache"
K, START = 32.0, 1500.0
INDOOR = {"Paris Masters", "Rotterdam", "Vienna", "Basel", "Montpellier",
          "Marseille", "Metz", "Antwerp", "Stockholm", "Sofia",
          "Tour Finals", "NextGen Finals", "Next Gen Finals"}
OUTDOOR = {"Australian Open", "Indian Wells Masters", "Miami Masters",
           "Cincinnati Masters", "Canada Masters", "US Open", "Us Open",
           "Washington", "Winston-Salem", "Dubai", "Acapulco", "Doha",
           "Delray Beach", "Tokyo", "Beijing", "Auckland", "Los Cabos",
           "Atlanta", "Brisbane", "Chengdu", "Sydney", "Pune",
           "Hong Kong", "Zhuhai", "Hangzhou", "San Diego", "Adelaide",
           "Adelaide 1", "Adelaide 2"}


def corr(pairs):
    pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
    if len(pairs) < 3:
        return None
    xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in pairs) / den, 3) if den else None


def venue(m):
    if m["surface"] != "Hard":
        return None
    if m["tourney_name"] in INDOOR:
        return "indoor"
    if m["tourney_name"] in OUTDOOR:
        return "outdoor"
    return None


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
    # favorito y saque por venue; jugador por venue; split-half indoor
    fav = defaultdict(Counter)
    serve = defaultdict(Counter)
    player = defaultdict(Counter)          # (pid, venue)
    player_seq = defaultdict(list)         # pid -> residuos indoor en orden
    by_event = defaultdict(Counter)
    by_level = defaultdict(Counter)
    counts = Counter()
    n_eval = 0

    def num(r, k):
        try:
            return float(r[k]) if r[k] else 0.0
        except ValueError:
            return 0.0

    for m in matches:
        w, l = m["winner_id"], m["loser_id"]
        names[w] = m["winner_name"]; names[l] = m["loser_name"]
        ew = 1 / (1 + 10 ** (-(elo[w] - elo[l]) / 400))
        if int(m["tourney_date"][:4]) >= 2016:
            n_eval += 1
            v = venue(m)
            counts[v or "excluido"] += 1
            if v:
                # favorito (Elo mayor; empate -> ganador como favorito 0.5)
                fw, fe = (1, ew) if ew >= 0.5 else (0, 1 - ew)
                for store, key in ((fav, v), (by_event, (v, m["tourney_name"])),
                                   (by_level, (v, m["tourney_level"]))):
                    c = store[key]; c["n"] += 1; c["wins"] += fw; c["exp"] += fe
                for pid, opp, result, exp, pre, opre in (
                        (w, l, 1, ew, "w", "l"), (l, w, 0, 1 - ew, "l", "w")):
                    c = player[(pid, v)]
                    c["n"] += 1; c["wins"] += result; c["exp"] += exp
                    if v == "indoor":
                        player_seq[pid].append(result - exp)
                    s = serve[v]
                    s["svpt"] += num(m, f"{pre}_svpt"); s["ace"] += num(m, f"{pre}_ace")
                    s["df"] += num(m, f"{pre}_df"); s["first_in"] += num(m, f"{pre}_1stIn")
                    s["first_won"] += num(m, f"{pre}_1stWon")
                    s["second_won"] += num(m, f"{pre}_2ndWon")
                    s["bp_saved"] += num(m, f"{pre}_bpSaved")
                    s["bp_faced"] += num(m, f"{pre}_bpFaced")
                    # resto: puntos del rival al saque no ganados por él
                    osvp = num(m, f"{opre}_svpt")
                    owon = num(m, f"{opre}_1stWon") + num(m, f"{opre}_2ndWon")
                    s["ret_pt"] += osvp; s["ret_won"] += osvp - owon
        elo[w] += K * (1 - ew); elo[l] += K * (0 - (1 - ew))

    def fin(c):
        return {"n": int(c["n"]), "win_pct": round(c["wins"] / c["n"], 4),
                "expected_pct": round(c["exp"] / c["n"], 4),
                "residual_per_100": round(100 * (c["wins"] - c["exp"]) / c["n"], 2)}

    venue_rows = []
    for v, label in (("indoor", "Bajo techo (proxy por nombre)"),
                     ("outdoor", "Aire libre (proxy por nombre)")):
        s = serve[v]
        svpt = s["svpt"]
        first_in = s["first_in"]; second_pt = svpt - first_in
        venue_rows.append({
            "group": label, "key": v, **fin(fav[v]),
            "ace_pct": round(s["ace"] / svpt, 4) if svpt else None,
            "df_pct": round(s["df"] / svpt, 4) if svpt else None,
            "first_in_pct": round(first_in / svpt, 4) if svpt else None,
            "first_won_pct": round(s["first_won"] / first_in, 4) if first_in else None,
            "second_won_pct": round(s["second_won"] / second_pt, 4) if second_pt else None,
            "serve_won_pct": round((s["first_won"] + s["second_won"]) / svpt, 4) if svpt else None,
            "return_won_pct": round(s["ret_won"] / s["ret_pt"], 4) if s["ret_pt"] else None,
            "bp_saved_pct": round(s["bp_saved"] / s["bp_faced"], 4) if s["bp_faced"] else None,
            "serve_points": int(svpt)})
    players = []
    for pid in names:
        ci, co = player[(pid, "indoor")], player[(pid, "outdoor")]
        if ci["n"] >= 30 and co["n"] >= 50:
            ri = 100 * (ci["wins"] - ci["exp"]) / ci["n"]
            ro = 100 * (co["wins"] - co["exp"]) / co["n"]
            diff = ri - ro
            players.append({"player": names[pid],
                            "n_indoor": int(ci["n"]), "n_outdoor": int(co["n"]),
                            "residual_indoor": round(ri, 2),
                            "residual_outdoor": round(ro, 2),
                            "diff": round(diff, 2),
                            "diff_shrunk": round(diff * ci["n"] / (ci["n"] + 30), 2),
                            "win_indoor": round(ci["wins"] / ci["n"], 4),
                            "win_outdoor": round(co["wins"] / co["n"], 4)})
    players.sort(key=lambda r: -r["diff_shrunk"])
    halves = []
    for pid, seq in player_seq.items():
        a, b = seq[0::2], seq[1::2]
        if len(a) >= 15 and len(b) >= 15:
            halves.append((100 * statistics.mean(a), 100 * statistics.mean(b)))
    events = [{"group": f"{v} · {name}", "venue": v, "event": name, **fin(c)}
              for (v, name), c in sorted(by_event.items(), key=lambda kv: -kv[1]["n"])
              if c["n"] >= 100]
    levels = [{"group": f"{v} · nivel {lv}", "venue": v, "level": lv, **fin(c)}
              for (v, lv), c in sorted(by_level.items()) if c["n"] >= 100]
    out = {"meta": {"source": "Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
                    "eval_matches": n_eval,
                    "indoor_matches": int(counts["indoor"]),
                    "outdoor_matches": int(counts["outdoor"]),
                    "excluded_matches": int(counts["excluido"]),
                    "indoor_names": sorted(INDOOR), "outdoor_names": sorted(OUTDOOR),
                    "players_qualified": len(players),
                    "corr_residual_in_out": corr([(p["residual_indoor"], p["residual_outdoor"]) for p in players]),
                    "split_half_indoor": {"r": corr(halves), "players": len(halves)},
                    "limit_label": "Sin campo venue/indoor en la fuente: proxy por nombre de torneo con listas declaradas, solo dura; lo no listado se excluye (Shanghai, Davis Cup y carpet fuera). Residuo vs Elo general; sin fecha exacta de partido; agregados.",
                    "method": "Elo secuencial K=32, 2015 burn-in; favorito vs esperado y saque/resto por venue-proxy; jugador 30+ indoor/50+ outdoor, diferencia encogida n/(n+30); split-half indoor."},
           "by_venue": venue_rows, "players": players,
           "by_event": events, "by_level": levels}
    dest = REPO / "docs/data/atp_indoor.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("eval", n_eval, dict(counts))
    print(venue_rows); print("levels", levels)
    print("players top", players[:8]); print("bottom", players[-8:])
    print("corr in-out", out["meta"]["corr_residual_in_out"],
          "split-half", out["meta"]["split_half_indoor"])
    print("events indoor", [e for e in events if e["venue"] == "indoor"])
    print("->", dest)


if __name__ == "__main__":
    main()
