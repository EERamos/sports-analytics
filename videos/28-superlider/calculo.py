"""¿Hay maldición del superlíder? Liga MX, Apertura 2010 a Apertura 2026. Entrada: torneos.json, un renglón por torneo (openfootball, CC0, y Wikipedia, CC BY-SA 4.0)."""
import json
from collections import Counter
from pathlib import Path

A = Path(__file__).parent
E = json.loads((A / "torneos.json").read_text(encoding="utf-8"))
T = E["torneos"]
c = Counter(t["puesto_campeon"] for t in T)
fin = sum(t["lider_en_final"] for t in T)
sal = dict(pieza="La maldición del superlíder", fuente=E["fuente"], licencia=E["licencia"], version=E["version"], torneos=len(T), lider_campeon=c[1], lider_en_final=fin, lider_pierde_final=fin - c[1],
           campeon_por_puesto={str(k): c[k] for k in range(1, 9)}, detalle=T)
(A / "resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
print(sal["campeon_por_puesto"], sum(c.values()))
assert (len(T), c[1], fin, fin - c[1], c[2], c[8]) == (32, 8, 19, 11, 10, 4) and sum(c.values()) == 32
print("Todas las cifras del video coinciden")
