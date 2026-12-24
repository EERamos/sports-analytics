<p align="center"><img src="docs/logo-simbolo-claro.svg" alt="Deporte con Datos" width="110"></p>

# Deporte con Datos

**Deporte explicado con datos y modelos matemáticos. No recomendamos apuestas**

Este repositorio es el brazo de cálculos de **Deporte con Datos**: aquí viven
los datos, el código y los gráficos que alimentan la cuenta y su sitio.
Si un número no se puede reproducir desde aquí, no se publica.


Ciencia de datos deportiva de **Deporte con Datos**, métodos cuantitativos
aplicados a fútbol, Fórmula 1, NBA, NFL, MLB y tenis. Cada análisis es reproducible:
datos, código, gráficos y fecha de corte incluidos. Si no se puede reproducir,
no se publica.

**Sitio:** https://eeramos.github.io/sports-analytics/

## Estructura: carpeta madre (monorepo) por deporte

Este repo es la carpeta madre; cada deporte es un sub-proyecto con su
código, su landing y su catálogo dentro del sitio. Desde la wave 95 cada
deporte vive en su subruta limpia y cada análisis bajo la ruta de su
deporte. Las URLs planas de siempre quedan como redirección (stub con
meta refresh + canonical) a la URL nueva: ningún enlace externo se rompe.

| Sección | Sub-proyecto (código) | Landing en el sitio | Fuente |
|---|---|---|---|
| Fútbol | `football/src/` · `football/README.md` | `docs/futbol/index.html` · /futbol/ | StatsBomb open data |
| NFL | `nfl/src/` · `nfl/README.md` | `docs/nfl/index.html` · /nfl/ | nflverse (CC-BY 4.0) |
| MLB | `mlb/src/` · `mlb/README.md` | `docs/mlb/index.html` · /mlb/ | Baseball Savant / Statcast |
| Tenis | `tennis/src/` · `tennis/README.md` | `docs/tenis/index.html` · /tenis/ | Sackmann (CC BY-NC-SA 4.0) |
| F1 | `f1/build_f1.py` · `f1/src/` · `f1/README.md` | `docs/f1/index.html` · /f1/ | Jolpica-F1 (CC BY-NC-SA 4.0); ritmo corregido con FastF1 sin números (requiere autenticación) |
| NBA | `nba/build_nba.py` · `nba/README.md` | `docs/nba/index.html` · /nba/ | BoxScore Lab (CC BY 4.0) |
| UFC | falta en el repo: `ufc/build_ufc.py` y `docs/ufc/ufc-data.js` | `docs/ufc/index.html` · /ufc/ | Cage Nightly (CC BY 4.0) |

Mapa de URLs (wave 106): raíz `/` = home con catálogo buscable;
`/futbol/` 107 análisis, `/nfl/` 106, `/mlb/` 102, `/tenis/` 104, `/f1/`
temporada 2026 y 1 método, `/nba/` temporada 2026-27 y Elo, `/ufc/` edad y
finalización y Elo; 431 páginas canónicas en total (con la raíz y el
registro Elo). Cada URL plana vieja (`/pases.html`, `/seccion-futbol.html`, …,
423 en total) redirige a su canónica (`/futbol/pases.html`,
`/futbol/`, …). El análisis Nº 1, que vivía en la raíz, ahora es
`/futbol/xg-final.html`; la raíz enlaza a él desde el catálogo. Las
referencias históricas `docs/<slug>.html` de abajo siguen resolviendo
vía stub. Verificación: `scripts/audit_site.py --strict` comprueba
canónicas, grafo de navegación y cada stub.

Compartido entre secciones: `docs/` (sitio y `docs/data/` JSON),
`notebooks/` (uno por pieza), `tests/`, `content/` (calendario y borradores
sin publicar), `agents/` y `scripts/audit_site.py`.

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
dropbacks), Joe Burrow, +0.186. Ranking, CPOE, equipos y cuarto down.
Página: `docs/nfl.html`. Código: `nfl/src/nfl_qb_epa.py` →
`docs/data/nfl_qb_epa.json`. Datos: nflverse/nflfastR.

### 5. Exit velocity (MLB 2026)
123,430 bolas en juego de Statcast: a 100–105 mph se batea .528/1.070,
contra .242/.313 a 90–95. El ángulo manda tanto como la fuerza.
Página: `docs/mlb.html`. Código: `mlb/src/mlb_exit_velocity.py` →
`docs/data/mlb_exit_velocity.json`. Datos: Baseball Savant/Statcast.

### 6. Elo ATP: Sinner saca y resta como nadie (tenis)
31,860 partidos ATP 2015–2026 (corte 25 may 2026): Sinner Elo 2250,
Alcaraz 2172; Sinner Nº 1 en puntos ganados al saque (72.6%) y al resto
(42.2%) en los últimos 365 días de datos. Elo por superficie y
calculadora de enfrentamientos. Página: `docs/tenis.html`. Código:
`tennis/src/atp_elo_serve_return.py` → `docs/data/atp_elo.json`.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0.

### 7. El mapa de amenaza xT (fútbol, Mundial 2022)
xT de rejilla 16×12 con los 64 partidos: de 0.004 en campo propio a
0.35 frente a portería. Griezmann empujó más amenaza (3.80 xT positivo)
que Messi (3.13); Alemania, más por partido (3.73) y fuera en grupos.
Página: `docs/xt.html`. Código: `football/src/wc2022_xt.py` →
`docs/data/wc2022_xt.json`. Data: StatsBomb open data.

### 8. Cuarto down: la liga despeja cuando el modelo dice ve (NFL)
Modelo propio en puntos esperados, 2021–2026: pide ir en el 49.9% de
9,767 decisiones neutrales; los equipos van en el 18.4% y dejan 0.14 EP
por decisión. Mapa de decisión interactivo. Página:
`docs/cuarto-down.html`. Código: `nfl/src/nfl_fourth_down.py` →
`docs/data/nfl_fourth_down.json`. Datos: nflverse/nflfastR.

### 9. Presión y definición (fútbol, Mundial 2022)
PPDA propio de las 32 selecciones: México 8.79, España 8.85, Costa Rica
24.30; correlación PPDA–diferencia de xG −0.46. Definición sin penales:
Países Bajos 10 goles desde 4.99 xG (+5.01, percentil 99.5 Monte Carlo).
Página: `docs/presion.html`. Código:
`football/src/wc2022_pressing_finishing.py` → `docs/data/wc2022_pressing.json`.
Data: StatsBomb open data.

### 10. Edad y superficie (tenis ATP)
Edad mediana del pico Elo: 28.2 años (110 jugadores con 200+ partidos).
Residuo vs Elo: +9.4 victorias/100 a los 18, −6.1 a los 36; el resto cae
con la edad y el saque no. Especialista en arcilla: Darderi +15.0/100
(y −21.6 en dura). Página: `docs/tenis-edad.html`. Código:
`tennis/src/atp_age_surface.py` → `docs/data/atp_age_surface.json`.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0; corte 25 may 2026.

### 11. La edad del QB (NFL 2021–2026)
116,291 dropbacks REG por edad exacta: edad mediana del mejor año 27.8,
scramble del 6.3% (22 años) al 1.6% (37), salto intra-QB a los 23
(+0.119 EPA/db). La curva transversal mide supervivencia, y se declara.
Página: `docs/qb-edad.html`. Código: `nfl/src/nfl_qb_aging.py` →
`docs/data/nfl_qb_aging.json`. Datos: nflverse/nflfastR.

### 13. Porteros: goles evitados con PSxG propio (fútbol, Mundial 2022)
PSxG propio sobre 486 tiros al arco sin penal: Livaković evitó +2.36
goles (30 al arco, 8.36 PSxG, 6 encajados); Dibu Martínez −1.24 sin
penales ni tandas (exclusión declarada). Validación 5-fold Brier 0.133
vs 0.174 solo-xG. Página: `docs/porteros.html`. Código:
`football/src/wc2022_goalkeepers.py` → `docs/data/wc2022_goalkeepers.json`.
Data: StatsBomb open data.

### 14. Clutch ATP: tiebreak, break points y set decisivo (tenis)
31,860 partidos 2015–2026 (corte 25 may 2026): Djokovic 67.4% en
tiebreaks (178/264), Alcaraz 72.4% en sets decisivos (71/98); el delta
de break points vs saque propio apenas persiste (r = 0.18 split-half).
Página: `docs/clutch.html`. Código: `tennis/src/atp_clutch.py` →
`docs/data/atp_clutch.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 15. La edad del RB (NFL 2021–2026)
67,997 acarreos de corredores: mejor temporada mediana a los 25.2 años,
EPA/acarreo −0.016 a los 27 → −0.054 a los 28 → −0.080 a los 32;
Gibbs 2024 la mejor temporada (+0.158). Página: `docs/rb-edad.html`.
Código: `nfl/src/nfl_rb_aging.py` → `docs/data/nfl_rb_aging.json`.
Datos: nflverse/nflfastR.

### 16. Arsenal y whiff (MLB 2026)
711,586 lanzamientos Statcast: slider de Mason Miller 56.3% de whiff
(mín. 300); splitter el tipo con más whiff (34.4%, 3.2% de uso);
entropía del arsenal vs run value r = −0.24 (1,000+ lanzamientos).
Página: `docs/arsenal.html`. Código: `mlb/src/mlb_pitch_arsenal.py` →
`docs/data/mlb_pitch_arsenal.json`. Datos: Baseball Savant/Statcast.

### 17. Balón parado (fútbol, Mundial 2022)
569 córners: 0.0347 xG por córner en ventana de 15 s (14 goles); el
corto/raso rinde 0.017 contra 0.0389 al área, y el outswinging (0.0431)
supera al inswinging (0.0332). Tiro libre directo: 2 goles de 46.
Página: `docs/balon-parado.html`. Código:
`football/src/wc2022_set_pieces.py` → `docs/data/wc2022_set_pieces.json`.
Data: StatsBomb open data.

### 18. Atacar el segundo saque (tenis ATP)
1,873,461 puntos de segundo saque 2015–2026 (corte con estadísticas
17 may 2026): el sacador gana el 50.8%; Djokovic ataca el 55.5% de los
segundos rivales y Sinner lidera los últimos 365 días (56.4% al resto,
59.2% defendiendo). Sin datos de posición del restador en Sackmann:
declarado, cero afirmaciones de posición. Página:
`docs/segundo-saque.html`. Código: `tennis/src/atp_second_serve.py` →
`docs/data/atp_second_serve.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 19. Cuota de targets WR (NFL 2021–2026)
58,573 targets WR a +0.180 EPA/target; cuota máxima Smith-Njigba 2026
(36.0%, +0.580, temporada en curso). La cuota persiste entre temporadas
(r = 0.43) más que el EPA/target (r = 0.24). Página:
`docs/wr-targets.html`. Código: `nfl/src/nfl_wr_target_share.py` →
`docs/data/nfl_wr_target_share.json`. Datos: nflverse/nflfastR.

### 20. Cambios e impacto (fútbol, Mundial 2022)
587 cambios: exceso de +0.075 de diferencia de xG (15′ después−antes,
50–85′) sobre la línea base por estado del marcador; positivo perdiendo
(+0.081), empatado (+0.069) y ganando (+0.075). 30/169 goles de
suplentes. Página: `docs/cambios.html`. Código:
`football/src/wc2022_substitutions.py` → `docs/data/wc2022_substitutions.json`.
Data: StatsBomb open data.

### 21. Primer saque: el trade-off (tenis ATP)
4,915,417 puntos de saque: primer dentro 61.9%, ganado con 1º 71.7% y
con 2º 50.8%. +1 pp de primeros vale +0.21 pp si W1 no cae (puede caer
0.33 pp); quintiles entre jugadores planos, intra-jugador r = 0.17.
Página: `docs/primer-saque.html`. Código: `tennis/src/atp_first_serve.py`
→ `docs/data/atp_first_serve.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 22. Línea ofensiva (proxy) y sack rate (NFL 2021–2026)
115,748 dropbacks: sack 6.5% (−1.42 EPA), 10.4% en 3º/4º y 7+. Ajuste
por down/distancia: Buffalo 2024 obs/esp 0.38, Giants 2023 1.93.
Persistencia QB r = 0.49 > equipo 0.40: proxy línea+QB, rotulado.
Página: `docs/linea-ofensiva.html`. Código:
`nfl/src/nfl_oline_sack_rate.py` → `docs/data/nfl_oline_sack_rate.json`.

### 23. Bullpen y leverage al contacto (MLB 2026)
123,929 bolas en juego Statcast: bullpen en leverage alta (7+, dif ≤2)
permite 0.350 xwOBA al contacto contra 0.368 del abridor; SD/TOR
lideran. Sin ponches en la caché: condicional a contacto, declarado.
Página: `docs/bullpen.html`. Código: `mlb/src/mlb_bullpen_leverage.py`
→ `docs/data/mlb_bullpen_leverage.json`. Datos: Baseball Savant/Statcast.

### 24. Defensa y bloqueos (fútbol, Mundial 2022)
25,180 acciones defensivas: 379/1,430 tiros sin penal bloqueados (26.5%,
20.37 xG); pase rival 70.8% completado bajo presión vs 83.7% libre.
España 50.9 acciones/100 pases rivales, Dinamarca bloqueó el 42.9% de
tiros recibidos. Página: `docs/defensa.html`. Código:
`football/src/wc2022_defensive_actions.py` → `docs/data/wc2022_defensive.json`.
Data: StatsBomb open data.

### 25. Estilos y matchups (tenis ATP)
293 jugadores por arquetipo (ace%/resto, in-sample declarado): restador
+0.86/100 vs sacador sobre el ranking, completo +6.24 vs base, zurdo
−0.55 vs diestro, +10 cm de altura +2.86. Estilo persiste: ace% r = 0.94.
Página: `docs/estilos.html`. Código: `tennis/src/atp_matchup_styles.py`
→ `docs/data/atp_matchup_styles.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 26. Zona roja y EPA (NFL 2021–2026)
29,023 jugadas: drive que entra anota TD el 58.5%. Goal-to-go: carrera
+0.089 EPA vs pase −0.048 (turnover 0.8% vs 2.7%); de 11–15 manda el pase.
Persistencia equipo r = 0.24. Página: `docs/zona-roja.html`. Código:
`nfl/src/nfl_red_zone_epa.py` → `docs/data/nfl_red_zone.json`.

### 27. Framing del catcher (proxy rotulado, MLB 2026)
La caché Statcast solo trae bolas en juego (0 tomados en 124,611 filas):
no mide framing. Proxy de localización/contacto por catcher (ID
Statcast, sin nombres en caché): cuota de borde 45.7%, persistencia
split-half r = 0.076. Página: `docs/framing.html`. Código:
`mlb/src/mlb_catcher_framing_proxy.py` →
`docs/data/mlb_catcher_framing_proxy.json`. Datos: Baseball Savant/Statcast.

### 28. Formaciones (fútbol, Mundial 2022)
128 salidas: 4-3-3 (36) y 4-2-3-1 (32) empatan en minutos; xG dif./90
+0.44 (4-2-3-1), +0.15 (4-3-3), −0.20 (4-4-2); línea de 3 −0.33 contra
+0.12 la de 4, con sesgo de marcador declarado. 90 cambios de dibujo de
243 ajustes. Página: `docs/formaciones.html`. Código:
`football/src/wc2022_formations.py` → `docs/data/wc2022_formations.json`.
Data: StatsBomb open data.

### 29. Zurdos y altura en profundidad (tenis ATP)
31,870 partidos 2015–2026: zurdo vs diestro −0.59/100 sobre el ranking
y −0.06 pp en el modelo conjunto (cero); +10 cm = +2.69 pp, con
interacción arcilla −3.24 (neto ≈0) e hierba +3.52 (neto ≈+6.2).
Página: `docs/zurdos-altura.html`. Código:
`tennis/src/atp_lefty_height.py` → `docs/data/atp_lefty_height.json`.
Datos: Sackmann, CC BY-NC-SA 4.0; corte 25 may 2026.

### 30. Play-action y EPA (NFL 2022–2026, FTN charting)
90,163 pases chartados (join 100%): play-action 22.0%, +0.086 EPA vs
−0.015 sin engaño; ajustado por down/distancia/zona +0.037 vs −0.010.
Shotgun con engaño +0.080. Página: `docs/play-action.html`. Código:
`nfl/src/nfl_play_action_epa.py` → `docs/data/nfl_play_action.json`.
Datos: nflverse (FTN charting; EPA nflfastR).

### 31. Robo de base y RE condicional (MLB 2026, caché BIP rotulada)
0 robos/ponches/bases en la caché: RE condicional a bola en juego (NO
RE24) y break-even teórico: robar 2ª 70.4/69.4/64.3% según outs,
robar 3ª con 2 outs 92.4%, home sin outs 97.0%. Página:
`docs/robo-base.html`. Código: `mlb/src/mlb_run_expectancy_steal.py`
→ `docs/data/mlb_run_expectancy.json`. Datos: Baseball Savant/Statcast.

### 32. Árbitros y faltas (fútbol, Mundial 2022)
1,775 faltas (27.7/partido) y 224 tarjetas (3.5/partido): Oliver 41.3
faltas/partido (34.5 encogido), Mateu Lahoz 59 faltas y 13 tarjetas en
Países Bajos–Argentina; falta en campo propio, 16.9 tarjetas/100 contra
7.6 en campo rival. Un partido sin árbitro en metadata, declarado.
Página: `docs/arbitros.html`. Código:
`football/src/wc2022_referee_fouls.py` → `docs/data/wc2022_referee_fouls.json`.
Data: StatsBomb open data.

### 33. Retiros y walkovers (tenis ATP 2015–2026)
877 retiros (2.75% de 31,870 empezados) y 195 walkovers (0.61% de
programados); Grand Slam 3.69%, dura 2.92% contra arcilla 2.50%; solo
47 retiros iban ganando en sets; el beneficiario gana el siguiente
partido el 43.9%. Página: `docs/retiros.html`. Código:
`tennis/src/atp_retirements_walkovers.py` → `docs/data/atp_retirements.json`.
Datos: Sackmann, CC BY-NC-SA 4.0; corte 25 may 2026.

### 34. Two-minute drill (NFL 2021–2026)
22,517 jugadas en los últimos 120 s; drill Q4 perdiendo por 1–8:
3,707 jugadas, +0.014 EPA, turnover 5.1%, carrera +0.212 contra pase
−0.025 (selección declarada); 810 drives anotan el 39.1%. Últimos
30 s: −0.137 EPA y 10.9% turnover. Página: `docs/dos-minutos.html`.
Código: `nfl/src/nfl_two_minute_drill.py` → `docs/data/nfl_two_minute.json`.
Datos: nflverse/nflfastR (2026 en curso).

### 35. Ángulo de salida y sweet spot (MLB 2026)
123,430 bolas en juego: sweet spot 8–32° = 35.3% del contacto y
0.671 xwOBA contra 0.193 fuera; pico 12–14° (0.773); óptimo 12–16°
por debajo de 100 mph y 28–32° con 100+ (1.310/1.902 xwOBA).
Persistencia de cuota split-half r = 0.27. Página: `docs/angulo.html`.
Código: `mlb/src/mlb_launch_angle_sweet_spot.py` →
`docs/data/mlb_launch_angle.json`. Datos: Baseball Savant/Statcast.

### 36. Penales y el hueco del VAR (fútbol, Mundial 2022)
23 penales en juego, 17 goles (73.9% vs 18.0 esperados por xG): espera
<150 s, 13/13; 150+ s, 4/10 (demora mediana 144 s). Argentina 5 a favor,
neto +3. Tanda 63.4% (26/41). **Sin eventos VAR en StatsBomb**: bloqueo
rotulado, demora = proxy, cero números VAR. Página: `docs/penales.html`.
Código: `football/src/wc2022_penalties_var.py` → `docs/data/wc2022_penalties.json`.
Data: StatsBomb open data.

