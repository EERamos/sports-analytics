"""La semana que toca congelar: temporada regular, playoffs y fin de temporada."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from elo_models import RONDAS_NFL, proxima_semana_nfl  # noqa: E402


def partidos(semana: int, tipo: str, n: int) -> list[dict]:
    return [{"week": str(semana), "game_type": tipo}] * n


def test_regular_salta_la_semana_en_curso():
    assert proxima_semana_nfl(partidos(16, "REG", 1) + partidos(17, "REG", 16)) == 17


def test_playoffs_acepta_rondas_cortas():
    for semana, (tipo, n) in enumerate([("WC", 6), ("DIV", 4), ("CON", 2), ("SB", 1)], start=19):
        assert proxima_semana_nfl(partidos(semana, tipo, n)) == semana
        assert tipo in RONDAS_NFL


def test_sin_partidos_no_falla():
    assert proxima_semana_nfl([]) is None
