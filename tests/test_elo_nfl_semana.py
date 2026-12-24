"""Qué partidos toca predecir: miércoles normal, corridas tardías, playoffs y fin de temporada."""
import sys
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from elo_models import ESTE, RONDAS_NFL, proxima_jornada_nfl  # noqa: E402


def partido(semana: int, inicio: str, marcador: str = "", tipo: str = "REG") -> dict[str, str]:
    dia, _, hora = inicio.partition(" ")
    return {"game_id": f"{semana}-{inicio}", "week": str(semana), "game_type": tipo,
            "gameday": dia, "gametime": hora, "home_score": marcador}


def elegidos(juegos: list[dict[str, str]], ahora: str) -> list[str]:
    return [g["game_id"] for g in proxima_jornada_nfl(juegos, datetime.fromisoformat(ahora).replace(tzinfo=ESTE))]


LUNES_16 = partido(16, "2026-12-28 20:15")
JUEVES_17 = partido(17, "2026-12-31 20:15")
DOMINGO_17 = [partido(17, "2027-01-03 13:00"), partido(17, "2027-01-03 20:20")]
SEMANA_18 = partido(18, "2027-01-10 13:00")
CALENDARIO = [LUNES_16, JUEVES_17, *DOMINGO_17, SEMANA_18]


def test_miercoles_elige_toda_la_semana_siguiente():
    juegos = [{**LUNES_16, "home_score": "20"}, *CALENDARIO[1:]]
    assert elegidos(juegos, "2026-12-30 17:00") == [g["game_id"] for g in (JUEVES_17, *DOMINGO_17)]


def test_corrida_tardia_rescata_lo_que_no_ha_empezado():
    # Domingo a media tarde: un partido en juego y otro por empezar. No debe brincar a la semana 18.
    assert elegidos(CALENDARIO, "2027-01-03 15:00") == [DOMINGO_17[1]["game_id"]]


def test_espera_a_que_termine_la_semana_en_juego():
    assert elegidos(CALENDARIO, "2026-12-28 21:00") == []


def test_un_partido_sin_marcador_no_detiene_la_semana_siguiente():
    assert elegidos(CALENDARIO, "2026-12-30 17:00")[0] == JUEVES_17["game_id"]


@pytest.mark.parametrize("tipo, n, inicio, ahora", [
    ("WC", 6, "2027-01-16 16:30", "2027-01-13 17:00"),
    ("DIV", 4, "2027-01-23 16:30", "2027-01-20 17:00"),
    ("CON", 2, "2027-01-31 15:00", "2027-01-27 17:00"),
    ("SB", 1, "2027-02-14 18:30", "2027-02-03 17:00"),
])
def test_playoffs(tipo, n, inicio, ahora):
    assert len(elegidos([partido(19, inicio, tipo=tipo)] * n, ahora)) == n
    assert tipo in RONDAS_NFL


def test_sin_partidos_cercanos_no_hay_nada_que_predecir():
    assert elegidos([], "2027-02-17 17:00") == []
    assert elegidos([partido(1, "2027-09-09 20:20")], "2027-05-20 17:00") == []


def test_sin_hora_solo_cuenta_si_es_de_otro_dia():
    juegos = [partido(19, "2027-01-16", tipo="WC")]
    assert len(elegidos(juegos, "2027-01-13 17:00")) == 1
    assert elegidos(juegos, "2027-01-16 09:00") == []
