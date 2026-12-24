"""¿Con cuántos puntos pasas en la Champions? Tabla de la fase de liga, 2024-25 y 2025-26. Solo biblioteca estándar.

Uso: python calculo.py [CARPETA]   (sin carpeta, descarga a una temporal). Fuente: openfootball (CC0), fijada por commit.
"""
import json
import re
import sys
import tempfile
import urllib.request
from collections import defaultdict
from pathlib import Path

V = "abfaeddc2ee3d14f99ecc163c9ddb46cb4d67cef"
RAIZ = Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp())
LINEA = re.compile(r"^\s*(?:\d{1,2}[:.]\d{2}\s+)?(.+?)\s+v\s+(.+?)\s{2,}(\d+)-(\d+)(.*)$")
sal = dict(pieza="¿Con cuántos puntos pasas en la Champions?", fuente="openfootball", licencia="CC0 (dominio público)", version=V, temporadas={})
for t in ("2024-25", "2025-26"):
    p = RAIZ / t / "cl.txt"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(urllib.request.urlopen(f"https://raw.githubusercontent.com/openfootball/champions-league/{V}/{t}/cl.txt", timeout=60).read())
    T, liga = defaultdict(lambda: [0, 0, 0, 0]), False
    for l in p.read_text(encoding="utf-8").splitlines():
        if l.startswith("▪"):
            liga = l.startswith("▪ League")
        if not liga or " v " not in l or not (m := LINEA.match(l)):
            continue
        a, b = int(m[3]), int(m[4])
        for e, x, y in ((m[1], a, b), (m[2], b, a)):
            r = T[re.sub(r"\s*\([A-Z]{3}\)\s*$", "", e).strip()]
            r[0] += 3 * (x > y) + (x == y)
            r[1] += x - y
            r[2] += x
            r[3] += 1
    o = sorted(T.items(), key=lambda kv: (-kv[1][0], -kv[1][1], -kv[1][2]))
    assert len(o) == 36 and all(r[3] == 8 for _, r in o), (t, len(o))
    sal["temporadas"][t] = [dict(lugar=i, equipo=e, puntos=r[0], diferencia=r[1]) for i, (e, r) in enumerate(o, 1)]
P = {t: [x["puntos"] for x in F] for t, F in sal["temporadas"].items()}
sal["por_puntos"] = [dict(puntos=k, equipos=sum(p.count(k) for p in P.values()), directo=sum(p[:8].count(k) for p in P.values()), repechaje=sum(p[8:24].count(k) for p in P.values()), fuera=sum(p[24:].count(k) for p in P.values()))
                     for k in range(17, 7, -1)]
Path(__file__).with_name("resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
K = {x["puntos"]: x for x in sal["por_puntos"]}
assert K[16]["directo"] == K[16]["equipos"] > 0 and K[15]["directo"] == 0
assert K[12]["fuera"] == 0 and K[11]["fuera"] == 1 and P["2025-26"][23] == 9
print("Todas las cifras del video coinciden")
