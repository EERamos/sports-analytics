"""La revancha en cuatro días: ¿repite el que ganó la primera? NBA, temporada regular, 1993-94 a 2025-26. Requiere pandas y pyarrow.

Uso: python calculo.py [CARPETA]   (sin carpeta, descarga a memoria). Fuente: hoopR (SportsDataverse), CC BY 4.0 sobre la compilación, fijada por commit.
"""
import io
import json
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

V = "82b5cf01bff6820a4e71b7b3dda627d385c613a1"
RAW = "https://raw.githubusercontent.com"
CACHE = Path(sys.argv[1]) if len(sys.argv) > 1 else None


def lee(y):
    u = f"{RAW}/sportsdataverse/hoopR-nba-data/{V}/nba/schedules/parquet/nba_schedule_{y}.parquet"
    p = CACHE / re.sub(r"\W+", "_", u[len(RAW):]) if CACHE else None
    b = p.read_bytes() if p and p.exists() else urllib.request.urlopen(u, timeout=60).read()
    if p and not p.exists():
        p.write_bytes(b)
    return pd.read_parquet(io.BytesIO(b))


C = ["id", "game_date", "season", "season_type", "status_type_completed", "notes_headline", "home_name", "away_name", "home_score", "away_score"]
with ThreadPoolExecutor(12) as ex:
    g = pd.concat([f.reindex(columns=C) for f in ex.map(lee, range(1994, 2028))], ignore_index=True)
for c in ("season", "season_type", "home_score", "away_score"):
    g[c] = pd.to_numeric(g[c], errors="coerce")
g = g[(g.status_type_completed.astype(str) == "True") & (g.home_score > 0) & g.season_type.isin([2, 3, 5])]
n = pd.concat([g.home_name, g.away_name]).value_counts()  # fuera el Juego de Estrellas y equipos especiales
g = g[g.home_name.map(n).gt(100) & g.away_name.map(n).gt(100)]
g = g[~(g.season_type.eq(2) & g.notes_headline.astype(str).str.contains("Championship"))]  # la final de la Copa no cuenta en la tabla
g = g[g.season_type.eq(2) & (g.season < 2027)].assign(d=lambda v: pd.to_datetime(v.game_date))
x = pd.concat([g.assign(t=g.home_name, o=g.away_name, m=g.home_score - g.away_score, casa=1), g.assign(t=g.away_name, o=g.home_name, m=g.away_score - g.home_score, casa=0)])
x = x.sort_values(["season", "t", "o", "d", "id"])
k = x.groupby(["season", "t", "o"])
x = x.assign(pm=k.m.shift(), pd_=k.d.shift(), pc=k.casa.shift())
u = x[(x.d - x.pd_).dt.days.le(4) & (x.pm > 0)]  # una fila por pareja, vista desde quien ganó la primera
tasa = lambda z: dict(repite=int((z.m > 0).sum()), de=len(z), pct=round(100 * float((z.m > 0).mean()), 1))
sal = dict(pieza="La revancha en cuatro días", fuente="hoopR (SportsDataverse)", licencia="CC BY 4.0 sobre la compilación", version=V, periodo="1993-94 a 2025-26, temporada regular",
           todas=tasa(u), misma_cancha=tasa(u[u.casa == u.pc]), cambia_cancha=tasa(u[u.casa != u.pc]), tras_ganar_por_20=tasa(u[u.pm >= 20]),
           margen_promedio=dict(primera=round(float(u.pm.mean()), 1), segunda=round(float(u.m.mean()), 1)))
s = u[(u.season == 2025) & (u.t == "Spurs") & (u.o == "Pacers")].iloc[0]
sal["spurs_paris_2025"] = dict(primera=int(s.pm), segunda=int(s.m))
Path(__file__).with_name("resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(sal, ensure_ascii=False))
assert (sal["todas"]["repite"], sal["todas"]["de"]) == (816, 1496) and sal["spurs_paris_2025"] == dict(primera=30, segunda=-38)
print("Todas las cifras del video coinciden")
