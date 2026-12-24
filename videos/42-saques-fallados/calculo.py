"""¿Por qué fallan tantos saques? Valor esperado de un saque suave y de uno fuerte en voleibol. Los porcentajes son un ejemplo, no datos medidos."""
import json
from pathlib import Path

suave = dict(saque="Suave", falla=5, gana_de_los_que_entran=35)
fuerte = dict(saque="Fuerte", falla=20, gana_de_los_que_entran=45)
for s in (suave, fuerte):
    s["entran"] = 100 - s["falla"]
    s["puntos_por_100"] = round(s["entran"] * s["gana_de_los_que_entran"] / 100, 2)
minimo = 100 * suave["puntos_por_100"] / fuerte["entran"]
sens = [dict(gana_de_los_que_entran=g, puntos_por_100=round(fuerte["entran"] * g / 100, 1), conviene=fuerte["entran"] * g / 100 > suave["puntos_por_100"]) for g in (35, 40, 42, 45, 50)]
sal = dict(pieza="¿Por qué fallan tantos saques?", tipo="Modelo propio con números de ejemplo", regla="FIVB 2025-2028, regla 6.1: cada jugada da un punto", saques=[suave, fuerte], minimo_para_que_convenga=round(minimo, 1), sensibilidad=sens)
Path(__file__).with_name("resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
assert (round(suave["puntos_por_100"]), round(fuerte["puntos_por_100"]), fuerte["falla"] / suave["falla"]) == (33, 36, 4)
print("Todas las cifras del video coinciden", round(minimo, 1))
