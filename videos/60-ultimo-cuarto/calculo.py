"""¿A qué minuto caen los goles? Clausura 2026 de Liga MX y Mundial 2026, sin prórrogas. Entrada: los dos CSV de esta carpeta."""
import csv
import json
from collections import Counter
from pathlib import Path

A = Path(__file__).parent
TRAMOS = ["1 a 15", "16 a 30", "31 a 45", "46 a 60", "61 a 75", "76 a 90"]


def minutos(archivo: str) -> list[tuple[int, int]]:
    """«90+5» se vuelve (90, 5)."""
    with (A / archivo).open(encoding="utf-8") as f:
        partes = [g["minuto"].split("+") for g in csv.DictReader(f)]
    return [(int(p[0]), int(p[1]) if len(p) > 1 else 0) for p in partes]


def cuenta(M: list[tuple[int, int]]) -> dict:
    M = [m for m in M if m[0] <= 90]
    agregado = {fin: sum(m[0] == fin and m[1] > 0 for m in M) for fin in (45, 90)}
    c = Counter((m[0] - 1) // 15 for m in M if not (m[0] in agregado and m[1]))
    ultimo, n = c[5] + agregado[90], len(M)
    return dict(goles=n, tramos={t: c[i] for i, t in enumerate(TRAMOS)}, agregado_primer_tiempo=agregado[45], agregado_final=agregado[90], ultimo_con_agregado=ultimo,
                ultimo_pct=round(100 * ultimo / n, 1), agregado_final_uno_de_cada=round(n / agregado[90], 1), de_mas=round(ultimo - (n - ultimo) / 5))


sal = dict(pieza="El último cuarto de hora no dura quince minutos", liga_mx=cuenta(minutos("liga_mx_clausura_2026.csv")), mundial=cuenta(minutos("mundial_2026_minutos.csv")))
(A / "resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
L, W = sal["liga_mx"], sal["mundial"]
print(L, W, sep="\n")
assert (L["goles"], L["ultimo_con_agregado"], L["agregado_final"], L["tramos"]["76 a 90"], L["tramos"]["31 a 45"], L["de_mas"]) == (419, 103, 34, 69, 66, 40)
assert (W["goles"], W["agregado_final"], W["de_mas"]) == (300, 34, 37)
print("Todas las cifras del video coinciden")
