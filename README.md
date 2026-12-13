# Sports Analytics

Ciencia de datos deportiva por **Eduardo Ramos, CFA** — métodos cuantitativos
aplicados a fútbol, Fórmula 1, NBA, NFL y MLB. Cada análisis es reproducible:
datos, código, gráficos y fecha de corte incluidos. Si no se puede reproducir,
no se publica.

**Sitio:** https://eeramos.github.io/sports-analytics/

## Análisis publicados

### 1. La final que el xG vio antes que el marcador (fútbol)
Final del Mundial 2022, Argentina vs Francia (3–3, tanda 4–2), tiro a tiro:
Argentina 20 tiros / 2.76 xG, Francia 10 / 2.27 xG; sin penales, 1.98 vs 0.71.
Mapa de tiros interactivo, carrera de xG acumulado y tabla de tiradores en el
sitio. Código: `football/src/wc2022_final_xg.py` →
`docs/data/wc2022_final.json`.

### 2. El torneo entero (fútbol)
Los 7 partidos de Argentina y los 7 de Francia en Catar 2022: Argentina
13.94 xG a favor / 4.24 en contra; Francia 11.82 / 9.45. Messi 6.03 xG
(3.91 de penales), Mbappé 8 goles desde 4.23 xG.
Código: `football/src/wc2022_tournament_xg.py` →
`docs/data/wc2022_tournament.json`.

### F1: ritmo corregido — método listo, sin datos aún
`f1/src/corrected_pace.py` implementa el ritmo corregido por combustible y
neumático con FastF1, pero el timing oficial hoy exige cuenta F1 gratuita y
no se publican números sin sesión real. Detalle honesto en `f1/README.md`.

## Datos y licencia
Data: StatsBomb open data — https://github.com/statsbomb/open-data —
licencia de **uso no comercial con atribución**. FastF1 es no oficial.
Ningún dato de pago; todo es abierto o gratuito.

## Cómo reproducir
```bash
python3 football/src/wc2022_final_xg.py       # final: JSON + PNG local
python3 football/src/wc2022_tournament_xg.py  # torneo: JSON
python3 tests/test_wc2022_final.py
python3 tests/test_wc2022_tournament.py
python3 -m http.server --directory docs       # sitio en localhost:8000
```
Solo biblioteca estándar para fútbol (matplotlib opcional para el PNG local,
que va gitignored: el sitio dibuja en SVG). F1 usa `.venv` con FastF1.

| Carpeta | Deporte | Fuente principal |
|---|---|---|
| `football/` | Fútbol | StatsBomb open data (xG, mapas de tiros) |
| `f1/` | Fórmula 1 | FastF1 (timing; requiere cuenta F1 gratuita) |
| `nba/` | NBA | nba_api |
| `nfl/` | NFL | nflverse |
| `mlb/` | MLB | pybaseball / Statcast |

Agentes especialistas en `agents/`; nada se publica sin aprobación humana.
Auditoría completa en `AUDIT.md`.
