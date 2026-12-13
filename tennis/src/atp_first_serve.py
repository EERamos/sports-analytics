#!/usr/bin/env python3
"""
Tenis ATP: el trade-off del primer saque (% dentro vs % ganado).

Datos: Jeff Sackmann / Tennis Abstract, dataset ATP, CC BY-NC-SA 4.0
(atribución, no comercial, compartir igual). Misma caché que 6/10/14/18.

Método (propio, declarado)
--------------------------
- Partidos tour-level 2015-2026 con estadísticas de saque de ambos,
  walkovers fuera (mismo universo que la pieza 18).
- Por sacador: p = 1stIn/svpt; W1 = 1stWon/1stIn; W2 = 2ndWon/(svpt-1stIn)
  (dobles incluidas en W2); total = p*W1 + (1-p)*W2, identidad exacta.
- La pregunta: ¿subir p (sacar más seguro) compensa si W1 baja? Precio
  de equilibrio con medias de liga: +1 punto de p vale (W1-W2) puntos de
  total si W1 no cae; se calcula cuánto puede caer W1 antes de perder.
- Evidencia cruzada: quintiles de p entre jugadores cualificados
  (5,000+ saques) y correlaciones p-W1, p-total.
- Evidencia intra-jugador: temporadas consecutivas (1,500+ saques por
  temporada): correlación y pendiente entre Δp y ΔW1 / Δtotal. Es la
  comparación menos contaminada por talento, pero Δp también refleja
  forma/rivales/superficie: correlación declarada, no causal.
- Por superficie y por año (liga), y ranking reciente 365 días.

Qué NO hay: velocidad/colocación del saque ni posición del restador en
Sackmann (tracking/charting no abierto): no se afirma nada sobre cómo
se sube p, solo el resultado en puntos.

Uso: python3 tennis/src/atp_first_serve.py [--refresh]
Salida: docs/data/atp_first_serve.json · Caché: tennis/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import argparse, csv, json, math, statistics, urllib.request
from collections import Counter, defaultdict
from datetime import date, timedelta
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


def slope(xs, ys):
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = sum((x - mx) ** 2 for x in xs)
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 3) if den else None


def finish(c):
    sv, fi = c["sv"], c["fi"]
    sec = sv - fi
    return {"serve_pts": sv, "first_pct": round(fi / sv, 4) if sv else None,
            "first_won_pct": round(c["fw"] / fi, 4) if fi else None,
            "second_won_pct": round(c["sw"] / sec, 4) if sec else None,
            "overall_won_pct": round((c["fw"] + c["sw"]) / sv, 4) if sv else None,
            "ace_pct": round(c["ace"] / sv, 4) if sv else None,
            "df_pct_of_second": round(c["df"] / sec, 4) if sec else None}


def add(c, r, side):
    c["sv"] += num(r[f"{side}_svpt"]); c["fi"] += num(r[f"{side}_1stIn"])
    c["fw"] += num(r[f"{side}_1stWon"]); c["sw"] += num(r[f"{side}_2ndWon"])
    c["ace"] += num(r[f"{side}_ace"]); c["df"] += num(r[f"{side}_df"])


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
    cd = date(int(cutoff[:4]), int(cutoff[4:6]), int(cutoff[6:]))
    recent_from = (cd - timedelta(days=365)).strftime("%Y%m%d")

    league, by_surface, by_year = Counter(), defaultdict(Counter), defaultdict(Counter)
    career, recent, season = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
    for r in matches:
        for side in "wl":
            name = r["winner_name"] if side == "w" else r["loser_name"]
            for c in (league, by_surface[r["surface"] or "Desconocida"],
                      by_year[r["tourney_date"][:4]], career[name],
                      season[(name, int(r["tourney_date"][:4]))]):
                add(c, r, side)
            if r["tourney_date"] >= recent_from:
                add(recent[name], r, side)
    lg = finish(league)
    gap = lg["first_won_pct"] - lg["second_won_pct"]
    breakeven = {
        "gap_first_vs_second": round(gap, 4),
        "value_plus_1pp_first_pct_if_w1_fixed": round(0.01 * gap, 4),
        "tolerable_w1_drop_for_plus_1pp": round(-0.01 * gap / (lg["first_pct"] + 0.01), 4),
        "note": "total = p*W1+(1-p)*W2. +1 pp de p con W1 fijo suma "
                "0.01*(W1-W2) al total; W1 puede caer hasta lo indicado "
                "(en fracción) antes de que el cambio deje de compensar.",
    }
    qual = [{"player": n, **finish(c)} for n, c in career.items() if c["sv"] >= 5000]
    qual.sort(key=lambda r: -r["overall_won_pct"])
    by_p = sorted(qual, key=lambda r: r["first_pct"])
    quintiles = []
    for i in range(5):
        g = by_p[i * len(by_p) // 5:(i + 1) * len(by_p) // 5]
        quintiles.append({"quintile": i + 1, "players": len(g),
                          **{k: round(statistics.mean(x[k] for x in g), 4)
                             for k in ("first_pct", "first_won_pct", "second_won_pct",
                                       "overall_won_pct", "ace_pct")}})
    # intra-jugador: temporadas consecutivas 1,500+
    seasons = defaultdict(list)
    for (name, year), c in season.items():
        if c["sv"] >= 1500:
            seasons[name].append((year, finish(c)))
    deltas = []
    for name, ss in seasons.items():
        ss.sort()
        for (y1, a), (y2, b) in zip(ss, ss[1:]):
            if y2 == y1 + 1:
                deltas.append((b["first_pct"] - a["first_pct"],
                               b["first_won_pct"] - a["first_won_pct"],
                               b["overall_won_pct"] - a["overall_won_pct"],
                               b["second_won_pct"] - a["second_won_pct"]))
    within = {"pairs": len(deltas),
              "corr_dp_dw1": corr([d[0] for d in deltas], [d[1] for d in deltas]),
              "corr_dp_doverall": corr([d[0] for d in deltas], [d[2] for d in deltas]),
              "corr_dp_dw2": corr([d[0] for d in deltas], [d[3] for d in deltas]),
              "slope_dw1_on_dp": slope([d[0] for d in deltas], [d[1] for d in deltas]),
              "slope_doverall_on_dp": slope([d[0] for d in deltas], [d[2] for d in deltas])}
    recent_q = [{"player": n, **finish(c)} for n, c in recent.items() if c["sv"] >= 1500]
    recent_q.sort(key=lambda r: -r["overall_won_pct"])
    out = {
        "meta": {
            "source": "Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0",
            "sources_used": sorted(sources), "matches": len(matches),
            "skipped_walkover_or_no_stats": skipped,
            "cutoff": f"{cutoff[:4]}-{cutoff[4:6]}-{cutoff[6:]}",
            "recent_from": f"{recent_from[:4]}-{recent_from[4:6]}-{recent_from[6:]}",
            "tracking": "SIN DATOS de velocidad/colocación del saque ni posición "
                        "del restador en Sackmann: solo resultado del punto.",
            "definition": "p=1stIn/svpt; W1=1stWon/1stIn; W2=2ndWon/(svpt-1stIn) "
                          "con dobles incluidas; total=p*W1+(1-p)*W2.",
        },
        "league": lg, "breakeven": breakeven,
        "by_surface": [{"surface": k, **finish(c)} for k, c in
                       sorted(by_surface.items(), key=lambda kv: -kv[1]["sv"])],
        "by_year": [{"year": int(k), **finish(c)} for k, c in sorted(by_year.items())],
        "qualified_min5000": qual,
        "cross_player_corr": {
            "players": len(qual),
            "first_pct_vs_first_won": corr([r["first_pct"] for r in qual],
                                           [r["first_won_pct"] for r in qual]),
            "first_pct_vs_overall": corr([r["first_pct"] for r in qual],
                                         [r["overall_won_pct"] for r in qual]),
            "first_won_vs_overall": corr([r["first_won_pct"] for r in qual],
                                         [r["overall_won_pct"] for r in qual])},
        "quintiles_by_first_pct": quintiles,
        "within_player_seasons": within,
        "recent365_min1500": recent_q,
        "highest_first_pct_min5000": sorted(qual, key=lambda r: -r["first_pct"])[:15],
        "lowest_first_pct_min5000": sorted(qual, key=lambda r: r["first_pct"])[:15],
    }
    dest = REPO / "docs" / "data" / "atp_first_serve.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK {dest.name}: {len(matches)} partidos, corte {out['meta']['cutoff']}, "
          f"liga p={lg['first_pct']} W1={lg['first_won_pct']} W2={lg['second_won_pct']} "
          f"total={lg['overall_won_pct']}")
    print("Breakeven:", breakeven)
    print("Quintiles:", quintiles)
    print("Intra-jugador:", within)
    print("Reciente top:", [(r["player"], r["overall_won_pct"], r["first_pct"])
                            for r in recent_q[:6]])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
