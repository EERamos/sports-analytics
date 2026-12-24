"""México de local en la Serie del Caribe, 1971 a 2026. Entrada: ediciones.json (Wikipedia, CC BY-SA 4.0)."""
import json
from pathlib import Path

A = Path(__file__).parent
E = json.loads((A / "ediciones.json").read_text(encoding="utf-8"))
D = [x for x in E["ediciones"] if x["anio"] >= 1971]
casa, fuera = [x for x in D if x["sede"] == "MEX"], [x for x in D if x["sede"] != "MEX"]
g = lambda L: [x["anio"] for x in L if x["campeon"] == "MEX"]
primero = min(g(casa))
sal = dict(pieza="México de local en la Serie del Caribe", fuente=E["fuente"], licencia=E["licencia"], en_casa=dict(torneos=len(casa), titulos=g(casa)), fuera=dict(torneos=len(fuera), titulos=g(fuera)),
           sedes_antes_del_primero=[x["anio"] for x in casa if x["anio"] < primero], primer_titulo_en_casa=primero,
           otros_en_casa={p: dict(torneos=sum(x["sede"] == p for x in D), titulos=sum(x["sede"] == x["campeon"] == p for x in D)) for p in ("DOM", "PRI", "VEN", "PAN")}, sedes_mexico=casa)
(A / "resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
assert (len(g(casa)), len(casa), len(g(fuera)), len(fuera)) == (3, 18, 7, 37)
assert len(sal["sedes_antes_del_primero"]) == 10 and primero == 2005
print("Todas las cifras del video coinciden")