### 37. Momentum en el set decisivo (tenis ATP)
10,036 sets decisivos 2015–2026: quien ganó el set previo gana el
decisivo 53.0% vs 50.4% esperado por ranking (residuo +2.67/100, SE 0.5).
Tras 6-2, +5.09; tras tiebreak, +1.27; arcilla +0.94, dura +3.65;
favorito −3.57, no favorito +9.22 (selección declarada). Página:
`docs/set-decisivo.html`. Código: `tennis/src/atp_deciding_set_momentum.py`
→ `docs/data/atp_deciding_momentum.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 38. Prórroga y primera posesión (NFL 2021–2026)
102 prórrogas: primera posesión 60-37-5, 61.9% sin empates (IC
51.9–70.9), 0.613 observado vs 0.556 WP nflfastR; estable entre eras
(59.1/62.5/63.0%) pese a la doble posesión. TD en primer drive 22/23;
despeje inicial 40.5%. **La moneda no está en el play-by-play**: primera
posesión = proxy rotulado. Página: `docs/prorroga.html`. Código:
`nfl/src/nfl_overtime_coin_toss.py` → `docs/data/nfl_overtime.json`.

### 39. Distancia de jonrón y efecto parque (MLB 2026)
5,570 HR (media 396.7 ft): ATH obs/esp 1.31 (+63.1), HOU 1.20 con HR
cortos (380.9 ft, residuo −11.3), COL 417.0 ft y residuo +21.2 con
obs/esp 1.02; STL 0.70. Correlación frecuencia-distancia ≈0. Jalado
7.05 HR/100 BIP, centro 2.93 a 417.3 ft. Página: `docs/jonrones.html`.
Código: `mlb/src/mlb_home_run_park_effects.py` → `docs/data/mlb_hr_parks.json`.
Datos: Baseball Savant/Statcast.

### 40. Transición y contraataque (fútbol, Mundial 2022) · En curso · push en cola
4,032 recuperaciones en juego abierto: tiro en ≤10 s el 2.6% (109 tiros,
15 goles), xG/tiro 0.114 contra 0.095 asentado; sensibilidad ≤5 s 0.145,
≤15 s 0.119. Por zona: tercio de ataque 17.5% tira rápido y rinde
0.021 xG/recuperación, defensivo 0.5% y 0.0007. Inglaterra 0.0114 por
recuperación; Canadá, cero tiros rápidos. Página: `docs/transicion.html`.
Código: `football/src/wc2022_transitions.py` → `docs/data/wc2022_transitions.json`.
Data: StatsBomb open data.

### 41. Break points contra tu propio nivel (tenis ATP) · En curso · push en cola
400,702 break points (29,582 partidos): salvados 61.1% contra 64.0% de
saque fuera de break point (−2.86/100); conversión espejo +2.86. Sinner
salva a su nivel (+0.06), Kyrgios convierte +5.81 encogido; persistencia
split-half r = 0.18/0.20. **Sin estado del juego en la fuente** (agregado
por partido, rotulado). Página: `docs/break-points.html`. Código:
`tennis/src/atp_break_points.py` → `docs/data/atp_break_points.json`.
Datos: Sackmann, CC BY-NC-SA 4.0, corte 2026-05-25.

### 42. Modelo de gol de campo (NFL 2021–2026) · En curso · push en cola
6,412 intentos (85.3%; 119 bloqueados = fallo): logística propia
distancia+cuadrado, 50 yd 73.4%, 60 yd 58.1% (sin bloqueados 50 yd:
75.4%). Distancia media 38.6→40.9 yd con acierto estable; coef. por
temporada ajustado positivo. Dicker +8.4 exceso encogido, Moody −4.7.
Clima solo donde poblado (3,316 outdoor con viento). Página:
`docs/pateadores.html`. Código: `nfl/src/nfl_field_goals.py` →
`docs/data/nfl_field_goals.json`.

### 43. Tercera vuelta al orden (MLB 2026) · En curso · push en cola
123,430 BIP: xwOBA al contacto 0.357/0.367/0.376 en 1ª/2ª/3ª vuelta;
pareado por salida (3,977) +0.019 (SE 0.005), EV +1.26 mph, velocidad
−0.92 mph. Inning 7+ baja (0.355, bullpen). **Condicional a contacto**:
caché BIP sin ponches/bases, rotulado. Página: `docs/tercera-vuelta.html`.
Código: `mlb/src/mlb_times_through_order.py` → `docs/data/mlb_tto.json`.
Datos: Baseball Savant/Statcast.

### 44. Calibración del xG (fútbol, Mundial 2022) · En curso · push en cola
1,430 tiros sin penal: 152 goles contra 137.9 xG (+14.1, z=1.4, ruido
compatible); Brier 0.076 contra 0.095 de la tasa base, log-loss 0.267
contra 0.339. Decil 9: 34 goles contra 25.2 esperados. Países Bajos
+5.0 sobre su xG, Bélgica −2.7. 172 goles del marcador = 169 de tiro
+ 3 autogoles sin xG, declarado. Página: `docs/calibracion-xg.html`.
Código: `football/src/wc2022_xg_calibration.py` → `docs/data/wc2022_xg_calibration.json`.
Data: StatsBomb open data.

### 45. Especialización por superficie (tenis ATP) · En curso · push en cola
31,793 partidos: residuo contra el Elo general por superficie.
Darderi +11.9/100 en arcilla, Musetti +9.8, Ruud +9.5; Medvedev
−11.2 en arcilla; Mannarino +9.0 hierba / −15.6 arcilla. Persistencia
split-half r=0.42 dura, 0.25 arcilla, 0.22 hierba (n=10). Página:
`docs/superficies.html`. Código: `tennis/src/atp_surface_specialization.py`
→ `docs/data/atp_surface_specialization.json`. Datos: Sackmann,
CC BY-NC-SA 4.0, corte 2026-05-25.

### 46. Conversión de dos puntos (NFL 2021–2026) · En curso · push en cola
782 intentos, 48.2% dentro contra 95.1% del extra point: EV en puntos
0.964 contra 0.951 (equilibrio 47.5%), pero en Q1–Q3 solo se intenta
el 4.5%. Correr entra el 58.5%, pasar el 44.4% (selección declarada).
Modelo FG pieza 42 a 33 yd: 94.7% contra 95.1% observado. Página:
`docs/dos-puntos.html`. Código: `nfl/src/nfl_two_point_decisions.py`
→ `docs/data/nfl_two_point.json`. Datos: nflverse CC-BY 4.0.

### 47. Platoon splits (MLB 2026) · En curso · push en cola
123,382 BIP: manos opuestas 0.369 xwOBA al contacto contra 0.352 del
mismo lado (+0.017); el zurdo gana +0.026 contra diestro, el diestro
+0.009 contra zurdo. Zurdo-zurdo 0.346, la celda peor. 44 ambidiestros
observables por comportamiento. **Condicional a contacto**, rotulado.
Página: `docs/platoon.html`. Código: `mlb/src/mlb_platoon_splits.py`
→ `docs/data/mlb_platoon.json`. Datos: Baseball Savant/Statcast.

### 48. Reinicios: banda, meta y tiro libre (fútbol, Mundial 2022) · En curso · push en cola
2,617 saques de banda: 0.0029 xG/lanzamiento en 15 s (córner 0.0347,
12×); banda defensivo neto −0.0007, ofensivo +0.0046; tiro libre
ofensivo 0.0132. Meta corto completa 99.7% y neto ≈0; largo 50+
completa 35.4% y neto +0.0035 (ventana, no posesión). Página:
`docs/reinicios.html`. Código: `football/src/wc2022_restarts.py` →
`docs/data/wc2022_restarts.json`. Data: StatsBomb open data.

### 49. Tiebreaks a fondo (tenis ATP) · En curso · push en cola
15,238 tiebreaks 2015–2026 (corte 25 may 2026): 23.3% extendidos;
modelo saque/resto tímido en extremos (decil alto 54.9% esp. vs 61.4%
obs.); Djokovic 67.4% vs 56.7% esperado, pero residuo split-half
r=0.005 (65 jugadores). Sin secuencia punto a punto: sin mini-breaks,
rotulado. Página: `docs/tiebreaks.html`. Código:
`tennis/src/atp_tiebreak_deep.py` → `docs/data/atp_tiebreak_deep.json`.
Datos: Sackmann, CC BY-NC-SA 4.0, agregados.

### 50. Despejes y campo (NFL 2021–2026) · En curso · push en cola
11,998 despejes: bruto 46.9, neto de campo 41.7, touchback 7.3%,
dentro-20 38.2%. Territorio propio neutral (7,672): modelo EP pide ir
33.1%, se despeja en 86.2% de esos casos, 0.098 EP/decisión; 4ª y 1
se despeja 61.6%. EV en puntos, no win probability. Página:
`docs/despejes.html`. Código: `nfl/src/nfl_punt_decisions.py` →
`docs/data/nfl_punt_decisions.json`. Datos: nflverse CC-BY 4.0.

### 51. Spray y posicionamiento (MLB 2026) · En curso · push en cola
123,321 BIP condicional a contacto: pull 44.8%, centro > pull >
opuesto en xwOBA; alineación no estándar 36.4% (shade 26.1%,
strategic 10.2%); roletazo pull pareado AVG 0.187→0.179, xwOBA
0.222→0.225. Caché solo 2026: sin comparación pre/post shift,
declarado. Página: `docs/spray-defensa.html`. Código:
`mlb/src/mlb_spray_defense.py` → `docs/data/mlb_spray_defense.json`.
Datos: Baseball Savant/Statcast.

### 52. Compactez defensiva, freeze frame (fútbol, Mundial 2022) · En curso · push en cola
1,424 tiros sin penal con freeze frame: pocos defensores entre tiro y
portería 0.174 xG/tiro, muro 0.037; bloque hundido 0.137 vs alto
0.060; estrecho concede más que ancho (0.117 vs 0.078). Proxy
condicionado a conceder el tiro (sin tracking en open data), rotulado.
Página: `docs/compactez.html`. Código:
`football/src/wc2022_defensive_compactness.py` →
`docs/data/wc2022_defensive_compactness.json`. Data: StatsBomb open data.

### 53. Remontadas desde set abajo (tenis ATP) · En curso · push en cola
30,909 veces set abajo 2015–2026 (corte 25 may 2026): remonta 19.7%;
favorito claro 35.4%, no favorito claro 8.8%, 0-2 en best-of-5 6.2%,
primer set en tiebreak 24.5% vs 18.5%. Djokovic 50.3% (73/145). Sin
puntos por ronda en la fuente: defensa de puntos no calculable,
pivote declarado. Página: `docs/remontadas.html`. Código:
`tennis/src/atp_comeback_set_down.py` → `docs/data/atp_comeback.json`.
Datos: Sackmann, CC BY-NC-SA 4.0, agregados.

### 54. Presión al QB, proxy qb_hit (NFL 2021–2026) · En curso · push en cola
110,052 dropbacks: limpio +0.150 EPA, golpeado sin sack −0.234
(40.4% completos, INT 4.3%), sack −1.417. Golpe+sack 15.6%; 3º y 7+
23.4%. Persistencia tasa por QB r=0.64 > equipo 0.45; residuo bajo
golpe Prescott +0.147 encogido. Sin hurries/throwaway en pbp abierto,
rotulado. Página: `docs/presion-qb.html`. Código:
`nfl/src/nfl_qb_pressure_proxy.py` → `docs/data/nfl_qb_pressure.json`.
Datos: nflverse CC-BY 4.0.

### 55. Tipo de lanzamiento y conteo (MLB 2026) · En curso · push en cola
123,869 BIP condicional a contacto: recta 0.384 xwOBA (residuo por
conteo +0.022), cambio 0.334 (−0.025), splitter 0.336; conteo 3-0
0.463 (245 BIP), 0-2 0.325; adelante bateador 0.389 vs dos strikes
0.343. Caché BIP solo 2026, sin whiffs: valor total en pieza 16.
Página: `docs/tipo-conteo.html`. Código:
`mlb/src/mlb_pitch_type_count.py` → `docs/data/mlb_pitch_type_count.json`.
Datos: Baseball Savant/Statcast.

### 56. Estado del marcador (fútbol, Mundial 2022) · En curso · push en cola
64 partidos, 1,430 tiros sin penal con exposición minutos-equipo por
diferencial: desde el 75' perdiendo 4.19 tiros/30 con 0.072 xG/tiro,
liderando 2.98 con 0.139 y 0.414 xG/30 vs 0.302. Con +2, 0.426 xG/30;
con −2, 0.230. Prórroga (5 partidos) 3.90 tiros/30 y 0.342 xG/30, sin
caída de volumen. Página: `docs/estado-marcador.html`. Código:
`football/src/wc2022_game_state.py` → `docs/data/wc2022_game_state.json`.
Data: StatsBomb open data (no comercial).

### 57. Head-to-head vs Elo (tenis ATP 2016–2026) · En curso · push en cola
28,931 partidos, 126 parejas con 8+ reuniones: dispersión del residuo
contra Elo 0.139, menor que el azar binomial 0.144; split-half r=−0.09
(51 parejas 10+). Extremos Zverev 8-0 a Cilic (4.6 esperadas) y Fritz
+33.1/100 vs Zverev son la cola esperada. Página: `docs/h2h.html`.
Código: `tennis/src/atp_h2h_residuals.py` → `docs/data/atp_h2h_residuals.json`.
Datos: Sackmann, CC BY-NC-SA 4.0, agregados, corte 2026-05-25.

### 58. Garbage time (NFL 2021–2026) · En curso · push en cola
192,048 jugadas: 15.1% con WP ≤5% o ≥95%. Perdiendo feo −0.056
EPA/jugada vs +0.016 neutral, 77.2% pase, INT 2.85%; QB perdiendo feo
−0.084 EPA/db. Hasta 33.3% de yardas de pase de un QB en garbage.
Página: `docs/garbage-time.html`. Código: `nfl/src/nfl_garbage_time.py`
→ `docs/data/nfl_garbage_time.json`. Datos: nflverse CC-BY 4.0.

### 59. Consistencia de exit velocity (MLB 2026) · En curso · push en cola
123,430 BIP: p90 EV persiste r=0.91 split-half (media 0.83) y predice
xwOBA de la otra mitad r=0.71 (media 0.69); sd/IQR no predicen
(r≈0). Cruz p90 111.2 mph, Wood media 95.4. Condicional a contacto,
solo 2026. Página: `docs/consistencia-ev.html`. Código:
`mlb/src/mlb_ev_consistency.py` → `docs/data/mlb_ev_consistency.json`.
Datos: Baseball Savant/Statcast.

### 60. Cambio de orientación y conducciones (fútbol, Mundial 2022) · En curso · push en cola
62,252 pases abiertos: el switch (|Δy|≥30) suma 0.0040 xT/intento vs
0.0013 del resto, 77.1% de acierto; diagonal larga 54.0%. Musiala
1.44 xT conduciendo > Messi 1.34. Página: `docs/cambio-orientacion.html`.
Código: `football/src/wc2022_switch_carries.py` →
`docs/data/wc2022_switch_carries.json`. Data: StatsBomb open data (no comercial).

### 61. Ranking ATP vs Elo (tenis ATP 2016–2026) · En curso · push en cola
28,455 partidos: favorito por ranking acierta 64.3%, por Elo 64.0%.
En 5,299 desacuerdos el pick Elo gana 49.4%; con brecha 150+, 66.1%.
Mannarino 45 vs rango Elo 121. Página: `docs/ranking-elo.html`.
Código: `tennis/src/atp_rank_vs_elo.py` → `docs/data/atp_rank_vs_elo.json`.
Datos: Sackmann, CC BY-NC-SA 4.0, agregados, corte 2026-05-25.

### 62. Motion pre-snap (NFL 2022–2026) · En curso · push en cola
157,316 jugadas FTN: motion 37.6% (2022) → 58.5% (2026), EPA ajustado
+0.004 vs −0.004; play-action con motion +0.049, pase sin engaño sin
ganancia. FTN no trae shift. Página: `docs/motion.html`. Código:
`nfl/src/nfl_motion_epa.py` → `docs/data/nfl_motion.json`. Datos: nflverse CC-BY 4.0.

### 63. Auditoría barrel (MLB 2026) · En curso · push en cola
123,430 BIP: barrel reconstruido 7.1%, xwOBA 1.287, HR 51.1%; justo
fuera de la cuña 0.644. Barrel% persiste r=0.72 < hard-hit 0.79.
Condicional a contacto. Página: `docs/barrel.html`. Código:
`mlb/src/mlb_barrel_audit.py` → `docs/data/mlb_barrel_audit.json`.
Datos: Baseball Savant/Statcast.

### 64. Duelos y segunda jugada (fútbol, Mundial 2022) · En curso · push en cola
4,408 aéreos: xG neto a 10 s +0.0008 ganado vs −0.0008 perdido;
tackle +0.0039 vs −0.0038 (brecha 5x). Aéreo ganado 56.3% en tercio
propio, 43.7% en el rival. Página: `docs/duelos.html`. Código:
`football/src/wc2022_duels_second_ball.py` → `docs/data/wc2022_duels.json`.
Data: StatsBomb open data (no comercial).

### 65. Entrada al cuadro vs Elo (tenis ATP 2016–2026) · En curso · push en cola
28,931 partidos: qualifier +4.25 victorias/100 sobre Elo, wildcard
−2.33, lucky loser −1.04. Q en Masters +7.42; WC en arcilla −4.92.
Página: `docs/entrada-cuadro.html`. Código:
`tennis/src/atp_entry_types.py` → `docs/data/atp_entry_types.json`.
Datos: Sackmann, CC BY-NC-SA 4.0, agregados, corte 2026-05-25.

### 66. QB novato y capital de draft (NFL 2021–2026) · En curso · push en cola
Años 1–3: pick 1–10 −0.014 EPA/db, no drafteado −0.240;
supervivencia año 3 66.7% vs 6.3% pick 106+. Spearman pick–EPA
−0.31; Purdy (262) lidera +0.191. Página: `docs/draft-qb.html`.
Código: `nfl/src/nfl_rookie_qb_draft.py` →
`docs/data/nfl_rookie_qb_draft.json`. Datos: nflverse CC-BY 4.0.

### 67. Rodados vs elevados (MLB 2026) · En curso · push en cola
123,929 BIP: quintil rodador HR 3.68% vs 5.49% elevado, xwOBA
0.360 vs 0.371; HR/elevado plano. GB% persiste r=0.66.
Condicional a contacto. Página: `docs/rodados.html`. Código:
`mlb/src/mlb_gb_fb_pitchers.py` → `docs/data/mlb_gb_fb_pitchers.json`.
Datos: Baseball Savant/Statcast.

### 68. Velocidad de construcción y directness (fútbol, Mundial 2022) · En curso · push en cola
8,721 posesiones con inicio x<80: xG/posesión 0.0008 (0–5 s) a 0.0201
(45+ s); xG/tiro pico 0.113 en 10–20 s. Túnez más directo (3.43),
España más lento (1.45); directness–xG r=−0.32. Sesgo de
supervivencia declarado. Página: `docs/construccion.html`. Código:
`football/src/wc2022_buildup_speed.py` → `docs/data/wc2022_buildup.json`.
Data: StatsBomb open data (no comercial).

### 69. Carga y fatiga vs Elo (tenis ATP 2016–2026) · En curso · push en cola
28,931 partidos: sin carga previa (proxy 14) −1.84 victorias/100 vs
Elo, con 3–4 partidos +1.64; diferencial ≥+2 vale +3.08. Sin fecha
exacta de partido en la fuente: proxy por semana de torneo declarado.
Página: `docs/fatiga.html`. Código: `tennis/src/atp_fatigue_load.py`
→ `docs/data/atp_fatigue.json`. Datos: Sackmann, CC BY-NC-SA 4.0,
agregados, corte 2026-05-25.

### 70. Goal-line: carrera contra pase (NFL 2021–2026) · En curso · push en cola
5,414 jugadas dentro de la 3: carrera +0.140 EPA/TD 46.3%, pase
−0.081/35.0% con doble turnover; QB sneak +0.500, play-action +0.060.
Sin personnel en pbp ni FTN: proxy backfield/box rotulado. Página:
`docs/goal-line.html`. Código: `nfl/src/nfl_goal_line.py` →
`docs/data/nfl_goal_line.json`. Datos: nflverse CC-BY 4.0.

### 71. Popup e infield fly (MLB 2026) · En curso · push en cola
123,929 BIP: popup 7.4% del contacto, xwOBA 0.031, hit 1.7%.
Persiste r=0.63 bateador y 0.53 lanzador; Mullins 17.1%, Wood 1.8%;
sweeper 10.6%, sinker 4.5%. Condicional a contacto. Página:
`docs/popup.html`. Código: `mlb/src/mlb_popup_profiles.py` →
`docs/data/mlb_popup.json`. Datos: Baseball Savant/Statcast.

### 72. Entradas al último tercio (fútbol, Mundial 2022) · En curso · push en cola
5,153 entradas (47.9% de posesiones): canal central 19.3% y 0.0265
xG/entrada contra 0.0134 izquierdo; conducción 0.0292 contra pase
0.0134; contraataque 0.0645. Alemania 0.0427, Australia 0.0061;
volumen–eficiencia r=0.05. Página: `docs/tercio-final.html`. Código:
`football/src/wc2022_final_third_entries.py` →
`docs/data/wc2022_final_third.json`. Data: StatsBomb open data (no comercial).

### 73. Bajo techo vs aire libre, proxy (tenis ATP 2016–2026) · En curso · push en cola
Sin campo venue en la fuente: proxy por nombre de torneo, solo dura
(3,172 indoor / 10,077 outdoor / 15,682 excluidos). Saque ganado
65.0% vs 64.0%, favorito −1.36 vs −2.30/100 vs Elo; especialista
split-half r=0.05. Página: `docs/bajo-techo.html`. Código:
`tennis/src/atp_indoor_proxy.py` → `docs/data/atp_indoor.json`.
Datos: Sackmann, CC BY-NC-SA 4.0, agregados, corte 2026-05-25.

### 74. Blitz y pass rushers FTN (NFL 2022–2026) · En curso · push en cola
94,732 dropbacks: blitz 28.0%, EPA 0.006 vs 0.034 sin blitz, sack
8.3% vs 5.9%, INT plana; 5 rushers 0.026 ≈ 4 (0.029), 6+ −0.012.
MIN blitz 44.9%; Purdy +0.131 vs blitz. Sin personnel/shift en FTN.
Página: `docs/blitz.html`. Código: `nfl/src/nfl_blitz_rushers.py` →
`docs/data/nfl_blitz.json`. Datos: nflverse CC-BY 4.0 + FTN.

### 75. Velocidad del lanzamiento y EV (MLB 2026) · En curso · push en cola
123,382 BIP: EV medio pico 90.0 mph contra 93–95, 88.2 contra 99+;
xwOBA 0.373 a 90–93 contra 0.338 a 99+. Pendiente EV por bateador
persiste r=0.44; 0-0 por banda. Sin secuencia/tunneling en la caché.
Página: `docs/velocidad-lanzamiento.html`. Código:
`mlb/src/mlb_pitch_speed_ev.py` → `docs/data/mlb_pitch_speed.json`.
Datos: Baseball Savant/Statcast.

### 76. Tipos de pase clave (fútbol, Mundial 2022) · En curso · push en cola
1,430 tiros sin penal: filtrado 0.222 xG/tiro, cutback 0.152, centro
0.129, otro pase clave 0.071; por 100 pases 3.75/3.52/2.02. Centro
raso 0.191 contra alto 0.108. Jerarquía cutback>filtrado>centro
declarada (solapes 87/4). Página: `docs/pase-clave.html`. Código:
`football/src/wc2022_shot_assist_types.py` →
`docs/data/wc2022_shot_assists.json`. Data: StatsBomb open data.

### 77. Formato Bo5 vs Bo3 (tenis ATP 2016–2026) · En curso · push en cola
28,154 partidos sin retiros: favorito +1.51/100 vs Elo en Bo5 contra
−3.00 en Bo3; teoría sets i.i.d. 73.2% contra 71.3% observado. Bo5
casi todo Grand Slam (confusión declarada); sin altitud/sede en la
fuente. Página: `docs/formato-sets.html`. Código:
`tennis/src/atp_best_of_format.py` → `docs/data/atp_format.json`.
Datos: Sackmann, CC BY-NC-SA 4.0, agregados, corte 2026-05-25.

### 78. Tiro profundo y agresividad (NFL 2021–2026) · En curso · push en cola
102,954 intentos: profundo 20+ (11.5%) +0.318 EPA e INT 6.1%; banda
15–19 óptima (+0.350). Cuota profunda QB persiste r=0.42 > EPA
r=0.29; quintiles planos. Página: `docs/tiro-profundo.html`. Código:
`nfl/src/nfl_deep_shots.py` → `docs/data/nfl_deep.json`.
Datos: nflverse CC-BY 4.0.

### 79. Superficie de hit EV×ángulo (MLB 2026) · En curso · push en cola
Logística propia P(hit|EV,LA), 123,430 BIP, prueba temporal: AUC
0.824, Brier 0.157 (solo EV 0.678, solo ángulo 0.768); calibración
≤7.6 pp por decil. 90 mph/15° = 65.3%. Página:
`docs/superficie-hit.html`. Código:
`mlb/src/mlb_hit_probability_surface.py` →
`docs/data/mlb_hit_surface.json`. Datos: Statcast BIP, condicional
a contacto.

### 80. Pie débil y definición (fútbol, Mundial 2022) · En curso · push en cola
218 tiros con el pie débil (proxy desde pases): 0.101 xG/tiro y +1.83
goles-xG/100 contra 0.084/+1.22 del dominante; selección declarada
(más cerca y centrado). En xG<.05 el débil marcó 0/87. Página:
`docs/pie-debil.html`. Código: `football/src/wc2022_weak_foot.py` →
`docs/data/wc2022_weak_foot.json`. Data: StatsBomb open data.

### 81. Tiebreak del set final (tenis ATP 2016–2026) · En curso · push en cola
1,628 tiebreaks decisivos: favorito 52.5% (Slam 49.2%, Masters
54.0%) contra 58.5% en final normal; residuo −12.71/100 vs −6.72.
Super tiebreak solo Laver/Davis (68, excluidos). Página:
`docs/tiebreak-final.html`. Código:
`tennis/src/atp_final_set_tiebreak.py` →
`docs/data/atp_final_tiebreak.json`. Datos: Sackmann, CC BY-NC-SA
4.0, agregados, corte 2026-05-25.

### 82. Pase pantalla y YAC (NFL 2022–2026) · En curso · push en cola
8,390 screens FTN: EPA −0.046, completos 85.3%, YAC 9.55/completo,
air −3.19; contra blitz −0.008, por el medio −0.148. Página:
`docs/screen.html`. Código: `nfl/src/nfl_screen_pass.py` →
`docs/data/nfl_screen.json`. Datos: nflverse CC-BY 4.0 + FTN.

### 83. Persistencia del sweet spot (MLB 2026) · En curso · push en cola
Mitades temporales: sweet spot r=0.265 (pendiente 0.271) contra EV
r=0.781 y ángulo r=0.754; mes a mes r=0.131; sweet permitido del
lanzador r=0.159. Página: `docs/persistencia-sweet.html`. Código:
`mlb/src/mlb_sweet_spot_persistence.py` →
`docs/data/mlb_sweet_persistence.json`. Datos: Statcast BIP,
condicional a contacto.

### 84. Primer toque vs controlado (fútbol, Mundial 2022) · En curso · push en cola
468 tiros al primer toque: 0.135 xG/tiro y 15.2% de conversión contra
0.078/8.4% controlado; dentro de bandas casi todo es selección, salvo
xG .35+ (28/41, +13.69/100). Página: `docs/primer-toque.html`. Código:
`football/src/wc2022_first_time_shots.py` →
`docs/data/wc2022_first_time.json`. Data: StatsBomb open data.

### 85. Hold por sets jugados (tenis ATP 2016–2026) · En curso · push en cola
Hold 79.4% en 27,035 partidos; Bo3 a 3 sets 80.0% contra 79.0% a 2
(paridad, no frescura). Break-back y hold por número de set imposibles
sin secuencia: pivote declarado. Página: `docs/hold-saque.html`.
Código: `tennis/src/atp_hold_by_sets.py` →
`docs/data/atp_hold_sets.json`. Datos: Sackmann, CC BY-NC-SA 4.0,
agregados, corte 2026-05-25.

### 86. Tercer down por distancia (NFL 2021–2026) · En curso · push en cola
39,552 terceros downs: 69.3% en 3º y 1 → 36.5% en 3º y 7 → 9.9% en
15+. Residuo por distancia: Purdy +8.33/100, Buffalo +5.81/100;
persistencia equipo r=0.336. Página: `docs/tercera-distancia.html`.
Código: `nfl/src/nfl_third_down_distance.py` →
`docs/data/nfl_third_down.json`. Datos: nflverse CC-BY 4.0.

### 87. Fly jalado y persistencia (MLB 2026) · En curso · push en cola
33,237 flies: jalado 28.9%, xwOBA 0.608 y 36.7% HR contra 0.215
opuesto; cuota jalada persiste r=0.611 entre mitades, lanzador
r=0.060. Página: `docs/fly-jalado.html`. Código:
`mlb/src/mlb_pulled_fly_persistence.py` →
`docs/data/mlb_pulled_fly.json`. Datos: Statcast BIP, condicional a
contacto.

### 88. Rebote y segunda ocasión (fútbol, Mundial 2022) · En curso · push en cola
154 tiros de orden 2+ en la posesión: 0.150 xG/tiro y 11.7% de
conversión; a ≤3 s, 0.242 xG y 15/79 goles. Sumar xG de la posesión
doble-cuenta (−9.58/100 en posesiones de 2 tiros). Página:
`docs/rebote.html`. Código: `football/src/wc2022_rebound_shots.py` →
`docs/data/wc2022_rebound.json`. Data: StatsBomb open data.

### 89. Costo de la doble falta (tenis ATP 2016–2026) · En curso · push en cola
161,124 DF, 9.6% de los segundos: costo contable 0.562 puntos por DF
y 1.67 por partido (hierba 2.03, arcilla 1.51). Asegurar el segundo
deja de pagar si el % sin DF cae >0.61 pp por cada 1 pp menos de DF.
Página: `docs/doble-falta.html`. Código:
`tennis/src/atp_double_fault_cost.py` → `docs/data/atp_double_fault.json`.
Datos: Sackmann, CC BY-NC-SA 4.0, agregados, corte 2026-05-25.

### 90. Tempo y no-huddle (NFL 2021–2026) · En curso · push en cola
19,203 jugadas no-huddle: en neutral 0.059 EPA, residuo +0.036,
contra 0.006 del huddle; reloj mediano entre snaps 27 s contra 40 s
(proxy declarado, play_clock en 0). Página: `docs/tempo.html`.
Código: `nfl/src/nfl_tempo_no_huddle.py` → `docs/data/nfl_tempo.json`.
Datos: nflverse CC-BY 4.0.

### 91. Warning track (MLB 2026) · En curso · push en cola
33,230 flies: 1,284 outs a 380+ pies (3.86/100 flies); fly profundo
67.9% jonrón. Colorado 7.15 warning outs/100 y 56.3% de jonrones en
380+; Boston 2.13. Página: `docs/warning-track.html`. Código:
`mlb/src/mlb_warning_track.py` → `docs/data/mlb_warning_track.json`.
Datos: Statcast BIP, condicional a contacto.

### 92. Colocación y dificultad de atajada (fútbol, Mundial 2022) · En curso · push en cola
486 tiros al arco sin penal, colocación proyectada a x=120: pegado al
poste 66.3% gol contra 12.2% al centro con xG parecido; lateral-bajo
62.5% (índice encogido 53.3%). Página: `docs/colocacion-tiro.html`.
Código: `football/src/wc2022_shot_placement.py` →
`docs/data/wc2022_placement.json`. Data: StatsBomb open data.

### 93. Aces y dominio al saque (tenis ATP 2016–2026) · En curso · push en cola
Ace% liga 7.9%; persistencia anual r=0.936 (715 pares); Isner 24.2%
aces y hold 92.9%; 196+ cm 13.1% contra 4.1% bajo 180 cm. Índice de
dominio editorial declarado. Página: `docs/aces-dominio.html`.
Código: `tennis/src/atp_ace_dominance.py` →
`docs/data/atp_ace_dominance.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 94. Scramble QB contra diseñada (NFL 2021–2026) · En curso · push en cola
Scramble +0.404 EPA y 7.51 yardas contra +0.191 diseñada QB (incl.
sneak) y −0.024 no-QB; residuo +0.350. Allen +0.706. Selección de
jugada rota declarada; 554 snaps abortados excluidos. Página:
`docs/scramble-qb.html`. Código: `nfl/src/nfl_qb_scramble.py` →
`docs/data/nfl_qb_scramble.json`. Datos: nflverse CC-BY 4.0.

### 95. Línea y persistencia (MLB 2026) · En curso · push en cola
Sin flag de toque/infield hit en caché BIP: pivote declarado a línea.
23.8% del contacto, xwOBA 0.640 y 62.4% hit, pero cuota persiste
r=0.198 entre mitades contra EV r=0.781. Página: `docs/linea.html`.
Código: `mlb/src/mlb_line_drive_persistence.py` →
`docs/data/mlb_line_drive.json`. Datos: Statcast BIP, condicional.

### 96. Portero escoba y salidas (fútbol, Mundial 2022) · En curso · push en cola
102 Keeper Sweeper (67 Claim x 10.3, 35 Clear x 19.0); asegurar
(173) dejó 0 tiros rivales en 15 s, el puño 20.2% y 0.023 xG.
Proxy sin posición media. Página: `docs/portero-escoba.html`.
Código: `football/src/wc2022_gk_sweeper_claims.py` →
`docs/data/wc2022_gk_sweeper.json`. Data: StatsBomb open data.

### 97. Minutos por punto (tenis ATP 2016–2026) · En curso · push en cola
Resto de 2º saque imposible sin posición/velocidad: pivote a ritmo.
42.3 s/punto (arcilla 43.5, hierba 39.6); persistencia r=0.888.
Página: `docs/ritmo-punto.html`. Código:
`tennis/src/atp_minutes_per_point.py` → `docs/data/atp_minutes_point.json`.
Datos: Sackmann, CC BY-NC-SA 4.0, corte 2026-05-25.

### 98. RPO FTN (NFL 2022–2026) · En curso · push en cola
8,020 RPO (5.11%): pase +0.042 EPA/residuo +0.020 e INT 0.89%;
carrera −0.021/−0.043. KC 9.66% de cuota, Rams 2.05%. Página:
`docs/rpo.html`. Código: `nfl/src/nfl_rpo_value.py` →
`docs/data/nfl_rpo.json`. Datos: nflverse + FTN CC-BY 4.0.

### 99. Campo opuesto y conteo (MLB 2026) · En curso · push en cola
Chase imposible en BIP-only: pivote a spray. Opuesto 26.8%,
xwOBA 0.271; dos strikes 6.06 sencillos opuestos/100 BIP contra
3.68 en conteo favorable. Página: `docs/opuesto.html`. Código:
`mlb/src/mlb_opposite_field_singles.py` →
`docs/data/mlb_opposite_field.json`. Datos: Statcast BIP, condicional.

### 100. Toques en el área y su valor (fútbol, Mundial 2022) · En curso · push en cola
Proxy de eventos declarado: 2,438/11,080 posesiones tocan el área
(22.0%) y concentran 141.9 xG (92.9%); 0.058 xG/posesión contra
0.003 del tercio sin área. Primer toque central 0.081 contra banda
0.041; Alemania 104 eventos/partido. Página: `docs/toques-area.html`.
Código: `football/src/wc2022_penalty_box_touches.py` →
`docs/data/wc2022_box_touches.json`. Data: StatsBomb open data.

### 101. Dominance Ratio (tenis ATP 2016–2026) · En curso · push en cola
DR = resto ganado % / saque perdido % en 27,056 partidos:
persistencia anual r=0.771 (688 pares), Q5 gana 69.5% al año
siguiente contra Q1 44.6%. Sinner 1.482 en 2024–2026; Federer
1.349 en la ventana. Página: `docs/dominancia.html`. Código:
`tennis/src/atp_dominance_ratio.py` →
`docs/data/atp_dominance_ratio.json`. Datos: Sackmann, CC BY-NC-SA.

### 102. Timeouts y valor proxy (NFL 2021–2026) · En curso · push en cola
11,535 timeouts pedidos: 59.0% en los últimos 2:00 de mitad;
residuo firmado de la jugada siguiente +0.048 ofensivo/+0.037
defensivo (proxy, sin contrafactual). Icing solo en FG 50+:
59.4% contra 69.5%. Página: `docs/timeouts.html`. Código:
`nfl/src/nfl_timeout_value.py` → `docs/data/nfl_timeouts.json`.
Datos: nflverse/nflfastR CC-BY.

### 103. Daño en la primera entrada (MLB 2026) · En curso · push en cola
Condicional a contacto (BIP-only): 1ª entrada 0.379 xwOBA y 5.6%
HR contra 0.355/4.3% en la 7ª–9ª; primer lanzamiento en la 1ª
0.402 y 7.2% HR. Persistencia lanzador r=0.487 (27). Página:
`docs/primera-entrada.html`. Código:
`mlb/src/mlb_first_inning_damage.py` →
`docs/data/mlb_first_inning.json`. Datos: Statcast BIP.

### 104. Pases progresivos y proxy rompelíneas (fútbol, Mundial 2022) · En curso · push en cola
12,685/47,040 pases completos de juego abierto progresan 10+
(27.0%, 238,235 de distancia), pero el xG tras progresar es
0.018 contra 0.015 hacia atrás: entrar al área 0.074, through
ball 0.154. Gvardiol lidera distancia (2,763). Página:
`docs/pases-progresivos.html`. Código:
`football/src/wc2022_progressive_passes.py` →
`docs/data/wc2022_progressive_passes.json`. Data: StatsBomb.

### 105. Win ugly: puntos contra victorias (tenis ATP 2016–2026) · En curso · push en cola
El ganador ganó menos puntos en 1,310/27,058 partidos (4.84%);
+1 pp de puntos acompaña +7.7 pp de victorias por temporada.
El índice win ugly persiste solo r=0.209. Página:
`docs/win-ugly.html`. Código: `tennis/src/atp_win_ugly.py` →
`docs/data/atp_win_ugly.json`. Datos: Sackmann, CC BY-NC-SA.

### 106. Jugadas explosivas y persistencia (NFL 2021–2026) · En curso · push en cola
18,479/192,048 jugadas explosivas (9.62%, pase 20+/carrera 10+)
producen 38.8% de yardas positivas. Persistencia ofensiva
r=0.261, defensiva r=0.228, pase permitido r=0.071. Página:
`docs/explosivas.html`. Código:
`nfl/src/nfl_explosive_persistence.py` →
`docs/data/nfl_explosive.json`. Datos: nflverse CC-BY.

### 107. Contacto duro permitido por tipo (MLB 2026) · En curso · push en cola
Condicional a contacto (BIP-only): recta 44.31% duro y 0.384
xwOBA, sweeper 30.44%. Persistencia total r=0.433, recta
r=0.165. Página: `docs/contacto-duro.html`. Código:
`mlb/src/mlb_hard_hit_by_pitch.py` →
`docs/data/mlb_hard_hit_pitch.json`. Datos: Statcast BIP.

### 108. Salida del tercio propio bajo presión (fútbol, Mundial 2022) · En curso · push en cola
15,454 pases desde x<40: 84.0% completados, 69.0% bajo presión
contra 85.7% sin presión. Perderla conduciendo deja 0.013 xG rival
en 15 s contra 0.002 del pase fallado. Página:
`docs/salida-presion.html`. Código:
`football/src/wc2022_defensive_third_buildup.py` →
`docs/data/wc2022_defensive_third.json`. Data: StatsBomb.

### 109. Saque en partidos con set decisivo, proxy (tenis ATP 2016–2026) · En curso · push en cola
Hold del partido entero 79.93% con decisivo (9,020 partidos)
contra 78.93% sin: paridad, no desplome. El hold del set aislado
no se puede calcular con agregados Sackmann (proxy declarado).
Página: `docs/saque-decisivo.html`. Código:
`tennis/src/atp_deciding_set_serve_proxy.py` →
`docs/data/atp_deciding_serve.json`. Datos: Sackmann, CC BY-NC-SA.

### 110. Concentración de targets en zona roja, TE vs WR (NFL 2021–2026) · En curso · push en cola
13,590 targets RZ: TE +0.230 EPA/target y 27.8% TD contra WR
+0.125 y 23.4%. Concentración HHI–EPA r=−0.005 (neutra); cuota TE
persiste r=0.398. Página: `docs/zona-roja-targets.html`. Código:
`nfl/src/nfl_red_zone_targets.py` →
`docs/data/nfl_red_zone_targets.json`. Datos: nflverse CC-BY.

### 111. Caída de EV con dos strikes (MLB 2026) · En curso · push en cola
Condicional a contacto (BIP-only): EV 87.62 mph con dos strikes,
−1.15 contra menos de dos; bat speed −1.61 mph. En 3-2 recupera a
89.54 mph. Página: `docs/dos-strikes.html`. Código:
`mlb/src/mlb_two_strike_ev.py` → `docs/data/mlb_two_strike_ev.json`.
Datos: Statcast BIP.

### 112. Cabezazos y origen del centro (fútbol, Mundial 2022) · En curso · push en cola
252 cabezazos, 0.106 xG/tiro: centro juego abierto 17 goles contra
10.64 xG; córner 2 contra 6.74. Altura sin varianza (High 228,
Low 5): pivote a origen/técnica. Página: `docs/cabezazos.html`.
Código: `football/src/wc2022_headed_shots.py` →
`docs/data/wc2022_headed.json`. Data: StatsBomb.

### 113. Edad pico del saque (tenis ATP 2016–2026) · En curso · push en cola
Ace% meseta 21–28 (~8.0%); 11.42% a los 37+ es supervivencia.
Mejor año ace% mediano 26.7 años. Página: `docs/edad-saque.html`.
Código: `tennis/src/atp_serve_age_peak.py` →
`docs/data/atp_serve_age.json`. Datos: Sackmann, CC BY-NC-SA.

### 114. Fuera de la bolsa / bootleg proxy (NFL 2022–2026) · En curso · push en cola
Fuera 14.38% EPA −0.130; bootleg proxy (PA+fuera) 0.000; fuera
sin PA −0.228, sack 14.76%. Página: `docs/fuera-bolsa.html`.
Código: `nfl/src/nfl_out_of_pocket_epa.py` →
`docs/data/nfl_out_of_pocket.json`. Datos: nflverse CC-BY/FTN.

### 115. Bat speed contra exit velocity (MLB 2026) · En curso · push en cola
Condicional a contacto: +0.917 mph EV por mph de bate (r=0.441);
techo EV 94.39 a 80–82 mph, 93.59 a 82+. Página:
`docs/velocidad-bate.html`. Código: `mlb/src/mlb_bat_speed_ev.py`
→ `docs/data/mlb_bat_speed_ev.json`. Datos: Statcast BIP.

