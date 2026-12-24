"""¿Por qué no se caen? Velocidad e inclinación en una curva plana. tan(ángulo) = v² / (g·r). Llanta delgada, sin alerones."""
import json
import math
from pathlib import Path

G = 9.81
v = lambda grados, r=100: 3.6 * math.sqrt(G * r * math.tan(math.radians(grados)))
F = [dict(inclinacion=a, velocidad_kmh=round(v(a)), empuje_en_pesos=round(math.tan(math.radians(a)), 2)) for a in (20, 30, 45, 55, 64)]
sal = dict(pieza="¿Por qué no se caen?", tipo="Modelo propio", radio_m=100, filas=F, otras_curvas=[dict(radio_m=r, a_45=round(v(45, r)), a_64=round(v(64, r))) for r in (50, 100, 200)])
Path(__file__).with_name("resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
print(F)
assert round(v(45)) == 113 and round(v(64)) == 161 and 2 < math.tan(math.radians(64)) < 2.1
print("Todas las cifras del video coinciden")
