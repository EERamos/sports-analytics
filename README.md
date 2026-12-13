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

### 3. La red de pases de la final (fútbol)
Argentina completó 560 pases contra 434 de Francia y progresó combinando
(155 pases progresivos vs 113); Francia, conduciendo (58 conducciones
progresivas vs 42). Red interactiva por equipo/periodo y progresión del
torneo entero. Página: `docs/pases.html`. Código:
`football/src/wc2022_pass_network.py` → `docs/data/wc2022_pass_network.json`.

### 4. EPA por dropback (NFL 2026, semanas 1–14)
Brock Purdy +0.346 EPA/dropback; el segundo QB cualificado (≥200
dropbacks), Joe Burrow, +0.203. Ranking, CPOE, equipos y cuarto down.
Página: `docs/nfl.html`. Código: `nfl/src/nfl_qb_epa.py` →
`docs/data/nfl_qb_epa.json`. Datos: nflverse/nflfastR.

### 5. Exit velocity (MLB 2026)
123,430 bolas en juego de Statcast: a 100–105 mph se batea .528/1.070,
contra .242/.313 a 90–95. El ángulo manda tanto como la fuerza.
Página: `docs/mlb.html`. Código: `mlb/src/mlb_exit_velocity.py` →
`docs/data/mlb_exit_velocity.json`. Datos: Baseball Savant/Statcast.

### F1: ritmo corregido — método listo, falta inyectar credenciales
`f1/src/corrected_pace.py` implementa el ritmo corregido por combustible y
neumático con FastF1. La cuenta F1 gratuita ya existe y está verificada
(contraseña en Secure Vault), pero sin credenciales inyectadas en el
proceso no hay sesión ni números. Paso exacto en `f1/README.md`.

### NBA: bloqueado por red
`stats.nba.com` no responde desde esta red (timeout con nba_api y directo);
sin números inventados. Detalle en `nba/README.md`.

## Datos y licencia
Data: StatsBomb open data — https://github.com/statsbomb/open-data —
licencia de **uso no comercial con atribución**. NFL: nflverse/nflfastR
(datos abiertos). MLB: Baseball Savant/Statcast (MLB, con atribución).
FastF1 es no oficial. Ningún dato de pago; todo es abierto o gratuito.

## Cómo reproducir
```bash
python3 football/src/wc2022_final_xg.py       # final xG: JSON + PNG local
python3 football/src/wc2022_tournament_xg.py  # torneo xG: JSON
python3 football/src/wc2022_pass_network.py   # red de pases + progresión
python3 nfl/src/nfl_qb_epa.py                 # NFL EPA (caché en nfl/cache/)
python3 mlb/src/mlb_exit_velocity.py          # MLB Statcast (1ª vez: minutos; caché en mlb/cache/)
for t in tests/test_*.py; do python3 "$t"; done
python3 -m http.server --directory docs       # sitio en localhost:8000
```
Solo biblioteca estándar para fútbol, NFL y MLB (matplotlib opcional para el
PNG local, gitignored: el sitio dibuja en SVG). F1 usa `.venv` con FastF1.

| Carpeta | Deporte | Fuente principal |
|---|---|---|
| `football/` | Fútbol | StatsBomb open data (xG, tiros, red de pases) |
| `f1/` | Fórmula 1 | FastF1 (timing; requiere cuenta F1 gratuita) |
| `nba/` | NBA | nba_api (bloqueado por red; ver `nba/README.md`) |
| `nfl/` | NFL | nflverse |
| `mlb/` | MLB | pybaseball / Statcast |

Agentes especialistas en `agents/`; nada se publica sin aprobación humana.
Auditoría completa en `AUDIT.md`.
