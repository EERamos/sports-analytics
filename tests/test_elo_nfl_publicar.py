"""Los frenos del guardado semanal: nada viejo cambia y no se cuela nada que no sea un pronóstico a tiempo."""
import copy
import sys
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from elo_models import ESTE  # noqa: E402
from elo_nfl_publicar import resumir, revisar  # noqa: E402

HOY = "2026-12-30"


def entrada(id_: str, evento: str, **otros) -> dict:
    return {"id": id_, "sport": "NFL", "date": "2026-12-27", "event": evento, "matchup": "A @ B", "pick": "B",
            "prob_pick": 0.6, "prob_home": 0.6, "implied_margin_home": 2.8, "frozen_on": "2026-12-24",
            "result": None, "correct": None, **otros}


VIEJA = entrada("nfl-2026_15_A_B", "Semana 15 · A @ B", result="A 3, B 7", correct=True)
PENDIENTE = entrada("nfl-2026_16_A_B", "Semana 16 · A @ B")
PELEA = entrada("ufc-x", "UFC 1", sport="UFC")
NUEVA = entrada("nfl-2026_17_A_B", "Semana 17 · A @ B", date="2026-12-31", frozen_on=HOY)
ANTES = {"started": "2026-12-13", "rules": ["nunca se edita"], "entries": [VIEJA, PENDIENTE, PELEA]}


@pytest.fixture
def despues() -> dict:
    registro = copy.deepcopy(ANTES)
    registro["entries"][1] |= {"result": "A 7, B 3", "correct": False}
    registro["entries"].append(dict(NUEVA))
    return registro


def test_un_resultado_y_un_pronostico_nuevos_pasan(despues):
    assert revisar(ANTES, despues, [], HOY) == []
    assert revisar(ANTES, ANTES, [], HOY) == []


@pytest.mark.parametrize("campo", [k for k in PENDIENTE if k not in ("id", "result", "correct")])
def test_ningun_dato_guardado_puede_cambiar(despues, campo):
    despues["entries"][1][campo] = "otro"
    assert revisar(ANTES, despues, [], HOY) == [f"cambió {campo} en {PENDIENTE['id']}"]


@pytest.mark.parametrize("cual, campo", [(0, "result"), (0, "correct"), (2, "result"), (2, "correct")])
def test_un_resultado_ya_escrito_y_los_de_otros_deportes_no_se_tocan(despues, cual, campo):
    despues["entries"][cual][campo] = "otro"
    assert len(revisar(ANTES, despues, [], HOY)) == 1


def test_no_se_borra_ni_se_repite_nada_ni_cambian_las_reglas(despues):
    sin_una = {**despues, "entries": despues["entries"][1:]}
    repetida = {**despues, "entries": [*despues["entries"], NUEVA]}
    otras_reglas = {**despues, "rules": []}
    for alterado in (sin_una, repetida, otras_reglas):
        assert len(revisar(ANTES, alterado, [], HOY)) == 1


@pytest.mark.parametrize("cambio", [{"sport": "UFC"}, {"frozen_on": "2026-12-29"}, {"result": "A 1, B 0"}, {"correct": True}])
def test_un_pronostico_nuevo_debe_ser_de_hoy_y_sin_resultado(despues, cambio):
    despues["entries"][-1] |= cambio
    assert len(revisar(ANTES, despues, [], HOY)) == 1


def test_no_se_acepta_un_pronostico_de_un_partido_empezado(despues):
    assert len(revisar(ANTES, despues, [NUEVA["id"]], HOY)) == 1


def juego(semana: int, inicio: str, marcador: str = "", tipo: str = "REG") -> dict[str, str]:
    dia, hora = inicio.split()
    return {"game_id": f"2026_{semana}_A_B", "week": str(semana), "game_type": tipo, "gameday": dia, "gametime": hora,
            "home_team": "B", "away_team": "A", "home_score": marcador}


MIERCOLES = datetime(2026, 12, 30, 17, tzinfo=ESTE)


def test_el_resumen_cuenta_la_semana_el_total_y_lo_guardado(despues):
    juegos = [juego(16, "2026-12-27 13:00", "3"), juego(17, "2026-12-31 20:15")]
    assert resumir(ANTES, despues, juegos, MIERCOLES) == [
        "Semana 16: 0 aciertos de 1.",
        "Total del registro: 1 acierto de 2; el modelo esperaba 1.2.",
        "Pronósticos guardados hoy: 1 (Semana 17).",
        "Siguiente partido: A @ B, jueves 31 de diciembre a las 19:15, hora de México.",
    ]


def test_el_empate_se_anota_y_no_cuenta(despues):
    despues["entries"][1] |= {"result": "A 7, B 7 (empate, no cuenta)", "correct": None}
    juegos = [juego(16, "2026-12-27 13:00", "7"), juego(17, "2026-12-31 20:15")]
    lineas = resumir(ANTES, despues, juegos, MIERCOLES)
    assert lineas[0] == "Semana 16: 0 aciertos de 0 (empates que no cuentan: 1)."


def test_avisa_de_lo_que_se_perdio_y_de_lo_que_falta():
    perdido, falta = juego(17, "2026-12-29 20:15", "3"), juego(17, "2026-12-31 20:15")
    lineas = resumir(ANTES, ANTES, [perdido, falta], MIERCOLES)
    assert [x[:5] for x in lineas] == ["AVISO", "AVISO", "Total", "Sigui"]


def test_avisa_cuando_termina_la_temporada():
    final = juego(22, "2027-02-14 18:30", "20", tipo="SB")
    registro = {**ANTES, "entries": [entrada("nfl-2026_22_A_B", "Super Bowl · A @ B", result="A 3, B 20", correct=True)]}
    ahora = datetime(2027, 2, 17, 17, tzinfo=ESTE)
    assert resumir(registro, registro, [final], ahora)[-1].startswith("TEMPORADA TERMINADA")
    assert not resumir(ANTES, ANTES, [juego(16, "2026-12-27 13:00", "3")], MIERCOLES)[-1].startswith("TEMPORADA")
