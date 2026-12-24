#!/usr/bin/env python3
"""Guarda y publica los pronósticos semanales de la NFL con un solo comando.

Trabaja en una copia temporal de lo que ya está en origin/main: no toca ni sube lo que haya a
medias en esta carpeta. Ahí corre elo_nfl_semana.py, revisa que ningún pronóstico viejo haya
cambiado y sube solo dos archivos. Si algo no cuadra, no sube nada, lo dice y termina con error.

Uso: python -X utf8 scripts/elo_nfl_publicar.py
"""
from __future__ import annotations

import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
from collections.abc import Iterable, Iterator, Sequence
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from elo_models import ESTE, inicio_nfl, proxima_jornada_nfl

Entrada = dict[str, Any]
Registro = dict[str, Any]
Partido = dict[str, str]

REPO = Path(__file__).resolve().parents[1]
REGISTRO = "docs/data/elo_registry.json"
DATOS_JS = "docs/elo-data.js"
CALENDARIO = "nfl/cache/games.csv"
SEMANAL = "scripts/elo_nfl_semana.py"

AUTOR = "Deporte con Datos"
MENSAJE = "Pronósticos de la NFL: resultados y siguiente semana"
FIRMA = "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"

INTENTOS = 3
PAUSA = 5  # segundos entre intentos
LIMITE = 60  # segundos por paso
# Corre sin nadie enfrente: si git pide una contraseña, es mejor fallar que quedarse esperando.
ENTORNO = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"}

MEXICO = ZoneInfo("America/Mexico_City")
DIAS = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")
MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre")


class RegistroAlterado(Exception):
    """El registro nuevo cambia algo que ya estaba guardado. No se publica."""


def correr(orden: Sequence[str], carpeta: Path, exigir: bool = True) -> str:
    return subprocess.run(orden, cwd=carpeta, env=ENTORNO, check=exigir, capture_output=True,
                          encoding="utf-8", timeout=LIMITE).stdout.strip()


def git(carpeta: Path, *orden: str, exigir: bool = True) -> str:
    return correr(["git", *orden], carpeta, exigir)


@contextmanager
def copia_de_main() -> Iterator[Path]:
    """Carpeta temporal con lo último de origin/main. Se borra al terminar."""
    git(REPO, "fetch", "-q", "origin", "main")
    copia = Path(tempfile.mkdtemp(prefix=".pronosticos-nfl-", dir=REPO.parent))
    try:
        git(REPO, "worktree", "add", "-q", "--detach", str(copia), "origin/main")
        yield copia
    finally:
        git(REPO, "worktree", "remove", "--force", str(copia), exigir=False)
        shutil.rmtree(copia, ignore_errors=True)


def leer_registro(copia: Path) -> Registro:
    return json.loads((copia / REGISTRO).read_text(encoding="utf-8"))


def registro_de_la_pagina(copia: Path) -> Registro:
    """El registro tal como lo lee la página, dentro de elo-data.js."""
    marca = "window.ELO_REGISTRY="
    lineas = (copia / DATOS_JS).read_text(encoding="utf-8").splitlines()
    return json.loads(next(x for x in lineas if x.startswith(marca)).removeprefix(marca).rstrip(";"))


def clave(partido: Partido) -> str:
    return f"nfl-{partido['game_id']}"


