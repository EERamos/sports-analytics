#!/usr/bin/env python3
"""Registro Elo de la NFL, una vez por semana: anota resultados y congela la siguiente.

Usa el mismo modelo de elo_models.py. Solo toca entradas NFL de docs/data/elo_registry.json
y docs/elo-data.js: no recalcula las páginas de ratings, ni NBA ni UFC.

- Resultado: se escribe una vez, junto a la probabilidad original, que no cambia.
  Un empate se anota y no cuenta como acierto ni como fallo.
- Congelar: solo partidos que no han empezado. Si uno ya empezó, se queda fuera.

Este script solo cambia los archivos. Para guardar y subir de una vez: elo_nfl_publicar.py.

Uso: python scripts/elo_nfl_semana.py   (antes del primer partido de la semana)
"""
from __future__ import annotations

import csv
import io
import json
import urllib.request
from datetime import datetime, timedelta

import elo_models as em

DURACION = timedelta(hours=6)  # antes de eso un marcador podría no ser el final, y se escribe una sola vez
URL = "https://github.com/nflverse/nflverse-data/releases/download/schedules/games.csv"


def main() -> None:
    ahora = datetime.now(em.ESTE)
    texto = urllib.request.urlopen(urllib.request.Request(URL, headers=em.UA), timeout=60).read().decode("utf-8")
    cache = em.REPO / "nfl/cache/games.csv"
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(texto, encoding="utf-8")
    juegos = {g["game_id"]: g for g in csv.DictReader(io.StringIO(texto))}

    ruta = em.REPO / "docs/data/elo_registry.json"
    reg = json.loads(ruta.read_text(encoding="utf-8"))

    resueltos = 0
    for e in reg["entries"]:
        g = juegos.get(e["id"].removeprefix("nfl-")) if e["sport"] == "NFL" else None
        if not g or not g["home_score"] or e["result"] is not None or ahora < em.inicio_nfl(g) + DURACION:
            continue
        local, visita = int(g["home_score"]), int(g["away_score"])
        marcador = f"{g['away_team']} {visita}, {g['home_team']} {local}"
        if local == visita:
            e["result"] = marcador + " (empate, no cuenta)"
        else:
            e["result"] = marcador
            e["correct"] = e["pick"] == (g["home_team"] if local > visita else g["away_team"])
        resueltos += 1

    conocidos = {e["id"] for e in reg["entries"]}
    hoy = ahora.astimezone().date().isoformat()
    nuevos = [{**p, "frozen_on": hoy, "result": None, "correct": None}
              for p in em.nfl(ahora)["predictions"] if p["id"] not in conocidos]
    reg["entries"] += nuevos
    reg["entries"].sort(key=lambda e: (e["date"], e["id"]))

    ruta.write_text(json.dumps(reg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    datos = json.loads((em.REPO / "docs/data/elo.json").read_text(encoding="utf-8"))
    (em.REPO / "docs/elo-data.js").write_text(
        "window.ELO_DATA=" + json.dumps(datos, ensure_ascii=False) + ";\n"
        "window.ELO_REGISTRY=" + json.dumps(reg, ensure_ascii=False) + ";\n", encoding="utf-8", newline="\n")

    cerr = [e for e in reg["entries"] if e["sport"] == "NFL" and e["correct"] is not None]
    print(f"resultados anotados: {resueltos} | congelados: {len(nuevos)} | "
          f"NFL: {sum(e['correct'] for e in cerr)} de {len(cerr)}, esperados {sum(e['prob_pick'] for e in cerr):.1f}")


if __name__ == "__main__":
    main()
