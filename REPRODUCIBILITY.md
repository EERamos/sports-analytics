# Reproducibilidad — índice, comandos y diccionario de datos

Regla del proyecto: si no se puede reproducir, no se publica. Este índice
cubre las 35 piezas (la Nº 12 es método F1 sin datos, rotulada). Todo el
código de fútbol/NFL/MLB/tenis es **solo biblioteca estándar** de Python
3.10+; F1 usa `.venv` con FastF1 (ver `f1/README.md`). Las cachés viven en
`<deporte>/cache/` (gitignored): la primera ejecución descarga de la
fuente abierta; las siguientes leen la caché. `--refresh` donde existe
fuerza re-descarga.

## Índice de piezas

| Nº | Pieza | Página | Script | JSON | Fuente / corte |
|---|---|---|---|---|---|
| 1 | Final WC2022 xG | `docs/index.html` | `football/src/wc2022_final_xg.py` | `wc2022_final.json` | StatsBomb, 18 dic 2022 |
| 2 | Torneo ARG/FRA | `docs/index.html` | `football/src/wc2022_tournament_xg.py` | `wc2022_tournament.json` | StatsBomb WC2022 |
| 3 | Red de pases | `docs/pases.html` | `football/src/wc2022_pass_network.py` | `wc2022_pass_network.json` | StatsBomb WC2022 |
| 4 | EPA por dropback QB | `docs/nfl.html` | `nfl/src/nfl_qb_epa.py` | `nfl_qb_epa.json` | nflverse 2026 sem. 1–14 |
| 5 | Exit velocity MLB | `docs/mlb.html` | `mlb/src/mlb_exit_velocity.py` | `mlb_exit_velocity.json` | Statcast 2026 |
| 6 | Elo ATP saque/resto | `docs/tenis.html` | `tennis/src/atp_elo_serve_return.py` | `atp_elo.json` | Sackmann 2015–2026, corte 25 may 2026 |
| 7 | xT WC2022 | `docs/xt.html` | `football/src/wc2022_xt.py` | `wc2022_xt.json` | StatsBomb, 64 partidos |
| 8 | Cuarto down | `docs/cuarto-down.html` | `nfl/src/nfl_fourth_down.py` | `nfl_fourth_down.json` | nflverse 2021–2026 |
| 9 | Presión y definición | `docs/presion.html` | `football/src/wc2022_pressing_finishing.py` | `wc2022_pressing.json` | StatsBomb WC2022 |
| 10 | Edad y superficie ATP | `docs/tenis-edad.html` | `tennis/src/atp_age_surface.py` | `atp_age_surface.json` | Sackmann, corte 25 may 2026 |
| 11 | Edad del QB | `docs/qb-edad.html` | `nfl/src/nfl_qb_aging.py` | `nfl_qb_aging.json` | nflverse 2021–2026 |
| 12 | F1 método (sin datos) | `docs/f1-ritmo.html` | `f1/src/corrected_pace.py` | — (simulador ilustrativo) | **Bloqueado**: credenciales F1 |
| 13 | Porteros PSxG propio | `docs/porteros.html` | `football/src/wc2022_goalkeepers.py` | `wc2022_goalkeepers.json` | StatsBomb WC2022 |
| 14 | Clutch ATP | `docs/clutch.html` | `tennis/src/atp_clutch.py` | `atp_clutch.json` | Sackmann, corte 25 may 2026 |
| 15 | Edad del RB | `docs/rb-edad.html` | `nfl/src/nfl_rb_aging.py` | `nfl_rb_aging.json` | nflverse 2021–2026 |
| 16 | Arsenal y whiff MLB | `docs/arsenal.html` | `mlb/src/mlb_pitch_arsenal.py` | `mlb_pitch_arsenal.json` | Statcast leaderboard 2026 |
| 17 | Balón parado WC2022 | `docs/balon-parado.html` | `football/src/wc2022_set_pieces.py` | `wc2022_set_pieces.json` | StatsBomb WC2022 |
| 18 | Segundo saque ATP | `docs/segundo-saque.html` | `tennis/src/atp_second_serve.py` | `atp_second_serve.json` | Sackmann, corte con stats 17 may 2026 |
| 19 | Targets WR NFL | `docs/wr-targets.html` | `nfl/src/nfl_wr_target_share.py` | `nfl_wr_target_share.json` | nflverse 2021–2026 (2026 sem. 1–14) |
| 20 | Cambios WC2022 | `docs/cambios.html` | `football/src/wc2022_substitutions.py` | `wc2022_substitutions.json` | StatsBomb, 64 partidos |
| 21 | Primer saque ATP | `docs/primer-saque.html` | `tennis/src/atp_first_serve.py` | `atp_first_serve.json` | Sackmann, corte 17 may 2026 |
| 22 | Línea/sacks NFL | `docs/linea-ofensiva.html` | `nfl/src/nfl_oline_sack_rate.py` | `nfl_oline_sack_rate.json` | nflverse 2021–2026 (2026 en curso) |
| 23 | Bullpen/leverage MLB | `docs/bullpen.html` | `mlb/src/mlb_bullpen_leverage.py` | `mlb_bullpen_leverage.json` | Statcast BIP 2026, caché pieza 5 |

