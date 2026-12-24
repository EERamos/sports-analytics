"""México en los Grand Slam: partidos de singles del cuadro principal, 1993 a 2026. Entrada: partidos.json (Wikipedia, CC BY-SA 4.0)."""
import json
from pathlib import Path

A = Path(__file__).parent
E = json.loads((A / "partidos.json").read_text(encoding="utf-8"))
P = E["partidos"]
H = [p for p in P if p["cuadro"] == "hombres"]
W = [p for p in P if p["cuadro"] == "mujeres" and p["anio"] >= 2020]
ult = [p for p in H if p["gano"]][-1]
despues = [p for p in H if p["anio"] > ult["anio"]]
sal = dict(pieza="México en los Grand Slam", fuente=E["fuente"], licencia=E["licencia"], hombres=dict(ultimo_triunfo=ult, desde_entonces=despues),
           mujeres_desde_2020=dict(triunfos=[p for p in W if p["gano"]], derrotas=[p for p in W if not p["gano"]]))
(A / "resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
g = [p["mexicano"] for p in W if p["gano"]]
assert (ult["anio"], ult["torneo"], ult["mexicano"]) == (1993, "Wimbledon", "Luis Herrera")
assert len(despues) == 6 and not any(p["gano"] for p in despues)
assert len(g) == 6 and g.count("Renata Zarazúa") == 5
z = [p for p in W if p["anio"] == 2026]
assert len(z) == 4 and all(p["ronda"] == 1 and not p["gano"] and p["mexicano"] == "Renata Zarazúa" for p in z)
print("Todas las cifras del video coinciden")
