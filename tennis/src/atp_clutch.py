#!/usr/bin/env python3
"""
Tenis ATP: clutch — tiebreaks, break points y sets decisivos.

Datos: Jeff Sackmann / Tennis Abstract, dataset ATP, CC BY-NC-SA 4.0
(atribución, no comercial, compartir igual). Mismo origen y caché que
las piezas 6 y 10 (original 404 en wave 3; espejo de archivo).

Método (propio, declarado)
--------------------------
- Partidos tour-level 2015-2026, walkovers fuera (W/O, DEF); retiros
  cuentan como jugados pero su marcador parcial solo aporta los sets
  completados que parsean (7-6/6-7 para tiebreak).
- Tiebreak: set 7-6 o 6-7 en el marcador (el dataset no da puntos del
  tiebreak, solo el set). % ganado, mínimo 60 tiebreaks para el ranking.
- Break points: bpSaved/bpFaced al saque y conversión al resto
  (1 - bpSaved_rival/bpFaced_rival). La comparación honesta no es el %
  bruto (quien saca mejor salva más por construcción) sino el DELTA
  contra su propio % de puntos ganados al saque: salvar break points
  por encima de tu nivel normal de saque. Mínimo 300 enfrentados.
- Set decisivo: partido que llega al último set posible (3º en best-of-3,
  5º en best-of-5); % ganado, mínimo 40.
- Shrinkage: cada % lleva también estimación encogida hacia la media de
  la liga con prior de 50 observaciones (tiebreak/decisivo) — el ranking
  principal ordena por el % bruto con mínimo, y se muestra el encogido.
- Split-half: correlación entre la primera y la segunda mitad de la
  ventana (por fecha) del % de tiebreak y del delta de break points,
  para quien cualifica en ambas: ¿el clutch persiste o es ruido?

Límites: el marcador no dice quién sacaba en cada punto del tiebreak ni
el contexto (rival, superficie se agregan); break point salvado mezcla
saque y resto del rival. Ventana desde 2015: Federer/Nadal parciales.

Uso: python3 tennis/src/atp_clutch.py [--refresh]
Salida: docs/data/atp_clutch.json · Caché: tennis/cache/ (gitignored)
Solo biblioteca estándar.
"""
from __future__ import annotations
import argparse, csv, io, json, math, re, statistics, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "tennis" / "cache"
ORIGINAL = "https://raw.githubusercontent.com/JeffSackmann/tennis_atp/master"
ARCHIVE = "https://raw.githubusercontent.com/Aneeshers/tennis-sackmann-archive/main/atp"
YEARS = list(range(2015, 2027))
SET_RE = re.compile(r"^(\d+)-(\d+)(?:\((\d+)\))?$")


def fetch_year(year: int, refresh: bool) -> tuple[str, str]:
    dest = CACHE / f"atp_matches_{year}.csv"
    src_file = CACHE / f"atp_matches_{year}.source.txt"
    if dest.exists() and src_file.exists() and not refresh:
        return dest.read_text(encoding="utf-8"), src_file.read_text().strip()
    CACHE.mkdir(parents=True, exist_ok=True)
    errors = []
    for base, label in ((ORIGINAL, "original JeffSackmann/tennis_atp"),
                        (ARCHIVE, "espejo Aneeshers/tennis-sackmann-archive")):
        try:
            req = urllib.request.Request(f"{base}/atp_matches_{year}.csv",
                                         headers={"User-Agent": "sports-analytics/0.1"})
            with urllib.request.urlopen(req, timeout=60) as r:
                text = r.read().decode("utf-8")
            dest.write_text(text, encoding="utf-8")
            src_file.write_text(label, encoding="utf-8")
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


def shrink(wins, n, prior_mean, prior_n=50):
    return round((wins + prior_mean * prior_n) / (n + prior_n), 3) if n else None


