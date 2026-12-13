# Audit — actualización 2026-12-13 (Front 4)
- Refreshed: NFL nflverse pbp (scripts/refresh_nfl_epa.py): 194→203 partidos,
  semana 14 con 10 partidos dentro (último 2026-12-13, semana incompleta y
  así etiquetada), docs/data/nfl_qb_epa.json actualizado. NBA BoxScore Lab
  (nba/build_nba.py) y F1 Jolpica (f1/build_f1.py) re-corridos: datos
  idénticos a los publicados (corte 2026-12-13; F1 temporada cerrada, 23 rondas).
  Flagship xG Mundial 2022 sin cambio (histórico).
- Nuevo (español): docs/actualizacion.html + docs/actualizacion-data.js,
  scripts/build_refresh_front4.py. NFL semana 14 EPA (IND dif +0.554, Bryce
  Young +0.432 EPA/dropback), NBA por net rating (SAS 20-5, net +10.6),
  cierre F1 2026 (Antonelli 442 pts, 10 victorias, margen 101, Mercedes 736).
  Atribuciones: nflverse/nflfastR, BoxScore Lab CC BY 4.0, Jolpica CC BY-NC-SA 4.0.
- Tests: tests/test_actualizacion_front4.py 3/3; node --check; HTTP local 200.