def revisar(antes: Registro, despues: Registro, empezados: Iterable[str], hoy: str) -> list[str]:
    """Motivos para no publicar. Vacío si solo hay resultados y pronósticos nuevos de la NFL."""
    problemas = []
    if any(antes.get(k) != despues.get(k) for k in (antes.keys() | despues.keys()) - {"entries"}):
        problemas.append("cambiaron las reglas del registro")

    viejas = {e["id"]: e for e in antes["entries"]}
    nuevas = {e["id"]: e for e in despues["entries"]}
    if len(nuevas) != len(despues["entries"]):
        problemas.append("hay pronósticos repetidos")

    for id_, vieja in viejas.items():
        if id_ not in nuevas:
            problemas.append(f"desapareció {id_}")
            continue
        # Lo único que puede cambiar es el resultado de un partido de la NFL que no lo tenía.
        libres = {"result", "correct"} if vieja["sport"] == "NFL" and vieja["result"] is None else set()
        nueva = nuevas[id_]
        tocados = {k for k in (vieja.keys() | nueva.keys()) - libres if vieja.get(k) != nueva.get(k)}
        if tocados:
            problemas.append(f"cambió {', '.join(sorted(tocados))} en {id_}")

    ya_empezados = set(empezados)
    for id_ in nuevas.keys() - viejas.keys():
        e = nuevas[id_]
        limpio = e["sport"] == "NFL" and e["frozen_on"] == hoy and e["result"] is None and e["correct"] is None
        if not limpio or id_ in ya_empezados:
            problemas.append(f"{id_} no es un pronóstico hecho hoy de un partido por jugar")
    return problemas


def contar(n: int, uno: str, varios: str) -> str:
    return f"{n} {uno if n == 1 else varios}"


def marcador(entradas: Iterable[Entrada]) -> str:
    con_resultado = [e for e in entradas if e["result"] is not None]
    decididos = [e for e in con_resultado if e["correct"] is not None]
    empates = len(con_resultado) - len(decididos)
    texto = f"{contar(sum(e['correct'] for e in decididos), 'acierto', 'aciertos')} de {len(decididos)}"
    return texto + (f" (empates que no cuentan: {empates})" if empates else "")


def cuando(partido: Partido) -> str:
    if not partido["gametime"]:
        return f"{partido['gameday']}, sin hora todavía"
    local = inicio_nfl(partido).astimezone(MEXICO)
    return f"{DIAS[local.weekday()]} {local.day} de {MESES[local.month - 1]} a las {local:%H:%M}, hora de México"


def resumir(antes: Registro, despues: Registro, juegos: Sequence[Partido], ahora: datetime) -> list[str]:
    """Lo que hay que contarle a Eduardo, en frases. Las que empiezan con AVISO piden atención."""
    nfl = [e for e in despues["entries"] if e["sport"] == "NFL"]
    ids = {e["id"] for e in nfl}
    viejas = {e["id"]: e for e in antes["entries"]}
    recientes = [g for g in juegos if ahora - timedelta(days=7) < inicio_nfl(g) <= ahora]
    proximos = proxima_jornada_nfl(juegos, ahora)

    lineas = []
    if perdidos := [g for g in recientes if clave(g) not in ids]:
        nombres = ", ".join(f"{g['away_team']} @ {g['home_team']}" for g in perdidos)
        lineas.append(f"AVISO: empezaron sin pronóstico y ya no se pueden guardar: {nombres}.")
    if faltan := [g for g in proximos if clave(g) not in ids]:
        lineas.append(f"AVISO: pronósticos sin guardar: {len(faltan)}; el primer partido es {cuando(faltan[0])}.")

    def semana(e: Entrada) -> tuple[str, str]:
        return e["id"][:8], e["event"].split(" · ")[0]  # temporada y nombre de la semana

    anotados = [e for e in nfl if e["result"] is not None and e["id"] in viejas and viejas[e["id"]]["result"] is None]
    for actual in dict.fromkeys(semana(e) for e in anotados):
        de_la_semana = [e for e in nfl if semana(e) == actual]
        por_jugar = sum(e["result"] is None for e in de_la_semana)
        lineas.append(f"{actual[1]}: {marcador(de_la_semana)}" + (f"; por jugarse: {por_jugar}." if por_jugar else "."))
    esperados = sum(e["prob_pick"] for e in nfl if e["correct"] is not None)
    lineas.append(f"Total del registro: {marcador(nfl)}; el modelo esperaba {esperados:.1f}.")

    nuevos = [e for e in nfl if e["id"] not in viejas]
    if nuevos:
        lineas.append(f"Pronósticos guardados hoy: {len(nuevos)} ({semana(nuevos[0])[1]}).")
    if proximos:
        siguiente = proximos[0]
        lineas.append(f"Siguiente partido: {siguiente['away_team']} @ {siguiente['home_team']}, {cuando(siguiente)}.")
    elif recientes:
        lineas.append("Todavía no toca guardar más: la semana sigue en juego o no se conocen los partidos que siguen.")
    if termino_la_temporada(juegos, nfl, ahora):
        lineas.append("TEMPORADA TERMINADA: ya se puede pausar la tarea semanal.")
    return lineas


