#!/usr/bin/env python3
"""
Tenis ATP: atacar el segundo saque (y defender el propio).

Datos: Jeff Sackmann / Tennis Abstract, dataset ATP, CC BY-NC-SA 4.0
(atribución, no comercial, compartir igual). Misma caché que piezas 6/10/14.

Qué NO hay: Sackmann no trae posición del restador, velocidad ni
colocación del saque (eso es tracking/charting de pago o parcial). Por
tanto esta pieza NO afirma nada sobre posición de resto: mide el
resultado del punto de segundo saque, que es lo que el dato abierto sí
sostiene. La metodología de posición queda rotulada como bloqueada.

Método (propio, declarado)
--------------------------
- Partidos tour-level 2015-2026, walkovers fuera. Solo partidos con
  estadísticas de saque completas para ambos (svpt>0).
- Puntos de segundo saque del sacador = svpt - 1stIn (incluye dobles
  faltas: una doble falta ES un punto de segundo saque perdido).
  % ganado al segundo = 2ndWon / (svpt - 1stIn). % de dobles faltas
  sobre puntos de segundo = df / (svpt - 1stIn).
- Ataque al resto = 1 - % ganado al segundo del rival, agregado sobre
  todos los rivales enfrentados. Mínimos: 1,500 puntos de segundo
  propios (defensa) / enfrentados (ataque) en la ventana; ranking
  reciente: últimos 365 días de datos, mínimo 400.
- Por superficie (liga): 1er %, % ganado con 1º/2º, DF% y ataque medio.
- Trade-off riesgo: correlación entre DF% y % ganado al segundo entre
  jugadores cualificados (¿quien arriesga más, gana más?).
- Persistencia split-half (mitades por fecha) del ataque y de la
  defensa al segundo, como en la pieza clutch.
- Shrinkage hacia la media de liga con prior de 300 puntos en el JSON.

Límites: sin ajuste por rival (atacar a Isner no es atacar a un
terrícola); la superficie mezcla torneos; ventana desde 2015 deja
parciales a Federer/Nadal; el % al segundo mezcla saque y rally.

Uso: python3 tennis/src/atp_second_serve.py [--refresh]
Salida: docs/data/atp_second_serve.json · Caché: tennis/cache/ (gitignored)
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


def shrink(won, n, league, prior=300):
    return round((won + prior * league) / (n + prior), 4)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    rows, sources = [], set()
    for y in YEARS:
        text, label = fetch_year(y, args.refresh); sources.add(label)
        rows.extend(csv.DictReader(text.splitlines()))
    matches, skipped = [], 0
    for r in rows:
        if "W/O" in (r["score"] or "") or "DEF" in (r["score"] or ""):
            skipped += 1; continue
        if num(r["w_svpt"]) == 0 or num(r["l_svpt"]) == 0:
            skipped += 1; continue
        matches.append(r)
    dates = [r["tourney_date"] for r in matches]
    cutoff = max(dates)
    cutoff_d = date(int(cutoff[:4]), int(cutoff[4:6]), int(cutoff[6:]))
    recent_from = (cutoff_d - timedelta(days=365)).strftime("%Y%m%d")
    mid_date = sorted(dates)[len(dates) // 2]

    # Contadores por jugador: defensa (propio 2º) y ataque (2º rival)
    def blank():
        return Counter()
    career, recent, halves = defaultdict(blank), defaultdict(blank), [defaultdict(blank), defaultdict(blank)]
    league, by_surface, by_year = Counter(), defaultdict(Counter), defaultdict(Counter)
    for r in matches:
        surf = r["surface"] or "Desconocida"
        for side, opp in (("w", "l"), ("l", "w")):
            name = r["winner_name" if side=="w" else "loser_name"]
            svpt, first_in = num(r[f"{side}_svpt"]), num(r[f"{side}_1stIn"])
            second_pts = svpt - first_in
            if second_pts <= 0:
                continue
            won2, df = num(r[f"{side}_2ndWon"]), num(r[f"{side}_df"])
            won1 = num(r[f"{side}_1stWon"])
            for store in (career[name],):
                store["second_pts"] += second_pts; store["second_won"] += won2
                store["df"] += df; store["svpt"] += svpt; store["first_in"] += first_in
                store["first_won"] += won1; store["matches"] += 1
                store["ace"] += num(r[f"{side}_ace"])
            if r["tourney_date"] >= recent_from:
                s = recent[name]
                s["second_pts"] += second_pts; s["second_won"] += won2; s["df"] += df
                s["svpt"] += svpt; s["first_in"] += first_in; s["first_won"] += won1; s["matches"] += 1
            h = halves[0 if r["tourney_date"] < mid_date else 1][name]
            h["second_pts"] += second_pts; h["second_won"] += won2
            # ataque: puntos de segundo del rival vistos por este jugador
            o_svpt, o_first = num(r[f"{opp}_svpt"]), num(r[f"{opp}_1stIn"])
            o_second = o_svpt - o_first
            if o_second > 0:
                career[name]["opp_second_pts"] += o_second
                career[name]["opp_second_won_by_server"] += num(r[f"{opp}_2ndWon"])
                if r["tourney_date"] >= recent_from:
                    recent[name]["opp_second_pts"] += o_second
                    recent[name]["opp_second_won_by_server"] += num(r[f"{opp}_2ndWon"])
                h["opp_second_pts"] += o_second
                h["opp_second_won_by_server"] += num(r[f"{opp}_2ndWon"])
            for store in (league, by_surface[surf], by_year[r["tourney_date"][:4]]):
                store["svpt"] += svpt; store["first_in"] += first_in
                store["first_won"] += won1; store["second_pts"] += second_pts
                store["second_won"] += won2; store["df"] += df

    def league_row(c):
        return {"svpt": c["svpt"], "first_pct": round(c["first_in"] / c["svpt"], 4),
                "first_won_pct": round(c["first_won"] / c["first_in"], 4),
                "second_pts": c["second_pts"],
                "second_won_pct": round(c["second_won"] / c["second_pts"], 4),
                "return_vs_second_pct": round(1 - c["second_won"] / c["second_pts"], 4),
                "df_pct_of_second": round(c["df"] / c["second_pts"], 4)}
    lg = league_row(league)

    def player_rows(store, min_second, min_opp):
        out = []
        for name, c in store.items():
            if c["second_pts"] < min_second and c["opp_second_pts"] < min_opp:
                continue
            out.append({
                "player": name, "matches": c["matches"],
                "second_pts": c["second_pts"],
                "second_won_pct": round(c["second_won"] / c["second_pts"], 4) if c["second_pts"] else None,
                "second_won_shrunk": shrink(c["second_won"], c["second_pts"], lg["second_won_pct"]) if c["second_pts"] else None,
                "df_pct_of_second": round(c["df"] / c["second_pts"], 4) if c["second_pts"] else None,
                "first_pct": round(c["first_in"] / c["svpt"], 4) if c["svpt"] else None,
                "first_won_pct": round(c["first_won"] / c["first_in"], 4) if c["first_in"] else None,
                "opp_second_pts": c["opp_second_pts"],
                "return_vs_second_pct": round(1 - c["opp_second_won_by_server"] / c["opp_second_pts"], 4) if c["opp_second_pts"] else None,
                "return_vs_second_shrunk": shrink(c["opp_second_pts"] - c["opp_second_won_by_server"],
                                                  c["opp_second_pts"], lg["return_vs_second_pct"]) if c["opp_second_pts"] else None})
        return out

    career_rows = player_rows(career, 1500, 1500)
    defense = sorted([r for r in career_rows if r["second_pts"] >= 1500],
                     key=lambda r: -r["second_won_pct"])
    attack = sorted([r for r in career_rows if r["opp_second_pts"] >= 1500],
                    key=lambda r: -r["return_vs_second_pct"])
    recent_rows = player_rows(recent, 400, 400)
    attack_recent = sorted([r for r in recent_rows if r["opp_second_pts"] >= 400],
                           key=lambda r: -r["return_vs_second_pct"])[:15]
    defense_recent = sorted([r for r in recent_rows if r["second_pts"] >= 400],
                            key=lambda r: -r["second_won_pct"])[:15]

    qual = [r for r in defense]
    risk_corr = corr([r["df_pct_of_second"] for r in qual],
                     [r["second_won_pct"] for r in qual])
    # Persistencia split-half
    def persistence(key_num, key_den, invert, minimum=600):
        xs, ys = [], []
        for name in halves[0]:
            a, b = halves[0][name], halves[1].get(name)
            if not b or a[key_den] < minimum or b[key_den] < minimum:
                continue
            va = a[key_num] / a[key_den]; vb = b[key_num] / b[key_den]
            xs.append(1 - va if invert else va); ys.append(1 - vb if invert else vb)
        return {"r": corr(xs, ys), "players": len(xs), "min_per_half": minimum}
    persist_attack = persistence("opp_second_won_by_server", "opp_second_pts", True)
    persist_defense = persistence("second_won", "second_pts", False)

    out = {
        "meta": {"source": "Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0",
                 "sources_used": sorted(sources), "matches": len(matches),
                 "skipped_walkover_or_no_stats": skipped,
                 "cutoff": f"{cutoff[:4]}-{cutoff[4:6]}-{cutoff[6:]}",
                 "recent_from": f"{recent_from[:4]}-{recent_from[4:6]}-{recent_from[6:]}",
                 "return_position": "SIN DATOS: Sackmann no trae posición del restador; "
                                    "ninguna afirmación de posición en esta pieza."},
        "league": lg,
        "by_surface": [{"surface": k, **league_row(v)} for k, v in
                       sorted(by_surface.items(), key=lambda kv: -kv[1]["svpt"])],
        "by_year": [{"year": k, **league_row(v)} for k, v in sorted(by_year.items())],
        "defense_career_min1500": defense, "attack_career_min1500": attack,
        "attack_recent365_min400": attack_recent,
        "defense_recent365_min400": defense_recent,
        "risk_tradeoff": {"corr_df_pct_vs_second_won": risk_corr, "players": len(qual)},
        "persistence": {"attack": persist_attack, "defense": persist_defense,
                        "split_date": f"{mid_date[:4]}-{mid_date[4:6]}-{mid_date[6:]}"},
    }
    dest = REPO / "docs" / "data" / "atp_second_serve.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("liga", lg); print("superficie", out["by_surface"])
    print("ataque", [(r["player"], r["return_vs_second_pct"], r["opp_second_pts"]) for r in attack[:8]])
    print("defensa", [(r["player"], r["second_won_pct"], r["df_pct_of_second"]) for r in defense[:8]])
    print("ataque reciente", [(r["player"], r["return_vs_second_pct"]) for r in attack_recent[:8]])
    print("riesgo", out["risk_tradeoff"], "persistencia", out["persistence"])
    print(f"OK -> {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
