#!/usr/bin/env python3
"""
Estilos y enfrentamientos (matchups) ATP — Sackmann 2015-2026.

Datos: Jeff Sackmann / Tennis Abstract, dataset ATP, CC BY-NC-SA 4.0
(atribución, no comercial, compartir igual). Misma caché que 6/10/14/18/21.

Método (propio, declarado)
--------------------------
- Perfil de estilo por jugador (carrera 2015-2026, partidos con stats de
  ambos, walkovers fuera): ace%, primer saque ganado, saque total ganado,
  resto ganado, break points salvados/convertidos, mano y altura mediana.
  Cualificado: 3,000+ puntos de saque y 3,000+ de resto.
- Arquetipo por cuartiles entre cualificados (in-sample, declarado: el
  perfil usa también el partido analizado; es clasificación descriptiva,
  no predicción fuera de muestra):
  sacador = ace% en cuartil alto y resto fuera del cuartil alto;
  restador = resto en cuartil alto y ace% fuera; completo = ambos;
  base = ninguno.
- Enfrentamiento: partidos con ambos cualificados. % de victorias por
  par de arquetipos (dirigido) y residuo vs expectativa por ranking:
  logística propia P(gana A) ~ log(rank_B/rank_A), orientada alfabéticamente
  para no sesgar, ajustada en los partidos con ranking de ambos.
  Residuo = victorias reales - esperadas por ranking (por 100 partidos).
- Mano (zurdo vs diestro) y altura (diferencia >=10 cm) con el mismo
  residuo; arquetipo x superficie.
- Persistencia del estilo: correlación ace%/resto entre 2015-2020 y
  2021-2026 (1,500+ saques por mitad).

Qué NO hay: velocidad/colocación, revés a una/dos manos, posición en
pista ni charting en Sackmann: "estilo" aquí es solo saque/resto/mano/
altura observables en el marcador. Declarado en la página.

Uso: python3 tennis/src/atp_matchup_styles.py [--refresh]
Salida: docs/data/atp_matchup_styles.json · Caché: tennis/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import argparse, csv, json, math, statistics, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "tennis" / "cache"
ORIGINAL = "https://raw.githubusercontent.com/JeffSackmann/tennis_atp/master"
ARCHIVE = "https://raw.githubusercontent.com/Aneeshers/tennis-sackmann-archive/main/atp"
YEARS = list(range(2015, 2027))


def fetch_year(year, refresh):
    dest = CACHE / f"atp_matches_{year}.csv"
    src = CACHE / f"atp_matches_{year}.source.txt"
    if dest.exists() and src.exists() and not refresh:
        return dest.read_text(encoding="utf-8"), src.read_text().strip()
    CACHE.mkdir(parents=True, exist_ok=True)
    errors = []
    for base, label in ((ORIGINAL, "original JeffSackmann/tennis_atp"),
                        (ARCHIVE, "espejo Aneeshers/tennis-sackmann-archive")):
        try:
            req = urllib.request.Request(f"{base}/atp_matches_{year}.csv",
                                         headers={"User-Agent": "sports-analytics/0.1"})
            with urllib.request.urlopen(req, timeout=60) as r:
                text = r.read().decode("utf-8")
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
        return None
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 3) if den else None


def quantile(sorted_vals, q):
    return sorted_vals[min(len(sorted_vals) - 1, int(q * len(sorted_vals)))]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    rows, sources = [], set()
    for y in YEARS:
        text, label = fetch_year(y, args.refresh); sources.add(label)
        rows.extend(csv.DictReader(text.splitlines()))
    matches, skipped = [], 0
    for r in rows:
        if "W/O" in (r["score"] or "") or "DEF" in (r["score"] or "") \
                or num(r["w_svpt"]) == 0 or num(r["l_svpt"]) == 0:
            skipped += 1; continue
        matches.append(r)
    cutoff = max(r["tourney_date"] for r in matches)

    prof = defaultdict(Counter); heights = defaultdict(list); hands = defaultdict(Counter)
    half = defaultdict(lambda: defaultdict(Counter))
    for r in matches:
        year = int(r["tourney_date"][:4])
        for side, opp in (("w", "l"), ("l", "w")):
            name = r["winner_name"] if side == "w" else r["loser_name"]
            c = prof[name]
            c["matches"] += 1; c["wins"] += side == "w"
            c["sv"] += num(r[f"{side}_svpt"]); c["ace"] += num(r[f"{side}_ace"])
            c["df"] += num(r[f"{side}_df"]); c["fi"] += num(r[f"{side}_1stIn"])
            c["fw"] += num(r[f"{side}_1stWon"]); c["sw"] += num(r[f"{side}_2ndWon"])
            c["bp_saved"] += num(r[f"{side}_bpSaved"]); c["bp_faced"] += num(r[f"{side}_bpFaced"])
            c["ret_pts"] += num(r[f"{opp}_svpt"])
            c["ret_won"] += num(r[f"{opp}_svpt"]) - num(r[f"{opp}_1stWon"]) - num(r[f"{opp}_2ndWon"])
            c["bp_chances"] += num(r[f"{opp}_bpFaced"])
            c["bp_converted"] += num(r[f"{opp}_bpFaced"]) - num(r[f"{opp}_bpSaved"])
            h = num(r["winner_ht"] if side == "w" else r["loser_ht"])
            if h:
                heights[name].append(h)
            hand = r["winner_hand"] if side == "w" else r["loser_hand"]
            if hand in ("L", "R"):
                hands[name][hand] += 1
            hc = half[name]["early" if year <= 2020 else "late"]
            hc["sv"] += num(r[f"{side}_svpt"]); hc["ace"] += num(r[f"{side}_ace"])
            hc["ret_pts"] += num(r[f"{opp}_svpt"])
            hc["ret_won"] += num(r[f"{opp}_svpt"]) - num(r[f"{opp}_1stWon"]) - num(r[f"{opp}_2ndWon"])

    def profile(name, c):
        return {"player": name, "matches": c["matches"], "wins": c["wins"],
                "serve_pts": c["sv"], "return_pts": c["ret_pts"],
                "ace_pct": round(c["ace"] / c["sv"], 4),
                "first_won_pct": round(c["fw"] / c["fi"], 4) if c["fi"] else None,
                "serve_won_pct": round((c["fw"] + c["sw"]) / c["sv"], 4),
                "return_won_pct": round(c["ret_won"] / c["ret_pts"], 4),
                "bp_saved_pct": round(c["bp_saved"] / c["bp_faced"], 4) if c["bp_faced"] else None,
                "bp_converted_pct": round(c["bp_converted"] / c["bp_chances"], 4) if c["bp_chances"] else None,
                "height_cm": round(statistics.median(heights[name])) if heights[name] else None,
                "hand": hands[name].most_common(1)[0][0] if hands[name] else None}
    qual = {n: profile(n, c) for n, c in prof.items()
            if c["sv"] >= 3000 and c["ret_pts"] >= 3000}
    ace_q3 = quantile(sorted(p["ace_pct"] for p in qual.values()), 0.75)
    ret_q3 = quantile(sorted(p["return_won_pct"] for p in qual.values()), 0.75)
    for p in qual.values():
        big, ret = p["ace_pct"] >= ace_q3, p["return_won_pct"] >= ret_q3
        p["archetype"] = "completo" if big and ret else "sacador" if big else "restador" if ret else "base"

    # Logística expectativa por ranking (orientación alfabética)
    obs = []
    for r in matches:
        wr, lr = num(r["winner_rank"]), num(r["loser_rank"])
        if not wr or not lr:
            continue
        a_is_winner = r["winner_name"] < r["loser_name"]
        rank_a, rank_b = (wr, lr) if a_is_winner else (lr, wr)
        obs.append((math.log(rank_b / rank_a), 1 if a_is_winner else 0))
    b0 = b1 = 0.0
    for _ in range(50):
        g0 = g1 = h00 = h01 = h11 = 0.0
        for x, y in obs:
            p = 1 / (1 + math.exp(-(b0 + b1 * x))); w = p * (1 - p)
            g0 += y - p; g1 += x * (y - p); h00 += w; h01 += x * w; h11 += x * x * w
        det = h00 * h11 - h01 * h01
        if abs(det) < 1e-12:
            break
        d0, d1 = (h11 * g0 - h01 * g1) / det, (h00 * g1 - h01 * g0) / det
        b0 += d0; b1 += d1
        if abs(d0) + abs(d1) < 1e-10:
            break

    def expected(rank_me, rank_opp):
        return 1 / (1 + math.exp(-(b0 + b1 * math.log(rank_opp / rank_me))))

    pair = defaultdict(Counter); hand_pair = defaultdict(Counter)
    height_pair = defaultdict(Counter); surf_arch = defaultdict(Counter)
    both_qual = 0
    for r in matches:
        w, l = r["winner_name"], r["loser_name"]
        if w not in qual or l not in qual:
            continue
        both_qual += 1
        wr, lr = num(r["winner_rank"]), num(r["loser_rank"])
        for me, opp, won, rm, ro in ((w, l, 1, wr, lr), (l, w, 0, lr, wr)):
            key = (qual[me]["archetype"], qual[opp]["archetype"])
            c = pair[key]; c["n"] += 1; c["wins"] += won
            if rm and ro:
                c["n_rank"] += 1; c["exp"] += expected(rm, ro); c["wins_rank"] += won
            surf_arch[(r["surface"] or "Desconocida", qual[me]["archetype"])]["n"] += 1
            surf_arch[(r["surface"] or "Desconocida", qual[me]["archetype"])]["wins"] += won
        hw, hl = qual[w]["hand"], qual[l]["hand"]
        if hw and hl and hw != hl:
            lefty_won = hw == "L"
            c = hand_pair["zurdo_vs_diestro"]
            c["n"] += 1; c["wins"] += lefty_won
            if wr and lr:
                c["n_rank"] += 1
                c["exp"] += expected(wr, lr) if lefty_won else expected(lr, wr)
                c["wins_rank"] += lefty_won
        htw, htl = qual[w]["height_cm"], qual[l]["height_cm"]
        if htw and htl and abs(htw - htl) >= 10:
            taller_won = htw > htl
            c = height_pair["alto_mas10cm"]
            c["n"] += 1; c["wins"] += taller_won
            if wr and lr:
                c["n_rank"] += 1
                c["exp"] += expected(wr, lr) if taller_won else expected(lr, wr)
                c["wins_rank"] += taller_won

    def finish_pair(c):
        return {"directed_matches": c["n"], "win_pct": round(c["wins"] / c["n"], 4) if c["n"] else None,
                "n_with_rank": c["n_rank"],
                "residual_wins_per100_vs_rank": round(100 * (c["wins_rank"] - c["exp"]) / c["n_rank"], 2)
                if c["n_rank"] else None}
    pairs = [{"archetype": a, "vs": b, **finish_pair(c)}
             for (a, b), c in sorted(pair.items())]
    arch_counts = Counter(p["archetype"] for p in qual.values())
    persist = {"ace": [], "ret": []}
    for name, halves in half.items():
        e, la = halves["early"], halves["late"]
        if e["sv"] >= 1500 and la["sv"] >= 1500:
            persist["ace"].append((e["ace"] / e["sv"], la["ace"] / la["sv"]))
            persist["ret"].append((e["ret_won"] / e["ret_pts"], la["ret_won"] / la["ret_pts"]))
    players = sorted(qual.values(), key=lambda p: -(p["serve_won_pct"] + p["return_won_pct"]))
    out = {
        "meta": {"matches_with_stats": len(matches), "skipped": skipped,
                 "cutoff": f"{cutoff[:4]}-{cutoff[4:6]}-{cutoff[6:]}",
                 "qualified_players": len(qual),
                 "matches_both_qualified": both_qual,
                 "archetype_counts": dict(arch_counts),
                 "ace_pct_q3_threshold": ace_q3, "return_won_q3_threshold": ret_q3,
                 "rank_logistic": {"intercept": round(b0, 4), "coef_log_rank_ratio": round(b1, 4),
                                   "n": len(obs),
                                   "note": "P(gana A)=logística(b0+b1*log(rank_B/rank_A)), orientación alfabética."},
                 "sources_used": sorted(sources),
                 "source": "Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0",
                 "definition": "Arquetipo in-sample por cuartiles de ace% y resto ganado (3,000+ saques/restos). "
                               "Sin velocidad, colocación ni charting en la fuente: estilo = saque/resto/mano/altura."},
        "archetype_pairs": pairs,
        "lefty_vs_righty": finish_pair(hand_pair["zurdo_vs_diestro"]),
        "taller_by_10cm": finish_pair(height_pair["alto_mas10cm"]),
        "surface_archetype": [
            {"surface": s, "archetype": a, "directed_matches": c["n"],
             "win_pct": round(c["wins"] / c["n"], 4)}
            for (s, a), c in sorted(surf_arch.items()) if c["n"] >= 200],
        "style_persistence": {
            "players_both_halves": len(persist["ace"]),
            "ace_pct_corr_2015_2020_vs_2021_2026": corr([x for x, _ in persist["ace"]], [y for _, y in persist["ace"]]),
            "return_won_corr": corr([x for x, _ in persist["ret"]], [y for _, y in persist["ret"]])},
        "players": players,
    }
    dest = REPO / "docs" / "data" / "atp_matchup_styles.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["meta"], ensure_ascii=False, indent=1))
    for p in pairs:
        print(p)
    print(out["lefty_vs_righty"], out["taller_by_10cm"], out["style_persistence"])
    print(players[:6]); print("->", dest)


if __name__ == "__main__":
    main()
