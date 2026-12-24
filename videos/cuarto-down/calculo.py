"""Cuarto down: qué hacen los equipos y qué les sale. Entrada: corte.json, la foto de datos con la que se hizo el video (13 de diciembre de 2026)."""
import json
from pathlib import Path

A = Path(__file__).parent
E = json.loads((A / "corte.json").read_text(encoding="utf-8"))
F = [dict(faltan=r["yards_to_go"], decisiones=r["decisions"], van=r["go"], van_pct=round(100 * r["go"] / r["decisions"], 1), lo_logran=r["converted"], lo_logran_pct=round(100 * r["converted"] / r["go"], 1)) for r in E["cuarto_down"]]
v, c, d = (sum(r[k] for r in F) for k in ("van", "lo_logran", "decisiones"))
sal = dict(pieza="Cuarto down: ¿jugársela o patear?", corte=E["corte"], partidos=E["partidos"], fuente=E["fuente"], filas=F, total=dict(decisiones=d, van=v, van_pct=round(100 * v / d, 1), lo_logran=c, lo_logran_pct=round(100 * c / v, 1)))
(A / "resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
print(sal["total"], [r["lo_logran_pct"] for r in F])
assert (c, v, sal["total"]["lo_logran_pct"]) == (314, 578, 54.3) and [r["lo_logran_pct"] for r in F[:3]] == [67.9, 58.9, 44.8]
print("Las cifras coinciden con el video")