def termino_la_temporada(juegos: Sequence[Partido], nfl: Iterable[Entrada], ahora: datetime) -> bool:
    ultimo = max((g for g in juegos if g["home_score"]), key=inicio_nfl)
    resuelto = any(e["id"] == clave(ultimo) and e["result"] is not None for e in nfl)
    return ultimo["game_type"] == "SB" and resuelto and not proxima_jornada_nfl(juegos, ahora)


def intentar(ahora: datetime) -> list[str]:
    with copia_de_main() as copia:
        antes = leer_registro(copia)
        correr([sys.executable, "-X", "utf8", SEMANAL], copia)
        despues = leer_registro(copia)
        with (copia / CALENDARIO).open(encoding="utf-8", newline="") as archivo:
            juegos = list(csv.DictReader(archivo))

        empezados = [clave(g) for g in juegos if inicio_nfl(g) <= ahora]
        problemas = revisar(antes, despues, empezados, ahora.astimezone().date().isoformat())
        if registro_de_la_pagina(copia) != despues:
            problemas.append("la página no trae el mismo registro")
        if problemas:
            raise RegistroAlterado("; ".join(problemas))

        lineas = resumir(antes, despues, juegos, ahora)
        git(copia, "add", "--", REGISTRO, DATOS_JS)
        if not git(copia, "diff", "--cached", "--name-only"):
            return ["LISTO: no había nada nuevo que subir.", *lineas]
        git(copia, "-c", f"user.name={AUTOR}", "commit", "-q", "-m", MENSAJE, "-m", FIRMA)
        version = git(copia, "rev-parse", "--short", "HEAD")
        git(copia, "push", "-q", "origin", "HEAD:main")
        return [f"LISTO: subido al sitio ({version}).", *lineas]


def publicar(ahora: datetime) -> list[str]:
    """Repite desde cero si falla la red o si alguien subió algo mientras tanto."""
    for intento in range(1, INTENTOS):
        try:
            return intentar(ahora)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
            print(f"Intento {intento} de {INTENTOS}: {explicar(error)}")
            time.sleep(PAUSA)
    return intentar(ahora)


def explicar(error: Exception) -> str:
    if isinstance(error, subprocess.CalledProcessError):
        detalle = (error.stderr or error.stdout or "sin detalle").strip().splitlines()[-1]
        return f"falló «{textwrap.shorten(' '.join(error.cmd), 80)}»: {detalle}"
    return f"{type(error).__name__}: {error}"


def main() -> int:
    try:
        lineas = publicar(datetime.now(ESTE))
    except Exception as error:  # entrada del programa: se explica y se sale con error
        print(f"NO SE SUBIÓ NADA. {explicar(error)}")
        print("Hay que repetirlo antes del próximo partido: uno que ya empezó no se puede guardar.")
        return 1
    print(*lineas, sep="\n", flush=True)
    # Deja esta carpeta al día si se puede. Si tiene cambios que chocan, git la deja como está.
    if git(REPO, "branch", "--show-current", exigir=False) == "main":
        git(REPO, "merge", "-q", "--ff-only", "origin/main", exigir=False)
    return int(any(x.startswith("AVISO") for x in lineas))


if __name__ == "__main__":
    sys.exit(main())
