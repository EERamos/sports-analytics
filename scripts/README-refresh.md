# Refresco de datos
- NFL EPA: `.venv/bin/python scripts/refresh_nfl_epa.py [--season AAAA]` descarga play-by-play de nflverse (release pbp), regenera `docs/data/nfl_qb_epa.json` y estampa `refrescado_utc` + fuente. El corte real sale de los datos (última semana/partido).
