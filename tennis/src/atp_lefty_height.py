#!/usr/bin/env python3
"""
Zurdos y altura en profundidad — ATP Sackmann 2015-2026.

Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0 (atribución, no
comercial, compartir igual). Misma caché que piezas 6/10/14/18/21/25;
corte = último partido con fecha en la caché.

Método (propio, declarado)
--------------------------
- Unidad: partido dirigido (cada partido aporta dos filas espejo en los
  conteos por mano/altura; los residuos se calculan orientando por
  orden alfabético para no sesgar, como en la pieza 25).
- Expectativa por ranking: logística propia P(gana A) ~ log(rank_B/
  rank_A) ajustada por Newton en partidos con ranking de ambos.
  Residuo = victorias reales - esperadas (por 100 partidos).
- Cortes: zurdo vs diestro por superficie y por era (2015-20/2021-26);
  zurdo vs zurdo y diestro vs diestro como control (residuo ~0 por
  construcción); diferencia de altura en bandas (0-4, 5-9, 10-14, 15+
  cm a favor) y altura absoluta en bandas (<183, 183-187, 188-192,
  193+ cm) para saque (ace%, % puntos de saque ganados) y resto
  (% puntos de resto ganados) desde las stats del marcador.
- Modelo conjunto: logística propia (Newton exacto, features
  estandarizadas por escala fija declarada) con log-ratio de ranking,
  zurdo (diferencia), altura (diferencia/10 cm) e interacciones con
  arcilla/hierba. Coeficientes en pp de probabilidad en el centro.
- Mano/altura faltantes (U o vacío) se excluyen de cada corte y se
  cuentan en meta. Alturas Sackmann vienen redondeadas (muchos 183/
  188/193): bandas anchas a propósito.

Qué NO hay: velocidad/colocación, revés a una/dos manos, posición de
resto ni charting. "Ventaja zurda" aquí es solo resultado vs ranking.

Uso: python3 tennis/src/atp_lefty_height.py
Salida: docs/data/atp_lefty_height.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, io, json, math
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "tennis" / "cache"
YEARS = list(range(2015, 2027))


def num(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return 0


def sigmoid(z):
    return 1 / (1 + math.exp(-max(-30, min(30, z))))


def main():
    matches = []
    for year in YEARS:
        text = (CACHE / f"atp_matches_{year}.csv").read_text(encoding="utf-8")
        for r in csv.DictReader(io.StringIO(text)):
            if "W/O" in (r["score"] or "") or not r["winner_name"]:
                continue
            matches.append(r)
    dates = [r["tourney_date"] for r in matches if r["tourney_date"]]
    # logística ranking (Newton, 1 coef + intercepto ~0 por simetría)
    xs, ys = [], []
    for r in matches:
        wr, lr = num(r["winner_rank"]), num(r["loser_rank"])
        if wr and lr:
            # orientación alfabética
            if r["winner_name"] < r["loser_name"]:
                xs.append(math.log(lr / wr)); ys.append(1)
            else:
                xs.append(math.log(wr / lr)); ys.append(0)
    beta = 0.5
    for _ in range(50):
        g = sum((y - sigmoid(beta * x)) * x for x, y in zip(xs, ys))
        h = -sum(sigmoid(beta * x) * (1 - sigmoid(beta * x)) * x * x for x, y in zip(xs, ys))
        beta -= g / h
    def expected(rank_a, rank_b):
        return sigmoid(beta * math.log(rank_b / rank_a)) if rank_a and rank_b else None
    # acumuladores dirigidos con residuo
    def new():
        return Counter()
    hand_pair = defaultdict(new)       # (hand_for, hand_against)
    hand_surface = defaultdict(new)    # surface, zurdo vs diestro
    hand_era = defaultdict(new)
    height_diff = defaultdict(new)     # banda de ventaja cm
    height_abs = defaultdict(new)      # banda absoluta: saque/resto
    lefty_players = Counter(); righty_players = Counter()
    missing_hand = missing_ht = 0
    feat_rows = []  # modelo conjunto
    for r in matches:
        sides = []
        for pre, opp, won in (("winner", "loser", 1), ("loser", "winner", 0)):
            sides.append({
                "name": r[f"{pre}_name"], "hand": r[f"{pre}_hand"], "ht": num(r[f"{pre}_ht"]),
                "rank": num(r[f"{pre}_rank"]), "won": won,
                "opp_hand": r[f"{opp}_hand"], "opp_ht": num(r[f"{opp}_ht"]),
                "opp_rank": num(r[f"{opp}_rank"]),
                "ace": num(r[f"{'w' if pre=='winner' else 'l'}_ace"]),
                "svpt": num(r[f"{'w' if pre=='winner' else 'l'}_svpt"]),
                "sv_won": num(r[f"{'w' if pre=='winner' else 'l'}_1stWon"]) + num(r[f"{'w' if pre=='winner' else 'l'}_2ndWon"]),
                "opp_svpt": num(r[f"{'l' if pre=='winner' else 'w'}_svpt"]),
                "opp_sv_won": num(r[f"{'l' if pre=='winner' else 'w'}_1stWon"]) + num(r[f"{'l' if pre=='winner' else 'w'}_2ndWon"]),
            })
        if any(s["hand"] not in ("L","R") for s in sides):
            missing_hand += 1
        if any(not s["ht"] for s in sides):
            missing_ht += 1
        for s in sides:
            if s["hand"] == "L":
                lefty_players[s["name"]] += 1
            elif s["hand"] == "R":
                righty_players[s["name"]] += 1
            exp = expected(s["rank"], s["opp_rank"])
            def add(c):
                c["n"] += 1; c["wins"] += s["won"]
                if exp is not None:
                    c["n_rank"] += 1; c["resid"] += s["won"] - exp
            if s["hand"] in ("L","R") and s["opp_hand"] in ("L","R"):
                add(hand_pair[(s["hand"], s["opp_hand"])])
                if (s["hand"], s["opp_hand"]) == ("L", "R"):
                    add(hand_surface[r["surface"] or "?"])
                    add(hand_era["2015-2020" if int(r["tourney_date"][:4]) <= 2020 else "2021-2026"])
            if s["ht"] and s["opp_ht"]:
                d = s["ht"] - s["opp_ht"]
                band = ("15+ cm a favor" if d >= 15 else "10-14 a favor" if d >= 10 else
                        "5-9 a favor" if d >= 5 else "0-4 (casi igual)" if d >= -4 else
                        "5-9 en contra" if d >= -9 else "10-14 en contra" if d >= -14 else "15+ en contra")
                add(height_diff[band])
            if s["ht"] and s["svpt"] >= 20:
                band = ("<183" if s["ht"] < 183 else "183-187" if s["ht"] < 188 else
                        "188-192" if s["ht"] < 193 else "193+")
                c = height_abs[band]
                c["matches"] += 1; c["ace"] += s["ace"]; c["svpt"] += s["svpt"]
                c["sv_won"] += s["sv_won"]; c["ret_pt"] += s["opp_svpt"]
                c["ret_won"] += s["opp_svpt"] - s["opp_sv_won"]
        # modelo conjunto, orientación alfabética, una fila por partido
        a, b = (sides[0], sides[1]) if sides[0]["name"] < sides[1]["name"] else (sides[1], sides[0])
        if a["rank"] and b["rank"] and a["hand"] in ("L","R") and b["hand"] in ("L","R") and a["ht"] and b["ht"]:
            clay = 1.0 if r["surface"] == "Clay" else 0.0
            grass = 1.0 if r["surface"] == "Grass" else 0.0
            lefty = (1 if a["hand"] == "L" else 0) - (1 if b["hand"] == "L" else 0)
            hdiff = (a["ht"] - b["ht"]) / 10
            feat_rows.append(([math.log(b["rank"] / a["rank"]), lefty, hdiff,
                               lefty * clay, lefty * grass, hdiff * clay, hdiff * grass], a["won"]))
    # logística multivariada por gradiente (sin intercepto: simetría)
    w = [beta, 0, 0, 0, 0, 0, 0]
    for _ in range(25):  # Newton exacto 7x7
        grad = [0.0] * 7; hess = [[0.0] * 7 for _ in range(7)]
        for x, y in feat_rows:
            p = sigmoid(sum(wi * xi for wi, xi in zip(w, x)))
            for i in range(7):
                grad[i] += (y - p) * x[i]
                for j in range(7):
                    hess[i][j] += p * (1 - p) * x[i] * x[j]
        # resolver hess * delta = grad (Gauss-Jordan)
        aug = [row[:] + [g] for row, g in zip(hess, grad)]
        for col in range(7):
            piv = max(range(col, 7), key=lambda rr: abs(aug[rr][col]))
            aug[col], aug[piv] = aug[piv], aug[col]
            d = aug[col][col]
            aug[col] = [v / d for v in aug[col]]
            for rr in range(7):
                if rr != col and aug[rr][col]:
                    f = aug[rr][col]
                    aug[rr] = [v - f * cv for v, cv in zip(aug[rr], aug[col])]
        delta = [aug[i][7] for i in range(7)]
        w = [wi + di for wi, di in zip(w, delta)]
        if max(abs(d) for d in delta) < 1e-10:
            break
    names = ["log_ratio_ranking", "zurdo_vs_diestro", "altura_+10cm",
             "zurdo_x_arcilla", "zurdo_x_hierba", "altura_x_arcilla", "altura_x_hierba"]
    model = [{"feature": n, "coef": round(c, 4),
              "pp_at_center": round(100 * (sigmoid(c) - 0.5), 2)} for n, c in zip(names, w)]
    def finish(c):
        return {"directed_matches": int(c["n"]), "win_pct": round(c["wins"] / c["n"], 4) if c["n"] else None,
                "n_with_rank": int(c["n_rank"]),
                "residual_per100": round(100 * c["resid"] / c["n_rank"], 2) if c["n_rank"] else None}
    order = ["15+ cm a favor", "10-14 a favor", "5-9 a favor", "0-4 (casi igual)",
             "5-9 en contra", "10-14 en contra", "15+ en contra"]
    out = {
        "meta": {"source": "Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0",
                 "matches": len(matches), "date_min": min(dates), "date_max": max(dates),
                 "rank_logistic_coef": round(beta, 4), "rank_model_matches": len(xs),
                 "missing_hand_matches": missing_hand, "missing_height_matches": missing_ht,
                 "lefty_players_seen": len(lefty_players), "righty_players_seen": len(righty_players),
                 "joint_model_matches": len(feat_rows),
                 "limits": "sin velocidad/colocación/revés/posición; alturas redondeadas en la fuente; residuo vs ranking, no causal"},
        "hand_pairs": {f"{a}_vs_{b}": finish(c) for (a, b), c in sorted(hand_pair.items())},
        "lefty_vs_righty_by_surface": {k: finish(c) for k, c in sorted(hand_surface.items())},
        "lefty_vs_righty_by_era": {k: finish(c) for k, c in sorted(hand_era.items())},
        "height_diff_bands": [{"band": b, **finish(height_diff[b])} for b in order],
        "height_absolute": [{"band_cm": b, "player_matches": int(c["matches"]),
                             "ace_pct": round(c["ace"] / c["svpt"], 4),
                             "serve_points_won_pct": round(c["sv_won"] / c["svpt"], 4),
                             "return_points_won_pct": round(c["ret_won"] / c["ret_pt"], 4)}
                            for b in ("<183","183-187","188-192","193+") for c in [height_abs[b]]],
        "joint_model": model,
        "top_lefties_by_matches": [{"player": p, "matches": n} for p, n in lefty_players.most_common(10)],
    }
    dest = REPO / "docs" / "data" / "atp_lefty_height.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK {dest} matches={len(matches)} beta={beta:.3f} corte={max(dates)}")
    print(out["hand_pairs"]); print(out["lefty_vs_righty_by_surface"]); print(out["lefty_vs_righty_by_era"])
    for r in out["height_diff_bands"]:
        print(r)
    print(out["height_absolute"]); print(model); print(out["top_lefties_by_matches"][:5])


if __name__ == "__main__":
    main()