| 24 | Defensa/bloqueos WC2022 | `docs/defensa.html` | `football/src/wc2022_defensive_actions.py` | `wc2022_defensive.json` | StatsBomb, 64 partidos |
| 25 | Estilos/matchups ATP | `docs/estilos.html` | `tennis/src/atp_matchup_styles.py` | `atp_matchup_styles.json` | Sackmann, corte 17 may 2026 |
| 26 | Zona roja/EPA NFL | `docs/zona-roja.html` | `nfl/src/nfl_red_zone_epa.py` | `nfl_red_zone.json` | nflverse 2021–2026 (2026 en curso) |
| 27 | Framing proxy MLB | `docs/framing.html` | `mlb/src/mlb_catcher_framing_proxy.py` | `mlb_catcher_framing_proxy.json` | Statcast BIP 2026, **sin tomados: proxy** |
| 28 | Formaciones WC2022 | `docs/formaciones.html` | `football/src/wc2022_formations.py` | `wc2022_formations.json` | StatsBomb, 64 partidos |
| 29 | Zurdos/altura ATP | `docs/zurdos-altura.html` | `tennis/src/atp_lefty_height.py` | `atp_lefty_height.json` | Sackmann, corte 25 may 2026 |
| 30 | Play-action NFL | `docs/play-action.html` | `nfl/src/nfl_play_action_epa.py` | `nfl_play_action.json` | nflverse FTN 2022–2026 (2026 en curso) |
| 31 | Robo/RE MLB | `docs/robo-base.html` | `mlb/src/mlb_run_expectancy_steal.py` | `mlb_run_expectancy.json` | Statcast BIP 2026, **condicional: no RE24** |
| 32 | Árbitros/faltas WC2022 | `docs/arbitros.html` | `football/src/wc2022_referee_fouls.py` | `wc2022_referee_fouls.json` | StatsBomb, 64 partidos |
| 33 | Retiros/W/O ATP | `docs/retiros.html` | `tennis/src/atp_retirements_walkovers.py` | `atp_retirements.json` | Sackmann, corte 25 may 2026 |
| 34 | Two-minute NFL | `docs/dos-minutos.html` | `nfl/src/nfl_two_minute_drill.py` | `nfl_two_minute.json` | nflverse 2021–2026 (2026 en curso) |
| 35 | Ángulo/sweet spot MLB | `docs/angulo.html` | `mlb/src/mlb_launch_angle_sweet_spot.py` | `mlb_launch_angle.json` | Statcast BIP 2026, caché pieza 5 |

Los JSON viven en `docs/data/`. Cada script lleva en su docstring el
método propio declarado, la definición exacta de cada métrica y sus
límites: el docstring manda sobre este índice.

## Comandos

