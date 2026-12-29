"""¿Qué le pasa a un goleador al torneo siguiente? Liga MX, fase regular, Apertura 2023 a Apertura 2026. Entrada: goleo.csv, los primeros de cada tabla de goleo."""
import csv
import json
from collections import defaultdict
from pathlib import Path

A = Path(__file__).parent
T: dict[str, dict[str, int]] = defaultdict(dict)
CLUB: dict[tuple[str, str], str] = {}
with (A / "goleo.csv").open(encoding="utf-8") as f:
    for g in csv.DictReader(f):
        T[g["torneo"]][g["jugador"]] = int(g["goles"])
        CLUB[g["torneo"], g["jugador"]] = g["club"]
orden = list(T)
# None: no aparece en la tabla del torneo siguiente. La tabla omite a algunos de seis o siete goles, así que solo prueba que no llegó a ocho
casos = [dict(torneo=a, jugador=j, club=CLUB[a, j], goles=n, siguiente=T[b].get(j)) for a, b in zip(orden, orden[1:]) for j, n in T[a].items() if n >= 8]
altos, medios, otros = ([c for c in casos if c["goles"] in r] for r in (range(12, 99), (8, 9), (10, 11)))
previos = [n for t in orden[:-1] for n in T[t].values()]
sal = dict(pieza="¿Qué le pasa al goleador?", torneos=orden, maximo_antes=max(previos), rondon=T["A2026"]["Salomón Rondón"], doce_o_mas=dict(casos=len(altos), repiten=sum((c["siguiente"] or 0) >= 12 for c in altos), detalle=altos),
           ocho_o_nueve=dict(casos=len(medios), repiten=sum((c["siguiente"] or 0) >= 8 for c in medios), detalle=medios),
           diez_u_once=dict(casos=len(otros), en_letra="tres", quienes=", ".join(c["jugador"] for c in otros[:-1]) + " y " + otros[-1]["jugador"], detalle=otros))
(A / "resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
D, M = sal["doce_o_mas"], sal["ocho_o_nueve"]
print(D["repiten"], D["casos"], M["repiten"], M["casos"])
assert all(min(T[t].values()) < 8 for t in orden), "la tabla no alcanza para decir que alguien no llegó a ocho"
assert len(otros) == 3 and not any((c["siguiente"] or 0) >= 8 for c in otros)
assert (sal["rondon"], sal["maximo_antes"], D["repiten"], D["casos"], M["repiten"], M["casos"]) == (17, 14, 4, 9, 0, 23)
print("Todas las cifras del video coinciden")
