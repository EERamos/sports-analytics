# NBA — 2026-27 (BoxScore Lab) + shot chart pendiente

**Estado: publicado.** `docs/nba/index.html` trae net rating, TS%,
anotadores y tendencia del triple con CSV de BoxScore Lab (CC BY 4.0,
sin cuenta ni llave, corte 2026-12-13). Builder: `nba/build_nba.py`.
BALLDONTLIE exige API key incluso gratis ($0, 5 req/min, datos básicos;
stats desde $9.99/mes): cuenta opcional pendiente de Eduardo, llave a
Secure Vault. El shot chart vía stats.nba.com sigue bloqueado por red.

## Qué se intentó (2026-12-13, wave 2)
- `nba_api` 1.12.0 instalado en un entorno temporal y llamada real a
  `ShotChartDetail` (temporada 2025-26, timeout 20 s): **ReadTimeout**
  contra `stats.nba.com`.
- Llamada directa equivalente al endpoint de stats.nba.com con cabeceras
  de navegador (25 s): también **timeout**.
- Es el bloqueo conocido de stats.nba.com a IPs de nube/datacenter. No se
  sustituyó por datos de otra fuente ni se inventó ninguna cifra; en su
  lugar se publicó el análisis NFL (nflverse) de esta wave.

## Cuando se desbloquee
Desde una red residencial o con un proxy aprobado:
```bash
pip install nba_api
python3 - <<'PY'
from nba_api.stats.endpoints import shotchartdetail
sc = shotchartdetail.ShotChartDetail(
    team_id=0, player_id=2544, season_nullable="2025-26",
    season_type_all_star="Regular Season", timeout=60)
print(sc.get_data_frames()[0].shape)
PY
```
Método previsto: eficiencia real por zona (FG% y puntos por tiro) contra
la media de la liga en la misma zona, con mínimo de intentos declarado.
