"""El global de la final femenil del Apertura 2026, gol por gol. Entrada: goles.json, con el orden de los goles según la prensa citada."""
import json
from pathlib import Path

AQUI = Path(__file__).parent
E = json.loads((AQUI / "goles.json").read_text(encoding="utf-8"))
g, pasos = {"América": 0, "Rayadas": 0}, []
for x in E["goles"]:
    g[x["equipo"]] += 1
    pasos.append(dict(partido=x["partido"], anota=x["anota"], equipo=x["equipo"], global_america=g["América"], global_rayadas=g["Rayadas"]))
a, r = E["asistencia"]["vuelta"], E["asistencia"]["record_anterior"]
sal = dict(pieza=E["pieza"], goles=len(pasos), final=g, pasos=pasos, asistencia=E["asistencia"], aumento=a - r, aumento_pct=round(100 * (a / r - 1), 1), fuentes=E["fuentes"], licencia=E["licencia"])
(AQUI / "resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
ruta = [(p["global_america"], p["global_rayadas"]) for p in pasos]
assert len(pasos) == 12 and ruta[-1] == (7, 5)
assert ruta[1] == (0, 2) and ruta[5] == (4, 2) and ruta[6] == (5, 2) and ruta[9] == (5, 5)
assert a > 74000 and a > r
print("Todas las cifras del video coinciden: 7 a 5")