```bash
# Regenerar todo (con caché presente tarda minutos; sin caché, descargas)
python3 football/src/wc2022_final_xg.py
python3 football/src/wc2022_tournament_xg.py
python3 football/src/wc2022_pass_network.py
python3 football/src/wc2022_xt.py
python3 football/src/wc2022_pressing_finishing.py
python3 football/src/wc2022_goalkeepers.py
python3 football/src/wc2022_set_pieces.py
python3 nfl/src/nfl_qb_epa.py
python3 nfl/src/nfl_fourth_down.py
python3 nfl/src/nfl_qb_aging.py
python3 nfl/src/nfl_rb_aging.py
python3 nfl/src/nfl_wr_target_share.py
python3 mlb/src/mlb_exit_velocity.py        # 1ª vez: minutos (Statcast por tramos)
python3 mlb/src/mlb_pitch_arsenal.py
python3 tennis/src/atp_elo_serve_return.py
python3 tennis/src/atp_age_surface.py
python3 tennis/src/atp_clutch.py
python3 tennis/src/atp_second_serve.py
python3 football/src/wc2022_substitutions.py
python3 tennis/src/atp_first_serve.py
python3 nfl/src/nfl_oline_sack_rate.py
python3 mlb/src/mlb_bullpen_leverage.py   # requiere caché Statcast de la pieza 5
python3 football/src/wc2022_defensive_actions.py
python3 tennis/src/atp_matchup_styles.py
python3 nfl/src/nfl_red_zone_epa.py
python3 mlb/src/mlb_catcher_framing_proxy.py  # requiere caché Statcast de la pieza 5

python3 football/src/wc2022_referee_fouls.py   # árbitros/faltas WC2022

python3 tennis/src/atp_retirements_walkovers.py # retiros/W/O ATP

python3 nfl/src/nfl_two_minute_drill.py         # two-minute drill NFL

python3 mlb/src/mlb_launch_angle_sweet_spot.py  # ángulo/sweet spot MLB (caché BIP)

# Verificación
for t in tests/test_*.py; do python3 "$t"; done   # 36 tests, sin red
for f in docs/*.js; do node --check "$f"; done    # sintaxis JS
python3 scripts/audit_site.py --strict            # enlaces + a11y estática
python3 -m http.server --directory docs           # sitio en localhost:8000
```

## Diccionario de datos (términos que se repiten)