### 116. Field tilt por estado del marcador (fútbol, Mundial 2022) · En curso · push en cola
Perdiendo por uno: 58.9% del último tercio (67.8% desde el 60'),
pero solo 54.5% del xG. España 81.9%, Costa Rica 14.6%.
Página: `docs/field-tilt.html`. Código:
`football/src/wc2022_field_tilt.py` → `docs/data/wc2022_field_tilt.json`.
Data: StatsBomb.

### 117. Edad pico del resto (tenis ATP 2016–2026) · En curso · push en cola
Meseta ~36.4% de puntos de resto de los 17 a los 36; a los 37+
cae a 33.6% (break 16.4%) pese a la supervivencia. Mejor año
mediano 27.0. Página: `docs/edad-resto.html`. Código:
`tennis/src/atp_return_age_peak.py` → `docs/data/atp_return_age.json`.
Datos: Sackmann, CC BY-NC-SA.

### 118. Cuarto cuarto y guion de remontada (NFL 2021–2026) · En curso · push en cola
Q4 perdiendo: 73.1% pase (78.9% por 9–16, +18.8 pp vs Q1–Q3);
ganando 37.7%. EPA pase de remontada −0.039 vs carrera +0.048.
Página: `docs/cuarto-cuarto.html`. Código:
`nfl/src/nfl_q4_pass_rate.py` → `docs/data/nfl_q4_pass.json`.
Datos: nflverse CC-BY.

### 119. Longitud del swing y contacto (MLB 2026) · En curso · push en cola
Condicional a contacto: EV techo 90.89 mph a 7.0–7.5 ft; a igual
bat speed el swing largo pierde 1.15–1.73 mph de EV y gana HR.
Página: `docs/longitud-swing.html`. Código:
`mlb/src/mlb_swing_length_contact.py` →
`docs/data/mlb_swing_length.json`. Datos: Statcast BIP.

### 120. Banquillo tardío y cuota de xG (fútbol, Mundial 2022) · En curso · push en cola
Suplentes: 56.8% del xG sin penales desde el 75' y 24/39 goles.
Proxy de despliegue (suplentes al 75') sin relación monótona con la
cuota tardía (r=0.059). Página: `docs/banquillo-tardio.html`.
Código: `football/src/wc2022_late_bench_xg.py` →
`docs/data/wc2022_late_bench.json`. Data: StatsBomb.

### 121. Altura contra resto (tenis ATP 2016–2026) · En curso · push en cola
De <178 a 198+ cm: saque 60.4%→67.6%, resto 37.8%→34.8%, total
49.2%→51.0%. Por 10 cm: +2.50/−1.74/+0.35 pp. Página:
`docs/altura-resto.html`. Código:
`tennis/src/atp_height_return_tradeoff.py` →
`docs/data/atp_height_return.json`. Datos: Sackmann, CC BY-NC-SA.

### 122. Tush push (proxy) y corto yardaje (NFL 2022–2026) · En curso · push en cola
3ª/4ª y 1–2: proxy convierte 81.8% (EPA +0.314), sneak resto
81.1%, carrera 67.6%, pase 53.5%. Sin personnel: proxy rotulado.
Página: `docs/tush-push.html`. Código:
`nfl/src/nfl_tush_push_proxy.py` → `docs/data/nfl_tush_push.json`.
Datos: nflverse CC-BY/FTN.

### 123. Squared-up proxy y persistencia (MLB 2026) · En curso · push en cola
Condicional a contacto: ratio EV/bat speed mediano 1.272, proxy
squared-up 61.2% de BIP, persistencia r=0.529. El ratio premia al
bate lento (1.322 vs 1.145). Página: `docs/squared-up.html`.
Código: `mlb/src/mlb_squared_up_proxy.py` →
`docs/data/mlb_squared_up.json`. Datos: Statcast BIP.

### 124. Primer gol e importancia (fútbol, Mundial 2022) · En curso · push en cola
Anotar primero: 43–8–6 (75.4% victorias, 89.5% sin perder) en 57
partidos con gol. Gol 0–15' solo 57.1% y 5 de 6 derrotas; en
eliminatoria 13/15 avanzan. Página: `docs/primer-gol.html`.
Código: `football/src/wc2022_first_goal.py` →
`docs/data/wc2022_first_goal.json`. Data: StatsBomb.

### 125. Bagels y breadsticks por brecha Elo (tenis ATP) · En curso · push en cola
30,909 partidos, 81,511 sets: bagel total en U (2.63% parejo,
2.00% brecha 200–299, 2.93% con 300+). Favorito 300+ reparte
2.74%/set y recibe 0.19%. Página: `docs/bagels-elo.html`.
Código: `tennis/src/atp_bagel_breadstick_elo.py` →
`docs/data/atp_bagel_elo.json`. Datos: Sackmann, CC BY-NC-SA.

### 126. Calibración WP y remontadas (NFL 2021–2026) · En curso · push en cola
1,553 partidos, snapshots por ventana: ECE 1.8 pp al inicio Q4,
Brier 0.130 vs 0.124 Vegas WP (gana en 7 ventanas). Perdiendo
8–10 al Q4 remonta 12.6% (WP 15.8%). Página:
`docs/wp-calibracion.html`. Código: `nfl/src/nfl_wp_calibration.py`
→ `docs/data/nfl_wp_calibration.json`. Datos: nflverse CC-BY.

### 127. Extra-base por EV y persistencia (MLB 2026) · En curso · push en cola
123,430 BIP: XBH 1.83% (<80 mph) a 47.12% (110+), monótono por
banda. Persistencia XBH% r=0.458 vs EV media r=0.782.
Página: `docs/xbh-ev.html`. Código:
`mlb/src/mlb_xbh_ev_persistence.py` → `docs/data/mlb_xbh_ev.json`.
Datos: Statcast BIP.

### 128. Remontadas y puntos desde perdiendo (fútbol, Mundial 2022) · En curso · push en cola
66 equipo-partidos perdiendo: 8–9–49, 33 puntos rescatados.
Déficit máximo de uno rescata 42.4%; de dos o más, 9.1% y cero
victorias. Página: `docs/puntos-remontada.html`. Código:
`football/src/wc2022_comeback_points.py` →
`docs/data/wc2022_comeback.json`. Data: StatsBomb.

### 129. Retiros y walkovers por ronda (tenis ATP) · En curso · push en cola
32,065 partidos: retiro R128 3.75% y final 1.09%; walkover se
concentra en octavos/cuartos (60.0%). Cuartos no se completa
4.84%. Página: `docs/retiros-ronda.html`. Código:
`tennis/src/atp_retirement_round.py` →
`docs/data/atp_retirement_round.json`. Datos: Sackmann, CC BY-NC-SA.

### 130. Calibración del spread (NFL 2021–2026) · En curso · push en cola
1,553 partidos REG: favorito gana 66.6%, cubre 49.7%, sesgo
+0.24 puntos, MAE 9.69. Spread exacto 3 empuja 10.4%. Página:
`docs/spread-calibracion.html`. Código:
`nfl/src/nfl_spread_calibration.py` →
`docs/data/nfl_spread_calibration.json`. Datos: nflverse CC-BY.

### 131. Dobles por spray (MLB 2026) · En curso · push en cola
123,868 BIP: doble pull 7.22%, opuesto 6.16%, centro 4.08%;
pull extremo 10.34%. Persistencia doble% r=0.175. Página:
`docs/dobles-spray.html`. Código: `mlb/src/mlb_doubles_spray.py`
→ `docs/data/mlb_doubles_spray.json`. Datos: Statcast BIP.

### 132. Portería a cero y xGA (fútbol, Mundial 2022) · En curso · push en cola
128 equipo-partidos: 40 ceros (31.2%) contra 49.2 esperados Poisson
por xGA. xGA <0.5 mantiene el cero 53.6%; Courtois-Bélgica +2.23 de
sobre-rendimiento. Página: `docs/porteria-cero.html`. Código:
`football/src/wc2022_clean_sheets.py` → `docs/data/wc2022_clean_sheets.json`.
Data: StatsBomb.

### 133. Semillas y sorpresas por ronda (tenis ATP) · En curso · push en cola
28,701 partidos G/M/A jugados: no sembrado vence a sembrado 30.8%;
21.2% en R128 y 37.5% en semifinal (supervivencia declarada).
Campeón no sembrado 24.5%. Página: `docs/semillas.html`. Código:
`tennis/src/atp_seed_upsets.py` → `docs/data/atp_seed_upsets.json`.
Datos: Sackmann, CC BY-NC-SA.

### 134. Primetime y divisional EPA (NFL 2021–2026) · En curso · push en cola
1,553 partidos REG: primetime proxy (≥19:00 ET) 0.018 EPA/jugada
contra 0.005; divisional 0.001 contra 0.011; jueves 0.030.
Página: `docs/primetime.html`. Código:
`nfl/src/nfl_primetime_divisional_epa.py` → `docs/data/nfl_primetime_epa.json`.
Datos: nflverse CC-BY.

### 135. Ángulo por tipo de lanzamiento (MLB 2026) · En curso · push en cola
122,775 BIP: ángulo medio FF 20.1° contra sinker 5.5°; familia
cambio 8.6° y xwOBA 0.335. Persistencia del ángulo por lanzador
r=0.69. Página: `docs/angulo-lanzamiento.html`. Código:
`mlb/src/mlb_launch_angle_pitch_type.py` → `docs/data/mlb_launch_angle_pitch.json`.
Datos: Statcast BIP.

### 136. Tiro libre directo contra indirecto (fútbol, Mundial 2022) · En curso · push en cola
46 directos: 2 goles (4.3%), 0.043 xG/tiro, 45.7% bloqueados; 239
indirectos: 11.3% y 0.089 xG/tiro. Barrera proxy 5+: cero goles en 16.
Página: `docs/tiro-libre.html`. Código:
`football/src/wc2022_direct_indirect_fk.py` →
`docs/data/wc2022_direct_indirect_fk.json`. Data: StatsBomb.

### 137. Dependencia del primer set (tenis ATP) · En curso · push en cola
30,909 partidos: ganar el primer set vale 80.3% del partido contra
55.5% esperado por Elo (+24.8 pp). Bo3 81.0%, Bo5 77.6%; Djokovic
remonta 50.3%. Página: `docs/primer-set.html`. Código:
`tennis/src/atp_first_set_path.py` → `docs/data/atp_first_set_path.json`.
Datos: Sackmann, CC BY-NC-SA.

### 138. Techo, superficie y clima EPA (NFL 2021–2026) · En curso · push en cola
1,553 partidos REG: bajo techo 0.013 EPA/jugada y 47.4 puntos contra
0.005 y 44.1 en exterior; viento 16+ mph -0.024 EPA, frío+viento
-0.037. Página: `docs/techo-clima.html`. Código:
`nfl/src/nfl_roof_weather_epa.py` → `docs/data/nfl_roof_weather_epa.json`.
Datos: nflverse CC-BY.

### 139. Spray por lanzamiento y conteo (MLB 2026) · En curso · push en cola
123,129 BIP: pull 55.4% contra cambio, 52.9% rompiente, 38.1% recta;
FF ángulo -1.5°. Dos strikes pull 43.4%; persistencia bateador r=0.68.
Página: `docs/spray-conteo.html`. Código:
`mlb/src/mlb_spray_pitch_count.py` → `docs/data/mlb_spray_pitch_count.json`.
Datos: Statcast BIP.

### 140. Saque de meta: retención y territorio (fútbol, Mundial 2022) · En curso · push en cola
1,002 saques: corto <20 completa 99.7% y retiene 60.3% a 30 s; largo 50+
completa 35.4% y retiene 38.1%, con menos último tercio (63.3% vs 77.2%).
Página: `docs/saque-meta.html`. Código:
`football/src/wc2022_goal_kick_buildup.py` →
`docs/data/wc2022_goal_kick_buildup.json`. Data: StatsBomb.

### 141. Duración del partido y cola larga (tenis ATP) · En curso · push en cola
27,919 partidos con minutes exacto: mediana 107 min, 7.1% sobre 3 horas
(Bo5 31.1%, Bo3 1.5%); proxy juegos R² 0.79 en Bo3. Sin puntos por ronda:
defensa de puntos no calculable, pivote declarado. Página:
`docs/duracion-partido.html`. Código: `tennis/src/atp_match_duration.py`
→ `docs/data/atp_match_duration.json`. Datos: Sackmann, CC BY-NC-SA.

### 142. Shotgun contra bajo centro (NFL 2021–2026) · En curso · push en cola
192,048 jugadas: shotgun 67.5%. Pase bajo centro +0.085 EPA y carrera
shotgun +0.033; ajustado por contexto se invierte el global. Selección
declarada. Página: `docs/shotgun.html`. Código:
`nfl/src/nfl_shotgun_under_center.py` →
`docs/data/nfl_shotgun_under_center.json`. Datos: nflverse CC-BY.

### 143. Distancia del batazo y persistencia (MLB 2026) · En curso · push en cola
123,420 BIP: distancia media 166.7 ft, 2.5% sobre 400; persistencia
split-half por bateador r=0.72, por lanzador r=0.56. Condicional a
contacto. Página: `docs/distancia-batazo.html`. Código:
`mlb/src/mlb_batted_ball_distance_persistence.py` →
`docs/data/mlb_batted_ball_distance.json`. Datos: Statcast BIP.

### 144. Altura de línea defensiva proxy (fútbol, Mundial 2022) · En curso · push en cola
1,430 tiros con freeze frame: línea a 9.6 de la portería; adelantada 15+
concede 0.0447 xG/tiro, hundida <10 concede 0.1229. Sin frame en pases:
proxy al tiro declarado. Página: `docs/linea-defensiva.html`. Código:
`football/src/wc2022_defensive_line_height.py` →
`docs/data/wc2022_defensive_line_height.json`. Data: StatsBomb.

### 145. Ritmo y partido largo (tenis ATP) · En curso · push en cola
Previo de 180+ min: residuo −3.42 pp contra Elo en la ronda siguiente;
60+ min más que el rival, −4.69. Arcilla 4.59 min/juego, hierba 4.09.
tourney_date = inicio: descanso no observable. Página:
`docs/partido-largo.html`. Código:
`tennis/src/atp_long_match_next_round.py` →
`docs/data/atp_long_match_next_round.json`. Datos: Sackmann, CC BY-NC-SA.

### 146. Hurry-up medido por estado (NFL 2021–2026) · En curso · push en cola
Tempo de pared 2022–2026: perdiendo en 2:00, 20.9% de jugadas a ≤25 s
con mediana 40.7; ganando 1–8, mediana 51.9. Perdiendo rápido +0.053 EPA.
Página: `docs/hurry-up.html`. Código:
`nfl/src/nfl_hurry_up_tempo_state.py` →
`docs/data/nfl_hurry_up_tempo_state.json`. Datos: nflverse CC-BY.

### 147. Jonrón y EV por zona del plato (MLB 2026) · En curso · push en cola
123,869 BIP con plate_x/z: HR abajo-adentro 7.24%, corazón 6.88%
(EV 93.6), abajo-afuera 1.90%, fuera-afuera 0.49%. Condicional a
contacto. Página: `docs/zonas-plato.html`. Código:
`mlb/src/mlb_hr_ev_plate_zones.py` →
`docs/data/mlb_hr_ev_plate_zones.json`. Datos: Statcast BIP.

### 148. Entradas al área por tipo de pase (fútbol, Mundial 2022) · En curso · push en cola
4,233 pases al área (denominador completo; pase clave 76 condicionó a
tiro): filtrado 0.0552 xG/entrada y gol 8.09%, cutback 38.65% a tiro,
raso 0.0446 contra alto 0.0258, punto penal 0.0410 contra área chica
0.0247. Página: `docs/entrada-area.html`. Código:
`football/src/wc2022_box_entries.py` → `docs/data/wc2022_box_entries.json`.
Datos: StatsBomb, periodo 5 excluido.

### 149. Edad saque/resto por superficie (tenis ATP 2016–2026) · En curso · push en cola
54,074 filas: pico del resto 24.0 años en dura y 21.7 en arcilla; saque
sin vértice (supervivencia). Intra-jugador dura 25–29→32+: resto −1.64 pp,
saque −0.26 (22 jugadores). Página: `docs/edad-superficie.html`. Código:
`tennis/src/atp_age_surface_serve_return.py` →
`docs/data/atp_age_surface_serve_return.json`. Datos: Sackmann CC BY-NC-SA,
corte 2026-05-25.

### 150. Blitz × presión, interacción (NFL 2022–2026) · En curso · push en cola
94,732 dropbacks FTN: blitz limpio +0.193/+0.190 EPA contra +0.152 sin
blitz limpio; blitz sack −1.455/−1.514. Sin campo man/zone en FTN (29
cols) ni pbp (372): cobertura no observable. Página:
`docs/blitz-presion.html`. Código:
`nfl/src/nfl_blitz_pressure_interaction.py` →
`docs/data/nfl_blitz_pressure.json`. Datos: nflverse CC-BY + FTN.

### 151. Velocidad × ubicación, daño middle-middle (MLB 2026) · En curso · push en cola
123,165 BIP: corazón xwOBA 0.425/HR 6.86%; recta corazón HR 8.01% a <90
contra 5.55% a 97+ (xwOBA 0.436→0.422): la velocidad protege el resto de
la zona, no el corazón. Página: `docs/velocidad-ubicacion.html`. Código:
`mlb/src/mlb_speed_location_damage.py` →
`docs/data/mlb_speed_location.json`. Datos: Statcast BIP, condicional.

### 152. Centros por altura × zona, denominador completo (fútbol, Mundial 2022) · En curso · push en cola
1,486 centros pass.cross (cabezazos 112 condicionó a tiro de cabeza):
raso 0.0581 xG/centro contra alto 0.0304; raso al área chica 0.0754 y
gol 12.12%; canal central 0.0450. Technique en 4/1,486: sin rosca
observable. Página: `docs/centros-altura.html`. Código:
`football/src/wc2022_cross_height_zone.py` →
`docs/data/wc2022_cross_height_zone.json`. Datos: StatsBomb, periodo 5 excluido.

### 153. Segundo saque por estado del marcador, proxy (tenis ATP 2016–2026) · En curso · push en cola
54,030 filas: 2º ganado rutina 49.54%, con tiebreak 52.40%, decisivo
50.93%, selección, no clutch: ganador 57.57%→53.07% y perdedor
42.45%→48.87% hacia el decisivo. Sin velocidad ni punto a punto (49
columnas). Página: `docs/segundo-marcador.html`. Código:
`tennis/src/atp_second_serve_score_state_proxy.py` →
`docs/data/atp_second_serve_score_state.json`. Datos: Sackmann CC BY-NC-SA,
corte 2026-05-25.

### 154. Profundidad del target × cobertura proxy (NFL 2022–2026) · En curso · push en cola
80,473 targets: disputado (proxy FTN) 25.59% en profundo contra 2.10%
detrás de línea; profundo disputado +0.267 EPA, corto disputado −0.248.
Sin man/zone, shell ni separación en pbp (372) ni FTN (29). Página:
`docs/profundidad-cobertura.html`. Código:
`nfl/src/nfl_target_depth_coverage_proxy.py` →
`docs/data/nfl_target_depth_coverage.json`. Datos: nflverse CC-BY + FTN.

### 155. Consistencia del punto de suelta, tunneling no observable (MLB 2026) · En curso · push en cola
release_pos en 124,551/124,611 filas pero BIP-only sin secuencia:
tunneling no observable. Dispersión Q1 xwOBA 0.362 contra Q4 0.366 al
contacto; centroides recta/rompiente cercanos 0.367 contra lejanos
0.369. Página: `docs/punto-suelta.html`. Código:
`mlb/src/mlb_release_point_consistency.py` →
`docs/data/mlb_release_consistency.json`. Datos: Statcast BIP, condicional.

### 156. Tiros lejanos por distancia × ángulo, denominador completo (fútbol, Mundial 2022) · En curso · push en cola
1,430 tiros sin penal: 48.95% desde 18+ yardas vale 0.0374 xG; 25+
yardas 0.0220 y gol 2.69%. A 18–25 yd con ángulo 20–35°, 0.0819
contra 0.0473 con 10–20°. Página: `docs/tiro-lejano.html`. Código:
`football/src/wc2022_long_shots_distance_angle.py` →
`docs/data/wc2022_long_shots.json`. Datos: StatsBomb (no comercial).

### 157. Conversión de break point por estilo del restador (tenis ATP 2016–2026) · En curso · push en cola
367,118 break points: conversión 38.88% contra resto ganado 36.29%.
Bajo (<185 cm) 39.56%, alto (193+ cm) 37.77%; Q4 de resto al segundo
41.00% contra Q1 36.15% (cuartil en muestra). Página:
`docs/conversion-break.html`. Código:
`tennis/src/atp_break_point_conversion_returner_style.py` →
`docs/data/atp_bp_conversion_style.json`. Datos: Sackmann CC BY-NC-SA,
corte 2026-05-25, agregados sin punto a punto.

### 158. Carga del RB (touches) y semana siguiente (NFL 2021–2026) · En curso · push en cola
game_date completo 2021–2026 (descanso observable). 5,083 pares: tras
25+ touches, EPA/touch siguiente +0.012 (dif. −0.011 vs temporada) y
19.9 touches siguientes. Proxy sin lesiones observables. Página:
`docs/carga-rb.html`. Código: `nfl/src/nfl_rb_workload_next_game.py` →
`docs/data/nfl_rb_workload.json`. Datos: nflverse CC-BY.

### 159. Extensión y ángulo del brazo contra daño (MLB 2026) · En curso · push en cola
123,512 BIP: extensión 6.5+ ft xwOBA 0.361 contra 5.5–6.0 ft 0.360;
ángulo bajo y alto 0.358. Condicional a contacto, sin whiffs en la
caché. Página: `docs/extension-brazo.html`. Código:
`mlb/src/mlb_extension_arm_angle_damage.py` →
`docs/data/mlb_extension_arm_angle.json`. Datos: Statcast BIP-only.

### 160. Segunda bola tras la atajada (fútbol, Mundial 2022) · En curso · push en cola
334 tiros atajados seguidos 15 s: ataque con la segunda bola 19.76%,
segundo tiro 11.68%, gol 2.40%. Atajada abierta segundo tiro 18.33%
contra central 7.41%; la baja concentra 6 de 8 goles. Página:
`docs/segunda-bola.html`. Código:
`football/src/wc2022_second_ball_after_save.py` →
`docs/data/wc2022_second_ball.json`. Datos: StatsBomb (no comercial).

### 161. Hold por altura × superficie (tenis ATP 2016–2026) · En curso · push en cola
53,350 filas: prima de hold 198+ cm contra <183 de +10.84 pp en dura,
+9.32 arcilla, +9.82 hierba; interacción +0.50 pp. Dos canales: menos
BP/game y más BP salvados. Página: `docs/hold-altura-superficie.html`.
Código: `tennis/src/atp_hold_height_surface.py` →
`docs/data/atp_hold_height_surface.json`. Datos: Sackmann CC BY-NC-SA,
corte 2026-05-25, agregados.

### 162. Carga del WR (targets) y semana siguiente (NFL 2021–2026) · En curso · push en cola
7,611 pares: tras 14+ targets, 9.1 targets siguientes y EPA/target
+0.226 (dif. −0.028 vs temporada). Proxy sin lesiones observables.
Página: `docs/carga-wr.html`. Código:
`nfl/src/nfl_wr_workload_next_game.py` → `docs/data/nfl_wr_workload.json`.
Datos: nflverse CC-BY.

### 163. Spin rate y daño al contacto por tipo (MLB 2026) · En curso · push en cola
123,674 BIP con spin (124,356/124,611 filas): recta Q1 xwOBA 0.372
contra Q4 0.368; rompiente 0.355 contra 0.353; cambio al revés.
Condicional a contacto, sin whiffs en la caché. Página:
`docs/spin-dano.html`. Código: `mlb/src/mlb_spin_rate_damage.py` →
`docs/data/mlb_spin_damage.json`. Datos: Statcast BIP-only.

### 164. Pase filtrado con denominador completo (fútbol, Mundial 2022) · En curso · push en cola
254 intentos de 68,515 pases: 31.89% completos, 20.08% fuera de juego,
3.75 xG por 100 intentos. Página: `docs/pase-filtrado.html`. Código:
`football/src/wc2022_through_ball_full_denominator.py` →
`docs/data/wc2022_through_ball.json`. Datos: StatsBomb (no comercial).

### 165. Resto contra sacador zurdo (tenis ATP 2016–2026) · En curso · push en cola
Resto ganado contra zurdo 36.66% contra 36.21% contra diestro.
Posición de resto y dirección del saque no existen en la caché: pivote
agregado declarado. Página: `docs/resto-zurdo.html`. Código:
`tennis/src/atp_return_vs_lefty_server.py` →
`docs/data/atp_return_lefty_server.json`. Datos: Sackmann CC BY-NC-SA,
corte 2026-05-25.

### 166. Carga del QB (dropbacks) y semana siguiente (NFL 2021–2026) · En curso · push en cola
2,863 pares: tras 45+ dropbacks, 38.0 siguientes y EPA/dropback
+0.029 (−0.001 contra su media). Proxy sin lesiones observables.
Página: `docs/carga-qb.html`. Código:
`nfl/src/nfl_qb_workload_next_game.py` → `docs/data/nfl_qb_workload.json`.
Datos: nflverse CC-BY.

### 167. Movimiento pfx y daño al contacto (MLB 2026) · En curso · push en cola
123,869 BIP: rompiente Q1 de movimiento xwOBA 0.366 contra Q4 0.339;
recta casi plana. Condicional a contacto, sin whiffs. Página:
`docs/movimiento-dano.html`. Código:
`mlb/src/mlb_pitch_movement_damage.py` →
`docs/data/mlb_pitch_movement.json`. Datos: Statcast BIP-only.

### 168. Switch estricto con denominador completo (fútbol, Mundial 2022) · En curso · push en cola
1,940 switches tercio a tercio de 68,515 pases (2.83%): 78.87%
completos, xT 0.0018 por intento contra 0.0084 del ancho no estricto.
Página: `docs/cambio-estricto.html`. Código:
`football/src/wc2022_switch_full_denominator.py` →
`docs/data/wc2022_switch_full.json`. Datos: StatsBomb (no comercial).

### 169. Hold del sacador zurdo por superficie (tenis ATP 2016–2026) · En curso · push en cola
Hold zurdo 78.81% contra 79.47% diestro; brecha dura −0.71 pp,
arcilla −0.22, hierba −0.48. Más BP por game en las tres. Página:
`docs/hold-zurdo-superficie.html`. Código:
`tennis/src/atp_lefty_server_hold_surface.py` →
`docs/data/atp_lefty_hold_surface.json`. Datos: Sackmann CC BY-NC-SA,
corte 2026-05-25, agregados.

### 170. Carga del TE (targets) y semana siguiente (NFL 2021–2026) · En curso · push en cola
4,059 pares: tras 10+ targets, 7.4 siguientes y EPA/target +0.249
(+0.045 contra su media). Carga de bloqueo inobservable: proxy.
Página: `docs/carga-te.html`. Código:
`nfl/src/nfl_te_workload_next_game.py` → `docs/data/nfl_te_workload.json`.
Datos: nflverse CC-BY.

### 171. Ángulo de aproximación vertical (VAA) proxy (MLB 2026) · En curso · push en cola
123,869 BIP con VAA de vx0/vy0/vz0 (124,551/124,611 filas): recta Q4
plana xwOBA 0.340 contra Q1 0.382 al contacto, con plate_z 3.00
contra 2.01. Condicional a BIP, sin whiffs. Página:
`docs/vaa-proxy.html`. Código:
`mlb/src/mlb_vertical_approach_angle_proxy.py` →
`docs/data/mlb_vaa_proxy.json`. Datos: Statcast BIP-only.

### 172. Diagonal larga con denominador completo (fútbol, Mundial 2022) · En curso · push en cola
1,454 diagonales largas (≥35, |Δy| 20–29) de 68,515 pases: 52.68%
completas, xT 0.0040 por intento contra 0.0064 del switch. Hacia
adelante 43.31%; hacia atrás 99.18%. Página: `docs/diagonal-larga.html`.
Código: `football/src/wc2022_diagonal_long_full_denominator.py` →
`docs/data/wc2022_diagonal_long_full.json`. Datos: StatsBomb (no comercial).

### 173. Zurdo contra zurdo (tenis ATP 2016–2026) · En curso · push en cola
498 partidos LL de 26,888: hold 77.42% contra 79.42% RR y 79.39%
mixto; aces 6.84% contra 7.97%. Página: `docs/zurdo-zurdo.html`.
Código: `tennis/src/atp_lefty_vs_lefty_matchup.py` →
`docs/data/atp_lefty_vs_lefty.json`. Datos: Sackmann CC BY-NC-SA,
corte 2026-05-25, agregados.

### 174. Carga defensiva (tackles) y semana siguiente (NFL 2021–2026) · En curso · push en cola
Sin snap counts en 372 columnas pbp: proxy créditos de tackle.
49,348 pares: tras 9+ tackles, 6.9 siguientes y +0.020 contra su
media. Página: `docs/carga-defensiva.html`. Código:
`nfl/src/nfl_defensive_workload_next_game.py` →
`docs/data/nfl_defensive_workload.json`. Datos: nflverse CC-BY.

### 175. Ángulo de aproximación horizontal (HAA) proxy (MLB 2026) · En curso · push en cola
123,869 BIP con HAA de vx0/vy0: recta Q4 de |HAA| xwOBA 0.356 contra
Q1 0.377 al contacto; cambio al revés 0.343 contra 0.322. Condicional
a BIP, sin whiffs. Página: `docs/haa-proxy.html`. Código:
`mlb/src/mlb_horizontal_approach_angle_proxy.py` →
`docs/data/mlb_haa_proxy.json`. Datos: Statcast BIP-only.

### 176. Pase hacia atrás con denominador completo (fútbol, Mundial 2022) · En curso · push en cola
25,805 pases atrás (Δx<0) de 68,515 (37.66%): 93.44% completos,
xT −0.0004 por intento contra 0.0035 adelante. España retrocede
43.48%. Página: `docs/pase-atras.html`. Código:
`football/src/wc2022_backward_pass_full_denominator.py` →
`docs/data/wc2022_backward_pass_full.json`. Datos: StatsBomb (no comercial).

### 177. Huella de estilo por superficie (tenis ATP 2016–2026) · En curso · push en cola
Sin campo de revés a una mano en 49 columnas (no observable, declarado).
Pivote agregado: ace% dura–arcilla r=0.942 (202 jugadores), BP salvados
0.517. Página: `docs/huella-estilo.html`. Código:
`tennis/src/atp_style_fingerprint_surface.py` →
`docs/data/atp_style_fingerprint.json`. Datos: Sackmann CC BY-NC-SA,
corte 2026-05-25, agregados.

### 178. Carga del pass rusher y semana siguiente (NFL 2021–2026) · En curso · push en cola
Proxy créditos sack/half/QB-hit sin snap counts. 9,466 pares: tras 4+
créditos, 2.37 siguientes y 32.60% repite 3+. Página:
`docs/carga-rusher.html`. Código:
`nfl/src/nfl_pass_rusher_workload_next_game.py` →
`docs/data/nfl_pass_rusher_workload.json`. Datos: nflverse CC-BY.

### 179. Tempo no disponible y profundidad del turno (MLB 2026) · En curso · push en cola
Sin timestamp por pitcheo (tfs/sv_id vacíos 124,611/124,611): tempo no
observable. Pivote pitch_number: xwOBA 0.372 al 1º contra 0.353 al 4º,
condicional a BIP. Página: `docs/profundidad-turno.html`. Código:
`mlb/src/mlb_pitch_tempo_unavailable_pa_depth.py` →
`docs/data/mlb_pa_depth.json`. Datos: Statcast BIP-only.

### 180. Pase lateral dominante con denominador completo (fútbol, Mundial 2022) · En curso · push en cola
36,532 pases laterales dominantes (|Δy|>|Δx|) de 68,515 (53.32%): 87.49%
completos, xT 0.0023 por intento; hacia el centro 0.0044, hacia la banda
−0.0002. España lateraliza 63.08%. Página: `docs/pase-lateral.html`. Código:
`football/src/wc2022_lateral_pass_full_denominator.py` →
`docs/data/wc2022_lateral_pass_full.json`. Datos: StatsBomb (no comercial).

### 181. Huella de estilo ATP: persistencia split-half (tenis ATP 2016–2026) · En curso · push en cola
Split-half alterno dentro de superficie (distinto de la 177 entre
superficies): dura ace% r=0.957, 1º dentro 0.903, resto 0.726, pero BP
salvados 0.382 (arcilla 0.069). Página: `docs/huella-split-half.html`.
Código: `tennis/src/atp_style_fingerprint_split_half.py` →
`docs/data/atp_style_split_half.json`. Datos: Sackmann CC BY-NC-SA,
corte 2026-05-25.

### 182. Carga de la secundaria NFL, targets faced proxy (NFL 2021–2026) · En curso · push en cola
Targets faced no observables (372 columnas sin defensor del target; FTN sin
id). Proxy desvíos+intercepciones en DB, 5,262 pares: tras 3+ créditos,
1.64 siguientes contra 1.58 tras 1; sin castigo visible, supervivencia
declarada. Página: `docs/carga-secundaria.html`. Código:
`nfl/src/nfl_secondary_workload_targets_faced_proxy.py` →
`docs/data/nfl_secondary_workload.json`. Datos: nflverse CC-BY.

### 183. Profundidad del turno × tipo, secuencia proxy (MLB 2026) · En curso · push en cola
Secuencia no observable (BIP-only). Mezcla del contacto por profundidad,
123,869 BIP: sinker 25.61% al 1º contra 17.88% profundo (−7.73 pp), cambio
7.43% contra 12.15% (+4.72 pp), FF plano ~31%. Página:
`docs/profundidad-tipo.html`. Código:
`mlb/src/mlb_pa_depth_pitch_type_sequence_proxy.py` →
`docs/data/mlb_pa_depth_pitch_type.json`. Datos: Statcast BIP-only.

### 184. Pase adelante por bandas de ángulo (fútbol, Mundial 2022) · En curso · push en cola
42,102 adelante de 68,515 (61.45%): recto 0–15° 59.38% completo y xT
0.0030; diagonal 45–60° 81.22% y 0.0035 (máximo); 75–90° 87.95% y
0.0024. Canadá/Alemania diagonal 34.84%. Página:
`docs/pase-adelante-angulo.html`. Código:
`football/src/wc2022_forward_pass_angle_bands_full_denominator.py` →
`docs/data/wc2022_forward_pass_angle.json`. Datos: StatsBomb (no comercial).

### 185. Huella ATP por era, persistencia (tenis ATP 2016–2026) · En curso · push en cola
Dura, eras 2016–19/2020–22/2023–26: ace r=0.902 entre extremas (65
jugadores), BP salvados 0.406; hold liga 79.69%→81.20%, Hurkacz ace
+7.64 pp. Página: `docs/huella-era.html`. Código:
`tennis/src/atp_style_fingerprint_era_persistence.py` →
`docs/data/atp_style_era.json`. Datos: Sackmann CC BY-NC-SA, corte 2026-05-25.

### 186. Carga línea ofensiva, castigos/sacks proxy (NFL 2021–2026) · En curso · push en cola
Sin snaps ni sacks_allowed (372 cols): proxy equipo-partido, 2,914
pares. Tras 75+ jugadas sack rate siguiente 5.99% contra 6.75% tras
<55; tras 5+ sacks 7.42%. Página: `docs/carga-linea-ofensiva.html`.
Código: `nfl/src/nfl_oline_workload_penalties_sacks_proxy.py` →
`docs/data/nfl_oline_workload.json`. Datos: nflverse CC-BY.

### 187. Mezcla por conteo exacto, BIP (MLB 2026) · En curso · push en cola
123,869 BIP, 12 conteos: 3-0 FF 60.82% y entropía 1.574 bits; 0-1
máxima 2.959; sinker 25.61% en 0-0 → 8.19% en 0-2. Mezcla del
contacto, no de pitcheos. Página: `docs/mezcla-conteo.html`. Código:
`mlb/src/mlb_pitch_mix_count_state_bip.py` →
`docs/data/mlb_pitch_mix_count.json`. Datos: Statcast BIP-only.

### 188. Pase por bandas de longitud, denominador completo (fútbol, Mundial 2022) · En curso · push en cola
12,774 pases de 30+ m de 68,515 (18.64%): 62.21% completos, xT 0.0047
(máximo); 10–15 m 91.24% y 0.0009; 0–5 m solo 39.91%. Irán largo
27.02%, España 12.49%. Página: `docs/longitud-pase.html`. Código:
`football/src/wc2022_pass_length_bands_full_denominator.py` →
`docs/data/wc2022_pass_length.json`. Datos: StatsBomb (no comercial).

### 189. Huella ATP por cohorte de edad (tenis ATP 2016–2026) · En curso · push en cola
Dura, 15,882 partidos: 33+ ace 9.33% y hold 80.62% pero resto 35.40%
contra 35.87% a los 21–24; <21 hold 79.47%. Página:
`docs/huella-edad.html`. Código:
`tennis/src/atp_style_fingerprint_age_cohorts.py` →
`docs/data/atp_style_age_cohorts.json`. Datos: Sackmann CC BY-NC-SA,
corte 2026-05-25.

### 190. Carga de equipos especiales, kicker/punter (NFL 2021–2026) · En curso · push en cola
3,211 pares kicker, 2,829 punter: tras 12+ patadas FG siguiente
84.96% contra 86.06% tras <6; descanso corto tras 9+ baja a 80.49%.
Página: `docs/carga-equipos-especiales.html`. Código:
`nfl/src/nfl_special_teams_workload_next_game.py` →
`docs/data/nfl_special_teams_workload.json`. Datos: nflverse CC-BY.

### 191. Entropía por lanzador al contacto, BIP (MLB 2026) · En curso · push en cola
135 lanzadores 300+ BIP: entropía BIP vs xwOBA r=0.127; contra
entropía de uso r=0.968 (brecha −0.019 bits), split-half 0.956.
Lugo 2.885 bits. Página: `docs/entropia-lanzador.html`. Código:
`mlb/src/mlb_pitcher_entropy_bip.py` →
`docs/data/mlb_pitcher_entropy_bip.json`. Datos: Statcast BIP-only.

### 200. Zona del receptor del pase (fútbol, Mundial 2022) · En curso · push en cola
Ataque central 5,705 pases: acierto 47.38%, xT 0.0160/intento contra
0.0024/0.0015 en canales de ataque (73%+ acierto). Página:
`docs/zona-receptor.html`. Código:
`football/src/wc2022_pass_recipient_zone_value.py` →
`docs/data/wc2022_pass_recipient_zone.json`. Datos: StatsBomb, periodo 5 excluido.

### 201. Huella de superficie año a año (tenis ATP 2016–2026) · En curso · push en cola
Ace año a año Hard r=0.887 (1,050 pares); brecha Hard−Clay de ace
+2.57 pp con persistencia r=0.368. Página: `docs/huella-transicion.html`.
Código: `tennis/src/atp_style_fingerprint_surface_transition_yoy.py` →
`docs/data/atp_style_surface_transition.json`. Datos: Sackmann CC BY-NC-SA,
corte 2026-05-25.

### 202. Long snapper/holder, chequeo y proxy (NFL 2021–2026) · En curso · push en cola
Cero columnas snapper/holder en 372 pbp; proxy continuidad kicker-punter
plano dentro de distancia, cambio de punter solo 92 FG. Página:
`docs/snapper-holder-proxy.html`. Código:
`nfl/src/nfl_long_snapper_holder_proxy_pair_continuity.py` →
`docs/data/nfl_snapper_holder_proxy.json`. Datos: nflverse CC-BY.

### 203. Entropía por conteo y lanzador, BIP (MLB 2026) · En curso · push en cola
Lanzador adelante 2.968 bits/xwOBA 0.340 contra bateador adelante
2.597/0.382; 101/135 abren 0.10+ bits, Δ contra ΔxwOBA r=0.067. Página:
`docs/entropia-conteo-lanzador.html`. Código:
`mlb/src/mlb_pitcher_entropy_by_count_bip.py` →
`docs/data/mlb_pitcher_entropy_count.json`. Datos: Statcast BIP-only.

### 204. Zona de origen del pase (fútbol, Mundial 2022) · En curso · push en cola
Origen ataque-central 2,411 pases: xT 0.0024/intento pero 3.91 xG/100
después; canales de ataque xT 0.0054/0.0062. Distinto de 200 (destino).
Página: `docs/zona-origen.html`. Código:
`football/src/wc2022_pass_origin_zone_value.py` →
`docs/data/wc2022_pass_origin_zone.json`. Datos: StatsBomb, periodo 5 excluido.

### 205. Huella por cohorte de ranking (tenis ATP 2016–2026) · En curso · push en cola
Top 10 contra 101+ en dura: hold 86.58% contra 76.54% (+10.04 pp),
resto 38.15% contra 34.52%, ace +2.69 pp; monotonía en 5 cohortes.
Página: `docs/huella-ranking.html`. Código:
`tennis/src/atp_style_fingerprint_ranking_cohorts.py` →
`docs/data/atp_style_ranking_cohorts.json`. Datos: Sackmann CC BY-NC-SA,
corte 2026-05-25.

### 206. Continuidad kicker-punter en despejes (NFL 2021–2026) · En curso · push en cola
11,821 despejes con pareja: kicker nuevo bruto 46.9 yd (n=173), igual
que con el mismo; pareja nueva neto 41.7 contra 43.0 a 60+ (selección).
Distinto de 202 (FG). Página: `docs/continuidad-despejes.html`. Código:
`nfl/src/nfl_kicker_punter_continuity_punts.py` →
`docs/data/nfl_kicker_punter_punts.json`. Datos: nflverse CC-BY.

### 207. Entropía por entrada, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: entropía 2.773 bits en la 1ª y 2.867 en la 9ª; fases
2.824/2.851/2.846 planas; solo 14 lanzadores con Δ tardía−temprana.
Página: `docs/entropia-entrada.html`. Código:
`mlb/src/mlb_pitch_entropy_by_inning_bip.py` →
`docs/data/mlb_pitch_entropy_inning.json`. Datos: Statcast BIP-only.

### 236. Entropía del pase: diferencial × minuto (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases: de 0–59 a 75+ reg., perdiendo abre +0.085 bits (a 5.295),
ganando cierra −0.011 (5.236); interacción +0.096. ≥+2 tarde: 5.158 bits
y 86.88% de acierto. Página: `docs/entropia-estado-minuto.html`. Código:
`football/src/wc2022_pass_entropy_state_minute_interaction.py` →
`docs/data/wc2022_pass_entropy_state_minute.json`. Data: StatsBomb open data.

### 237. Huella entrada × superficie (tenis ATP 2016–2026) · En curso · push en cola
27,038 partidos: LL hold 75.14% en dura (−5.67 pp vs directa), −3.93 en
tierra, −3.05 en hierba; WC −4.31 en hierba. Página:
`docs/huella-entrada-superficie.html`. Código:
`tennis/src/atp_style_fingerprint_entry_surface.py` →
`docs/data/atp_style_entry_surface.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 238. Caída por diferencial con control de origen (NFL 2021–2026) · En curso · push en cola
11,944 despejes: ≤−15 gross 48.7 pero final residual −1.80 yd; ≥+15
+0.17. Interacción ganando grande − perdiendo grande: +2.35 yd en origen
51–70, +1.41 en pin, con caída casi igual. Sin hang time. Página:
`docs/caida-diferencial-origen.html`. Código:
`nfl/src/nfl_punt_landing_score_bands_origin_control.py` →
`docs/data/nfl_punt_landing_score_bands_origin.json`. Datos: nflverse CC-BY.

### 239. Entropía por mes, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: abril 2.874 bits, julio 2.867, septiembre 2.818 (parcial).
Persistencia equipo entre mitades r=0.594; Atlanta +0.234, TB −0.161.
Condicional a contacto. Página: `docs/entropia-mes.html`. Código:
`mlb/src/mlb_pitch_entropy_by_month_bip.py` →
`docs/data/mlb_pitch_entropy_month.json`. Datos: Statcast BIP-only.

### 240. Entropía del pase por posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: pico 5.268 bits en el 4º–5º pase, 5.130 en
el 10º+ (acierto 84.70%); en posesiones largas, tarde +0.044 bits pero
acierto −7.06 pp. Página: `docs/entropia-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_sequence.py` →
`docs/data/wc2022_pass_entropy_possession.json`. Data: StatsBomb open data.

### 241. Huella entrada × nivel (tenis ATP 2016–2026) · En curso · push en cola
26,995 partidos: LL en Grand Slam −6.07 pp de hold vs directa (n=159, celda
chica); Q −4.82 en Slam, −2.66 en Masters. D/F sin Q/WC/LL: ausentes
declaradas. Página: `docs/huella-entrada-nivel.html`. Código:
`tennis/src/atp_style_fingerprint_entry_level.py` →
`docs/data/atp_style_entry_level.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 242. Caída viento × origen (NFL 2021–2026) · En curso · push en cola
11,944 despejes: el viento no mueve la caída (+0.07 yd) pero el pin con
15+ mph cierra +3.93 yd residual vía touchback; bajo techo −2.26. Sin hang
time ni dirección. Página: `docs/caida-viento-origen.html`. Código:
`nfl/src/nfl_punt_landing_wind_origin_control.py` →
`docs/data/nfl_punt_landing_wind_origin.json`. Datos: nflverse CC-BY.

### 243. Entropía conteo × outs, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: brecha 2 strikes−conteo de bateador 0.843 bits sin outs contra
0.560 con 2; interacción −0.283. Condicional a contacto. Página:
`docs/entropia-conteo-outs.html`. Código:
`mlb/src/mlb_pitch_entropy_count_outs_bip.py` →
`docs/data/mlb_pitch_entropy_count_outs.json`. Datos: Statcast BIP-only.

### 244. Entropía por origen de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: nacer en ataque 4.799 bits contra 5.249
desde defensivo (−0.450), pero tiro 22.89% y 2.47 xG/100 posesiones.
Página: `docs/entropia-origen-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_origin.py` →
`docs/data/wc2022_pass_entropy_possession_origin.json`. Data: StatsBomb open data.

### 245. Huella entrada × ronda (tenis ATP 2016–2026) · En curso · push en cola
25,275 partidos (RR/BR excluidos): LL −5.09 pp de hold contra directa en
fase temprana y tardía (interacción 0.00); Q −0.75, WC +0.95. Página:
`docs/huella-entrada-ronda.html`. Código:
`tennis/src/atp_style_fingerprint_entry_round.py` →
`docs/data/atp_style_entry_round.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 246. Caída temperatura × origen (NFL 2021–2026) · En curso · push en cola
11,944 despejes: frío−calor final residual bombazo +3.59 yd, medio +1.29,
pin −2.45 vía touchback evitado; caída fría +2.66 yd residual. Sin hang
time. Página: `docs/caida-temperatura-origen.html`. Código:
`nfl/src/nfl_punt_landing_temp_origin_control.py` →
`docs/data/nfl_punt_landing_temp_origin.json`. Datos: nflverse CC-BY.

### 247. Entropía bases × outs, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: RISP−vacías 0.136 bits sin outs contra 0.074 con dos
(interacción −0.062); llenas de +0.177 a −0.019. Condicional a contacto.
Página: `docs/entropia-bases-outs.html`. Código:
`mlb/src/mlb_pitch_entropy_base_outs_bip.py` →
`docs/data/mlb_pitch_entropy_base_outs.json`. Datos: Statcast BIP-only.

### 248. Entropía por desenlace de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases: posesión con tiro 5.162 bits contra 5.245 sin tiro (−0.083);
solo primer pase −0.149; acierto +7.87 pp. Selección ex post (look-ahead)
declarada. Página: `docs/entropia-desenlace-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_outcome.py` →
`docs/data/wc2022_pass_entropy_possession_outcome.json`. Data: StatsBomb open data.

### 249. Huella entrada × cuadro (tenis ATP 2016–2026) · En curso · push en cola
27,055 partidos: Q −3.26 pp de hold en cuadro 24–32 contra −4.13 en 96–128
(interacción −0.87); WC plano (+0.05); LL peor en 48–64 (−6.51). ≤16 sin
Q/WC/LL: ausentes declaradas. Página: `docs/huella-entrada-cuadro.html`. Código:
`tennis/src/atp_style_fingerprint_entry_draw_size.py` →
`docs/data/atp_style_entry_draw_size.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 250. Caída precipitación (texto) × origen (NFL 2021–2026) · En curso · push en cola
11,944 despejes: sin columna numérica de precipitación (pivote al texto
`weather`); lluvia −0.05 yd final vs seco, nieve +5.60 con n=82 y viento
mezclado. Sin hang time. Página: `docs/caida-precipitacion-origen.html`. Código:
`nfl/src/nfl_punt_landing_precip_origin_control.py` →
`docs/data/nfl_punt_landing_precip_origin.json`. Datos: nflverse CC-BY.

### 251. Entropía marcador × outs, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: ganando por 5+ menos cerrado +0.247 bits sin outs y +0.206 con
dos; perdiendo por 5+ −0.031. El signo (del bateo) manda. Condicional a
contacto. Página: `docs/entropia-marcador-outs.html`. Código:
`mlb/src/mlb_pitch_entropy_score_diff_outs_bip.py` →
`docs/data/mlb_pitch_entropy_score_diff_outs.json`. Datos: Statcast BIP-only.

### 252. Entropía por duración de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: <5 s 4.861 bits, pico 5.286 a 10–20 s,
40+ s 5.207; solo primer pase la brecha cae de +0.346 a +0.106 (selección
ex post declarada). Página: `docs/entropia-duracion-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_duration.py` →
`docs/data/wc2022_pass_entropy_possession_duration.json`. Data: StatsBomb open data.

### 253. Huella entrada × temporada de inicio (tenis ATP 2016–2026) · En curso · push en cola
27,055 partidos: Q −3.85 pp de hold en Ene–Mar contra −2.17 en Oct–Dic;
WC al revés, −4.30 en Oct–Dic. Página: `docs/huella-entrada-temporada.html`.
Código: `tennis/src/atp_style_fingerprint_entry_season.py` →
`docs/data/atp_style_entry_season.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 254. Caída superficie × origen (NFL 2021–2026) · En curso · push en cola
11,944 despejes: pin artificial −2.47 yd final residual contra grass vía
touchback −4.07 pp; al aire libre −1.34. Sin hang time. Página:
`docs/caida-superficie-origen.html`. Código:
`nfl/src/nfl_punt_landing_surface_origin_control.py` →
`docs/data/nfl_punt_landing_surface_origin.json`. Datos: nflverse CC-BY.

### 255. Entropía fase de entrada × marcador, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: ganando por 5+ menos cerrado +0.001 bits en entradas 1–3 y
+0.348 en 7–9. Condicional a contacto. Página:
`docs/entropia-entrada-marcador.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_score_diff_bip.py` →
`docs/data/mlb_pitch_entropy_inning_score_diff.json`. Datos: Statcast BIP-only.

### 256. Entropía por velocidad de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,356 pases analizados (159 de duración 0 excluidos): <0.20 pases/s 5.398
bits contra 4.449 a 0.60+; solo primer pase −0.857 (selección ex post
declarada). Página: `docs/entropia-velocidad-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_speed.py` →
`docs/data/wc2022_pass_entropy_possession_speed.json`. Data: StatsBomb open data.

### 257. Huella entrada × cohorte de edad (tenis ATP 2016–2026) · En curso · push en cola
27,053 partidos: WC −5.63 pp de hold a los 21–24 contra −1.66 a los 29–32;
LL −8.26 a los 33+ (n=123, celda chica). Página:
`docs/huella-entrada-edad.html`. Código:
`tennis/src/atp_style_fingerprint_entry_age.py` →
`docs/data/atp_style_entry_age.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 258. Caída techo/estadio × superficie (NFL 2021–2026) · En curso · push en cola
11,944 despejes, 45 estadios: interacción bajo techo menos fuera −1.02 yd
final y +1.21 en caída; grass bajo techo inside-10 +6.94 pp. Sin hang
time. Página: `docs/caida-techo-superficie.html`. Código:
`nfl/src/nfl_punt_landing_roof_surface.py` →
`docs/data/nfl_punt_landing_roof_surface.json`. Datos: nflverse CC-BY.

### 259. Entropía bases × marcador, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: RISP−vacías +0.098 bits en cerrado, +0.108 ganando por 5+ y
+0.107 perdiendo por 5+ (pivote: outs × marcador ya era la 251).
Condicional a contacto. Página: `docs/entropia-bases-marcador.html`.
Código: `mlb/src/mlb_pitch_entropy_base_score_diff_bip.py` →
`docs/data/mlb_pitch_entropy_base_score_diff.json`. Datos: Statcast BIP-only.

### 260. Entropía por directividad de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: 6+ u/pase 5.347 bits contra 5.168
retrocediendo (brecha +0.179; solo primer pase +0.876, selección ex post
declarada; distinta de la directness por equipo de la 68). Página:
`docs/entropia-directividad-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_directness.py` →
`docs/data/wc2022_pass_entropy_possession_directness.json`. Data: StatsBomb open data.

### 261. Huella entrada × cohorte de altura (tenis ATP 2016–2026) · En curso · push en cola
26,688 partidos (484 sin altura excluidos): Q −1.94 pp de hold en <180 cm
contra −3.92 en 196+; WC −3.80 contra −2.52; LL −5.84 a 191–195 (n=193).
Página: `docs/huella-entrada-altura.html`. Código:
`tennis/src/atp_style_fingerprint_entry_height.py` →
`docs/data/atp_style_entry_height.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 262. Caída divisional × origen (NFL 2021–2026) · En curso · push en cola
11,944 despejes: pin divisional −0.79 yd final contra no divisional,
bombazo +0.37, interacción +1.16. Pivote declarado: sin columnas de
altitud/coordenadas en las 372 del pbp. Sin hang time. Página:
`docs/caida-divisional-origen.html`. Código:
`nfl/src/nfl_punt_landing_division_origin.py` →
`docs/data/nfl_punt_landing_division_origin.json`. Datos: nflverse CC-BY.

### 263. Entropía conteo × marcador, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: 2−0 strikes +0.265 bits en cerrado, +0.077 ganando por 5+ y
+0.318 perdiendo por 5+ (interacción −0.188). Condicional a contacto.
Página: `docs/entropia-conteo-marcador.html`. Código:
`mlb/src/mlb_pitch_entropy_count_score_diff_bip.py` →
`docs/data/mlb_pitch_entropy_count_score_diff.json`. Datos: Statcast BIP-only.

### 264. Entropía por ancho de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: 40–60 u de dispersión lateral 5.354 bits
contra 4.511 estrecha (<20) y 5.175 a 72+ (campana; selección mecánica y
look-ahead declarados; distinta de la directividad de la 260). Página:
`docs/entropia-ancho-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_width.py` →
`docs/data/wc2022_pass_entropy_possession_width.json`. Data: StatsBomb open data.

### 265. Huella entrada × mano (tenis ATP 2016–2026) · En curso · push en cola
26,904 partidos (212 exclusiones por mano ausente): Q zurdo −1.89 pp de hold
contra −3.59 diestro; WC zurdo −4.65 contra −3.42; LL zurdo −4.66 (n=131,
chica). Página: `docs/huella-entrada-mano.html`. Código:
`tennis/src/atp_style_fingerprint_entry_handedness.py` →
`docs/data/atp_style_entry_handedness.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 266. Caída conferencia × origen (NFL 2021–2026) · En curso · push en cola
11,944 despejes (AFC 6,154, NFC 5,790): pin AFC +0.43 yd final contra NFC
pese a caer −0.41 más cerca (touchback +1.31 pp), interacción −0.25.
Mapeo declarado: sin columna de conferencia en las 372 del pbp, posteam
32/32 a la alineación estándar. Sin hang time. Página:
`docs/caida-conferencia-origen.html`. Código:
`nfl/src/nfl_punt_landing_conference_origin.py` →
`docs/data/nfl_punt_landing_conference_origin.json`. Datos: nflverse CC-BY.

### 267. Entropía bases × conteo, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: RISP−vacías +0.315 bits con 0 strikes y +0.030 con 2
(interacción −0.285; 54/96 celdas <500 BIP). Condicional a contacto.
Página: `docs/entropia-bases-conteo.html`. Código:
`mlb/src/mlb_pitch_entropy_base_count_bip.py` →
`docs/data/mlb_pitch_entropy_base_count.json`. Datos: Statcast BIP-only.

### 268. Entropía por profundidad de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: 80–100 u de rango vertical 5.335 bits
contra 4.379 corta (<20) y 5.305 a 100+ (sube y satura; selección mecánica
y look-ahead declarados; distinta del ancho de la 264). Página:
`docs/entropia-profundidad-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_depth.py` →
`docs/data/wc2022_pass_entropy_possession_depth.json`. Data: StatsBomb open data.

### 269. Huella entrada × ranking (tenis ATP 2016–2026) · En curso · push en cola
26,791 partidos (324 exclusiones por ranking ausente; LL Top 32 ausente):
dentro de cohorte Q 101+ +0.52 pp de hold y WC +0.17 contra directo de la
misma cohorte; solo el LL paga (−1.42 en 33–100, −1.82 en 101+). Página:
`docs/huella-entrada-ranking.html`. Código:
`tennis/src/atp_style_fingerprint_entry_rank.py` →
`docs/data/atp_style_entry_rank.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 270. Caída fase de temporada × origen (NFL 2021–2026) · En curso · push en cola
11,944 despejes (temprana 4,275, media 4,058, tardía 3,611): bombazo
tardía−temprana +1.47 yd de caída residual y +0.60 final; pin −0.03;
interacción +0.63. Fase mezcla clima/calendario; 2026 parcial declarado.
Sin hang time. Página: `docs/caida-fase-origen.html`. Código:
`nfl/src/nfl_punt_landing_week_phase_origin.py` →
`docs/data/nfl_punt_landing_week_phase_origin.json`. Datos: nflverse CC-BY.

### 271. Entropía entrada × bases, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: RISP−vacías +0.151 bits en entradas 1–3 y +0.082 en 7–9
(interacción −0.069; extras +0.301 con vacías n=80, chica). Condicional a
contacto. Página: `docs/entropia-entrada-bases.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_base_bip.py` →
`docs/data/mlb_pitch_entropy_inning_base.json`. Datos: Statcast BIP-only.

### 272. Entropía por área de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: 1,500–3,000 u² de rectángulo ancho ×
profundidad 5.299 bits contra 4.408 chica (<500) y 5.275 a 5,000+ (sube
de golpe y se aplana; selección mecánica y look-ahead declarados; distinta
del ancho de la 264 y la profundidad de la 268). Página:
`docs/entropia-area-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_area.py` →
`docs/data/wc2022_pass_entropy_possession_area.json`. Data: StatsBomb open data.

### 273. Huella entrada × siembra (tenis ATP 2016–2026) · En curso · push en cola
27,055 partidos (9/20 celdas ausentes por construcción: Q y LL nunca
sembrados, WC sembrado n=19): sin siembra Q −1.08, WC −1.37 y LL −2.76 pp
de hold contra directa; pool WC sembrado 81.08%, −1.95 contra directa
sembrada. Página: `docs/huella-entrada-siembra.html`. Código:
`tennis/src/atp_style_fingerprint_entry_seed.py` →
`docs/data/atp_style_entry_seed.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 274. Caída año de temporada × origen (NFL 2021–2026) · En curso · push en cola
11,944 despejes: caída residual bombazo −0.330 yd/año y medio −0.255, pero
final sin 2026 casi plano (bombazo −0.015); 2025−2021 interacción final
−0.93 yd; 2026 parcial declarado. Sin hang time. Página:
`docs/caida-temporada-origen.html`. Código:
`nfl/src/nfl_punt_landing_season_origin_trend.py` →
`docs/data/nfl_punt_landing_season_origin_trend.json`. Datos: nflverse CC-BY.

### 275. Entropía día de semana × entrada, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: fin de semana menos entre semana +0.013 bits en entradas 1–3
y −0.008 en 7–9 (interacción −0.021; 7/28 celdas <500 BIP). Condicional a
contacto. Página: `docs/entropia-dia-entrada.html`. Código:
`mlb/src/mlb_pitch_entropy_weekday_inning_bip.py` →
`docs/data/mlb_pitch_entropy_weekday_inning.json`. Datos: Statcast BIP-only.

### 276. Entropía por compactez de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: área/pase muy compacta (<100 u²/pase)
4.213 bits, media (250–500) 5.227 y muy dispersa (1,000+) 5.421
(monótona; mecánica en dos sentidos y look-ahead declarados; distinta del
área total de la 272). Acierto pico en compacta 100–250 (89.28%) y 55.11%
en muy dispersa. Página: `docs/entropia-compactez-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_compactness.py` →
`docs/data/wc2022_pass_entropy_possession_compactness.json`. Data: StatsBomb open data.

### 277. Huella entrada × ranking del rival (tenis ATP 2016–2026) · En curso · push en cola
27,055 partidos: contra Top 10 brecha de hold Q −3.23, WC −1.98 y LL
−6.73 pp (n=111, chica); contra 101+ WC −4.68 (interacción WC +2.70).
Selección por ronda/cuadro declarada; distinta del ranking propio (269).
Página: `docs/huella-entrada-ranking-rival.html`. Código:
`tennis/src/atp_style_fingerprint_entry_opponent_rank.py` →
`docs/data/atp_style_entry_opponent_rank.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 278. Caída tipo de partido × origen (NFL 2021–2025) · En curso · push en cola
10,469 REG contra 472 POST (season_type verificado; REG 2026 parcial
fuera, POST 2026 ausente): playoff menos regular final residual pin
−1.04 yd (n=81), medio −0.41, bombazo +1.11; interacción +2.15 yd.
Sin hang time. Página: `docs/caida-playoff-origen.html`. Código:
`nfl/src/nfl_punt_landing_game_type_origin.py` →
`docs/data/nfl_punt_landing_game_type_origin.json`. Datos: nflverse CC-BY.

### 279. Entropía mes × entrada, BIP (MLB 2026) · En curso · push en cola
123,869 BIP (marzo–septiembre, marzo parcial, sin octubre): segunda
mitad menos primera −0.027 bits en entradas 4–6 y +0.004 en 7–9
(interacción +0.010); agosto 7–9−1–3 +0.074, septiembre −0.038.
Condicional a contacto. Página: `docs/entropia-mes-entrada.html`. Código:
`mlb/src/mlb_pitch_entropy_month_inning_bip.py` →
`docs/data/mlb_pitch_entropy_month_inning.json`. Datos: Statcast BIP-only.

### 280. Entropía por perímetro proxy de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: perímetro 2×(ancho+profundidad) chico
(<120 u) 4.500 bits, pico en 120–200 (5.295) y grande (340+) 5.261
(satura; mecánica y look-ahead declarados; distinto de ancho 264,
profundidad 268, área 272 y área/pase 276). Tiro 10.99% → 19.97%.
Página: `docs/entropia-perimetro-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_perimeter.py` →
`docs/data/wc2022_pass_entropy_possession_perimeter.json`. Data: StatsBomb open data.

### 281. Huella entrada × edad del rival (tenis ATP 2016–2026) · En curso · push en cola
27,055 partidos: contra rival 33+ brecha de hold Q −4.12, WC −4.27 y LL
−4.31 pp (n=159, chica); contra <21 LL −5.83 (n=88, chica); interacción
Q −0.31. Supervivencia declarada; distinta de la edad propia (257).
Página: `docs/huella-entrada-edad-rival.html`. Código:
`tennis/src/atp_style_fingerprint_entry_opponent_age.py` →
`docs/data/atp_style_entry_opponent_age.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 282. Caída ronda de playoff × origen (NFL 2021–2025) · En curso · push en cola
472 POST por ronda (WC 213/Div 139/Conf 71/SB 49, week verificado;
11/12 celdas chicas): pool tardío menos temprano final residual medio
+5.37 yd, pin −1.01, bombazo +0.77; Conferencia +2.72. Sin hang time.
Página: `docs/caida-ronda-playoff-origen.html`. Código:
`nfl/src/nfl_punt_landing_playoff_round_origin.py` →
`docs/data/nfl_punt_landing_playoff_round_origin.json`. Datos: nflverse CC-BY.

### 283. Entropía mes × bases, BIP (MLB 2026) · En curso · push en cola
123,869 BIP (marzo–septiembre, marzo parcial, sin octubre): RISP menos
vacías +0.099 bits en ambas mitades (interacción 0.000); segunda menos
primera −0.013 en vacías y RISP. Condicional a contacto.
Página: `docs/entropia-mes-bases.html`. Código:
`mlb/src/mlb_pitch_entropy_month_base_bip.py` →
`docs/data/mlb_pitch_entropy_month_base.json`. Datos: Statcast BIP-only.

### 284. Entropía por forma de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,502 pases analizados, 10,444 posesiones: razón ancho/profundidad con
pico en 0.4–0.7 (5.331 bits), muy vertical 5.050 y muy ancha 5.032
(ancha menos vertical −0.018; look-ahead y tamaño declarados; distinto de
ancho 264, profundidad 268, área 272, área/pase 276 y perímetro 280).
Tiro 15.71% muy ancha contra 6.08% muy vertical.
Página: `docs/entropia-forma-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_shape.py` →
`docs/data/wc2022_pass_entropy_possession_shape.json`. Data: StatsBomb open data.

### 285. Huella entrada × altura del rival (tenis ATP 2016–2026) · En curso · push en cola
27,055 partidos: brecha de hold Q −5.19 pp contra rival <180 cm y −2.14
contra 196+ (interacción +3.05); WC −4.02/−1.99 (+2.03); LL sin patrón
con celdas chicas. Composición declarada; distinta de la altura propia
(261), el ranking del rival (277) y la edad del rival (281).
Página: `docs/huella-entrada-altura-rival.html`. Código:
`tennis/src/atp_style_fingerprint_entry_opponent_height.py` →
`docs/data/atp_style_entry_opponent_height.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 286. Caída primetime × origen (NFL 2021–2025) · En curso · push en cola
Campo verificado: sin columna primetime/weekday en 372; proxy start_time
≥19:00 ET completo. 2,159 primetime contra 8,310 no (REG): caída
residual primetime menos no +0.75 yd medio y +0.83 bombazo, final
−0.03/−0.30; pin +0.03/−0.28; interacción final −0.02. Sin hang time.
Página: `docs/caida-primetime-origen.html`. Código:
`nfl/src/nfl_punt_landing_primetime_origin.py` →
`docs/data/nfl_punt_landing_primetime_origin.json`. Datos: nflverse CC-BY.

### 287. Entropía mes × outs, BIP (MLB 2026) · En curso · push en cola
123,869 BIP (marzo–septiembre, marzo parcial, sin octubre): 2−0 outs
+0.028 bits en primera mitad y +0.018 en segunda (interacción −0.010);
pico 1 out; septiembre +0.003, marzo parcial +0.099. Condicional a contacto.
Página: `docs/entropia-mes-outs.html`. Código:
`mlb/src/mlb_pitch_entropy_month_outs_bip.py` →
`docs/data/mlb_pitch_entropy_month_outs.json`. Datos: Statcast BIP-only.

### 288. Entropía por zona del centroide de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: centroide medio central 5.230 bits,
ataque lateral 2.764–2.863; ataque menos defensivo −0.355 bits con tiro
+24.80 pp (look-ahead y tamaño declarados, r perímetro 0.979; distinto de
nacimiento 244 y rectángulo 264/268/272/276/280/284).
Página: `docs/entropia-centroide-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_centroid.py` →
`docs/data/wc2022_pass_entropy_possession_centroid.json`. Data: StatsBomb open data.

### 289. Huella entrada × mano del rival (tenis ATP 2016–2026) · En curso · push en cola
27,055 partidos: brecha de hold WC −5.09 pp contra zurdo y −3.33 contra
diestro (interacción −1.76); Q casi igual (−3.50/−3.30); LL chica y
solo-dura revierte. Composición declarada; distinta de mano propia (265),
ranking (277), edad (281) y altura (285) del rival.
Página: `docs/huella-entrada-mano-rival.html`. Código:
`tennis/src/atp_style_fingerprint_entry_opponent_handedness.py` →
`docs/data/atp_style_entry_opponent_handedness.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 290. Caída día de semana × origen (NFL 2021–2025) · En curso · push en cola
Campo verificado: sin columna weekday en 372; día derivado de game_date,
fecha de start_time sin mismatches. Jueves final residual −0.86 yd contra
domingo, lunes +0.67, sábado+otros −0.57 (REG); bombazo jueves −1.05.
Sin hang time.
Página: `docs/caida-dia-origen.html`. Código:
`nfl/src/nfl_punt_landing_weekday_origin.py` →
`docs/data/nfl_punt_landing_weekday_origin.json`. Datos: nflverse CC-BY.

### 291. Entropía mes × conteo, BIP (MLB 2026) · En curso · push en cola
123,869 BIP (marzo–septiembre, marzo parcial, sin octubre): 2 strikes
menos bateador +0.686 bits en primera mitad y +0.629 en segunda
(interacción −0.057); agosto brecha mínima +0.608. Condicional a contacto.
Página: `docs/entropia-mes-conteo.html`. Código:
`mlb/src/mlb_pitch_entropy_month_count_bip.py` →
`docs/data/mlb_pitch_entropy_month_count.json`. Datos: Statcast BIP-only.

### 292. Entropía por zona final de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: final ataque central 5.205 bits con tiro
41.63%, defensivo lateral 4.448–4.594; ataque menos defensivo +0.283 bits
con tiro +17.83 pp (look-ahead declarado; pivote al último evento del
equipo en posesión; distinto de nacimiento 244, desenlace 248, centroide 288).
Página: `docs/entropia-zona-final-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_end_zone.py` →
`docs/data/wc2022_pass_entropy_possession_end_zone.json`. Data: StatsBomb open data.

### 293. Huella entrada × siembra del rival (tenis ATP 2016–2026) · En curso · push en cola
27,055 partidos: brecha de hold WC −1.73 pp contra sembrado 1–4 y −4.02
contra sin siembra (interacción +2.29); Q −2.28/−3.17; LL chica.
Composición declarada; distinta de siembra propia (273), ranking (277),
edad (281), altura (285) y mano (289) del rival.
Página: `docs/huella-entrada-siembra-rival.html`. Código:
`tennis/src/atp_style_fingerprint_entry_opponent_seed.py` →
`docs/data/atp_style_entry_opponent_seed.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 294. Caída descanso proxy × origen (NFL 2021–2025) · En curso · push en cola
Campo verificado: sin columna rest/bye/days en 372; descanso derivado de
días desde el partido anterior en la misma temporada. Corto ≤6 final
residual −0.75 yd contra normal 7, largo 8–13 +0.24 (pin +2.13), bye+ +0.43.
Sin hang time.
Página: `docs/caida-descanso-origen.html`. Código:
`nfl/src/nfl_punt_landing_rest_days_origin.py` →
`docs/data/nfl_punt_landing_rest_days_origin.json`. Datos: nflverse CC-BY.

### 295. Entropía día de semana × bases, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: RISP menos vacías +0.102 bits entre semana y +0.092 el fin de
semana (interacción −0.010); lunes brecha máxima +0.122. Condicional a contacto.
Página: `docs/entropia-dia-bases.html`. Código:
`mlb/src/mlb_pitch_entropy_weekday_base_bip.py` →
`docs/data/mlb_pitch_entropy_weekday_base.json`. Datos: Statcast BIP-only.

### 296. Entropía por transición inicio→fin de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: defensivo→ataque 5.328 bits con tiro
17.25%, ataque→ataque 4.618 con tiro 24.91%; fin ataque menos defensivo
+0.736 naciendo en defensivo y −0.594 naciendo en ataque (look-ahead y
mecánica declarados; distinto de nacimiento 244, zona final 292).
Página: `docs/entropia-transicion-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_transition.py` →
`docs/data/wc2022_pass_entropy_possession_transition.json`. Data: StatsBomb open data.

### 297. Huella entrada × entrada del rival (tenis ATP 2016–2026) · En curso · push en cola
27,055 partidos: brecha de hold WC −5.73 pp contra rival Q y −3.48 contra
directa (interacción +2.25); Q casi plana (−3.35/−2.96); LL −4.88/−5.77
con celdas chicas. Composición declarada; distinta de ranking (277), edad
(281), altura (285), mano (289) y siembra (293) del rival.
Página: `docs/huella-entrada-entrada-rival.html`. Código:
`tennis/src/atp_style_fingerprint_entry_opponent_entry.py` →
`docs/data/atp_style_entry_opponent_entry.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 298. Caída diferencial de descanso proxy × origen (NFL 2021–2025) · En curso · push en cola
Campo verificado: sin columna rest/bye/days en 372; diferencial propio
menos rival (defteam) derivado de días desde el partido anterior de cada
equipo. Pin final +3.35 yd en desventaja fuerte (≤−3) y +2.27 en ventaja
fuerte (≥+3) contra parejo; medio/bombazo casi planos. Sin hang time.
Página: `docs/caida-diferencial-descanso-origen.html`. Código:
`nfl/src/nfl_punt_landing_rest_diff_origin.py` →
`docs/data/nfl_punt_landing_rest_diff_origin.json`. Datos: nflverse CC-BY.

### 299. Entropía día de semana × outs, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: 2−0 outs +0.017 bits entre semana y +0.035 el fin de semana
(interacción +0.018); domingo +0.064, martes −0.005; pico en 1 out.
Condicional a contacto.
Página: `docs/entropia-dia-outs.html`. Código:
`mlb/src/mlb_pitch_entropy_weekday_outs_bip.py` →
`docs/data/mlb_pitch_entropy_weekday_outs.json`. Datos: Statcast BIP-only.

### 300. Entropía por transición de canal de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: central→central 5.311 bits, lateral mismo
4.872/4.825; lateral→central tiro 33.95% con entropía pool plana (−0.002
contra mismo canal; look-ahead declarado; distinto de tercio 296).
Página: `docs/entropia-canal-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_channel_transition.py` →
`docs/data/wc2022_pass_entropy_possession_channel_transition.json`. Data: StatsBomb open data.

### 301. Huella superficie × entrada del rival (tenis ATP 2016–2026) · En curso · push en cola
27,038 partidos: brecha de hold contra rival WC +4.95 pp en arcilla y
+0.67 en hierba (interacción −2.88); rival Q estable (+2.39 a +3.40).
Composición declarada; distinta de entrada×superficie (237) y entrada×
entrada rival (297).
Página: `docs/huella-superficie-entrada-rival.html`. Código:
`tennis/src/atp_style_fingerprint_surface_opponent_entry.py` →
`docs/data/atp_style_surface_opponent_entry.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 302. Caída ventana de inicio start_time × origen (NFL 2021–2025) · En curso · push en cola
Verificado: sin columnas de viaje/huso/coordenadas/ciudad en 372; pivote a
ventana start_time ET. Mañana pin −5.94 yd final vs temprana (n=37, chica),
tardía pin +3.67 (TB 22.2%); medio/bombazo casi planos. Sin hang time.
Página: `docs/caida-ventana-inicio-origen.html`. Código:
`nfl/src/nfl_punt_landing_start_window_origin.py` →
`docs/data/nfl_punt_landing_start_window_origin.json`. Datos: nflverse CC-BY.

### 303. Entropía día de semana × conteo, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: 2 strikes − bateador +0.662 bits entre semana y +0.655 el fin
de semana (interacción −0.007); miércoles +0.726, lunes +0.610.
Condicional a contacto.
Página: `docs/entropia-dia-conteo.html`. Código:
`mlb/src/mlb_pitch_entropy_weekday_count_bip.py` →
`docs/data/mlb_pitch_entropy_weekday_count.json`. Datos: Statcast BIP-only.

### 304. Entropía por número de switches de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: 0 switches 5.141 bits, 1 switch 5.339
(+0.198), 2+ 5.295 (−0.044 vs 1; look-ahead/mecánica declarados; distinto
del switch a nivel pase 60/168 y del canal inicio→fin 300).
Página: `docs/entropia-switches-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_switch_count.py` →
`docs/data/wc2022_pass_entropy_possession_switch_count.json`. Data: StatsBomb open data.

### 305. Huella nivel × entrada del rival (tenis ATP 2016–2026) · En curso · push en cola
26,995 partidos: brecha de hold contra rival Q +3.33 pp en Grand Slam y
+1.66 en ATP 250/500 (interacción +1.67); rival WC estable (+3.30 a +3.79).
D/F sin rival Q/WC/LL (6 ausentes). Composición declarada; distinta de
entrada×nivel (241) y superficie×entrada rival (301).
Página: `docs/huella-nivel-entrada-rival.html`. Código:
`tennis/src/atp_style_fingerprint_level_opponent_entry.py` →
`docs/data/atp_style_level_opponent_entry.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 306. Caída local/visitante designado × origen (NFL 2021–2025) · En curso · push en cola
10,469 despejes: visitante−local final +0.99 yd en bombazo, −0.13 en pin
y −0.24 en medio (interacción +1.12; sin mañana +1.01). Local designado,
sede neutral no separable. Sin hang time.
Página: `docs/caida-local-visitante-origen.html`. Código:
`nfl/src/nfl_punt_landing_home_away_origin.py` →
`docs/data/nfl_punt_landing_home_away_origin.json`. Datos: nflverse CC-BY.

### 307. Entropía día de semana × marcador, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: ganando por 5+ − cerrado +0.221 bits entre semana y +0.204
el fin de semana (interacción −0.017); perdiendo por 5+ se cierra.
Condicional a contacto.
Página: `docs/entropia-dia-marcador.html`. Código:
`mlb/src/mlb_pitch_entropy_weekday_score_bip.py` →
`docs/data/mlb_pitch_entropy_weekday_score.json`. Datos: Statcast BIP-only.

### 308. Entropía por tasa de switches de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: tasa 0 = 5.141 bits, (0,10%] 5.230,
(10,20%] 5.390, >20% 5.447 (+0.306 vs 0), pero el tiro cae a 7.22% en la
banda alta (look-ahead/mecánica declarados; distinto del conteo 304).
Página: `docs/entropia-tasa-switches-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_switch_rate.py` →
`docs/data/wc2022_pass_entropy_possession_switch_rate.json`. Data: StatsBomb open data.

### 309. Huella ronda × entrada del rival (tenis ATP 2016–2026) · En curso · push en cola
27,052 partidos: brecha de hold contra rival Q +2.81 pp en ronda inicial
y +1.34 en ronda final (interacción −1.47); rival WC +3.47 a +2.02.
RR sin rival Q/WC/LL (3 ausentes), 1 celda chica. Supervivencia declarada;
distinta de huella por ronda (217) y nivel×entrada rival (305).
Página: `docs/huella-ronda-entrada-rival.html`. Código:
`tennis/src/atp_style_fingerprint_round_opponent_entry.py` →
`docs/data/atp_style_round_opponent_entry.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 310. Caída sede neutral × origen (NFL 2021–2025) · En curso · push en cola
10,469 despejes REG, 208 en sede neutral (26 partidos): neutral−Home final
−7.48 yd en pin (n=37, chica), −1.32 en medio y −2.30 en bombazo. Campo
location verificado; distinto del local designado (306). Sin hang time.
Página: `docs/caida-sede-neutral-origen.html`. Código:
`nfl/src/nfl_punt_landing_neutral_origin.py` →
`docs/data/nfl_punt_landing_neutral_origin.json`. Datos: nflverse CC-BY.

### 311. Entropía mes × marcador, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: ganando por 5+ − cerrado +0.194 bits en primera mitad y
+0.239 en segunda (interacción +0.045); agosto +0.343, septiembre +0.075.
Marzo parcial, 2/35 celdas chicas. Condicional a contacto.
Página: `docs/entropia-mes-marcador.html`. Código:
`mlb/src/mlb_pitch_entropy_month_score_bip.py` →
`docs/data/mlb_pitch_entropy_month_score.json`. Datos: Statcast BIP-only.

### 312. Entropía por cuota hacia atrás de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: cuota 0 = 5.104 bits, (0,25%] 5.245,
(25,40%] 5.234, >40% 5.200 pero tiro 14.31% (look-ahead/mecánica
declarados; distinto del pase atrás 176 y switches 304/308).
Página: `docs/entropia-cuota-atras-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_backward_share.py` →
`docs/data/wc2022_pass_entropy_possession_backward_share.json`. Data: StatsBomb open data.

### 313. Huella cuadro × entrada del rival (tenis ATP 2016–2026) · En curso · push en cola
27,055 partidos: brecha de hold contra rival Q +1.62 pp en cuadro 24–32
y +2.91 en 96–128 (interacción +1.29); rival WC plano +3.44 a +3.43.
Cuadro ≤16 sin rival Q/WC/LL (3 ausentes), 0 celdas chicas; distinta de
entrada propia × cuadro (249) y ronda × entrada rival (309).
Página: `docs/huella-cuadro-entrada-rival.html`. Código:
`tennis/src/atp_style_fingerprint_draw_opponent_entry.py` →
`docs/data/atp_style_draw_opponent_entry.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 314. Caída neutral internacional (proxy) × origen (NFL 2021–2025) · En curso · push en cola
10,469 despejes REG, 197 internacionales proxy (24 partidos) y 11
domésticos (2 reubicados): intl−Home final −7.45 yd en pin (n=34,
chica), −1.16 en medio y −2.67 en bombazo. Proxy estadio-sin-Home
verificado; distinto de neutral total (310). Sin hang time.
Página: `docs/caida-internacional-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_neutral_origin.py` →
`docs/data/nfl_punt_landing_international_neutral_origin.json`. Datos: nflverse CC-BY.

### 315. Entropía entrada × conteo, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: 2 strikes − temprano-neutro +0.124 bits en entradas 1–3,
+0.068 en 4–6, +0.001 en 7–9 y −0.064 en extras (interacción −0.097);
bateador −0.60 estable. 1/12 celdas chicas. Condicional a contacto.
Página: `docs/entropia-entrada-conteo.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_count_bip.py` →
`docs/data/mlb_pitch_entropy_inning_count.json`. Datos: Statcast BIP-only.

### 316. Entropía por cuota hacia adelante de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: cuota <50% = 5.174 bits, [50,65%) 5.211,
[65,80%) 5.256, ≥80% 5.195 con acierto 63.98% (look-ahead/mecánica
declarados; no es espejo de 312: 608 laterales Δx=0).
Página: `docs/entropia-cuota-adelante-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_forward_share.py` →
`docs/data/wc2022_pass_entropy_possession_forward_share.json`. Data: StatsBomb open data.

### 317. Huella temporada × entrada del rival (tenis ATP 2016–2026) · En curso · push en cola
27,055 partidos: brecha de hold contra rival Q +1.81 pp en Ene–Mar y
+3.01 en Abr–Jun (interacción +1.20); rival WC +3.65 en Ene–Mar y +1.96
en Oct–Dic. 1 celda chica (LL Oct–Dic, n=167); distinta de entrada
propia × temporada (253) y cuadro × entrada rival (313).
Página: `docs/huella-temporada-entrada-rival.html`. Código:
`tennis/src/atp_style_fingerprint_season_opponent_entry.py` →
`docs/data/atp_style_season_opponent_entry.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 318. Caída internacional de mañana (proxy) × origen (NFL 2021–2025) · En curso · push en cola
10,469 despejes REG, 180 internacionales de mañana proxy (21 partidos) y
17 de resto (3 nocturnos, celda chica): mañana−Home final −6.67 yd en pin
(n=31, chica), −1.33 en medio y −2.78 en bombazo (caída −2.14). Proxy
estadio × hora; distinto de internacional total (314) y mañana (302).
Sin hang time.
Página: `docs/caida-internacional-manana-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_morning_origin.py` →
`docs/data/nfl_punt_landing_international_morning_origin.json`. Datos: nflverse CC-BY.

### 319. Entropía entrada × outs, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: 2 outs − 0 outs +0.059 bits en entradas 1–3, 0.000 en 4–6,
+0.013 en 7–9 y −0.075 en extras (interacción −0.020); 1 out pica
temprano (+0.079). 1/12 celdas chicas. Condicional a contacto.
Página: `docs/entropia-entrada-outs.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_outs_bip.py` →
`docs/data/mlb_pitch_entropy_inning_outs.json`. Datos: Statcast BIP-only.

### 320. Entropía por cuota lateral de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: cuota lateral dominante (|Δy|>|Δx|,
36,532 pases) <25% = 5.066 bits, [40,55%) 5.231, ≥55% 5.221 con tiro
15.67% (look-ahead/mecánica declarados; no es residuo de 312+316).
Página: `docs/entropia-cuota-lateral-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_lateral_share.py` →
`docs/data/wc2022_pass_entropy_possession_lateral_share.json`. Data: StatsBomb open data.

### 321. Huella edad propia × entrada del rival (tenis ATP 2016–2026) · En curso · push en cola
27,055 partidos: brecha de hold contra rival WC +4.22 pp con <21 y +2.76
con 29–32 (interacción −1.46); contra Q estable (+2.06 a +2.22). 2 celdas
chicas (LL extremos); distinta de entrada×edad propia (257) y rival (281).
Página: `docs/huella-edad-entrada-rival.html`. Código:
`tennis/src/atp_style_fingerprint_age_opponent_entry.py` →
`docs/data/atp_style_age_opponent_entry.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 322. Caída internacional (proxy) × año, tendencia (NFL 2021–2025) · En curso · push en cola
197 despejes internacionales proxy (24 partidos): pendiente ponderada del
final intl−Home +0.003 yd/año (plana); pool 2021–22 −2.89 contra 2024–25
−2.71 yd. Celdas anuales chicas (2021 n=14). Sin hang time.
Página: `docs/caida-internacional-ano.html`. Código:
`nfl/src/nfl_punt_landing_international_year_origin.py` →
`docs/data/nfl_punt_landing_international_year_origin.json`. Datos: nflverse CC-BY.

### 323. Entropía entrada exacta × bases, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: RISP−vacías +0.192 bits en la 1ª entrada, +0.022 en la 7ª y
+0.102 en la 9ª (pendiente de la brecha −0.0115 bits/entrada); distinta de
fase×bases (271). 2/30 celdas chicas. Condicional a contacto.
Página: `docs/entropia-entrada-exacta-bases.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_exact_base_bip.py` →
`docs/data/mlb_pitch_entropy_inning_exact_base.json`. Datos: Statcast BIP-only.

### 324. Entropía por cuota diagonal de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: cuota diagonal (30–60°, 21,145 pases,
30.86%) <15% = 5.249 bits, [15,30%) valle 5.207, ≥45% pico 5.295
(look-ahead/mecánica declarados; una U por composición).
Página: `docs/entropia-cuota-diagonal-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_diagonal_share.py` →
`docs/data/wc2022_pass_entropy_possession_diagonal_share.json`. Data: StatsBomb open data.

### 325. Huella altura propia × entrada del rival (tenis ATP 2016–2026) · En curso · push en cola
27,055 partidos: brecha de hold contra rival WC +4.78 pp con <180 cm y
+3.03 con 196+ (interacción −1.75); contra Q +2.92 a +1.99. 3 celdas
chicas (LL extremos); distinta de entrada×altura propia (261) y rival (285).
Página: `docs/huella-altura-entrada-rival.html`. Código:
`tennis/src/atp_style_fingerprint_height_opponent_entry.py` →
`docs/data/atp_style_height_opponent_entry.json`. Datos: Sackmann, CC BY-NC-SA 4.0.

### 326. Caída internacional (proxy) × pool de estadio (NFL 2021–2025) · En curso · push en cola
197 despejes internacionales proxy (24 partidos): Tottenham −2.07 yd
final contra Home (87, 44.16%), Wembley −4.05, Frankfurt −0.77, resto
pool −4.09; sin Tottenham −3.41. Pools chicos (<100). Sin hang time.
Página: `docs/caida-internacional-estadio.html`. Código:
`nfl/src/nfl_punt_landing_international_stadium_pool_origin.py` →
`docs/data/nfl_punt_landing_international_stadium_pool_origin.json`. Datos: nflverse CC-BY.

### 327. Entropía entrada exacta × outs, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: 2 outs − 0 outs +0.143 bits en la 1ª entrada, −0.008 en la
4ª y −0.006 en la 9ª (pendiente de la brecha −0.0106 bits/entrada);
distinta de fase×outs (319). 1/30 celdas chicas. Condicional a contacto.
Página: `docs/entropia-entrada-exacta-outs.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_exact_outs_bip.py` →
`docs/data/mlb_pitch_entropy_inning_exact_outs.json`. Datos: Statcast BIP-only.

### 328. Entropía por cuota larga de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: cuota larga 30+ de 0 = 4.752 bits,
(0,20%] 5.154, (20,40%] 5.416 y >40% 5.588 (acierto 59.72%); distinta de
longitud 30+ a nivel pase y de 312/316/320/324. Look-ahead declarado;
periodo 5 excluido. Página: `docs/entropia-cuota-larga-posesion.html`.
Código: `football/src/wc2022_pass_entropy_possession_long_share.py` →
`docs/data/wc2022_pass_entropy_possession_long_share.json`.
Data: StatsBomb open data.

### 329. Huella mano propia × entrada del rival (tenis ATP 2016–2026) · En curso · push en cola
27,055 partidos (corte 25 may 2026): brecha de hold contra rival WC
+3.01 pp zurdo contra +3.59 diestro (interacción −0.58); Q +2.21 contra
+2.35. 1 celda chica (LL zurdo n=181). Página:
`docs/huella-mano-entrada-rival.html`. Código:
`tennis/src/atp_style_fingerprint_hand_opponent_entry.py` →
`docs/data/atp_style_hand_opponent_entry.json`.
Datos: Sackmann, CC BY-NC-SA 4.0.

### 330. Caída internacional (proxy) × designado × origen (NFL 2021–2025) · En curso · push en cola
197 despejes intl, 24 partidos: visitante designado −3.65 yd contra su
equivalente Home, local designado −1.92 (DiD −1.73; caída DiD solo
−0.26). 6 celdas intl designado × origen chicas. Página:
`docs/caida-internacional-designado-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_designated_origin.py` →
`docs/data/nfl_punt_landing_international_designated_origin.json`.
Datos: nflverse (CC-BY 4.0); sin hang time.

### 331. Entropía entrada exacta × pool de marcador, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: ganando por 5+ − cerrado −0.005 bits en la 1ª entrada,
+0.433 en la 8ª y +0.430 en la 9ª (eephus 13.64%: jugador de posición);
distinta de fase×marcador (255). 9/50 celdas chicas. Condicional a
contacto. Página: `docs/entropia-entrada-exacta-marcador.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_exact_score_bip.py` →
`docs/data/mlb_pitch_entropy_inning_exact_score.json`. Datos: Statcast BIP-only.

### 332. Entropía por cuota corta de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: cuota corta <10 de <20% = 5.345 bits,
[20,35%) 5.162, [35,50%) 4.994 (tiro 16.41%) y ≥50% 4.502 (acierto
73.93%); espejo de la cuota larga (328), distinta de 312/316/320/324.
Look-ahead declarado; periodo 5 excluido. Página:
`docs/entropia-cuota-corta-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_short_share.py` →
`docs/data/wc2022_pass_entropy_possession_short_share.json`.
Data: StatsBomb open data.

### 333. Huella entrada propia × mano del rival × superficie (tenis ATP 2016–2026) · En curso · push en cola
27,055 partidos (corte 25 may 2026); pivote: entrada × mano del rival ya
era la 289. WC contra zurdo −5.14 pp en dura (interacción −2.22) contra
−3.55 en arcilla (+0.02); Q −4.41 en dura, −2.56 en arcilla. 7/24 celdas
chicas. Página: `docs/huella-entrada-mano-rival-superficie.html`. Código:
`tennis/src/atp_style_fingerprint_entry_opponent_hand_surface.py` →
`docs/data/atp_style_entry_opponent_hand_surface.json`.
Datos: Sackmann, CC BY-NC-SA 4.0.

### 334. Caída internacional (proxy) × fase de semana × origen (NFL 2021–2025) · En curso · push en cola
197 despejes intl, 24 partidos, semanas 1–11: temprana −2.68 yd contra
Home de la misma fase, media −2.98 (DiD −0.30); fase tardía ausente.
Pin media −13.67 con n=14 (celda chica). Página:
`docs/caida-internacional-fase-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_week_phase_origin.py` →
`docs/data/nfl_punt_landing_international_week_phase_origin.json`.
Datos: nflverse (CC-BY 4.0); sin hang time.

### 335. Entropía entrada exacta × pool de conteo, BIP (MLB 2026) · En curso · push en cola
123,869 BIP: 2 strikes − temprano-neutro +0.191 bits en la 1ª entrada,
+0.020 en la 4ª y −0.056 en la 9ª (pendiente de brecha −0.0225);
bateador −0.6 constante. Distinta de fase×conteo (315). 1/30 celdas
chicas. Condicional a contacto. Página:
`docs/entropia-entrada-exacta-conteo.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_exact_count_bip.py` →
`docs/data/mlb_pitch_entropy_inning_exact_count.json`. Datos: Statcast BIP-only.

### 336. Entropía por cuota media de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: cuota media 10–<30 de <35% = 5.277 bits,
[35,55%) 5.309 (pico), [55,75%) 5.229 (tiro 12.85%) y ≥75% 5.135; U
invertida, residuo frente a corta (332)/larga (328) declarado.
Look-ahead declarado; periodo 5 excluido. Página:
`docs/entropia-cuota-media-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_medium_share.py` →
`docs/data/wc2022_pass_entropy_possession_medium_share.json`.
Data: StatsBomb open data.

### 337. Huella entrada del rival × mano del rival (tenis ATP 2016–2026) · En curso · push en cola
27,055 partidos (corte 25 may 2026), ambos atributos del rival: contra Q
zurdo +1.14 pp de hold contra +2.58 diestro (interacción −1.44); WC +3.01
contra +3.62 (−0.61). 1 celda chica (LL zurdo n=131). Página:
`docs/huella-entrada-rival-mano-rival.html`. Código:
`tennis/src/atp_style_fingerprint_opponent_entry_opponent_hand.py` →
`docs/data/atp_style_opponent_entry_opponent_hand.json`.
Datos: Sackmann, CC BY-NC-SA 4.0.

### 338. Caída internacional (proxy) × descanso (proxy) × origen (NFL 2021–2025) · En curso · push en cola
188 despejes intl con anterior, 22 partidos: 180 con 7 días exactos y
−2.88 yd contra Home del mismo descanso; 8 con 8 días (1 partido, +1.88,
celda chica); corto y bye+ ausentes. Página:
`docs/caida-internacional-descanso-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_rest_origin.py` →
`docs/data/nfl_punt_landing_international_rest_origin.json`.
Datos: nflverse (CC-BY 4.0); sin hang time.

### 339. Entropía entrada exacta × bases × outs, BIP (MLB 2026) · En curso · push en cola
123,869 BIP, 90 celdas: brecha RISP−vacías +0.332 bits en la 1ª con
0 outs, +0.116 con 2 outs (interacción −0.216), plana en la 9ª; extras
+0.44 (ghost runner). 10/90 celdas chicas. Condicional a contacto.
Página: `docs/entropia-entrada-exacta-bases-outs.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_exact_base_outs_bip.py` →
`docs/data/mlb_pitch_entropy_inning_exact_base_outs.json`. Datos: Statcast BIP-only.

### 340. Entropía por varianza de longitud de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: varianza <25 = 4.924 bits, [25,75) 5.012,
[75,150) 5.200 (tiro 15.21%) y ≥150 5.448; rampa de +0.524 bits. Sin
posesiones de 1 pase la banda baja cae a 4.652. Look-ahead declarado;
periodo 5 excluido. Página: `docs/entropia-varianza-longitud-posesion.html`.
Código: `football/src/wc2022_pass_entropy_possession_length_variance.py` →
`docs/data/wc2022_pass_entropy_possession_length_variance.json`.
Data: StatsBomb open data.

### 341. Huella entrada propia × superficie × entrada del rival (tenis ATP 2016–2026) · En curso · push en cola
27,038 partidos (corte 25 may 2026); pivote: entrada rival × superficie ya
existía. Con entrada directa contra WC: +4.79 pp de hold en arcilla,
+3.74 en dura, +1.05 en hierba; contra Q estable. Propio LL en dura
−5.68 pp. 28/48 celdas chicas. Página:
`docs/huella-entrada-superficie-entrada-rival.html`. Código:
`tennis/src/atp_style_fingerprint_own_entry_surface_opponent_entry.py` →
`docs/data/atp_style_own_entry_surface_opponent_entry.json`.
Datos: Sackmann, CC BY-NC-SA 4.0.

### 342. Caída internacional (proxy) × techo × origen (NFL 2021–2025) · En curso · push en cola
197 despejes intl, 24 partidos: 185 al aire libre (22 partidos) y −3.41 yd
contra Home outdoors, pin −7.62 (n=32); cerrado 7 y domo 5 (1 partido
cada uno, sin lectura); abierto ausente. Página:
`docs/caida-internacional-techo-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_roof_origin.py` →
`docs/data/nfl_punt_landing_international_roof_origin.json`.
Datos: nflverse (CC-BY 4.0); sin hang time.

### 343. Entropía entrada exacta × marcador × outs, BIP (MLB 2026) · En curso · push en cola
123,869 BIP, 149 celdas: en 7–9 la brecha ganando 5+ − cerrado vale
+0.336/+0.354/+0.353 bits por outs (interacción +0.017); perdiendo 5+
plana. 62/149 celdas chicas, 1 ausente. Condicional a contacto.
Página: `docs/entropia-entrada-exacta-marcador-outs.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_exact_score_outs_bip.py` →
`docs/data/mlb_pitch_entropy_inning_exact_score_outs.json`. Datos: Statcast BIP-only.

### 344. Entropía por longitud media de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: media <14 = 4.363 bits, [14,19) 5.004,
[19,25) 5.264 y ≥25 5.612; rampa de +1.249 bits. El acierto cae a 68.31%
en ≥25 contra 87.02% en [14,19). Look-ahead declarado; periodo 5 excluido.
Página: `docs/entropia-media-longitud-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_length_mean.py` →
`docs/data/wc2022_pass_entropy_possession_length_mean.json`.
Data: StatsBomb open data.

### 345. Huella entrada propia × superficie × mano propia (tenis ATP 2016–2026) · En curso · push en cola
26,888 partidos (corte 25 may 2026); pivote: «superficie del rival» es
duplicado (la superficie es del partido). Q zurdo −1.57 pp de hold en dura
contra −3.57 diestro; WC zurdo −5.11 contra −2.92. 7/24 celdas chicas.
Página: `docs/huella-entrada-superficie-mano-propia.html`. Código:
`tennis/src/atp_style_fingerprint_own_entry_surface_own_hand.py` →
`docs/data/atp_style_own_entry_surface_own_hand.json`.
Datos: Sackmann, CC BY-NC-SA 4.0.

### 346. Caída internacional (proxy) × superficie × origen (NFL 2021–2025) · En curso · push en cola
197 despejes intl, 24 partidos: 110 en grass (13 partidos) y −1.66 yd
contra Home grass, pin −3.84 (n=21); 87 sin dato (11 partidos, −5.85,
faltante no piso); artificial ausente. Página:
`docs/caida-internacional-superficie-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_surface_origin.py` →
`docs/data/nfl_punt_landing_international_surface_origin.json`.
Datos: nflverse (CC-BY 4.0); sin hang time.

### 347. Entropía entrada exacta × bases × marcador, BIP (MLB 2026) · En curso · push en cola
123,869 BIP, 148 celdas: en 7–9 la brecha ganando 5+ − cerrado vale
+0.316/+0.304/+0.409 bits por bases (interacción +0.093); temprano
−0.155. 69/148 celdas chicas, 2 ausentes. Condicional a contacto.
Página: `docs/entropia-entrada-exacta-bases-marcador.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_exact_base_score_bip.py` →
`docs/data/mlb_pitch_entropy_inning_exact_base_score.json`. Datos: Statcast BIP-only.

### 348. Entropía por longitud mediana de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: mediana <13 = 4.718 bits, [13,18) 5.124,
[18,24) 5.304 y ≥24 5.593; rampa de +0.875 bits (media 344: +1.249).
Acierto 65.69% en ≥24 contra 86.29% en [13,18). Look-ahead declarado;
periodo 5 excluido. Página: `docs/entropia-mediana-longitud-posesion.html`.
Código: `football/src/wc2022_pass_entropy_possession_length_median.py` →
`docs/data/wc2022_pass_entropy_possession_length_median.json`.

### 349. Huella entrada propia × superficie × edad del rival (tenis ATP 2016–2026) · En curso · push en cola
27,036 partidos (corte 25 may 2026); pivote: entrada × superficie × mano
del rival ya era la 333. Q en dura −2.97 pp de hold contra rival <25 y
−3.48 ante 30+; WC en arcilla −3.57 contra jóvenes. 12/36 celdas chicas.
Página: `docs/huella-entrada-superficie-edad-rival.html`. Código:
`tennis/src/atp_style_fingerprint_own_entry_surface_opponent_age.py` →
`docs/data/atp_style_own_entry_surface_opponent_age.json`.

### 350. Caída internacional (proxy) × clima-texto × origen (NFL 2021–2025) · En curso · push en cola
197 despejes intl, 24 partidos: seco 154 (18 partidos) −2.81 yd contra
Home seco; lluvia 31 (3 partidos) −3.07, DiD −0.26; sin condición 12;
nieve/niebla/amenaza ausentes. Sin hang time. Página:
`docs/caida-internacional-clima-texto-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_weather_text_origin.py` →
`docs/data/nfl_punt_landing_international_weather_text_origin.json`.

### 351. Entropía entrada exacta × conteo × outs, BIP (MLB 2026) · En curso · push en cola
123,869 BIP, 90 celdas: brecha 2 strikes − temprano en 1–3 +0.178 bits
con 0 outs y +0.093 con 2 (interacción −0.085); en 7–9 −0.039 con 2 outs
(−0.090). 36/90 celdas chicas, 0 ausentes. Condicional a contacto.
Página: `docs/entropia-entrada-exacta-conteo-outs.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_exact_count_outs_bip.py` →
`docs/data/mlb_pitch_entropy_inning_exact_count_outs.json`. Datos: Statcast BIP-only.

### 352. Entropía por longitud máxima de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: máximo <25 = 4.545 bits, [25,40) 5.067,
[40,55) 5.298 y ≥55 5.467; rampa de +0.922 bits. Tiro pica en [25,40)
(14.76%) y baja a 8.76% en ≥55; acierto 78.30%. Look-ahead/mecánica del
extremo declarados; periodo 5 excluido. Página:
`docs/entropia-maxima-longitud-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_length_max.py` →
`docs/data/wc2022_pass_entropy_possession_length_max.json`.

### 353. Huella entrada propia × superficie × altura del rival (tenis ATP 2016–2026) · En curso · push en cola
26,675 partidos (corte 25 may 2026). Q en dura −3.94 pp de hold contra
rival <186 cm y −3.09 ante 191+; WC en dura −4.11 contra rival bajo.
Con entrada directa en dura: hold −1.91 y resto +3.36 contra rival bajo.
11/36 celdas chicas. Página: `docs/huella-entrada-superficie-altura-rival.html`.
Código: `tennis/src/atp_style_fingerprint_own_entry_surface_opponent_height.py` →
`docs/data/atp_style_own_entry_surface_opponent_height.json`.

### 354. Caída internacional (proxy) × viento × origen (NFL 2021–2025) · En curso · push en cola
197 despejes intl, 24 partidos: 112 sin viento registrado (14 partidos,
56.9%), calma 13 (2) −6.33 yd contra Home misma banda, 5–9 mph 45 (5)
−1.23, 10–14 mph 27 (3) −0.62; 15+ mph ausente. Sin hang time. Página:
`docs/caida-internacional-viento-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_wind_origin.py` →
`docs/data/nfl_punt_landing_international_wind_origin.json`.

### 355. Entropía entrada exacta × conteo × marcador, BIP (MLB 2026) · En curso · push en cola
123,869 BIP, 150 celdas: brecha 2 strikes − temprano en 7–9 +0.056 bits
en cerrado y −0.102 ganando 5+ (interacción −0.158); ganando 5+ contra
cerrado +0.381/+0.525/+0.223 según conteo. 78/149 celdas chicas, 1
ausente. Condicional a contacto. Página:
`docs/entropia-entrada-exacta-conteo-marcador.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_exact_count_score_bip.py` →
`docs/data/mlb_pitch_entropy_inning_exact_count_score.json`. Datos: Statcast BIP-only.

### 356. Entropía por longitud mínima de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: mínimo <6 = 5.106 bits, [6,9) 5.197,
[9,15) 5.309 y ≥15 5.525; rampa de +0.419 bits. La banda sin pase corto
tiene acierto 61.12% y 52.82% de posesiones de 1 pase. Look-ahead/mecánica
del extremo declarados; periodo 5 excluido. Página:
`docs/entropia-minima-longitud-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_length_min.py` →
`docs/data/wc2022_pass_entropy_possession_length_min.json`.

### 357. Huella entrada propia × superficie × altura propia (tenis ATP 2016–2026) · En curso · push en cola
26,675 partidos (corte 25 may 2026). Q en dura −2.16 pp de hold si mide
<186 cm y −4.14 si mide 191+; WC en dura −2.87/−2.67. Con entrada directa
en dura: hold −5.93 y resto +1.39 midiendo <186 contra 191+. 13/36 celdas
chicas. Página: `docs/huella-entrada-superficie-altura-propia.html`.
Código: `tennis/src/atp_style_fingerprint_own_entry_surface_own_height.py` →
`docs/data/atp_style_own_entry_surface_own_height.json`.

### 358. Caída internacional (proxy) × temperatura × origen (NFL 2021–2025) · En curso · push en cola
197 despejes intl, 24 partidos: 112 sin temperatura registrada (14 partidos,
56.9%), templado 50–69 °F 78 (9) −1.66 yd contra Home misma banda, fresco
33–49 °F 7 (1 partido) −3.76 declarado sin titularizar; frío ≤32 y calor
70+ °F ausentes. Sin hang time. Página:
`docs/caida-internacional-temperatura-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_temp_origin.py` →
`docs/data/nfl_punt_landing_international_temp_origin.json`. Datos: nflverse CC-BY.

### 359. Entropía entrada exacta × bases × conteo, BIP (MLB 2026) · En curso · push en cola
123,869 BIP, 90 celdas: brecha RISP − vacías en conteo de bateador +0.588
bits en 1–3 y +0.572 en 7–9; con 2 strikes +0.008 en 7–9 (interacción
−0.095). 34/90 celdas chicas, 0 ausentes. Condicional a contacto. Página:
`docs/entropia-entrada-exacta-bases-conteo.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_exact_base_count_bip.py` →
`docs/data/mlb_pitch_entropy_inning_exact_base_count.json`. Datos: Statcast BIP-only.

### 360. Entropía por IQR de longitud de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: IQR <4 = 5.004 bits, [4,9) 5.054,
[9,14) 5.209 y ≥14 5.453; rampa de +0.449 bits. El acierto pica en
[9,14) con 85.87% y cae a 77.95% en ≥14; sin posesiones de 1 pase
(IQR=0) la banda baja marca 4.728. Look-ahead/mecánica declarados;
periodo 5 excluido. Página: `docs/entropia-iqr-longitud-posesion.html`.
Código: `football/src/wc2022_pass_entropy_possession_length_iqr.py` →
`docs/data/wc2022_pass_entropy_possession_length_iqr.json`.

### 361. Huella entrada propia × superficie × edad propia (tenis ATP 2016–2026) · En curso · push en cola
27,036 partidos (corte 25 may 2026). WC en dura −5.10 pp de hold si
tiene <25 y −1.28 con 25–29; Q en dura −4.18 con 30+. Con entrada
directa en dura: 81.19% joven contra 80.68% con 30+. 12/36 celdas
chicas. Página: `docs/huella-entrada-superficie-edad-propia.html`.
Código: `tennis/src/atp_style_fingerprint_own_entry_surface_own_age.py` →
`docs/data/atp_style_own_entry_surface_own_age.json`.

### 362. Caída internacional (proxy) × designado × clima-texto × origen (NFL 2021–2025) · En curso · push en cola
Pivote: internacional × ventana de inicio ya era la 318. 197 despejes
intl, 24 partidos: en lluvia visitante designado −5.63 yd (16, 3
partidos) contra local designado −0.36 (15, 3), DiD −5.27 declarado
sin titularizar; en seco −3.53 (81) contra −2.01 (73), DiD −1.52.
Nieve/niebla/amenaza ausentes. Sin hang time. Página:
`docs/caida-internacional-designado-clima-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_designated_weather_origin.py` →
`docs/data/nfl_punt_landing_international_designated_weather_origin.json`.
Datos: nflverse CC-BY.

### 363. Entropía entrada exacta × outs × mitad, BIP (MLB 2026) · En curso · push en cola
Pivote: entrada exacta × outs × marcador ya era la 343. 123,869 BIP,
60 celdas: brecha baja − alta en la 9ª −0.145/−0.207/−0.173 bits por
outs y en la 8ª +0.187/+0.116/+0.171; selección de la baja de la 9ª
declarada. 6/60 celdas chicas, 0 ausentes. Condicional a contacto.
Página: `docs/entropia-entrada-exacta-outs-mitad.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_exact_outs_half_bip.py` →
`docs/data/mlb_pitch_entropy_inning_exact_outs_half.json`. Datos:
Statcast BIP-only.

### 364. Entropía por rango de longitud de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: rango <10 = 4.891 bits, [10,25) 5.007,
[25,40) 5.193 y ≥40 5.379; rampa de +0.488 bits. El acierto y el tiro
pican en [25,40) con 85.17% y 13.48%; sin posesiones de 1 pase
(rango=0) la banda baja marca 4.516. Distinto del IQR central (360).
Look-ahead/mecánica declarados; periodo 5 excluido. Página:
`docs/entropia-rango-longitud-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_length_range.py` →
`docs/data/wc2022_pass_entropy_possession_length_range.json`.

### 365. Huella entrada propia × nivel × superficie (tenis ATP 2016–2026) · En curso · push en cola
Pivote: entrada × superficie × edad rival ya era la 349. 25,462 partidos
en G/M/A (corte 25 may 2026): Q en dura −4.63 pp de hold en Grand Slam
contra −3.20 en ATP 250/500; WC en dura −4.14 en A contra −2.52 en
Masters. 11/32 celdas chicas, 4 ausentes (M hierba). Página:
`docs/huella-entrada-nivel-superficie.html`. Código:
`tennis/src/atp_style_fingerprint_own_entry_level_surface.py` →
`docs/data/atp_style_own_entry_level_surface.json`.

### 366. Caída internacional (proxy) × designado × viento × origen (NFL 2021–2025) · En curso · push en cola
197 despejes intl, 24 partidos: sin viento registrado (112/197)
visitante designado −4.97 yd (56, 14 partidos) contra local −1.24
(56, 14), DiD −3.73; con 5–9 mph DiD +1.84 y con 10–14 +5.29
(3 partidos por lado, declarado). Viento 15+ ausente. Sin hang time.
Página: `docs/caida-internacional-designado-viento-origen.html`.
Código: `nfl/src/nfl_punt_landing_international_designated_wind_origin.py`
→ `docs/data/nfl_punt_landing_international_designated_wind_origin.json`.
Datos: nflverse CC-BY.

### 367. Entropía entrada exacta × bases × mitad, BIP (MLB 2026) · En curso · push en cola
123,869 BIP, 60 celdas: RISP − vacías en 1–3 +0.165 bits en la alta y
+0.135 en la baja, interacción por mitad casi nula; baja − alta en la
9ª −0.177/−0.158/−0.162 por bases y en la 8ª +0.150/+0.144/+0.162;
selección de la baja de la 9ª declarada. 4/60 celdas chicas, 0
ausentes. Condicional a contacto. Página:
`docs/entropia-entrada-exacta-bases-mitad.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_exact_base_half_bip.py` →
`docs/data/mlb_pitch_entropy_inning_exact_base_half.json`. Datos:
Statcast BIP-only.

### 368. Entropía por desviación estándar de longitud de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: DE <5 = 4.924 bits, [5,9) 5.020,
[9,13) 5.224 y ≥13 5.468; rampa de +0.544 bits. El acierto pica en
[5,9) con 87.58% y el tiro en [9,13) con 15.00%; sin posesiones de
1 pase (DE=0) la banda baja marca 4.652. Raíz de la varianza de 340
(mismo orden, cortes en unidades del pase). Look-ahead/mecánica
declarados; periodo 5 excluido. Página:
`docs/entropia-desviacion-longitud-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_length_std.py` →
`docs/data/wc2022_pass_entropy_possession_length_std.json`.

### 369. Huella entrada propia × nivel × mano propia (tenis ATP 2016–2026) · En curso · push en cola
25,462 partidos en G/M/A (corte 25 may 2026): Q diestro −5.24 pp de
hold en Grand Slam contra Q zurdo −2.26 (n=129, celda chica);
interacción zurdo menos diestro del Q +2.98/+1.98/+1.31 en G/M/A.
WC diestro plano: −3.63/−3.66/−3.64. 8/24 celdas chicas, 0 ausentes.
Página: `docs/huella-entrada-nivel-mano-propia.html`. Código:
`tennis/src/atp_style_fingerprint_own_entry_level_own_hand.py` →
`docs/data/atp_style_own_entry_level_own_hand.json`.

### 370. Caída internacional (proxy) × designado × temperatura × origen (NFL 2021–2025) · En curso · push en cola
197 despejes intl, 24 partidos: en templado 50–69 °F visitante
designado −1.07 yd (41, 9 partidos) contra local −2.31 (37, 9),
DiD +1.24; sin temperatura registrada (112/197) visitante −4.97
contra local −1.24, DiD −3.73. Fresco 7 despejes/1 partido
declarado; frío y calor ausentes. Sin hang time. Página:
`docs/caida-internacional-designado-temperatura-origen.html`.
Código: `nfl/src/nfl_punt_landing_international_designated_temp_origin.py`
→ `docs/data/nfl_punt_landing_international_designated_temp_origin.json`.
Datos: nflverse CC-BY.

### 371. Entropía entrada exacta × conteo × mitad, BIP (MLB 2026) · En curso · push en cola
123,869 BIP, 60 celdas: 2 strikes − temprano en 1–3 +0.123 bits en
la alta y +0.126 en la baja, interacción por mitad casi nula; baja −
alta en la 9ª −0.610 en bateador, −0.191 temprano y −0.100 con
2 strikes, y en la 8ª +0.262/+0.193/+0.084; selección de la baja de
la 9ª declarada. 24/60 celdas chicas, 0 ausentes. Condicional a
contacto. Página: `docs/entropia-entrada-exacta-conteo-mitad.html`.
Código: `mlb/src/mlb_pitch_entropy_inning_exact_count_half_bip.py` →
`docs/data/mlb_pitch_entropy_inning_exact_count_half.json`. Datos:
Statcast BIP-only.

### 372. Entropía por coeficiente de variación de longitud de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: CV <0.4 = 5.196 bits, [0.4,0.7) 5.252,
[0.7,1.0) 5.261 y ≥1.0 cae a 4.938 (102 posesiones); el acierto pica en
[0.4,0.7) con 84.31%. La DE de 368 subía sin parar; al dividir por la
media, la rampa se voltea arriba. Look-ahead/mecánica declarados;
periodo 5 excluido. Página: `docs/futbol/entropia-cv-longitud-posesion.html`.
Código: `football/src/wc2022_pass_entropy_possession_length_cv.py` →
`docs/data/wc2022_pass_entropy_possession_length_cv.json`.

### 373. Huella entrada propia × nivel × mano rival (tenis ATP 2016–2026) · En curso · push en cola
25,462 partidos en G/M/A (corte 25 may 2026): WC en ATP 250/500 −5.37 pp
de hold contra rival zurdo y −3.51 contra diestro, interacción −1.86;
Q en Grand Slam −5.86 contra zurdo (n=119, celda chica) y −4.67 contra
diestro. 8/24 celdas chicas, 0 ausentes. Página:
`docs/tenis/huella-entrada-nivel-mano-rival.html`. Código:
`tennis/src/atp_style_fingerprint_own_entry_level_opponent_hand.py` →
`docs/data/atp_style_own_entry_level_opponent_hand.json`.

### 374. Caída internacional (proxy) × designado × superficie × origen (NFL 2021–2025) · En curso · push en cola
197 despejes intl, 24 partidos: en grass local designado +0.31 yd
contra Home (50, 13 partidos) y visitante −3.34 (60, 13), DiD −3.65;
sin dato de superficie (87/197) local −4.92 y visitante −6.80.
Artificial internacional ausente para ambos designados. Sin hang time.
Página: `docs/nfl/caida-internacional-designado-superficie-origen.html`.
Código: `nfl/src/nfl_punt_landing_international_designated_surface_origin.py`
→ `docs/data/nfl_punt_landing_international_designated_surface_origin.json`.
Datos: nflverse CC-BY.

### 375. Entropía entrada exacta × marcador × mitad, BIP (MLB 2026) · En curso · push en cola
123,869 BIP, 100 celdas: ganando por 5+ menos cerrado en 7–9 +0.307
bits en la alta y +0.390 en la baja; baja de la 8ª +0.481 y alta de la
9ª +0.419; ganando en la baja de la 9ª es celda ausente por
construcción. 23/92 celdas chicas, 8 ausentes. Condicional a contacto.
Página: `docs/mlb/entropia-entrada-exacta-marcador-mitad.html`.
Código: `mlb/src/mlb_pitch_entropy_inning_exact_score_half_bip.py` →
`docs/data/mlb_pitch_entropy_inning_exact_score_half.json`. Datos:
Statcast BIP-only.

### 376. Entropía por asimetría de longitud de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: asimetría negativa 5.171 bits y
acierto 79.10%; [0,0.5) 5.276 con mecánica de 1–2 pases; [0.5,1.0)
5.252; ≥1.0 5.242 con acierto 85.67% y tiro 13.13%. El mapa casi no
se mueve (+0.071); el acierto sí. Look-ahead/mecánica declarados;
periodo 5 excluido. Página:
`docs/futbol/entropia-asimetria-longitud-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_length_skew.py` →
`docs/data/wc2022_pass_entropy_possession_length_skew.json`.

### 377. Huella entrada propia × nivel × edad rival (tenis ATP 2016–2026) · En curso · push en cola
25,462 partidos en G/M/A (corte 25 may 2026): Q en Grand Slam −6.50 pp
de hold contra rival 30+ (n=232) y −3.36 contra <25 (n=288),
interacción −3.14; WC en G −5.34 contra 30+ con celda chica; en ATP
250/500 la brecha casi no se mueve con la edad. 11/36 celdas chicas,
0 ausentes. Página: `docs/tenis/huella-entrada-nivel-edad-rival.html`.
Código: `tennis/src/atp_style_fingerprint_own_entry_level_opponent_age.py`
→ `docs/data/atp_style_own_entry_level_opponent_age.json`.

### 378. Caída internacional (proxy) × designado × techo × origen (NFL 2021–2025) · En curso · push en cola
197 despejes intl, 24 partidos: outdoors (185) local designado
−2.54 yd contra Home (91, 22 partidos) y visitante −4.23 (94, 22),
DiD −1.69; closed 7 y dome 5 en un partido cada uno, open ausente.
Sin hang time. Página:
`docs/nfl/caida-internacional-designado-techo-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_designated_roof_origin.py`
→ `docs/data/nfl_punt_landing_international_designated_roof_origin.json`.
Datos: nflverse CC-BY.

### 379. Entropía entrada exacta × marcador × platoon, BIP (MLB 2026) · En curso · push en cola
123,869 BIP, 100 celdas: ganando por 5+ menos cerrado en 7–9 +0.401
bits del mismo lado y +0.318 del lado contrario; contrario menos
mismo en cerrado 7–9 +0.102 y en ganando 5+ +0.019. Entrada ×
marcador × conteo ya existía (355): pivote a platoon declarado.
28/100 celdas chicas, 0 ausentes. Condicional a contacto. Página:
`docs/mlb/entropia-entrada-exacta-marcador-platoon.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_exact_score_platoon_bip.py` →
`docs/data/mlb_pitch_entropy_inning_exact_score_platoon.json`. Datos:
Statcast BIP-only.

### 380. Entropía por curtosis de longitud de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: curtosis <−1 5.256 bits y acierto
76.23%; [−1,0) 5.222; [0,1) 5.289 con mecánica de 1 pase (62.84%);
≥1 5.206 con acierto 87.79%, tiro 14.19% y 16.06 pases por posesión.
Look-ahead/mecánica declarados; periodo 5 excluido. Página:
`docs/futbol/entropia-curtosis-longitud-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_length_kurtosis.py` →
`docs/data/wc2022_pass_entropy_possession_length_kurtosis.json`.

### 381. Huella entrada propia × nivel × altura rival (tenis ATP 2016–2026) · En curso · push en cola
25,462 partidos en G/M/A (corte 25 may 2026): Q en Grand Slam −5.30 pp
de hold contra rival <186 cm (n=405) y −4.13 contra 191+ (n=300),
interacción +1.17; la brecha se achica contra rivales altos en los
tres niveles y las tres entradas. 13/36 celdas chicas, 0 ausentes.
Página: `docs/tenis/huella-entrada-nivel-altura-rival.html`. Código:
`tennis/src/atp_style_fingerprint_own_entry_level_opponent_height.py`
→ `docs/data/atp_style_own_entry_level_opponent_height.json`.

### 382. Caída internacional (proxy) × designado × descanso × origen (NFL 2021–2025) · En curso · push en cola
188 despejes intl con anterior, 22 partidos: descanso normal (180)
local designado −1.53 yd contra Home (86, 21 partidos) y visitante
−4.11 (94, 21), DiD −2.58; descanso largo 8 en un partido, corto y
bye+ ausentes. El clima por designado ya existía (362–378): pivote a
descanso declarado. Sin hang time. Página:
`docs/nfl/caida-internacional-designado-descanso-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_designated_rest_origin.py` →
`docs/data/nfl_punt_landing_international_designated_rest_origin.json`.
Datos: nflverse CC-BY.

### 383. Entropía entrada exacta × bases × platoon, BIP (MLB 2026) · En curso · push en cola
123,869 BIP, 60 celdas: contrario menos mismo en 7–9 +0.080 bits con
bases vacías, +0.113 con solo 1ª y +0.120 con RISP; RISP menos vacías
7–9 +0.053 mismo lado y +0.093 contrario. 4/60 celdas chicas,
0 ausentes. Condicional a contacto. Página:
`docs/mlb/entropia-entrada-exacta-bases-platoon.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_exact_base_platoon_bip.py` →
`docs/data/mlb_pitch_entropy_inning_exact_base_platoon.json`. Datos:
Statcast BIP-only.

### 384. Entropía por varianza de duración de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: varianza de intervalos entre pases
<1 s² 5.238 bits y acierto 72.72% (mecánica de 1-2 pases); [1,4)
5.213 y 86.04%; [4,9) 5.266 con tiro 19.39%; ≥9 5.364 con acierto
76.43%. La longitud ya existía (340-380) y 252 la duración total:
pivote a varianza de duración. Look-ahead declarado; periodo 5
excluido. Página: `docs/futbol/entropia-varianza-duracion-posesion.html`.
Código: `football/src/wc2022_pass_entropy_possession_duration_variance.py`
→ `docs/data/wc2022_pass_entropy_possession_duration_variance.json`.

### 385. Huella entrada propia × nivel × edad propia (tenis ATP 2016–2026) · En curso · push en cola
25,462 partidos en G/M/A (corte 25 may 2026): WC en ATP 250/500
−6.04 pp de hold con <25 años (n=1,040) y −2.62 con 30+ (n=516),
interacción +3.42; Q en Grand Slam −5.44 y −6.03 (30+ celda chica).
12/36 celdas chicas, 0 ausentes. Página:
`docs/tenis/huella-entrada-nivel-edad-propia.html`. Código:
`tennis/src/atp_style_fingerprint_own_entry_level_own_age.py`
→ `docs/data/atp_style_own_entry_level_own_age.json`.

### 386. Caída internacional (proxy) × designado × fase de semana × origen (NFL 2021–2025) · En curso · push en cola
197 despejes intl, 24 partidos: fase temprana (110) local designado
−2.65 yd contra Home y visitante −2.70, DiD −0.05; fase media (87)
local −0.64 y visitante −4.91, DiD −4.27; fase tardía ausente.
Sin hang time. Página:
`docs/nfl/caida-internacional-designado-fase-semana-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_designated_week_phase_origin.py` →
`docs/data/nfl_punt_landing_international_designated_week_phase_origin.json`.
Datos: nflverse CC-BY.

### 387. Entropía entrada exacta × conteo × platoon, BIP (MLB 2026) · En curso · push en cola
123,869 BIP, 60 celdas: contrario menos mismo en 7–9 +0.186 bits en
conteo temprano, +0.086 bateador y +0.020 con 2 strikes; 2 strikes
menos temprano 7–9 +0.115 mismo lado y −0.051 contrario. 19/60
celdas chicas, 0 ausentes. Condicional a contacto. Página:
`docs/mlb/entropia-entrada-exacta-conteo-platoon.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_exact_count_platoon_bip.py` →
`docs/data/mlb_pitch_entropy_inning_exact_count_platoon.json`. Datos:
Statcast BIP-only.

### 388. Entropía por intervalo medio de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: intervalo medio ≥4 s marca 5.447
bits, acierto 76.03% y tiro 15.43% (1,607 posesiones); [3,4) marca
5.275 bits y 85.48%; <2 s es mecánica (1,725 posesiones de un pase
valen 0) y sin ellas marca 4.657 bits. Distinto de 384 (varianza de
intervalos) y 252 (duración total). Periodo 5 excluido. Página:
`docs/futbol/entropia-intervalo-medio-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_interval_mean.py`
→ `docs/data/wc2022_pass_entropy_possession_interval_mean.json`.

### 389. Huella entrada propia × nivel × altura propia (tenis ATP 2016–2026) · En curso · push en cola
25,462 partidos G/M/A, 36 celdas: Q en Masters 1000 −0.81 pp de
hold contra directa con <186 cm (n=719) y −3.56 con 191+ (n=337),
interacción −2.75; Q en Grand Slam −3.70 y −5.13; WC en ATP 250/500
plano (−3.18 y −3.67). 14/36 celdas chicas, 0 ausentes. Corte
2026-05-25. Página:
`docs/tenis/huella-entrada-nivel-altura-propia.html`. Código:
`tennis/src/atp_style_fingerprint_own_entry_level_own_height.py`
→ `docs/data/atp_style_own_entry_level_own_height.json`.

### 390. Caída internacional (proxy) × designado × pool de estadio × origen (NFL 2021–2025) · En curso · push en cola
197 despejes intl, 24 partidos: Frankfurt local designado +10.82 yd
contra Home (10 despejes, 2 partidos) y visitante −10.44 (12, 2),
DiD −21.26; Tottenham DiD +1.27, Wembley +1.60, resto −0.39.
22/24 celdas chicas, 2 ausentes. Sin hang time. Página:
`docs/nfl/caida-internacional-designado-estadio-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_designated_stadium_pool_origin.py` → `docs/data/nfl_punt_landing_international_designated_stadium_pool_origin.json`.
Datos: nflverse CC-BY.

### 391. Entropía entrada exacta × outs × platoon, BIP (MLB 2026) · En curso · push en cola
123,869 BIP, 60 celdas: contrario menos mismo en 7–9 +0.096 bits
con 0 outs, +0.127 con 1 out y +0.062 con 2 outs; 2 outs menos 0
en 7–9 +0.041 mismo lado y +0.007 contrario. 6/60 celdas chicas,
0 ausentes. Condicional a contacto. Página:
`docs/mlb/entropia-entrada-exacta-outs-platoon.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_exact_outs_platoon_bip.py` → `docs/data/mlb_pitch_entropy_inning_exact_outs_platoon.json`. Datos:
Statcast BIP-only.

### 392. Entropía por intervalo mediano de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: intervalo mediano ≥4 s marca 5.436
bits, acierto 73.39% y tiro 14.82% (1,208 posesiones); [3,4) marca
5.357 bits y 83.00%; <2 s es mecánica (1,725 posesiones de un pase
valen 0) y sin ellas marca 4.852 bits. Distinto de 388 (media de
intervalos) y 384 (varianza). Periodo 5 excluido. Página:
`docs/futbol/entropia-intervalo-mediano-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_interval_median.py`
→ `docs/data/wc2022_pass_entropy_possession_interval_median.json`.

### 393. Huella entrada propia × cuadro × superficie (tenis ATP 2016–2026) · En curso · push en cola
Pivote verificado: entrada × nivel × mano propia ya era la 369.
25,462 partidos G/M/A, 36 celdas: Q en dura −3.25 pp de hold contra
directa en cuadro chico ≤32 (n=1,685) y −4.22 en grande 96–128
(n=954), interacción −0.97; Q en arcilla −2.96 y −4.11; WC en dura
al revés (−4.73 a −2.35). 13/36 celdas chicas, 1 ausente. Corte
2026-05-25. Página:
`docs/tenis/huella-entrada-cuadro-superficie.html`. Código:
`tennis/src/atp_style_fingerprint_own_entry_draw_surface.py`
→ `docs/data/atp_style_own_entry_draw_surface.json`.

### 394. Caída internacional (proxy) × designado × ventana de inicio × origen (NFL 2021–2025) · En curso · push en cola
197 despejes intl, 24 partidos: de mañana (<13 ET, 180 despejes,
21 partidos) visitante designado −3.93 yd contra Home (94) y local
−1.55 (86), DiD −2.38; resto ≥13 ET suma 17 despejes en 3 partidos
y voltea el signo (DiD +5.26), sin titular de horario. 12/12 celdas
chicas, 0 ausentes. Sin hang time. Página:
`docs/nfl/caida-internacional-designado-ventana-inicio-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_designated_start_window_origin.py` → `docs/data/nfl_punt_landing_international_designated_start_window_origin.json`.
Datos: nflverse CC-BY.

### 395. Entropía entrada exacta × mitad × platoon, BIP (MLB 2026) · En curso · push en cola
Pivote verificado: entrada exacta × marcador × platoon ya era la 379.
123,869 BIP, 40 celdas: contrario menos mismo en 7–9 +0.099 bits
en la alta y +0.090 en la baja; baja menos alta en 7–9 +0.036
mismo lado y +0.027 contrario. 4/40 celdas chicas, 0 ausentes.
Condicional a contacto; baja de la 9ª seleccionada. Página:
`docs/mlb/entropia-entrada-exacta-mitad-platoon.html`. Código:
`mlb/src/mlb_pitch_entropy_inning_exact_half_platoon_bip.py` → `docs/data/mlb_pitch_entropy_inning_exact_half_platoon.json`. Datos:
Statcast BIP-only.

### 396. Entropía por intervalo máximo de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: intervalo máximo ≥8 s marca 5.260
bits, acierto 85.46% y tiro 20.00% (1,315 posesiones); [5,8) marca
5.251 bits y tiro 13.19%; la entropía se aplana desde [3,5) (5.257)
y el tiro sube con la longitud de la posesión (mecánica declarada:
el máximo crece con el número de pases; <3 s carga las 1,725
posesiones de un pase que valen 0, sin ellas 4.802 bits). Distinto
de 388 (media), 392 (mediana) y 384 (varianza) de intervalos.
Periodo 5 excluido. Página:
`docs/futbol/entropia-intervalo-maximo-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_interval_max.py`
→ `docs/data/wc2022_pass_entropy_possession_interval_max.json`.

### 397. Huella entrada propia × cuadro × mano propia (tenis ATP 2016–2026) · En curso · push en cola
Pivote verificado: entrada × cuadro × superficie ya era la 393 y
entrada × nivel × mano propia la 369. 25,392 partidos G/M/A, 24
celdas: Q diestro −3.46 pp de hold contra directa en cuadro chico
≤32 (n=2,659) y −4.56 en grande 96–128 (n=1,318), interacción
−1.10; Q zurdo −2.16 (n=524) y −1.32 (n=222), interacción +0.84.
7/24 celdas chicas, 0 ausentes. Corte 2026-05-25. Página:
`docs/tenis/huella-entrada-cuadro-mano-propia.html`. Código:
`tennis/src/atp_style_fingerprint_own_entry_draw_own_hand.py`
→ `docs/data/atp_style_own_entry_draw_own_hand.json`.

### 398. Caída internacional (proxy) × designado × año × origen (NFL 2021–2025) · En curso · push en cola
197 despejes intl, 24 partidos: DiD visitante menos local designado
−9.61 yd en 2023 (24/25 despejes, 5 partidos por lado), +5.70 en
2024 y −1.45 en 2025 (28/29, 7 por lado); 2021 suma 14 despejes en
2 partidos. 30/30 celdas designado × año × origen chicas, 0
ausentes; composición por sede/equipos, sin titular de año. Sin
hang time. Página:
`docs/nfl/caida-internacional-designado-ano-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_designated_year_origin.py` → `docs/data/nfl_punt_landing_international_designated_year_origin.json`.
Datos: nflverse CC-BY.

### 399. Entropía día de semana × platoon, BIP (MLB 2026) · En curso · push en cola
Pivote verificado: entrada exacta × bases × mitad y entrada exacta
× conteo × mitad ya existían. 123,869 BIP, 14 celdas: contrario
menos mismo +0.090 bits entre semana y +0.068 en fin de semana;
fin menos entre +0.014 mismo lado y −0.008 contrario, interacción
−0.022. Por día, contrario menos mismo de +0.058 (domingo) a
+0.110 (miércoles). 0/14 celdas chicas, 0 ausentes. Condicional a
contacto. Página: `docs/mlb/entropia-dia-platoon.html`. Código:
`mlb/src/mlb_pitch_entropy_weekday_platoon_bip.py` → `docs/data/mlb_pitch_entropy_weekday_platoon.json`. Datos:
Statcast BIP-only.

### 400. Entropía por intervalo mínimo de la posesión (fútbol, Mundial 2022) · En curso · push en cola
68,515 pases, 10,457 posesiones: intervalo mínimo ≥3 s marca 5.418
bits y acierto 65.93% (1,037 posesiones); [2,3) marca 5.424 bits y
acierto 77.85%; el tiro casi no se mueve (12.00% en <1 s, 11.86% en
≥3 s). Mecánica declarada: el mínimo baja con el número de pases y
<1 s carga las 1,725 posesiones de un pase que valen 0 (sin ellas
5.123 bits, acierto 86.89%). Distinto de 396 (máximo), 392
(mediana), 388 (media) y 384 (varianza). Periodo 5 excluido. Página:
`docs/futbol/entropia-intervalo-minimo-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_interval_min.py`
→ `docs/data/wc2022_pass_entropy_possession_interval_min.json`.

### 401. Huella entrada propia × cuadro × mano del rival (tenis ATP 2016–2026) · En curso · push en cola
Pivote verificado: entrada × cuadro × superficie ya era la 393 y
entrada × cuadro × mano propia la 397. 25,392 partidos G/M/A, 24
celdas: en entrada directa, rival zurdo menos diestro marca −0.11 pp
de hold en cuadro chico ≤32 (n=2,929 contra 17,192), −0.66 en
mediano y +0.45 en grande 96–128; Q en grande −4.80 pp contra
directa con rival zurdo (n=200) y −4.00 con rival diestro (n=1,340).
7/24 celdas chicas, 0 ausentes. Corte 2026-05-25. Página:
`docs/tenis/huella-entrada-cuadro-mano-rival.html`. Código:
`tennis/src/atp_style_fingerprint_own_entry_draw_opp_hand.py`
→ `docs/data/atp_style_own_entry_draw_opp_hand.json`.

### 402. Caída internacional (proxy) × designado × línea total × origen (NFL 2021–2025) · En curso · push en cola
Pivote verificado: designado × estadio (390), × superficie (374) y
× descanso (382) ya existían, igual que origen × designado en la
muestra total (306). 197 despejes intl, 24 partidos: DiD visitante
menos local designado −4.66 yd con total ≤42 (39/41 despejes, 9
partidos por lado), −0.01 en (42,46] y +1.30 con total >46 (28/23,
7 por lado). 18/18 celdas designado × total × origen chicas, 0
ausentes; composición por equipos/clima esperado/sede/mercado, no
consejo de apuestas. Sin hang time. Página:
`docs/nfl/caida-internacional-designado-total-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_designated_total_origin.py` → `docs/data/nfl_punt_landing_international_designated_total_origin.json`.
Datos: nflverse CC-BY.

### 403. Entropía mes × platoon, BIP (MLB 2026) · En curso · push en cola
Pivote verificado: día × platoon ya era la 399 y mes × entrada/
conteo/outs/bases/marcador ya existían. 123,869 BIP, 14 celdas:
contrario menos mismo +0.087 bits en primera mitad (mar–jun) y
+0.078 en segunda (jul–sep); segunda menos primera +0.003 mismo
lado y −0.006 contrario, interacción −0.009. Por mes, contrario
menos mismo de +0.022 (marzo, parcial) a +0.112 (septiembre),
positivo los 7 meses. 0/14 celdas chicas, 0 ausentes. Condicional a
contacto. Página: `docs/mlb/entropia-mes-platoon.html`. Código:
`mlb/src/mlb_pitch_entropy_month_platoon_bip.py` → `docs/data/mlb_pitch_entropy_month_platoon.json`. Datos:
Statcast BIP-only.

### 404. Entropía por rango del intervalo de la posesión (fútbol, Mundial 2022) · En curso · push en cola
Pivote verificado: 388 cubrió la media del intervalo entre pases,
392 su mediana, 384 su varianza, 396 su máximo y 400 su mínimo; el
rango (máximo menos mínimo) no existía. 68,515 pases, 10,457
posesiones: rango ≥6 s marca 5.240 bits, acierto 86.49% y tiro
18.93% (1,717 posesiones); &lt;1 s marca 5.163 bits y acierto
62.53% con la mecánica de las 3,060 posesiones de 1 o 2 pases
(rango 0). Sin las de 1 pase, &lt;1 s baja a 5.117 bits. Periodo 5
excluido. Página: `docs/futbol/entropia-intervalo-rango-posesion.html`.
Código: `football/src/wc2022_pass_entropy_possession_interval_range.py`
→ `docs/data/wc2022_pass_entropy_possession_interval_range.json`.

### 405. Huella entrada propia × cuadro × altura propia (tenis ATP 2016–2026) · En curso · push en cola
Pivote verificado: entrada × cuadro × superficie ya era la 393,
× mano propia la 397 y × mano del rival la 401; entrada × altura
propia sin cuadro era la 261. 25,359 partidos G/M/A, 36 celdas: en
entrada directa, propia 191+ menos propia &lt;186 marca +6.08 pp de
hold en cuadro chico ≤32 (n=6,289 contra 9,915), +5.63 en mediano
y +6.22 en grande 96–128; Q 191+ en grande −4.65 pp contra directa
(n=416). 14/36 celdas chicas, 0 ausentes. Espejo archival Sackmann
CC BY-NC-SA, corte 2026-05-25; tourney_date es el inicio del
torneo. Página: `docs/tenis/huella-entrada-cuadro-altura-propia.html`.
Código: `tennis/src/atp_style_fingerprint_own_entry_draw_own_height.py`
→ `docs/data/atp_style_own_entry_draw_own_height.json`.

### 406. Caída internacional (proxy) × designado × spread × origen (NFL 2021–2025) · En curso · push en cola
Pivote verificado: internacional × designado × línea total ya era
la 402 y designado × estadio la 390. 197 despejes intl, 24
partidos: DiD visitante menos local designado en posición final
−0.18 yd siendo no favorito ≤−3 (26/42 despejes), −6.33 en parejo
(−3,3) (43/35) y +4.61 siendo favorito ≥3 (34/17); spread propio
con signo según designado. 18/18 celdas designado × spread × origen
chicas, 0 ausentes; composición por fuerza de equipos/sede/mercado,
no consejo de apuestas. Sin hang time. Página:
`docs/nfl/caida-internacional-designado-spread-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_designated_spread_origin.py`
→ `docs/data/nfl_punt_landing_international_designated_spread_origin.json`.
Datos: nflverse CC-BY.

### 407. Entropía mes × mitad de entrada, BIP (MLB 2026) · En curso · push en cola
Pivote verificado: mes × fase de entrada ya era la 279 y mes ×
platoon la 403; se cruza mes con mitad de entrada (alta/baja).
123,869 BIP, 14 celdas: mitad baja menos alta −0.009 bits en
primera mitad de temporada (mar–jun) y +0.024 en segunda (jul–sep);
segunda menos primera −0.026 en mitad alta y +0.007 en baja,
interacción +0.033. Por mes, baja menos alta de −0.021 (junio) a
+0.064 (julio). 0/14 celdas chicas, 0 ausentes. Condicional a
contacto; la caché trae plate_x/plate_z y no trae día/noche.
Página: `docs/mlb/entropia-mes-mitad.html`. Código:
`mlb/src/mlb_pitch_entropy_month_half_bip.py`
→ `docs/data/mlb_pitch_entropy_month_half.json`. Datos:
Statcast BIP-only.

### 408. Entropía por IQR del intervalo de la posesión (fútbol, Mundial 2022) · En curso · push en cola
Pivote verificado: 388 cubrió la media del intervalo entre pases,
392 su mediana, 384 su varianza, 396 su máximo, 400 su mínimo y 404
su rango; el IQR (Q3 menos Q1) no existía. 68,515 pases, 10,457
posesiones: IQR ≥3 s marca 5.312 bits, acierto 81.16% y tiro
18.46% (623 posesiones); &lt;0.5 s marca 5.179 bits y acierto
64.79% con la mecánica de las 3,060 posesiones de 1 o 2 pases
(IQR 0). Sin las de 1 pase, &lt;0.5 s baja a 5.132 bits. Periodo 5
excluido. Página: `docs/futbol/entropia-intervalo-iqr-posesion.html`.
Código: `football/src/wc2022_pass_entropy_possession_interval_iqr.py`
→ `docs/data/wc2022_pass_entropy_possession_interval_iqr.json`.

### 409. Huella entrada propia × cuadro × edad propia (tenis ATP 2016–2026) · En curso · push en cola
Pivote verificado: entrada × cuadro × superficie ya era la 393,
× mano propia la 397, × mano del rival la 401 y × altura propia la
405; entrada × edad propia sin cuadro ya existía. 25,462 partidos
G/M/A, 36 celdas: en entrada directa, propia 30+ menos propia
&lt;25 marca −1.38 pp de hold en cuadro chico ≤32 (n=5,710 contra
6,141), −0.19 en mediano y −0.79 en grande 96–128; Q 30+ en grande
−5.85 pp contra directa (n=252). 12/36 celdas chicas, 0 ausentes.
Espejo archival Sackmann CC BY-NC-SA, corte 2026-05-25;
tourney_date es el inicio del torneo. Página:
`docs/tenis/huella-entrada-cuadro-edad-propia.html`. Código:
`tennis/src/atp_style_fingerprint_own_entry_draw_own_age.py`
→ `docs/data/atp_style_own_entry_draw_own_age.json`.

### 410. Caída internacional (proxy) × designado × día × origen (NFL 2021–2025) · En curso · push en cola
Pivote verificado: internacional × designado × ventana de inicio ya
era la 100, × línea total la 402 y × spread propio la 406. 197
despejes intl, 24 partidos: DiD visitante menos local designado en
posición final −2.38 yd en domingo (86/94 despejes) y +5.26 fuera
del domingo viernes/lunes (8/9, 3 partidos); día derivado de
game_date y confundido con ventana/sede. 12/12 celdas designado ×
día × origen chicas, 0 ausentes; composición, no consejo de
apuestas. Sin hang time. Página:
`docs/nfl/caida-internacional-designado-dia-origen.html`. Código:
`nfl/src/nfl_punt_landing_international_designated_weekday_origin.py`
→ `docs/data/nfl_punt_landing_international_designated_weekday_origin.json`.
Datos: nflverse CC-BY.

### 411. Entropía mes × outs × mitad de entrada, BIP (MLB 2026) · En curso · push en cola
Pivote verificado: mes × outs ya existía, mes × mitad era la 407 y
outs × mitad ya existía sin mes. 123,869 BIP, 42 celdas: mitad baja
menos alta en segunda mitad de temporada (jul–sep) +0.035 bits con
0 outs, +0.003 con 1 out y +0.035 con 2 outs; en primera mitad
+0.001, −0.017 y −0.015, interacción +0.034/+0.020/+0.050. Julio
marca +0.076/+0.049/+0.065. 0/42 celdas chicas, 0 ausentes.
Condicional a contacto; la caché trae plate_x/plate_z y no trae
día/noche. Página: `docs/mlb/entropia-mes-outs-mitad.html`. Código:
`mlb/src/mlb_pitch_entropy_month_outs_half_bip.py`
→ `docs/data/mlb_pitch_entropy_month_outs_half.json`. Datos:
Statcast BIP-only.

### 412. Entropía por desviación estándar del intervalo de la posesión (fútbol, Mundial 2022) · En curso · push en cola
Pivote verificado: 384 cubrió la varianza del intervalo entre pases,
408 su IQR, 404 su rango, 388 su media, 392 su mediana, 396 su máximo
y 400 su mínimo; la DE poblacional es monótona con la varianza, así
que los cortes (&lt;0.75 / [0.75,1.5) / [1.5,2.5) / ≥2.5 s) no son los
equivalentes a 384 y la partición difiere. 68,515 pases, 10,457
posesiones: DE ≥2.5 s marca 5.337 bits, acierto 80.35% y tiro
18.71% (727 posesiones); &lt;0.75 s marca 5.189 bits y acierto
68.22% con la mecánica de las 3,060 posesiones de 1 o 2 pases
(DE 0). Sin las de 1 pase, &lt;0.75 s baja a 5.141 bits. Periodo 5
excluido. Página: `docs/futbol/entropia-intervalo-desviacion-posesion.html`.
Código: `football/src/wc2022_pass_entropy_possession_interval_sd.py`
→ `docs/data/wc2022_pass_entropy_possession_interval_sd.json`.

### 413. Huella entrada propia × cuadro × edad del rival (tenis ATP 2016–2026) · En curso · push en cola
Pivote verificado: entrada × cuadro × superficie ya era la 393,
× mano propia la 397, × mano del rival la 401, × altura propia la
405 y × edad propia la 409; entrada × edad del rival sin cuadro ya
existía. 25,462 partidos G/M/A, 36 celdas: en entrada directa,
rival 30+ menos rival &lt;25 marca +0.98 pp de hold en cuadro chico
≤32 (n=5,499 contra 6,561), +0.81 en mediano y +0.74 en grande
96–128; Q contra rival 30+ en grande −5.43 pp contra directa
(n=377), interacción grande menos chico −1.93 pp. 12/36 celdas
chicas, 0 ausentes. Espejo archival Sackmann CC BY-NC-SA, corte
2026-05-25; tourney_date es el inicio del torneo. Página:
`docs/tenis/huella-entrada-cuadro-edad-rival.html`. Código:
`tennis/src/atp_style_fingerprint_own_entry_draw_opp_age.py`
→ `docs/data/atp_style_own_entry_draw_opp_age.json`.

### 414. Caída internacional (proxy) × designado × descanso × total × origen (NFL 2021–2025) · En curso · push en cola
Pivote verificado: internacional × designado × descanso ya era la
382 y × línea total la 402. 188 despejes intl analizados tras
excluir sin partido anterior, 22 partidos: con descanso normal
(180 despejes) el DiD visitante menos local designado en posición
final marca −4.94 yd con total ≤42 (41/39 despejes), −1.21 en
(42,46] y +0.92 con total &gt;46, interacción de total +5.86 yd.
Descanso largo solo trae 8 despejes de 8 días con total (42,46];
corto y bye+ ausentes en internacional. Celdas chicas o ausentes
declaradas; composición, no consejo de apuestas. Sin hang time.
Página: `docs/nfl/caida-internacional-designado-descanso-total-origen.html`.
Código: `nfl/src/nfl_punt_landing_international_designated_rest_total_origin.py`
→ `docs/data/nfl_punt_landing_international_designated_rest_total_origin.json`.
Datos: nflverse CC-BY.

### 415. Entropía mes × bases × mitad de entrada, BIP (MLB 2026) · En curso · push en cola
Pivote verificado: mes × bases ya existía, mes × mitad era la 407,
mes × outs × mitad la 411 y bases × mitad ya existía sin mes.
123,869 BIP, 42 celdas: mitad baja menos alta con RISP marca
−0.033 bits en primera mitad de temporada (mar–jun) y +0.041 en
segunda (jul–sep), interacción +0.074; con bases vacías +0.009 y
+0.024, con solo 1ª −0.023 y +0.002. Julio marca +0.109 con RISP
y +0.066 con bases vacías. 4/42 celdas chicas (marzo parcial),
0 ausentes. Condicional a contacto; la caché trae plate_x/plate_z
y no trae día/noche. Página: `docs/mlb/entropia-mes-bases-mitad.html`.
Código: `mlb/src/mlb_pitch_entropy_month_bases_half_bip.py`
→ `docs/data/mlb_pitch_entropy_month_bases_half.json`. Datos:
Statcast BIP-only.

### 416. Entropía por coeficiente de variación del intervalo de la posesión (fútbol, Mundial 2022) · En curso · push en cola
Pivote verificado: 412 cubrió la DE del intervalo en segundos, 384 su
varianza, 408 su IQR, 404 su rango, 388 su media, 392 su mediana, 396
su máximo y 400 su mínimo; el CV = DE/media es adimensional y no sube
ni baja en línea con la DE ni con la media. 68,515 pases, 10,457
posesiones: CV [0.5,0.75) marca 5.177 bits, acierto 85.67% y tiro
15.27% (2,410 posesiones); ≥0.75 marca 5.256 bits y tiro 16.11%
(416); &lt;0.25 marca 5.280 bits con la mecánica de las 3,060
posesiones de 1 o 2 pases (CV 0). Sin las de 1 pase, &lt;0.25 marca
5.259 bits. Periodo 5 excluido. Página:
`docs/futbol/entropia-intervalo-cv-posesion.html`. Código:
`football/src/wc2022_pass_entropy_possession_interval_cv.py`
→ `docs/data/wc2022_pass_entropy_possession_interval_cv.json`.

### 417. Huella entrada propia × cuadro × altura del rival (tenis ATP 2016–2026) · En curso · push en cola
Pivote verificado: entrada × cuadro × superficie ya era la 393,
× mano propia la 397, × mano del rival la 401, × altura propia la
405, × edad propia la 409 y × edad del rival la 413; entrada × altura
del rival sin cuadro ya existía. 25,359 partidos G/M/A, 36 celdas: en
entrada directa, rival 191+ cm menos rival &lt;186 marca +2.95 pp de
hold en cuadro chico ≤32 (n=6,177 contra 10,146), +2.43 en mediano
y +1.98 en grande 96–128, con el resto en −3.55 pp en chico y
grande; Q contra rival 191+ en grande −4.15 pp contra directa
(n=540), interacción grande menos chico −1.77 pp. 12/36 celdas
chicas, 0 ausentes. Espejo archival Sackmann CC BY-NC-SA, corte
2026-05-25; tourney_date es el inicio del torneo. Página:
`docs/tenis/huella-entrada-cuadro-altura-rival.html`. Código:
`tennis/src/atp_style_fingerprint_own_entry_draw_opp_height.py`
→ `docs/data/atp_style_own_entry_draw_opp_height.json`.

### 418. Caída internacional (proxy) × designado × descanso × spread × origen (NFL 2021–2025) · En curso · push en cola
Pivote verificado: internacional × designado × descanso ya era la
382, × spread propio la 406 y × descanso × total la 414. 188 despejes
intl analizados tras excluir sin partido anterior, 22 partidos: con
descanso normal (180 despejes) el DiD visitante menos local
designado en posición final marca −6.54 yd en spread parejo (−3,3)
(33/41 despejes), −2.12 como no favorito ≤−3 y +4.35 como favorito
≥3, interacción de spread +6.47 yd de favorito menos no favorito.
Descanso largo solo trae 8 despejes de 8 días en dos celdas sueltas;
corto y bye+ ausentes en internacional. Celdas chicas o ausentes
declaradas; composición, no consejo de apuestas. Sin hang time.
Página: `docs/nfl/caida-internacional-designado-descanso-spread-origen.html`.
Código: `nfl/src/nfl_punt_landing_international_designated_rest_spread_origin.py`
→ `docs/data/nfl_punt_landing_international_designated_rest_spread_origin.json`.
Datos: nflverse CC-BY.

### 419. Entropía mes × conteo × mitad de entrada, BIP (MLB 2026) · En curso · push en cola
Pivote verificado: mes × conteo ya existía, mes × mitad era la 407,
mes × outs × mitad la 411 y mes × bases × mitad la 415. 123,869 BIP,
42 celdas: mitad baja menos alta en conteo de bateador (2-0, 3-0,
3-1) marca −0.056 bits en primera mitad de temporada (mar–jun) y
+0.076 en segunda (jul–sep), interacción +0.132; en temprano/neutro
−0.008 y +0.032, con 2 strikes 0.000 y +0.011. Agosto marca +0.140
en conteo de bateador y julio +0.085 en temprano/neutro. 2/42 celdas
chicas (marzo parcial), 0 ausentes. Condicional a contacto; la caché
trae plate_x/plate_z y no trae día/noche. Página:
`docs/mlb/entropia-mes-conteo-mitad.html`. Código:
`mlb/src/mlb_pitch_entropy_month_count_half_bip.py`
→ `docs/data/mlb_pitch_entropy_month_count_half.json`. Datos:
Statcast BIP-only.

### 12. F1: método y simulador ilustrativo (sin datos F1)
Página `docs/f1-ritmo.html`: explica el ritmo corregido y trae un
simulador con entradas del lector, rotulado ilustrativo. Cero números
F1 publicados hasta autenticar el timing oficial (ver abajo).

### F1: ritmo corregido, método listo, falta inyectar credenciales
`f1/src/corrected_pace.py` implementa el ritmo corregido por combustible y
neumático con FastF1. La cuenta F1 gratuita ya existe y está verificada
(contraseña en Secure Vault), pero sin credenciales inyectadas en el
proceso no hay sesión ni números. Paso exacto en `f1/README.md`.

### NBA: bloqueado por red
`stats.nba.com` no responde desde esta red (timeout con nba_api y directo);
sin números inventados. Detalle en `nba/README.md`.

## Datos y licencia
Data: StatsBomb open data, https://github.com/statsbomb/open-data, licencia de **uso no comercial con atribución**. NFL: nflverse/nflfastR
(datos abiertos). MLB: Baseball Savant/Statcast (MLB, con atribución).
FastF1 es no oficial. Tenis: Jeff Sackmann / Tennis Abstract,
CC BY-NC-SA 4.0 (atribución, no comercial, compartir igual). Ningún
dato de pago; todo es abierto o gratuito.

## Cómo reproducir
```bash
python3 football/src/wc2022_final_xg.py       # final xG: JSON + PNG local
python3 football/src/wc2022_tournament_xg.py  # torneo xG: JSON
python3 football/src/wc2022_pass_network.py   # red de pases + progresión
python3 nfl/src/nfl_qb_epa.py                 # NFL EPA (caché en nfl/cache/)
python3 mlb/src/mlb_exit_velocity.py          # MLB Statcast (1ª vez: minutos; caché en mlb/cache/)
python3 tennis/src/atp_elo_serve_return.py    # Elo ATP + saque/resto (caché en tennis/cache/)
python3 football/src/wc2022_xt.py             # xT Mundial 2022 (caché en football/cache/)
python3 nfl/src/nfl_fourth_down.py            # 4º down NFL 2021-2026 (caché en nfl/cache/)
python3 football/src/wc2022_pressing_finishing.py  # PPDA + definición WC2022
python3 tennis/src/atp_age_surface.py         # edad/superficie ATP (caché en tennis/cache/)
python3 nfl/src/nfl_qb_aging.py               # edad del QB 2021-2026 (caché en nfl/cache/)
python3 football/src/wc2022_goalkeepers.py    # porteros PSxG WC2022 (caché en football/cache/)
python3 tennis/src/atp_clutch.py              # clutch ATP (caché en tennis/cache/)
python3 nfl/src/nfl_rb_aging.py               # edad del RB 2021-2026 (caché en nfl/cache/)
python3 mlb/src/mlb_pitch_arsenal.py          # arsenal/whiff MLB 2026 (caché en mlb/cache/)
python3 football/src/wc2022_set_pieces.py     # balón parado WC2022 (caché en football/cache/)
python3 tennis/src/atp_second_serve.py        # segundo saque ATP (caché en tennis/cache/)
python3 nfl/src/nfl_wr_target_share.py        # targets WR 2021-2026 (caché en nfl/cache/)
python3 football/src/wc2022_substitutions.py  # cambios WC2022 (caché en football/cache/)
python3 tennis/src/atp_first_serve.py         # primer saque ATP (caché en tennis/cache/)
python3 nfl/src/nfl_oline_sack_rate.py        # sack rate/proxy línea (caché en nfl/cache/)
python3 mlb/src/mlb_bullpen_leverage.py       # bullpen/leverage (caché Statcast pieza 5)
python3 football/src/wc2022_defensive_actions.py # defensa/bloqueos WC2022 (caché en football/cache/)
python3 tennis/src/atp_matchup_styles.py      # estilos/matchups ATP (caché en tennis/cache/)
python3 nfl/src/nfl_red_zone_epa.py           # zona roja EPA (caché en nfl/cache/)
python3 mlb/src/mlb_catcher_framing_proxy.py  # framing PROXY, sin tomados (caché Statcast pieza 5)
python3 football/src/wc2022_formations.py     # formaciones WC2022 (caché en football/cache/)
python3 tennis/src/atp_lefty_height.py        # zurdos/altura ATP (caché en tennis/cache/)
python3 nfl/src/nfl_play_action_epa.py        # play-action FTN 2022-2026 (caché en nfl/cache/)
python3 mlb/src/mlb_run_expectancy_steal.py   # RE condicional + break-even robo (caché BIP)
python3 football/src/wc2022_referee_fouls.py   # árbitros/faltas WC2022 (caché en football/cache/)
python3 tennis/src/atp_retirements_walkovers.py # retiros/W/O ATP (caché en tennis/cache/)
python3 nfl/src/nfl_two_minute_drill.py         # two-minute drill NFL (caché en nfl/cache/)
python3 mlb/src/mlb_launch_angle_sweet_spot.py  # ángulo/sweet spot MLB (caché BIP)
python3 football/src/wc2022_penalties_var.py  # penales/VAR hueco WC2022 (caché en football/cache/)
python3 tennis/src/atp_deciding_set_momentum.py # momentum set decisivo ATP (caché en tennis/cache/)
python3 nfl/src/nfl_overtime_coin_toss.py     # prórroga/1ª posesión NFL (caché en nfl/cache/)
python3 mlb/src/mlb_home_run_park_effects.py  # jonrones/parques MLB (caché BIP)
python3 football/src/wc2022_transitions.py    # transición WC2022 (caché en football/cache/)
python3 tennis/src/atp_break_points.py        # break points ATP (caché en tennis/cache/)
python3 nfl/src/nfl_field_goals.py            # goles de campo NFL (caché en nfl/cache/)
python3 mlb/src/mlb_times_through_order.py    # tercera vuelta MLB (caché BIP)
python3 football/src/wc2022_xg_calibration.py # calibración xG WC2022 (caché en football/cache/)
python3 tennis/src/atp_surface_specialization.py # superficies ATP (caché en tennis/cache/)
python3 nfl/src/nfl_two_point_decisions.py   # dos puntos NFL (caché en nfl/cache/)
python3 mlb/src/mlb_platoon_splits.py        # platoon MLB (caché BIP)
python3 football/src/wc2022_defensive_compactness.py # compactez freeze frame WC2022 (caché en football/cache/)
python3 tennis/src/atp_comeback_set_down.py   # remontadas ATP (caché en tennis/cache/)
python3 nfl/src/nfl_qb_pressure_proxy.py      # presión QB proxy (caché en nfl/cache/)
python3 mlb/src/mlb_pitch_type_count.py       # tipo/conteo MLB (caché BIP)
python3 football/src/wc2022_game_state.py     # estado marcador WC2022 (caché en football/cache/)
python3 tennis/src/atp_h2h_residuals.py       # H2H vs Elo ATP (caché en tennis/cache/)
python3 nfl/src/nfl_garbage_time.py           # garbage time NFL (caché en nfl/cache/)
python3 mlb/src/mlb_ev_consistency.py         # consistencia EV MLB (caché BIP)
python3 football/src/wc2022_switch_carries.py # switch/conducciones WC2022 (caché en football/cache/)
python3 tennis/src/atp_rank_vs_elo.py         # ranking vs Elo ATP (caché en tennis/cache/)
python3 nfl/src/nfl_motion_epa.py             # motion FTN 2022-2026 (caché en nfl/cache/)
python3 mlb/src/mlb_barrel_audit.py           # auditoría barrel MLB (caché BIP)
python3 football/src/wc2022_duels_second_ball.py # duelos/segunda jugada WC2022 (caché football/)
python3 tennis/src/atp_entry_types.py         # entrada al cuadro ATP (caché en tennis/cache/)
python3 nfl/src/nfl_rookie_qb_draft.py        # QB novato/draft (caché en nfl/cache/)
python3 mlb/src/mlb_gb_fb_pitchers.py         # rodados/elevados MLB (caché BIP)
python3 football/src/wc2022_buildup_speed.py  # construcción WC2022 (caché football/)
python3 tennis/src/atp_fatigue_load.py        # carga/fatiga ATP (caché en tennis/cache/)
python3 nfl/src/nfl_goal_line.py              # goal-line NFL (caché en nfl/cache/)
python3 mlb/src/mlb_popup_profiles.py         # popup MLB (caché BIP)
python3 football/src/wc2022_shot_assist_types.py # pase clave WC2022 (caché football/)
python3 tennis/src/atp_best_of_format.py      # formato Bo5/Bo3 ATP (caché en tennis/cache/)
python3 nfl/src/nfl_deep_shots.py             # tiro profundo NFL (caché en nfl/cache/)
python3 mlb/src/mlb_hit_probability_surface.py # superficie hit MLB (caché BIP)
python3 football/src/wc2022_weak_foot.py       # pie débil WC2022 (caché football/)
python3 tennis/src/atp_final_set_tiebreak.py   # tiebreak final ATP (caché tennis/cache/)
python3 nfl/src/nfl_screen_pass.py             # screen/YAC FTN (caché nfl/cache/)
python3 mlb/src/mlb_sweet_spot_persistence.py  # persistencia sweet spot MLB (caché BIP)
python3 football/src/wc2022_first_time_shots.py # primer toque WC2022 (caché football/)
python3 tennis/src/atp_hold_by_sets.py          # hold por sets ATP (caché tennis/cache/)
python3 nfl/src/nfl_third_down_distance.py      # tercer down NFL (caché nfl/cache/)
python3 mlb/src/mlb_pulled_fly_persistence.py   # fly jalado MLB (caché BIP)
python3 football/src/wc2022_rebound_shots.py  # rebote WC2022 (caché football/)
python3 tennis/src/atp_double_fault_cost.py   # doble falta ATP (caché tennis/cache/)
python3 nfl/src/nfl_tempo_no_huddle.py        # tempo NFL (caché nfl/cache/)
python3 mlb/src/mlb_warning_track.py          # warning track MLB (caché BIP)
python3 football/src/wc2022_shot_placement.py # colocación WC2022 (caché football/)
python3 tennis/src/atp_ace_dominance.py       # aces/dominio ATP (caché tennis/cache/)
python3 nfl/src/nfl_qb_scramble.py            # scramble QB NFL (caché nfl/cache/)
python3 mlb/src/mlb_line_drive_persistence.py # línea MLB (caché BIP)
python3 football/src/wc2022_gk_sweeper_claims.py # portero escoba WC2022
python3 tennis/src/atp_minutes_per_point.py   # minutos/punto ATP
python3 nfl/src/nfl_rpo_value.py               # RPO FTN NFL
python3 mlb/src/mlb_opposite_field_singles.py # campo opuesto MLB
python3 football/src/wc2022_penalty_box_touches.py # toques área WC2022
python3 tennis/src/atp_dominance_ratio.py     # Dominance Ratio ATP
python3 nfl/src/nfl_timeout_value.py          # timeouts NFL
python3 mlb/src/mlb_first_inning_damage.py    # 1ª entrada MLB
python3 football/src/wc2022_progressive_passes.py # pases progresivos WC2022
python3 tennis/src/atp_win_ugly.py            # win ugly ATP
python3 nfl/src/nfl_explosive_persistence.py  # explosivas NFL
python3 mlb/src/mlb_hard_hit_by_pitch.py      # contacto duro por tipo MLB
python3 football/src/wc2022_defensive_third_buildup.py # salida tercio propio WC2022
python3 tennis/src/atp_deciding_set_serve_proxy.py # saque/set decisivo proxy ATP
python3 nfl/src/nfl_red_zone_targets.py        # targets zona roja TE/WR NFL
python3 mlb/src/mlb_two_strike_ev.py           # dos strikes EV MLB
python3 football/src/wc2022_headed_shots.py   # cabezazos WC2022
python3 tennis/src/atp_serve_age_peak.py      # edad pico saque ATP
python3 nfl/src/nfl_out_of_pocket_epa.py      # fuera de bolsa/bootleg proxy NFL
python3 mlb/src/mlb_bat_speed_ev.py           # bat speed vs EV MLB
python3 football/src/wc2022_field_tilt.py      # field tilt WC2022
python3 tennis/src/atp_return_age_peak.py     # edad pico resto ATP
python3 nfl/src/nfl_q4_pass_rate.py           # Q4 pass rate NFL
python3 mlb/src/mlb_swing_length_contact.py   # swing length MLB
python3 football/src/wc2022_late_bench_xg.py  # banquillo tardío WC2022
python3 tennis/src/atp_height_return_tradeoff.py # altura vs resto ATP
python3 nfl/src/nfl_tush_push_proxy.py        # tush push proxy NFL
python3 mlb/src/mlb_squared_up_proxy.py       # squared-up proxy MLB
python3 football/src/wc2022_first_goal.py     # primer gol WC2022
python3 tennis/src/atp_bagel_breadstick_elo.py # bagels por Elo ATP
python3 nfl/src/nfl_wp_calibration.py        # calibración WP NFL
python3 mlb/src/mlb_xbh_ev_persistence.py    # XBH por EV MLB
python3 football/src/wc2022_comeback_points.py # remontadas WC2022
python3 tennis/src/atp_retirement_round.py    # retiros por ronda ATP
python3 nfl/src/nfl_spread_calibration.py     # calibración spread NFL
python3 mlb/src/mlb_doubles_spray.py          # dobles por spray MLB
python3 football/src/wc2022_clean_sheets.py   # portería a cero/xGA WC2022
python3 tennis/src/atp_seed_upsets.py         # semillas/sorpresas ATP
python3 nfl/src/nfl_primetime_divisional_epa.py # primetime/divisional EPA NFL
python3 mlb/src/mlb_launch_angle_pitch_type.py # ángulo por lanzamiento MLB
python3 football/src/wc2022_direct_indirect_fk.py # tiro libre directo/indirecto WC2022
python3 tennis/src/atp_first_set_path.py      # dependencia primer set ATP
python3 nfl/src/nfl_roof_weather_epa.py       # techo/clima EPA NFL
python3 mlb/src/mlb_spray_pitch_count.py      # spray por lanzamiento/conteo MLB
python3 football/src/wc2022_goal_kick_buildup.py # saque de meta WC2022
python3 tennis/src/atp_match_duration.py      # duración ATP
python3 nfl/src/nfl_shotgun_under_center.py   # shotgun NFL
python3 mlb/src/mlb_batted_ball_distance_persistence.py # distancia MLB
python3 football/src/wc2022_defensive_line_height.py # línea defensiva WC2022
python3 tennis/src/atp_long_match_next_round.py   # partido largo ATP
python3 nfl/src/nfl_hurry_up_tempo_state.py       # hurry-up NFL
python3 mlb/src/mlb_hr_ev_plate_zones.py          # zonas del plato MLB
python3 football/src/wc2022_cross_height_zone.py # centros altura/zona WC2022
python3 tennis/src/atp_second_serve_score_state_proxy.py # 2º saque/marcador ATP
python3 nfl/src/nfl_target_depth_coverage_proxy.py # profundidad/cobertura proxy NFL
python3 mlb/src/mlb_release_point_consistency.py # punto de suelta MLB
python3 football/src/wc2022_long_shots_distance_angle.py # tiros lejanos WC2022
python3 tennis/src/atp_break_point_conversion_returner_style.py # conversión BP ATP
python3 nfl/src/nfl_rb_workload_next_game.py # carga RB NFL
python3 mlb/src/mlb_extension_arm_angle_damage.py # extensión/brazo MLB
python3 football/src/wc2022_second_ball_after_save.py # segunda bola WC2022
python3 tennis/src/atp_hold_height_surface.py # hold altura x superficie ATP
python3 nfl/src/nfl_wr_workload_next_game.py  # carga WR NFL
python3 mlb/src/mlb_spin_rate_damage.py       # spin y daño MLB
python3 football/src/wc2022_through_ball_full_denominator.py # pase filtrado WC2022
python3 tennis/src/atp_return_vs_lefty_server.py # resto vs zurdo ATP agregado
python3 nfl/src/nfl_qb_workload_next_game.py  # carga QB NFL
python3 mlb/src/mlb_pitch_movement_damage.py  # movimiento pfx MLB
python3 football/src/wc2022_switch_full_denominator.py # switch estricto WC2022
python3 tennis/src/atp_lefty_server_hold_surface.py # hold zurdo superficie ATP
python3 nfl/src/nfl_te_workload_next_game.py   # carga TE NFL
python3 mlb/src/mlb_vertical_approach_angle_proxy.py # VAA proxy MLB
python3 football/src/wc2022_diagonal_long_full_denominator.py # diagonal larga WC2022
python3 tennis/src/atp_lefty_vs_lefty_matchup.py # zurdo vs zurdo ATP agregado
python3 nfl/src/nfl_defensive_workload_next_game.py  # carga defensiva NFL proxy
python3 mlb/src/mlb_horizontal_approach_angle_proxy.py # HAA proxy MLB
python3 football/src/wc2022_backward_pass_full_denominator.py # pase atrás WC2022
python3 tennis/src/atp_style_fingerprint_surface.py # huella estilo ATP agregado
python3 nfl/src/nfl_pass_rusher_workload_next_game.py # carga rusher NFL proxy
python3 mlb/src/mlb_pitch_tempo_unavailable_pa_depth.py # tempo hueco/profundidad MLB
python3 football/src/wc2022_lateral_pass_full_denominator.py # pase lateral WC2022
python3 tennis/src/atp_style_fingerprint_split_half.py # huella split-half ATP
python3 nfl/src/nfl_secondary_workload_targets_faced_proxy.py # carga secundaria NFL proxy
python3 mlb/src/mlb_pa_depth_pitch_type_sequence_proxy.py # profundidad x tipo MLB
python3 football/src/wc2022_forward_pass_angle_bands_full_denominator.py # pase adelante ángulo WC2022
python3 tennis/src/atp_style_fingerprint_era_persistence.py # huella por era ATP
python3 nfl/src/nfl_oline_workload_penalties_sacks_proxy.py # carga línea ofensiva NFL proxy
python3 mlb/src/mlb_pitch_mix_count_state_bip.py      # mezcla por conteo MLB BIP
python3 football/src/wc2022_pass_length_bands_full_denominator.py # longitud pase WC2022
python3 tennis/src/atp_style_fingerprint_age_cohorts.py # huella edad ATP
python3 nfl/src/nfl_special_teams_workload_next_game.py # carga equipos especiales NFL
python3 mlb/src/mlb_pitcher_entropy_bip.py           # entropía lanzador MLB BIP
python3 football/src/wc2022_pass_speed_proxy_duration.py # velocidad pase proxy WC2022
python3 tennis/src/atp_style_fingerprint_height_cohorts.py # huella altura ATP
python3 nfl/src/nfl_returner_workload_next_game.py    # carga retornador NFL
python3 mlb/src/mlb_batter_pitch_entropy_faced_bip.py  # entropía bateador MLB BIP
python3 football/src/wc2022_pass_duration_bands.py # duración pase WC2022
python3 tennis/src/atp_style_fingerprint_handedness_cohorts.py # huella mano ATP
python3 nfl/src/nfl_gunner_st_tackles_workload_proxy.py # carga gunner NFL proxy
python3 mlb/src/mlb_batter_entropy_by_count_bip.py # entropía conteo bateador MLB BIP
python3 football/src/wc2022_pass_recipient_zone_value.py # zona receptor WC2022
python3 tennis/src/atp_style_fingerprint_surface_transition_yoy.py # huella transición ATP
python3 nfl/src/nfl_long_snapper_holder_proxy_pair_continuity.py # snapper/holder proxy NFL
python3 mlb/src/mlb_pitcher_entropy_by_count_bip.py # entropía conteo lanzador MLB BIP
python3 football/src/wc2022_pass_origin_zone_value.py # zona origen WC2022
python3 tennis/src/atp_style_fingerprint_ranking_cohorts.py # huella ranking ATP
python3 nfl/src/nfl_kicker_punter_continuity_punts.py # continuidad despejes NFL
python3 mlb/src/mlb_pitch_entropy_by_inning_bip.py # entropía entrada MLB BIP
python3 football/src/wc2022_pass_origin_destination_matrix.py # matriz pase WC2022
python3 tennis/src/atp_style_fingerprint_seed_cohorts.py # huella siembra ATP
python3 nfl/src/nfl_punt_continuity_return_yards.py # retorno despejes NFL
python3 mlb/src/mlb_pitch_entropy_by_base_state_bip.py # entropía bases MLB BIP
python3 football/src/wc2022_pass_matrix_entropy_by_team.py # entropía matriz equipo WC2022
python3 tennis/src/atp_style_fingerprint_entry_cohorts.py # huella entrada ATP
python3 nfl/src/nfl_punt_hang_time_field_check_landing_proxy.py # hang time hueco/caída NFL
python3 mlb/src/mlb_pitch_entropy_by_outs_bip.py      # entropía outs MLB BIP
python3 football/src/wc2022_pass_entropy_by_player.py # entropía jugador WC2022
python3 tennis/src/atp_style_fingerprint_round_cohorts.py # huella ronda ATP
python3 nfl/src/nfl_punt_landing_punter_persistence.py # persistencia caída NFL
python3 mlb/src/mlb_pitch_entropy_by_score_diff_bip.py # entropía marcador MLB BIP
python3 football/src/wc2022_pass_entropy_by_position.py # entropía posición WC2022
python3 tennis/src/atp_style_fingerprint_draw_size_cohorts.py # huella cuadro ATP
python3 nfl/src/nfl_punt_landing_weather_roof.py # caída techo/clima NFL
python3 mlb/src/mlb_pitch_entropy_leverage_proxy_bip.py # entropía leverage proxy MLB BIP
python3 football/src/wc2022_pass_entropy_by_formation.py # entropía formación WC2022
python3 tennis/src/atp_style_fingerprint_indoor_proxy_cohorts.py # huella indoor proxy ATP
python3 nfl/src/nfl_punt_landing_score_state.py # caída por marcador NFL
python3 mlb/src/mlb_pitch_entropy_by_park_bip.py # entropía parque MLB BIP
python3 football/src/wc2022_pass_entropy_by_game_state.py # entropía estado WC2022
python3 tennis/src/atp_style_fingerprint_month_cohorts.py # huella mes inicio declarado ATP
python3 nfl/src/nfl_punt_landing_quarter_time.py      # caída cuarto/reloj NFL
python3 mlb/src/mlb_pitch_entropy_home_away_bip.py    # entropía local/visitante MLB BIP
python3 football/src/wc2022_pass_entropy_by_minute_band.py # entropía minuto WC2022
python3 tennis/src/atp_style_fingerprint_level_cohorts.py # huella nivel ATP
python3 nfl/src/nfl_punt_landing_field_position_bands.py # caída por origen NFL
python3 mlb/src/mlb_pitch_entropy_weekday_bip.py       # entropía día semana MLB BIP
python3 football/src/wc2022_pass_entropy_state_minute_interaction.py # entropía estado×minuto WC2022
python3 tennis/src/atp_style_fingerprint_entry_surface.py # huella entrada×superficie ATP
python3 nfl/src/nfl_punt_landing_score_bands_origin_control.py # caída diferencial×origen NFL
python3 mlb/src/mlb_pitch_entropy_by_month_bip.py       # entropía por mes MLB BIP
python3 football/src/wc2022_pass_entropy_possession_sequence.py # entropía posesión WC2022
python3 tennis/src/atp_style_fingerprint_entry_level.py    # huella entrada×nivel ATP
python3 nfl/src/nfl_punt_landing_wind_origin_control.py    # caída viento×origen NFL
python3 mlb/src/mlb_pitch_entropy_count_outs_bip.py        # entropía conteo×outs MLB BIP
python3 football/src/wc2022_pass_entropy_possession_origin.py # entropía origen posesión WC2022
python3 tennis/src/atp_style_fingerprint_entry_round.py    # huella entrada×ronda ATP
python3 nfl/src/nfl_punt_landing_temp_origin_control.py    # caída temperatura×origen NFL
python3 mlb/src/mlb_pitch_entropy_base_outs_bip.py         # entropía bases×outs MLB BIP
python3 football/src/wc2022_pass_entropy_possession_outcome.py # entropía desenlace posesión WC2022
python3 tennis/src/atp_style_fingerprint_entry_draw_size.py # huella entrada×cuadro ATP
python3 nfl/src/nfl_punt_landing_precip_origin_control.py  # caída precipitación texto×origen NFL
python3 mlb/src/mlb_pitch_entropy_score_diff_outs_bip.py   # entropía marcador×outs MLB BIP
python3 football/src/wc2022_pass_entropy_possession_duration.py # entropía duración posesión WC2022
python3 tennis/src/atp_style_fingerprint_entry_season.py # huella entrada×temporada ATP
python3 nfl/src/nfl_punt_landing_surface_origin_control.py # caída superficie×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_score_diff_bip.py # entropía entrada×marcador MLB BIP
python3 football/src/wc2022_pass_entropy_possession_speed.py # entropía velocidad posesión WC2022
python3 tennis/src/atp_style_fingerprint_entry_age.py # huella entrada×edad ATP
python3 nfl/src/nfl_punt_landing_roof_surface.py # caída techo×superficie NFL
python3 mlb/src/mlb_pitch_entropy_base_score_diff_bip.py # entropía bases×marcador MLB BIP
python3 football/src/wc2022_pass_entropy_possession_directness.py # entropía directividad posesión WC2022
python3 tennis/src/atp_style_fingerprint_entry_height.py # huella entrada×altura ATP
python3 nfl/src/nfl_punt_landing_division_origin.py  # caída divisional×origen NFL
python3 mlb/src/mlb_pitch_entropy_count_score_diff_bip.py # entropía conteo×marcador MLB BIP
python3 football/src/wc2022_pass_entropy_possession_width.py # entropía ancho posesión WC2022
python3 tennis/src/atp_style_fingerprint_entry_handedness.py # huella entrada×mano ATP
python3 nfl/src/nfl_punt_landing_conference_origin.py  # caída conferencia×origen NFL
python3 mlb/src/mlb_pitch_entropy_base_count_bip.py    # entropía bases×conteo MLB BIP
python3 football/src/wc2022_pass_entropy_possession_depth.py # entropía profundidad posesión WC2022
python3 tennis/src/atp_style_fingerprint_entry_rank.py  # huella entrada×ranking ATP
python3 nfl/src/nfl_punt_landing_week_phase_origin.py   # caída fase×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_base_bip.py    # entropía entrada×bases MLB BIP
python3 football/src/wc2022_pass_entropy_possession_area.py # entropía área posesión WC2022
python3 tennis/src/atp_style_fingerprint_entry_seed.py   # huella entrada×siembra ATP
python3 nfl/src/nfl_punt_landing_season_origin_trend.py  # caída temporada×origen NFL
python3 mlb/src/mlb_pitch_entropy_weekday_inning_bip.py   # entropía día×entrada MLB BIP
python3 football/src/wc2022_pass_entropy_possession_compactness.py # entropía compactez posesión WC2022
python3 tennis/src/atp_style_fingerprint_entry_opponent_rank.py # huella entrada×ranking rival ATP
python3 nfl/src/nfl_punt_landing_game_type_origin.py  # caída playoff×origen NFL
python3 mlb/src/mlb_pitch_entropy_month_inning_bip.py   # entropía mes×entrada MLB BIP
python3 football/src/wc2022_pass_entropy_possession_perimeter.py # entropía perímetro posesión WC2022
python3 tennis/src/atp_style_fingerprint_entry_opponent_age.py # huella entrada×edad rival ATP
python3 nfl/src/nfl_punt_landing_playoff_round_origin.py # caída ronda playoff×origen NFL
python3 mlb/src/mlb_pitch_entropy_month_base_bip.py # entropía mes×bases MLB BIP
python3 football/src/wc2022_pass_entropy_possession_shape.py # entropía forma posesión WC2022
python3 tennis/src/atp_style_fingerprint_entry_opponent_height.py # huella entrada×altura rival ATP
python3 nfl/src/nfl_punt_landing_primetime_origin.py # caída primetime×origen NFL
python3 mlb/src/mlb_pitch_entropy_month_outs_bip.py   # entropía mes×outs MLB BIP
python3 football/src/wc2022_pass_entropy_possession_centroid.py # entropía centroide posesión WC2022
python3 tennis/src/atp_style_fingerprint_entry_opponent_handedness.py # huella entrada×mano rival ATP
python3 nfl/src/nfl_punt_landing_weekday_origin.py   # caída día×origen NFL
python3 mlb/src/mlb_pitch_entropy_month_count_bip.py # entropía mes×conteo MLB BIP
python3 football/src/wc2022_pass_entropy_possession_end_zone.py # entropía zona final posesión WC2022
python3 tennis/src/atp_style_fingerprint_entry_opponent_seed.py # huella entrada×siembra rival ATP
python3 nfl/src/nfl_punt_landing_rest_days_origin.py # caída descanso proxy×origen NFL
python3 mlb/src/mlb_pitch_entropy_weekday_base_bip.py # entropía día×bases MLB BIP
python3 football/src/wc2022_pass_entropy_possession_transition.py # entropía transición posesión WC2022
python3 tennis/src/atp_style_fingerprint_entry_opponent_entry.py # huella entrada×entrada rival ATP
python3 nfl/src/nfl_punt_landing_rest_diff_origin.py # caída diferencial descanso×origen NFL
python3 mlb/src/mlb_pitch_entropy_weekday_outs_bip.py # entropía día×outs MLB BIP
python3 football/src/wc2022_pass_entropy_possession_channel_transition.py # entropía canal posesión WC2022
python3 tennis/src/atp_style_fingerprint_surface_opponent_entry.py # huella superficie×entrada rival ATP
python3 nfl/src/nfl_punt_landing_start_window_origin.py # caída ventana inicio×origen NFL
python3 mlb/src/mlb_pitch_entropy_weekday_count_bip.py # entropía día×conteo MLB BIP
python3 football/src/wc2022_pass_entropy_possession_switch_count.py # entropía switches posesión WC2022
python3 tennis/src/atp_style_fingerprint_level_opponent_entry.py # huella nivel×entrada rival ATP
python3 nfl/src/nfl_punt_landing_home_away_origin.py # caída local/visitante×origen NFL
python3 mlb/src/mlb_pitch_entropy_weekday_score_bip.py # entropía día×marcador MLB BIP
python3 football/src/wc2022_pass_entropy_possession_switch_rate.py # entropía tasa switches posesión WC2022
python3 tennis/src/atp_style_fingerprint_round_opponent_entry.py # huella ronda×entrada rival ATP
python3 nfl/src/nfl_punt_landing_neutral_origin.py   # caída sede neutral×origen NFL
python3 mlb/src/mlb_pitch_entropy_month_score_bip.py # entropía mes×marcador MLB BIP
python3 football/src/wc2022_pass_entropy_possession_backward_share.py # entropía cuota atrás posesión WC2022
python3 tennis/src/atp_style_fingerprint_draw_opponent_entry.py # huella cuadro×entrada rival ATP
python3 nfl/src/nfl_punt_landing_international_neutral_origin.py # caída internacional proxy×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_count_bip.py   # entropía entrada×conteo MLB BIP
python3 football/src/wc2022_pass_entropy_possession_forward_share.py # entropía cuota adelante posesión WC2022
python3 tennis/src/atp_style_fingerprint_season_opponent_entry.py # huella temporada×entrada rival ATP
python3 nfl/src/nfl_punt_landing_international_morning_origin.py # caída internacional mañana×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_outs_bip.py    # entropía entrada×outs MLB BIP
python3 football/src/wc2022_pass_entropy_possession_lateral_share.py # entropía cuota lateral posesión WC2022
python3 tennis/src/atp_style_fingerprint_age_opponent_entry.py # huella edad×entrada rival ATP
python3 nfl/src/nfl_punt_landing_international_year_origin.py # caída internacional×año NFL
python3 mlb/src/mlb_pitch_entropy_inning_exact_base_bip.py    # entropía entrada exacta×bases MLB BIP
python3 football/src/wc2022_pass_entropy_possession_diagonal_share.py # entropía cuota diagonal posesión WC2022
python3 tennis/src/atp_style_fingerprint_height_opponent_entry.py # huella altura×entrada rival ATP
python3 nfl/src/nfl_punt_landing_international_stadium_pool_origin.py # caída internacional×estadio NFL
python3 mlb/src/mlb_pitch_entropy_inning_exact_outs_bip.py    # entropía entrada exacta×outs MLB BIP
python3 football/src/wc2022_pass_entropy_possession_long_share.py # entropía cuota larga posesión WC2022
python3 tennis/src/atp_style_fingerprint_hand_opponent_entry.py # huella mano×entrada rival ATP
python3 nfl/src/nfl_punt_landing_international_designated_origin.py # caída internacional designado×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_exact_score_bip.py    # entropía entrada exacta×marcador MLB BIP
python3 football/src/wc2022_pass_entropy_possession_short_share.py # entropía cuota corta posesión WC2022
python3 tennis/src/atp_style_fingerprint_entry_opponent_hand_surface.py # huella entrada×mano rival×superficie ATP
python3 nfl/src/nfl_punt_landing_international_week_phase_origin.py # caída internacional fase×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_exact_count_bip.py    # entropía entrada exacta×conteo MLB BIP
python3 football/src/wc2022_pass_entropy_possession_medium_share.py # entropía cuota media posesión WC2022
python3 tennis/src/atp_style_fingerprint_opponent_entry_opponent_hand.py # huella entrada rival×mano rival ATP
python3 nfl/src/nfl_punt_landing_international_rest_origin.py # caída internacional descanso×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_exact_base_outs_bip.py    # entropía triple entrada×bases×outs MLB BIP
python3 football/src/wc2022_pass_entropy_possession_length_mean.py # entropía media longitud posesión WC2022
python3 tennis/src/atp_style_fingerprint_own_entry_surface_own_hand.py # huella entrada×superficie×mano propia ATP
python3 nfl/src/nfl_punt_landing_international_surface_origin.py # caída internacional superficie×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_exact_base_score_bip.py # entropía triple entrada×bases×marcador MLB BIP
python3 football/src/wc2022_pass_entropy_possession_length_median.py # entropía mediana longitud posesión WC2022
python3 tennis/src/atp_style_fingerprint_own_entry_surface_opponent_age.py # huella entrada×superficie×edad rival ATP
python3 nfl/src/nfl_punt_landing_international_weather_text_origin.py # caída internacional clima-texto×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_exact_count_outs_bip.py # entropía triple entrada×conteo×outs MLB BIP
python3 football/src/wc2022_pass_entropy_possession_length_max.py # entropía máximo longitud posesión WC2022
python3 tennis/src/atp_style_fingerprint_own_entry_surface_opponent_height.py # huella entrada×superficie×altura rival ATP
python3 nfl/src/nfl_punt_landing_international_wind_origin.py # caída internacional viento×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_exact_count_score_bip.py # entropía triple entrada×conteo×marcador MLB BIP
python3 football/src/wc2022_pass_entropy_possession_length_min.py # entropía mínimo longitud posesión WC2022
python3 tennis/src/atp_style_fingerprint_own_entry_surface_own_height.py # huella entrada×superficie×altura propia ATP
python3 nfl/src/nfl_punt_landing_international_temp_origin.py # caída internacional temperatura×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_exact_base_count_bip.py # entropía triple entrada×bases×conteo MLB BIP
python3 football/src/wc2022_pass_entropy_possession_length_iqr.py # entropía IQR longitud posesión WC2022
python3 tennis/src/atp_style_fingerprint_own_entry_surface_own_age.py # huella entrada×superficie×edad propia ATP
python3 nfl/src/nfl_punt_landing_international_designated_weather_origin.py # caída internacional designado×clima×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_exact_outs_half_bip.py # entropía triple entrada×outs×mitad MLB BIP
python3 football/src/wc2022_pass_entropy_possession_length_range.py # entropía rango longitud posesión WC2022
python3 tennis/src/atp_style_fingerprint_own_entry_level_surface.py # huella entrada×nivel×superficie ATP
python3 nfl/src/nfl_punt_landing_international_designated_wind_origin.py # caída internacional designado×viento×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_exact_base_half_bip.py # entropía triple entrada×bases×mitad MLB BIP
python3 football/src/wc2022_pass_entropy_possession_length_std.py # entropía desviación longitud posesión WC2022
python3 tennis/src/atp_style_fingerprint_own_entry_level_own_hand.py # huella entrada×nivel×mano propia ATP
python3 nfl/src/nfl_punt_landing_international_designated_temp_origin.py # caída internacional designado×temperatura×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_exact_count_half_bip.py # entropía triple entrada×conteo×mitad MLB BIP
python3 football/src/wc2022_pass_entropy_possession_length_cv.py # entropía CV longitud posesión WC2022
python3 tennis/src/atp_style_fingerprint_own_entry_level_opponent_hand.py # huella entrada×nivel×mano rival ATP
python3 nfl/src/nfl_punt_landing_international_designated_surface_origin.py # caída internacional designado×superficie×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_exact_score_half_bip.py # entropía triple entrada×marcador×mitad MLB BIP
python3 football/src/wc2022_pass_entropy_possession_length_skew.py # entropía asimetría longitud posesión WC2022
python3 tennis/src/atp_style_fingerprint_own_entry_level_opponent_age.py # huella entrada×nivel×edad rival ATP
python3 nfl/src/nfl_punt_landing_international_designated_roof_origin.py # caída internacional designado×techo×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_exact_score_platoon_bip.py # entropía triple entrada×marcador×platoon MLB BIP
python3 football/src/wc2022_pass_entropy_possession_duration_variance.py # entropía varianza duración posesión WC2022
python3 tennis/src/atp_style_fingerprint_own_entry_level_own_age.py # huella entrada×nivel×edad propia ATP
python3 nfl/src/nfl_punt_landing_international_designated_week_phase_origin.py # caída internacional designado×fase×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_exact_count_platoon_bip.py # entropía triple entrada×conteo×platoon MLB BIP
python3 football/src/wc2022_pass_entropy_possession_interval_mean.py # entropía intervalo medio posesión WC2022
python3 tennis/src/atp_style_fingerprint_own_entry_level_own_height.py # huella entrada×nivel×altura propia ATP
python3 nfl/src/nfl_punt_landing_international_designated_stadium_pool_origin.py # caída internacional designado×estadio×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_exact_outs_platoon_bip.py # entropía triple entrada×outs×platoon MLB BIP
python3 football/src/wc2022_pass_entropy_possession_interval_median.py # entropía intervalo mediano posesión WC2022
python3 tennis/src/atp_style_fingerprint_own_entry_draw_surface.py # huella entrada×cuadro×superficie ATP
python3 nfl/src/nfl_punt_landing_international_designated_start_window_origin.py # caída internacional designado×ventana inicio×origen NFL
python3 mlb/src/mlb_pitch_entropy_inning_exact_half_platoon_bip.py # entropía triple entrada×mitad×platoon MLB BIP
python3 football/src/wc2022_pass_entropy_possession_interval_max.py # entropía intervalo máximo posesión WC2022
python3 tennis/src/atp_style_fingerprint_own_entry_draw_own_hand.py # huella entrada×cuadro×mano propia ATP
python3 nfl/src/nfl_punt_landing_international_designated_year_origin.py # caída internacional designado×año×origen NFL
python3 mlb/src/mlb_pitch_entropy_weekday_platoon_bip.py      # entropía día×platoon MLB BIP
python3 football/src/wc2022_pass_entropy_possession_interval_min.py # entropía intervalo mínimo posesión WC2022
python3 tennis/src/atp_style_fingerprint_own_entry_draw_opp_hand.py # huella entrada×cuadro×mano rival ATP
python3 nfl/src/nfl_punt_landing_international_designated_total_origin.py # caída internacional designado×total×origen NFL
python3 mlb/src/mlb_pitch_entropy_month_platoon_bip.py      # entropía mes×platoon MLB BIP
python3 football/src/wc2022_pass_entropy_possession_interval_iqr.py # entropía IQR intervalo posesión WC2022
python3 tennis/src/atp_style_fingerprint_own_entry_draw_own_age.py # huella entrada×cuadro×edad propia ATP
python3 nfl/src/nfl_punt_landing_international_designated_weekday_origin.py # caída internacional designado×día×origen NFL
python3 mlb/src/mlb_pitch_entropy_month_outs_half_bip.py      # entropía mes×outs×mitad MLB BIP
python3 scripts/audit_site.py --strict        # enlaces + a11y estática del sitio
for t in tests/test_*.py; do python3 "$t"; done
python3 -m http.server --directory docs       # sitio en localhost:8000
```
Solo biblioteca estándar para fútbol, NFL, MLB y tenis (matplotlib opcional para el
PNG local, gitignored: el sitio dibuja en SVG). F1 usa `.venv` con FastF1.

| Carpeta | Deporte | Fuente principal |
|---|---|---|
| `football/` | Fútbol | StatsBomb open data (xG, tiros, red de pases) |
| `f1/` | Fórmula 1 | FastF1 (timing; requiere cuenta F1 gratuita) |
| `nba/` | NBA | nba_api (bloqueado por red; ver `nba/README.md`) |
| `nfl/` | NFL | nflverse |
| `mlb/` | MLB | pybaseball / Statcast |
| `tennis/` | Tenis | Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0) |

Agentes especialistas en `agents/`; nada se publica sin aprobación humana.
Auditoría completa en `AUDIT.md`; índice de reproducibilidad y
diccionario de datos en `REPRODUCIBILITY.md`.
