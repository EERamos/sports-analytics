"""¿El 2-0 es traicionero? Marcador al descanso contra resultado final en la Liga MX, 2010-11 a 2024-25. Solo biblioteca estándar.

Uso: python calculo.py [CARPETA]   (sin carpeta, descarga a una temporal). Fuente: openfootball (CC0), fijada por commit.
Cuenta la prórroga y no los penales: un partido que se fue a penales es un empate.
"""
import json
import re
import sys
import tempfile
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

V = "113452a16d2c081f4dc93a4e67385a5815cb1700"
T = [f"{a}-{(a + 1) % 100:02d}" for a in range(2010, 2025)]
RAIZ = Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp())


def baja(t):
    p = RAIZ / f"{t}_mx1.txt"
    if not p.exists():
        p.write_bytes(urllib.request.urlopen(f"https://raw.githubusercontent.com/openfootball/world/{V}/north-america/mexico/{t}_mx1.txt", timeout=60).read())
    return p.read_text(encoding="utf-8")


with ThreadPoolExecutor(8) as ex:
    TXT = dict(zip(T, ex.map(baja, T)))
FECHA = re.compile(r"^\s*(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)\s+(\S.*?)\s*$")
D, leidos, caidas = defaultdict(Counter), 0, []
for t in T:
    for l in TXT[t].splitlines():
        if " v " not in l or l.startswith("#") or "cancelled" in l:
            continue
        izq, der = l.split(" v ", 1)
        m = re.search(r"\s(\d+-\d+.*)$", der)
        if not m:
            continue
        z = [tuple(map(int, q)) for q in re.findall(r"(\d+)-(\d+)", m[1])]
        z = z[1:] if "pen." in l else z  # "2-4 pen. 2-1 a.e.t. (2-1, 2-0)": fuera la tanda; el último marcador es el del descanso
        if len(z) == 1:
            if z[0] != (0, 0):
                continue  # sin marcador al descanso
            z = [(0, 0), (0, 0)]
        (a, b), (c, d) = z[0], z[-1]
        leidos += 1
        if c == d:
            continue
        r = "gana" if (a - b) * (c - d) > 0 else "empata" if a == b else "pierde"
        k = f"{max(c, d)}-{min(c, d)}"
        D[k][r] += 1
        if k == "2-0" and r == "pierde":
            loc, vis = re.sub(r"^\s*(?:\d{1,2}:\d{2}\s+)?", "", izq).strip(), der[: m.start()].strip()
            caidas.append(dict(temporada=t, ganaba=loc if c > d else vis, rival=vis if c > d else loc, final=f"{a}-{b}" if c > d else f"{b}-{a}", prorroga="a.e.t" in l))
tabla = [dict(descanso=k, partidos=sum(v.values()), gana=v["gana"], empata=v["empata"], pierde=v["pierde"], gana_pct=round(100 * v["gana"] / sum(v.values()), 1))
         for k, v in sorted(D.items()) if sum(v.values()) >= 50]
sal = dict(pieza="El 2-0 traicionero", fuente="openfootball", licencia="CC0 (dominio público)", version=V, temporadas="2010-11 a 2024-25", partidos=leidos, tabla=tabla, derrotas_tras_2_0=caidas)
Path(__file__).with_name("resultado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
x = {r["descanso"]: r for r in tabla}
for c in caidas:
    print(c)
print(leidos, x["2-0"], x["1-0"])
assert 4900 < leidos < 5000 and len(T) == 15
assert (x["2-0"]["partidos"], x["2-0"]["gana"], x["2-0"]["empata"], x["2-0"]["pierde"]) == (512, 463, 37, 12) and len(caidas) == 12
assert round(x["2-0"]["gana_pct"]) == 90 and round(x["1-0"]["gana_pct"]) == 65
print("Todas las cifras del video coinciden")