| Término | Definición en este proyecto |
|---|---|
| xG | Probabilidad de gol del tiro según **StatsBomb** (`shot_statsbomb_xg`), no modelo propio. Penal = 0.78. |
| PSxG propio (Nº 13) | Logística propia sobre tiros al arco sin penal, colocación proyectada a x=120. No es el PSxG de ningún proveedor. |
| xT (Nº 7) | Amenaza esperada por zona, rejilla 16×12 ajustada con los 64 partidos (método Karun Singh, implementación propia). |
| PPDA propio (Nº 9) | Pases rivales en su 60% defensivo / acciones defensivas propias en esa zona. Definición exacta en el docstring. |
| Ventana balón parado (Nº 17) | Tiros del mismo equipo ≤15 s tras el lanzamiento (sensibilidad 10/20 s en el JSON). |
| EPA | Expected Points Added de **nflfastR**, no propio. EPA/target (Nº 19) incluye incompletos e intercepciones al receptor. |
| Target share (Nº 19) | Targets del jugador / targets de su equipo esa temporada. WR = `position_group` actual en players.csv. |
| CPOE | Completion % over expected de nflfastR (del QB; contexto, no mérito del receptor). |
| Elo ATP (Nº 6/10) | Elo propio secuencial sobre Sackmann; superficie y edad según docstrings. |
| Segundo saque (Nº 18) | Puntos de segundo = `svpt − 1stIn`, dobles faltas incluidas. Ataque = 1 − % ganado al segundo del rival. |
| Clutch (Nº 14) | Tiebreak 7-6, delta de break points vs saque propio, set decisivo; persistencia split-half. |
| Whiff / run value (Nº 16) | Definiciones del leaderboard oficial de Baseball Savant; medias ponderadas por lanzamientos. |
| Shrinkage | Estimación encogida hacia la media de liga con prior declarado (50 clutch, 300 segundo saque). |
| Exceso tras cambio (Nº 20) | Delta de dif. xG 15′ tras cambio (50–85′) menos delta de rejilla base por estado; no causal. |
| Trade-off 1er saque (Nº 21) | total = p·W1+(1−p)·W2; equilibrio con medias de liga; intra-jugador por temporadas. |
| Obs/esp sack (Nº 22) | Sacks observados / esperados por cubeta down×yardas. Proxy línea+QB, no bloqueo. |
| Leverage proxy (Nº 23) | Alta = inning 7+ y dif ≤2. NO es Leverage Index; xwOBA solo al contacto (caché BIP). |
| Acción defensiva (Nº 24) | Pressure+Interception+Clearance+Block+Tackle; Ball Recovery/falta aparte. xG bloqueado = xG de tiros Blocked (proxy). |
| Arquetipo ATP (Nº 25) | Cuartiles in-sample de ace%/resto (3,000+); residuo vs logística de ranking por 100 partidos. |
| Zona roja (Nº 26) | yardline_100≤20, pass/run REG; drive = fixed_drive que entra a ≤20. EPA de nflfastR. |
| Framing proxy (Nº 27) | Cuota de BIP en el borde por catcher (fielder_2, sin nombres). **No es framing**: 0 tomados en caché. |
| Estrictez arbitral (Nº 32) | Faltas/partido encogidas (prior 3) + residuo vs esperado leave-one-out por equipos. 1 partido sin árbitro en metadata. |
| RET / W/O (Nº 33) | RET entre empezados, W/O entre programados; retirado = perdedor registrado; sin causa médica en la fuente. |
| Two-minute (Nº 34) | half_seconds_remaining ≤120 en Q2/Q4; drill = Q4 perdiendo por 1–8; spikes/kneels contados aparte. |
| Sweet spot (Nº 35) | Ángulo 8–32° (Statcast); óptimo por tramo de EV con mín. 200 BIP/celda; condicional a bola en juego. |
| Espera de penal (Nº 36) | Segundos falta→tiro; PROXY de revisión/protesta. Sin eventos VAR en StatsBomb: no identifica VAR. |
| Residuo set decisivo (Nº 37) | Observado − esperado por logística de ranking (coef. 0.587) para el ganador del set previo; momentum + señal. |
| Primera posesión OT (Nº 38) | Equipo del primer drive ofensivo de la prórroga; PROXY: el pbp no trae moneda ni elección. |
| Obs/esp HR parque (Nº 39) | HR observados / esperados por celdas EV×ángulo de liga (in-sample); parque = home_team, sin clima. |
| Transición (Nº 40) | Tiro sin penal ≤10 s tras recuperación (posesión Regular Play/From Counter, equipo distinto a la anterior); asentado >15 s/no-recuperación. |
| Residuo break point (Nº 41) | Salvado/conversión menos % propio fuera de break points; encogido prior 200. Sin estado del juego en la fuente. |
| Modelo FG (Nº 42) | Logística propia distancia centrada 40 + cuadrado; bloqueado = fallo; exceso pateador encogido prior 50. |
| Tercera vuelta (Nº 43) | n_thruorder_pitcher al contacto (caché BIP); pareado lanzador-partido 1ª vs 3ª. Sin ponches/bases. |
| Calibración xG (Nº 44) | Deciles de igual n sin penales; SE binomial √(Σp(1−p)); Brier/log-loss vs tasa base; autogoles sin xG fuera. |
| Residuo superficie (Nº 45) | Victorias − esperadas por Elo general previo, por 100 partidos en la superficie; encogido prior 50; 2015 burn-in. |
| EV dos puntos (Nº 46) | EV en puntos: 2·P(2) vs P(XP) observada; NO win probability. P(2) por celda encogida prior 100. |
| Platoon (Nº 47) | Celdas stand×p_throws al contacto (caché BIP); ambidiestro observable = 30+ BIP por stand, proxy sin campo en fuente. |
| Reinicios (Nº 48) | xG neto 15 s por pass.type, al reinicio más reciente; meta por longitud; residuo equipo prior 200. |
| Tiebreak esperado (Nº 49) | DP exacta con p(punto) saque/resto encogidos, promedia primer sacador (ausente); margen del paréntesis; sin mini-breaks. |
| Valor despeje (Nº 50) | Neto de campo por posición rival siguiente; EV ir vs despeje empírico, territorio propio neutral; EP ≠ WP. |
| Spray/alineación (Nº 51) | Ángulo hc_x/hc_y, pull>15°; if_fielding_alignment categórica; caché 2026, sin pre/post shift; condicional a contacto. |
| Estado marcador (Nº 56) | Exposición minutos-equipo por diferencial (segmentos entre goles); tiros sin penal, tanda excluida; prórroga seleccionada. |
| Residuo H2H (Nº 57) | Victorias − esperadas por Elo general previo por pareja; ruido binomial Σ p(1−p); split-half reuniones alternas. |
| Garbage time (Nº 58) | WP en posesión ≤5% o ≥95% (nflfastR); scrimmage sin spikes/kneels; cuota yardas QB en garbage. |
| Consistencia EV (Nº 59) | Percentiles EV por bateador al contacto; split-half BIP alternos 2026; predicción cruzada de xwOBA. |
| Directness (Nº 68) | Mediana avance/max(duración,1), posesiones 3+ s inicio x<80; duración primer–último evento con balón. Supervivencia declarada. |
| Carga ATP (Nº 69) | Previa 7/14 por diferencia de tourney_date (inicio de torneo, NO fecha exacta: proxy); carga/minutos en torneo exactos; residuo vs Elo. |
| Goal-line (Nº 70) | yardline_100≤3 run/pass REG sin kneel/spike; sin personnel en pbp/FTN: backfield/box/sneak FTN = proxy. |
| Popup (Nº 71) | bb_type=popup de Savant sobre BIP (proxy infield fly, sin etiqueta oficial); split-half alterno; condicional a contacto. |
| Último tercio (Nº 72) | Primer cruce x>=80 por posesión (punto con balón o end_location); canal por tercios de y; xG sin penal tras la entrada; nace-en-tercio aparte. |
| Bajo techo ATP (Nº 73) | SIN campo venue/indoor en Sackmann: proxy por listas de nombres de torneo, solo dura; no listado excluido (Shanghai/Davis/carpet fuera). |
| Blitz NFL (Nº 74) | FTN n_blitzers/n_pass_rushers (charting, no personnel/shift); residuo EPA vs celda down×distancia; anomalías de rango excluidas. |
| Velocidad/EV MLB (Nº 75) | Bandas release_speed sobre BIP; pendiente OLS EV~velocidad por bateador; caché sin secuencia: tunneling imposible, rotulado. |
| Corte | Última fecha de datos incluida; 2026 NFL/MLB y ATP 2026 son parciales y se rotulan así. |