def main() -> int:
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
            matches.append(r)
    matches.sort(key=lambda r: (r["tourney_date"], r["tourney_id"], num(r["match_num"])))
    cutoff = max(r["tourney_date"] for r in matches)
    half = len(matches) // 2

    # P[mitad][jugador] contadores; mitad 2 = todo (para rankings)
    P = [defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)]
    tb_total = dec_total = 0
    for idx, r in enumerate(matches):
        halves = (0 if idx < half else 1, 2)
        w, l = r["winner_name"], r["loser_name"]
        sets = []
        for tok in (r["score"] or "").split():
            m = SET_RE.match(tok)
            if m:
                sets.append((int(m.group(1)), int(m.group(2))))
        best_of = num(r["best_of"]) or 3
        for h in halves:
            for name in (w, l):
                P[h][name]["matches"] += 1
            P[h][w]["wins"] += 1
            for a, b in sets:
                if {a, b} == {7, 6}:
                    P[h][w]["tb"] += 1; P[h][l]["tb"] += 1
                    P[h][w if a > b else l]["tb_w"] += 1
                P[h][w]["sets"] += 1; P[h][l]["sets"] += 1
                P[h][w if a > b else l]["sets_w"] += 1
            if len(sets) == best_of and best_of >= 3:
                P[h][w]["dec"] += 1; P[h][l]["dec"] += 1
                P[h][w]["dec_w"] += 1
            for pre, name, opp in (("w", w, l), ("l", l, w)):
                c = P[h][name]
                c["bp_saved"] += num(r[f"{pre}_bpSaved"])
                c["bp_faced"] += num(r[f"{pre}_bpFaced"])
                c["svpt"] += num(r[f"{pre}_svpt"])
                c["sv_won"] += num(r[f"{pre}_1stWon"]) + num(r[f"{pre}_2ndWon"])
                o = "l" if pre == "w" else "w"
                c["bp_chances"] += num(r[f"{o}_bpFaced"])
                c["bp_converted"] += num(r[f"{o}_bpFaced"]) - num(r[f"{o}_bpSaved"])
        tb_total += sum(1 for a, b in sets if {a, b} == {7, 6})
        dec_total += int(len(sets) == best_of and best_of >= 3)

    allp = P[2]
    league_tb = sum(c["tb_w"] for c in allp.values()) / max(1, sum(c["tb"] for c in allp.values()))
    league_dec = sum(c["dec_w"] for c in allp.values()) / max(1, sum(c["dec"] for c in allp.values()))
    league_bp_save = (sum(c["bp_saved"] for c in allp.values()) /
                      max(1, sum(c["bp_faced"] for c in allp.values())))
    league_serve = (sum(c["sv_won"] for c in allp.values()) /
                    max(1, sum(c["svpt"] for c in allp.values())))

    def row(name, c):
        return {
            "player": name, "matches": c["matches"], "wins": c["wins"],
            "tb": c["tb"], "tb_w": c["tb_w"],
            "tb_pct": round(c["tb_w"] / c["tb"], 3) if c["tb"] else None,
            "tb_pct_shrunk": shrink(c["tb_w"], c["tb"], league_tb),
            "bp_faced": c["bp_faced"], "bp_saved": c["bp_saved"],
            "bp_save_pct": round(c["bp_saved"] / c["bp_faced"], 3) if c["bp_faced"] else None,
            "serve_pct": round(c["sv_won"] / c["svpt"], 3) if c["svpt"] else None,
            "bp_delta": round(c["bp_saved"] / c["bp_faced"] - c["sv_won"] / c["svpt"], 3)
                        if c["bp_faced"] and c["svpt"] else None,
            "bp_chances": c["bp_chances"],
            "bp_conv_pct": round(c["bp_converted"] / c["bp_chances"], 3) if c["bp_chances"] else None,
            "dec": c["dec"], "dec_w": c["dec_w"],
            "dec_pct": round(c["dec_w"] / c["dec"], 3) if c["dec"] else None,
            "dec_pct_shrunk": shrink(c["dec_w"], c["dec"], league_dec),
        }

    players = [row(n, c) for n, c in allp.items()]
    tb_rank = sorted([p for p in players if p["tb"] >= 60],
                     key=lambda p: -p["tb_pct"])
    bp_rank = sorted([p for p in players if p["bp_faced"] >= 300],
                     key=lambda p: -p["bp_save_pct"])
    bp_delta_rank = sorted([p for p in players if p["bp_faced"] >= 500],
                           key=lambda p: -p["bp_delta"])
    dec_rank = sorted([p for p in players if p["dec"] >= 40],
                      key=lambda p: -p["dec_pct"])

    # Split-half persistence
    def split_corr(key_fn, min_n, count_key):
        xs, ys = [], []
        for name in allp:
            c0, c1 = P[0][name], P[1][name]
            if c0[count_key] >= min_n and c1[count_key] >= min_n:
                v0, v1 = key_fn(c0), key_fn(c1)
                if v0 is not None and v1 is not None:
                    xs.append(v0); ys.append(v1)
        return {"n_players": len(xs), "corr": corr(xs, ys)}

    split_tb = split_corr(lambda c: c["tb_w"] / c["tb"] if c["tb"] else None, 30, "tb")
    split_bp = split_corr(
        lambda c: (c["bp_saved"] / c["bp_faced"] - c["sv_won"] / c["svpt"])
        if c["bp_faced"] and c["svpt"] else None, 200, "bp_faced")
    split_dec = split_corr(lambda c: c["dec_w"] / c["dec"] if c["dec"] else None, 20, "dec")

    out = {
        "meta": {
            "source": "Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0",
            "source_used": sorted(sources), "matches": len(matches),
            "cutoff_tourney_date": cutoff, "window": "2015-2026 (corte en datos)",
            "tiebreak_sets": tb_total, "deciding_set_matches": dec_total,
            "league": {"tb_pct": round(league_tb, 3), "dec_pct": round(league_dec, 3),
                       "bp_save_pct": round(league_bp_save, 3),
                       "serve_pct": round(league_serve, 3)},
            "split_half": {"tiebreak_pct": split_tb, "bp_delta": split_bp,
                           "deciding_pct": split_dec},
            "note": "Tiebreak = set 7-6/6-7 del marcador; delta BP = % salvado "
                    "menos % puntos ganados al saque propio.",
        },
        "tiebreak_ranking_min60": tb_rank[:25],
        "bp_save_ranking_min300": bp_rank[:25],
        "bp_delta_ranking_min500": bp_delta_rank[:25],
        "deciding_ranking_min40": dec_rank[:25],
        "players_min20_matches": sorted([p for p in players if p["matches"] >= 20],
                                        key=lambda p: -(p["tb_pct"] or 0)),
    }
    dest = REPO / "docs" / "data" / "atp_clutch.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK {dest.name}: {len(matches)} partidos, corte {cutoff}, "
          f"{tb_total} tiebreaks, {dec_total} sets decisivos")
    print("Liga:", out["meta"]["league"], "split-half:", out["meta"]["split_half"])
    for label, rank, fmt in (
            ("TB%", tb_rank, lambda p: f"{p['tb_pct']:.1%} ({p['tb_w']}/{p['tb']})"),
            ("BP save%", bp_rank, lambda p: f"{p['bp_save_pct']:.1%} delta {p['bp_delta']:+.3f}"),
            ("BP delta", bp_delta_rank, lambda p: f"{p['bp_delta']:+.3f} (save {p['bp_save_pct']:.1%}, saque {p['serve_pct']:.1%})"),
            ("Decisivo%", dec_rank, lambda p: f"{p['dec_pct']:.1%} ({p['dec_w']}/{p['dec']})")):
        print(label, "·", " | ".join(f"{p['player']} {fmt(p)}" for p in rank[:6]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