## Fuentes y licencias

- **StatsBomb open data** — https://github.com/statsbomb/open-data —
  uso no comercial con atribución. En cada página de fútbol: «Data: StatsBomb open data».
- **nflverse/nflfastR** — datos abiertos (play-by-play + players).
- **Baseball Savant/Statcast (MLB)** — con atribución; el CSV de Search
  corta en 25,000 filas/petición (verificado wave 5).
- **Jeff Sackmann / Tennis Abstract** — CC BY-NC-SA 4.0 (atribución, no
  comercial, compartir igual). Original con 404 en wave 3: se usa el
  espejo de archivo declarado en cada JSON (`sources_used`).
- **FastF1** — no oficial; sin números publicados (bloqueo abajo).
- Ningún dato de pago; nada de odds (términos no aclarados).

## Bloqueos (metodología rotulada, cero números inventados)

- **F1**: cuenta gratuita creada y verificada; falta inyectar credenciales
  desde Secure Vault por flujo aprobado o autenticar interactivamente
  (`f1/README.md`). La página Nº 12 es método + simulador ilustrativo.
- **NBA**: `stats.nba.com` no responde desde esta red (`nba/README.md`).
- **Posición del restador (tenis)**: Sackmann no trae tracking; la Nº 18
  mide resultado del punto y declara el hueco.
- **Odds/apuestas**: términos no aclarados; sin pieza.
- **Bloqueos/presión NFL y ponches MLB**: charting de pago / fuera de la
  caché BIP; las Nº 22–23 usan proxies rotulados, sin afirmar lo que falta.
- **Framing MLB**: la caché BIP no trae lanzamientos tomados (0/124,611);
  la Nº 27 es proxy de localización/contacto rotulado, persistencia r=0.076.
  Framing real exige descargar todos los lanzamientos (pieza pendiente).
- Notebooks de lectura (waves 7–10): `notebooks/README.md` (índice) + 16 `.ipynb`
  sobre los JSON; la fuente de verdad sigue siendo cada script.
