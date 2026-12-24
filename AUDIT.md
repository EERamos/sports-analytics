# AUDIT, sports-analytics

Fecha de corte: 2026-12-13. Todo local; sin push (lo hace el coordinador).
Sin gasto: solo datos abiertos/gratuitos. Sin publicación social.

## Pieza 1: final Mundial 2022 (xG)
- Fuente: StatsBomb open data, https://github.com/statsbomb/open-data
  (uso no comercial, con atribución en sitio, README y aquí).
  Data: StatsBomb open data.
- Ruta: `matches/43/106.json` (competición 43, temporada 106) → stage
  "Final" → **match_id 3869685**, 2022-12-18, Lusail, marcador registrado 3–3.
- Eventos: `events/3869685.json`. Tiros = eventos Shot periodos 1–4.
  **Hallazgo de auditoría:** el periodo 5 es la tanda de penales y viene
  como eventos Shot; incluirla inflaba goles a 7–5. Se excluye de los
  totales y se reporta aparte (`shootout` en el JSON): Argentina 4–2.
- Resultados: Argentina 20 tiros, 2.76 xG, 3 goles, xG/tiro 0.138,
  1 penal (0.78 xG), xG sin penales 1.98, al arco 10.
  Francia 10 tiros, 2.27 xG, 3 goles, xG/tiro 0.227, 2 penales (1.57 xG),
  xG sin penales 0.71, al arco 5. Primer tiro francés: minuto 67.
  Mejores ocasiones: tres penales a 0.783; mejor en juego abierto Messi
  107' 0.488 (gol); Kolo Muani 122' 0.278 (atajado).
- Comando: `python3 football/src/wc2022_final_xg.py` →
  `docs/data/wc2022_final.json` + PNG local en `football/outputs/`
  (**gitignored**: el snapshot de GitHub solo acepta texto; el sitio dibuja
  el mapa en SVG del lado del cliente).

## Pieza 2: torneo completo Argentina/Francia
- 13 partidos únicos (7+7, final compartida), tandas excluidas.
- Argentina 13.94 xG a favor / 4.24 en contra, 15 goles.
  Francia 11.82 / 9.45, 16 goles.
- Messi 32 tiros, 6.03 xG (sin penales 2.12; 5 penales), 7 goles.
  Mbappé 31 tiros, 4.23 xG (sin penales 2.67), 8 goles (+3.77 sobre xG).
  Giroud 3.04 xG / 4 goles; Lautaro 2.12 xG / 0 goles; Julián Álvarez
  1.91 xG / 4 goles.
- Comando: `python3 football/src/wc2022_tournament_xg.py` →
  `docs/data/wc2022_tournament.json`.

## F1 (FastF1): intentado, bloqueado por autenticación
- `.venv` con FastF1 3.10.0 (gitignored, igual que `.fastf1_cache/`).
- Bahrain 2024 y 2023: "Failed to authenticate with Formula 1 account...
  Failed to load timing data"; `session.laps` → DataNotLoadedError.
- Método implementado en `f1/src/corrected_pace.py` (vueltas limpias,
  corrección combustible 0.03 s/vuelta, regresión por compuesto/edad);
  el CLI sale con código 2 y mensaje claro sin datos. **Cero números F1
  publicados.** Desbloqueo: cuenta F1 gratuita de Eduardo vía flujo seguro.

## Tests ejecutados (todos PASS)
- `python3 tests/test_wc2022_final.py`, tiros > 0, xG ∈ [0,1],
  ubicaciones en cancha 120×80, goles 3–3 y tanda 4–2 desde los datos,
  resumen y tiradores recalculados de forma independiente.
- `python3 tests/test_wc2022_tournament.py`, cobertura 13 partidos/7 por
  equipo, goles conocidos Messi 7 / Mbappé 8, goles por equipo = marcadores.
- `node --check docs/app.js` OK. Servidor local: `/` y JSON → HTTP 200.
  IDs referenciados en JS presentes en HTML (salvo cursor/overlay del
  gráfico, creados dinámicamente). Cifras duras del HTML contrastadas
  contra los JSON.
- Sin captura visual: no hay Chrome/Chromium en la VM (impeccable shot lo
  confirmó); revisión visual pendiente del coordinador/Eduardo.

## Límites
- El xG es el modelo de StatsBomb, no propio; cada penal vale 0.78 xG y
  sesga totales (por eso se reporta xG sin penales).
- "Ocasión clara" = xG ≥ 0.30, umbral editorial declarado (ARG 3, FRA 2).
- Cobertura open data: solo competiciones liberadas por StatsBomb.
- El xG no mide dominio sin tiro ni tandas de penales.
- F1: corrección de combustible aproximada y sin corrección de tráfico.

## Reproducir
```bash
python3 football/src/wc2022_final_xg.py
python3 football/src/wc2022_tournament_xg.py
python3 tests/test_wc2022_final.py && python3 tests/test_wc2022_tournament.py
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 2 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social, sin datos fabricados. F1: ver sección propia.

## Pieza 3: red de pases y progresión (fútbol, StatsBomb)
- Fuente: StatsBomb open data (no comercial, con atribución en sitio,
  README y aquí). Final match_id 3869685 + 13 partidos ARG/FRA del torneo.
- Comando: `python3 football/src/wc2022_pass_network.py` →
  `docs/data/wc2022_pass_network.json` (994 pases completados de la final,
  pase a pase; el sitio agrega la red con filtros equipo/periodo/enlace).
- Definiciones propias declaradas: pase progresivo = completado de juego
  abierto que avanza ≥10 unidades (cancha 120×80); conducción progresiva
  ≥10; posición media = inicio de pases dados + puntos de recepción.
- Final: ARG 560 completados (80.8%), 155 pases progresivos, 42
  conducciones progresivas, 34 entradas al último tercio por pase.
  FRA 434 (76.1%), 113, 58, 33. Par top ARG Otamendi→Romero 18;
  FRA Varane→Upamecano 16. Enzo Fernández 79 dados/84 recibidos.
  Por periodo: 1T ARG 265–FRA 162 completados; 2T FRA 208–ARG 164.
- Torneo (7 partidos c/u): ARG 3,939 completados, 1,249 acciones
  progresivas (178.4/partido), 249 entradas último tercio.
  FRA 3,291, 1,133 (161.9), 265. Líder acciones progresivas: Otamendi 192
  (152 pases + 40 conducciones), ojo: progresar desde el área propia
  cuenta igual con esta definición; se compensa mostrando entradas al
  último tercio (líder Enzo Fernández 44, Tchouaméni 43).

## Pieza 4: NFL EPA por dropback (nflverse)
- Fuente: nflverse open data, release `pbp`
  (play_by_play_2026.csv.gz, 13.6 MB) + release `players` para nombres.
  Descarga directa equivalente a nflreadpy; caché en `nfl/cache/`
  (gitignored). EPA/CPOE son modelos de nflfastR, no propios.
- Comando: `python3 nfl/src/nfl_qb_epa.py --season 2026` →
  `docs/data/nfl_qb_epa.json`.
- Cobertura honesta: temporada 2026 **en curso**, semanas 1–14,
  194 partidos, 2026-09-09 a 2026-12-10 (último partido en los datos).
- Dropback = qb_dropback con pasador + scrambles atribuidos al QB que
  corre (en los datos el scramble no trae pasador); sin spikes/kneels.
  Incluye sacks e intercepciones.
- **Refresco del 24 dic 2026 (semana 15, 224 partidos):** Purdy +0.330 (433 db), Josh Allen +0.187, Burrow +0.176, Goff +0.174, Prescott +0.166.
  Sin scrambles y con `qb_epa`, el segundo sería Goff (+0.189) y Allen, quinto: la página cuenta scrambles y usa `epa`. Lo de abajo es el corte del 13 dic.
- QBs ≥200 dropbacks (29): 1º Brock Purdy (SF) +0.346 EPA/db, 363 db,
  27 TD/5 INT, CPOE +7.0. 2º Joe Burrow +0.203 (CPOE +7.9). Mahomes
  +0.184, Goff +0.177, Prescott +0.167. Último Daniel Jones −0.195.
  Muestra corta destacada: Lamar Jackson +0.316 con 112 db.
- Equipos (EPA/jugada pass/run): mejor ofensiva SF +0.196; mejor defensa
  KC −0.086 permitido; peor diferencia LAC −0.200.
- Cuarto down: 4ª y 1 se va 72.3% y convierte 67.2% (156/232);
  4ª y 2 se va 37.8% y convierte 60.0%; 4ª y 5+ se va 7.9%.
- Límite: sin ajuste por rival/contexto; EPA de QB mezcla QB, línea y
  esquema. Se declara en la página.

## Pieza 5: MLB exit velocity (Statcast)
- Fuente: Baseball Savant / Statcast (MLB), CSV público de Statcast
  Search, la misma fuente que consulta pybaseball; se pidió directo
  para no depender de la librería. Temporada regular 2026 completa.
- Comando: `python3 mlb/src/mlb_exit_velocity.py --season 2026` →
  `docs/data/mlb_exit_velocity.json`. Descarga por ventanas de medio mes
  (15 peticiones, 3 en paralelo; caché comprimida en `mlb/cache/`,
  gitignored). Primera ejecución ~95 s + reintento de ventanas; con
  caché, segundos.
- **Bug encontrado y corregido en auditoría:** las ventanas con fechas
  inexistentes (31 abr/jun/sep) devolvían 1 fila de error y se perdían
  tres medios meses (total parcial 95,047 BBE, último partido 15 sep).
  Corregido con `calendar.monthrange`; total final correcto abajo.
- Resultado: 123,430 bolas en juego con EV registrada (excluye sac_bunt
  y EV ausente), 2026-03-25 a 2026-09-27, 2,429 partidos. EV media
  88.3 mph, hard-hit 38.9%, barrels 7.7%, AVG en juego .326, SLG .535.
  EV máxima 119.0 mph (Oneil Cruz, doble, 2026-04-16).
- Tramos: 90–95 mph AVG .242/SLG .313; 95–100 .351/.574;
  100–105 .528/1.070; 105–110 .670/1.494; 110+ .775/1.758 (HR 25.0%).
- Ángulo en batazos duros (95+): 25–35° SLG 2.171, HR 47.7%;
  <0° SLG .286; 35°+ AVG .176.
- Bateadores ≥250 BBE: mayor EV media James Wood 95.4 mph (337 BBE);
  Elly De La Cruz 94.7; Yordan Alvarez 94.4 (máx 118.5).
- **Validación cruzada:** las filas descargadas (124,611) igualan
  exactamente la suma de `attempts` del leaderboard Statcast de Savant
  2026 (min=1); la diferencia con nuestros 123,430 BBE son sac_bunt y
  EV ausente, excluidos por definición. EV media de Wood/Alvarez
  coincide con el leaderboard (95.4/94.4); BBE difiere en 1–2 por la
  misma exclusión.

## NBA (nba_api): intentado, bloqueado por red
- nba_api 1.12.0 en entorno temporal: `ShotChartDetail` 2025-26 →
  ReadTimeout contra stats.nba.com (20 s). Endpoint directo con
  cabeceras de navegador: timeout (25 s). Bloqueo conocido a IPs de nube.
- Sin números NBA publicados; se pivotó a NFL según lo previsto.
  Detalle y método previsto en `nba/README.md`.

## F1 (FastF1): cuenta creada, falta inyección de credenciales
- Cuenta F1 gratuita creada y email verificado por Eduardo; contraseña
  en Secure Vault. En la sesión del agente: `F1_USERNAME`/`F1_PASSWORD`
  **ausentes** del entorno y **sin token almacenado** de FastF1
  (verificado por booleanos, sin imprimir secretos). No hay flujo
  aprobado para extraer la contraseña del vault a este proceso, y no se
  extrajo ningún token/contraseña a archivos, chat o repo.
- Paso exacto restante: inyectar `F1_USERNAME`/`F1_PASSWORD`
  transitoriamente desde Secure Vault en el entorno del proceso, o
  `.venv/bin/python -m fastf1 auth f1tv --authenticate`; después
  `.venv/bin/python f1/src/corrected_pace.py <año> <GP> --export`
  (nuevo: escribe `docs/data/f1_corrected_pace.json` con sensibilidad de
  combustible 0.02/0.03/0.04 solo si la sesión carga; verificado que sin
  datos no se genera JSON). **Cero números F1 publicados en wave 2.**

## Sitio wave 2
- Nuevas páginas con el mismo diseño editorial (Fraunces/Newsreader/
  IBM Plex Mono, papel/tinta, un acento): `docs/pases.html` (+`pases.js`),
  `docs/nfl.html` (+`nfl.js`), `docs/mlb.html` (+`mlb.js`); navegación
  común y tarjetas "Más análisis" en `docs/index.html`; CSS extendido en
  `docs/style.css`. Interactivo: filtros/sliders, SVG con tooltip y foco
  por teclado, tablas ordenables, responsive.
- Cifras duras del HTML contrastadas contra los JSON generados.

## Tests ejecutados wave 2 (todos PASS)
- `python3 tests/test_wc2022_pass_network.py`, red recalculada pase a
  pase (nodos, aristas, posiciones medias), totales conocidos 560/434.
- `python3 tests/test_nfl_qb_epa.py`, cobertura semanas 1–14/194
  partidos, EPA/db consistente, titulares Purdy/Burrow/Jones, 32 equipos,
  cuarto down suma.
- `python3 tests/test_mlb_exit_velocity.py`, tramos suman 123,430,
  AVG/SLG recalculados, ángulo, titulares Wood/119.0.
- Tests wave 1 siguen pasando. `node --check` OK en app/pases/nfl/mlb.js.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Reproducir wave 2
```bash
python3 football/src/wc2022_pass_network.py
python3 nfl/src/nfl_qb_epa.py --season 2026
python3 mlb/src/mlb_exit_velocity.py --season 2026
for t in tests/test_*.py; do python3 "$t"; done
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 3 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social, sin datos fabricados. F1 y NBA siguen bloqueados
(credenciales / red, ver waves 1–2); sin números de ninguno de los dos.

## Pieza 6: Elo ATP + saque/resto (tenis, Sackmann)
- Licencia verificada en el README del dataset: **CC BY-NC-SA 4.0**
  (atribución, no comercial, compartir igual), Jeff Sackmann / Tennis
  Abstract. Atribución visible en sitio, README y aquí.
- **Hallazgo:** el repo original `github.com/JeffSackmann/tennis_atp`
  respondía **404** al ejecutar (raw y API). El script intenta primero
  el original y cae al espejo de archivo
  `Aneeshers/tennis-sackmann-archive` (snapshot de junio de 2026 del
  upstream, misma licencia; la fuente usada queda en el JSON).
- Comando: `python3 tennis/src/atp_elo_serve_return.py` →
  `docs/data/atp_elo.json` (caché en `tennis/cache/`, gitignored).
- Cobertura: 31,860 partidos tour-level 2015–2026, 205 walkovers
  excluidos; **corte 2026-05-25** (último tourney_date; foto de ese
  momento, no ranking actual, declarado en la página).
- Método propio: Elo inicio 1500, K=32; Elo por superficie separado.
  Saque/resto últimos 365 días de datos, mín. 800+800 puntos (126
  jugadores).
- Resultados: Sinner Elo 2250 (83–8 en ventana), Alcaraz 2172,
  Zverev 2004, Djokovic 1994. Arcilla: Alcaraz 2038. Hierba: Djokovic
  1899 (muestras chicas, declarado). Sinner Nº 1 en saque (72.6%,
  5,940 puntos) y resto (42.2%, 6,598) a la vez.
- Validación walk-forward 2025–2026 (n=3,649, ambos con 10+ partidos
  previos): Brier 0.220, log-loss 0.631, acierto del favorito 64.4%
  vs 64.0% del baseline «gana el de mejor ranking ATP».

## Pieza 7: xT de rejilla (fútbol, StatsBomb Mundial 2022)
- Fuente: StatsBomb open data (no comercial, con atribución). Los 64
  partidos; eventos cacheados en `football/cache/` (gitignored).
- Comando: `python3 football/src/wc2022_xt.py` → `docs/data/wc2022_xt.json`.
- Método propio: rejilla 16×12; xT = p_tiro·p_gol + p_mov·T·xT por
  iteración a 1e-7 (convergió en 84 iteraciones). **Bug de diseño
  detectado y corregido:** sin término de pérdida (denominador solo
  tiros+movimientos exitosos) el mapa salía plano (~0.108 en campo
  propio, porque toda cadena terminaba en tiro); con todas las
  acciones en el denominador y pérdida = valor 0, el gradiente es
  0.004 → 0.087 de media por columna, celda central frente a portería
  0.35. Tiros 1,430 (sin penales), goles 152, movimientos 110,110.
- Resultados: xT positivo por partido Alemania 3.73 (3 partidos),
  Brasil 2.98, España 2.71, Francia 2.52, Argentina 2.23. Jugadores
  (mín. 200 movimientos): Griezmann 3.80, Messi 3.13, Mbappé 2.90;
  por 100 movimientos Raphinha 0.98, De Bruyne 0.88. Final: Argentina
  2.29 xT positivo vs Francia 1.86.
- Límites: un torneo para 192 celdas, sin suavizado; xT positivo suma
  solo deltas > 0 (neto también exportado y mostrado).

## Pieza 8: modelo de 4º down (NFL, nflverse 2021–2026)
- Fuente: nflverse open data, releases `pbp` 2021–2026 (descarga
  directa; 2026 en curso semanas 1–14, último partido 2026-12-10).
- Comando: `python3 nfl/src/nfl_fourth_down.py` →
  `docs/data/nfl_fourth_down.json` (caché en `nfl/cache/`).
- Modelo propio en EP: EP1(y) = ep medio de nflfastR en 1º y 10
  suavizado ±3 yardas; p(convertir) logística propia (4,461 intentos:
  p(1)=0.653 vs empírico 0.680, p(5)=0.486 vs 0.484); p(gol de campo)
  logística (6,169 intentos: 30 yd 0.957, 55 yd 0.640); valor del
  despeje empírico por franjas de 5 yardas (desde la propia 20:
  −1.43 EP). Supuestos declarados en script y página (ganancia exacta
  al convertir; media de liga sin ajuste por equipo/rival; no es
  modelo de WP).
- Contexto neutral (cuartos 1–3 o 4º >10 min, marcador −16..+16,
  yardline 15–85, 1–10 por avanzar): 9,767 decisiones. Modelo pide ir
  49.9%, equipos van 18.4%; cuando el modelo dice ir, van 32.8%;
  cuando dice patear, van 4.0%. EP dejado medio 0.138/decisión
  (2021: 0.153 → 2026: 0.126).
- Equipos 2024–2026 (menos EP dejado): DAL 0.072, IND 0.076, ATL
  0.085; más: LA 0.187 (va mucho pero también cuando no debe), SF
  0.177, LAC 0.163.
- Mapa: en medio campo ir hasta 4ª y 7; dentro de la 45 rival
  despejar nunca es óptimo; 4ª y 1 óptimo ir en todo el dominio.

## Sitio wave 3
- Nuevas páginas mismo diseño editorial: `docs/tenis.html` (+`tenis.js`,
  barras por superficie, dispersión saque/resto, calculadora Elo,
  tabla ordenable), `docs/xt.html` (+`xt.js`, mapa de calor SVG con
  tooltip/foco, barras y tabla), `docs/cuarto-down.html`
  (+`cuarto-down.js`, mapa de decisión, ingredientes, temporadas,
  tabla). Navegación común actualizada en las 7 páginas y 3 tarjetas
  nuevas en `docs/index.html`. Cifras duras del HTML contrastadas
  contra los JSON (incl. corrección: medio campo ir hasta 4ª y 7,
  no y 10).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 3 (todos PASS)
- `python3 tests/test_atp_elo.py`, licencia/corte, ranking ordenado,
  Sinner/Alcaraz, saque-resto consistente, validación > baseline.
- `python3 tests/test_wc2022_xt.py`, 64 partidos, rejilla 16×12,
  gradiente creciente por columna, conteos suman, Alemania/Griezmann.
- `python3 tests/test_nfl_fourth_down.py`, cobertura 2021–2026,
  componentes sanos, best = máximo en cada celda, titular de
  comportamiento, 32 equipos.
- Tests waves 1–2 siguen pasando (suite completa abajo).
- `node --check` OK en los 7 JS. Servidor local: páginas y JSON
  nuevos → HTTP 200; IDs referenciados en JS presentes en HTML.

## Reproducir wave 3
```bash
python3 tennis/src/atp_elo_serve_return.py
python3 football/src/wc2022_xt.py
python3 nfl/src/nfl_fourth_down.py
for t in tests/test_*.py; do python3 "$t"; done
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 4 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social, sin datos fabricados. F1 y NBA siguen bloqueados.

## Pieza 9: presión (PPDA) y definición (fútbol, StatsBomb WC2022)
- Fuente: StatsBomb open data (no comercial, con atribución). 64 partidos,
  eventos de la caché local.
- Comando: `python3 football/src/wc2022_pressing_finishing.py` →
  `docs/data/wc2022_pressing.json`.
- PPDA propio declarado: pases rivales en su 60% defensivo (x<=72) /
  acciones defensivas propias en esa zona (x>=48): entradas +
  intercepciones + faltas + bloqueos. Presión StatsBomb aparte;
  recuperación alta x>=80 con tiro en <=15 s en la misma posesión
  (incluye segundas jugadas: 1,571 rec., 498 con tiro, 54 con gol).
- Resultados: PPDA México 8.79, España 8.85, Ecuador 9.39; Costa Rica
  24.30, Catar 23.15. Argentina 12.24, Francia 15.14. Presiones/partido:
  Japón 173.0, Marruecos 155.0 (solo 17.3% en último tercio; Alemania
  43.8%). Corr. PPDA-diferencia xG/partido −0.46; PPDA-compleción rival
  en zona +0.813.
- Definición sin penales (1,430 tiros, 152 goles): Países Bajos 10g vs
  4.99 xG (+5.01, z=2.59, percentil MC 99.5), Inglaterra +4.83, Portugal
  +4.25, España +4.03 (6 goles tras recuperación alta con tiro);
  Brasil −2.72, Bélgica −2.69. Mbappé en juego abierto 6g vs 2.67 xG.
  Percentil: Monte Carlo 20,000 réplicas, semilla 20221218, tiros
  independientes p=xG (supuesto declarado); sd Poisson-binomial.
- Límite: 3–7 partidos/equipo, sin ajuste por rival/marcador/minuto.

## Pieza 10: edad y superficie (tenis ATP, Sackmann CC BY-NC-SA 4.0)
- Comando: `python3 tennis/src/atp_age_surface.py` →
  `docs/data/atp_age_surface.json`. 31,860 partidos, corte 2026-05-25.
- Curva por edad cumplida con Elo previo (mín. 10 partidos previos):
  residuo victoria−esperado +0.0935 a los 18, +0.036 a los 22, ~0 a los
  27–29, −0.061 a los 36. Saque 66.3% a los 38 vs resto 34.7% (36.7% a
  los 24): el resto envejece, el saque no. Supervivencia declarada:
  Elo medio 1725 a los 38 (20 jugadores) > 1632 a los 27 (213).
- Edad del pico (200+ partidos, n=110): mediana 28.2, IQR 25.4–30.9,
  47.3% entre 23 y 28. Sinner pico 2281 a los 24.7 (censurado por corte),
  Alcaraz 2228 a los 22.8, Djokovic 2210 a los 36.4.
- Especialistas = sobre-rendimiento en superficie menos general, /100
  partidos (mín. 40, activos): arcilla Darderi +15.0 / Mannarino −26.5;
  dura Darderi −21.6 (el espejo); hierba Bublik +16.4 (solo 27
  cualificados). Se descartó Elo_superficie−Elo_general por rezago del
  rating por superficie (detectado en auditoría: Sinner «−255 en arcilla»).

## Pieza 11: edad del QB (NFL, nflverse 2021–2026)
- Comando: `python3 nfl/src/nfl_qb_aging.py` → `docs/data/nfl_qb_aging.json`.
  116,291 dropbacks REG, 1,553 partidos, 2021-09-09 a 2026-12-10
  (2026 en curso); edad exacta al partido; 0 dropbacks sin nacimiento.
- Transversal (supervivencia declarada): EPA/db −0.060 a los 22, +0.062
  a los 26, +0.098 a los 30, +0.133 a los 44 (847 db, un solo QB).
  Scramble 6.3% a los 22 → 1.6% a los 37; sack 8.3% → 5.4%.
- Intra-QB (temporadas consecutivas 200+ db): salto a los 23
  +0.119 EPA/db (7 pares); resto ruido ~0. Edad mediana del mejor año
  27.8 (35 QBs con 3+ temporadas cualificadas).
- Extra draft: ronda 1 +0.051 (72,582 db), ronda 7 +0.100 (Purdy y poco
  más), sin draft −0.106 (5,995 db, 65 QBs).

## Pieza 12: F1 método + simulador ilustrativo (SIN datos F1)
- Página `docs/f1-ritmo.html` + `f1-ritmo.js`: explica el método y un
  simulador con entradas del lector, rotulado «Ilustrativo, sin datos
  de F1» en aviso, gráfico y metodología. Cero números F1 reales.
- **Bug encontrado y corregido en auditoría:** la corrección de
  combustible sumaba el efecto (`+0.03 x vueltas restantes`) en vez de
  restarlo, duplicándolo. Corregido en `f1/src/corrected_pace.py` y en
  el simulador; nunca se publicaron números F1, nada que retirar.
- Mejora: efecto piloto y degradación por compuesto se estiman
  alternando (antes el intercepto del compuesto contaminaba la mediana
  por piloto). Identificación requiere solape de compuestos.
  Verificado con datos sintéticos (`tests/test_f1_corrected_pace.py`,
  rotulados ilustrativos): recupera brecha verdadera de 0.4 s.
- Bloqueo sin cambio: falta inyectar credenciales F1 desde Secure Vault
  por flujo aprobado o autenticar interactivamente (ver `f1/README.md`).

## Polish wave 4 (las 11 páginas)
- Navegación agrupada por deporte (`details/summary`, sin JS para abrir;
  `docs/common.js` cierra grupos con click fuera/Escape y hace las
  tablas ordenables por teclado con `aria-sort`).
- Skip link a `#contenido`, `theme-color`, Open Graph desde título/
  descripción de cada página, foco visible global, objetivos táctiles
  ≥44px, `prefers-reduced-motion` apaga animación/transiciones,
  animación de entrada sobria (rise), barras con transición, tarjetas
  con subrayado al hover/focus, sombras editoriales, móvil (nav en
  columna, tipografía fluida, tablas con scroll) y hoja de impresión.
- Puntos SVG de tooltip: `role="button"` → `role="img"` (no accionan);
  errores de carga de JSON visibles en xT y 4º down (antes silenciosos).
- Contraste calculado: tinta/papel 15.6:1, tinta suave 8.5:1, acento
  5.1:1. Sin captura visual (sin Chrome/Chromium en la VM); revisión
  visual pendiente del coordinador/Eduardo.
- 4 tarjetas nuevas en `docs/index.html` («Más análisis»).

## Tests ejecutados wave 4 (todos PASS)
- `python3 tests/test_wc2022_pressing.py`, 32 equipos, totales
  1,430/152, PPDA recalculado, titulares México/Costa Rica/Países Bajos.
- `python3 tests/test_atp_age_surface.py`, residuo joven/veterano,
  saque vs resto, pico 28.2, espejo Darderi.
- `python3 tests/test_nfl_qb_aging.py`, cobertura, scramble por edad,
  salto intra-QB a los 23, draft.
- `python3 tests/test_f1_corrected_pace.py`, sintético: brecha 0.4 s
  recuperada, signo de combustible.
- Suite completa waves 1–4 + `node --check` en los 12 JS (incl.
  `common.js`); servidor local: 11 páginas y JSON nuevos → HTTP 200;
  IDs JS presentes en HTML; enlaces internos existentes.

## Reproducir wave 4
```bash
python3 football/src/wc2022_pressing_finishing.py
python3 tennis/src/atp_age_surface.py
python3 nfl/src/nfl_qb_aging.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 5 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social (3 borradores en `content/drafts/wave5-*.md`), sin
datos fabricados. F1 sigue bloqueado por credenciales (cero números F1;
método/simulador ilustrativo de wave 4 sin cambios), NBA por red, y no
hay pieza de odds (términos no aclarados).

## Pieza 13: porteros y PSxG propio (fútbol, StatsBomb WC2022)
- Fuente: StatsBomb open data (no comercial, con atribución). 64 partidos,
  eventos de la caché local. StatsBomb no publica PSxG en open data.
- Comando: `python3 football/src/wc2022_goalkeepers.py` →
  `docs/data/wc2022_goalkeepers.json`.
- Definición: tiro al arco (Goal/Saved/Saved to Post) sin penal, periodos
  1–4: 486 tiros, 152 goles (31.3%). Penales (23, 17 goles) y tandas
  excluidos y declarados, por eso Dibu Martínez sale −1.24 y Bounou −0.10.
- **Fuga detectada y corregida en auditoría:** en tiros parados,
  `end_location` es el punto de la atajada (x media 117.3) y no el cruce
  de línea (120.0 en goles); usar |y destino − y portero| crudo daba
  Brier 0.077 (demasiado bueno: predecía la parada por construcción).
  Corrección: proyectar la trayectoria tiro→end_location en línea recta
  hasta x=120 y usar esa colocación (y, z). Tras corregir: Brier 5-fold
  por partido 0.133 / log-loss 0.445 vs 0.174/0.525 solo-xG pre-tiro y
  0.215/0.621 tasa base. Coeficientes estandarizados: logit(xG) +0.97,
  |y−centro| +0.90, z −0.73, distancia al portero +0.43, distancia −0.67.
- Resultados: Livaković +2.36 goles evitados (30 al arco, PSxG 8.36, 6
  encajados), Noppert +1.77, Epassy +1.76, Lloris +1.65, Gonda +1.43;
  Keylor Navas enfrentó el mayor PSxG (10.38, 21 tiros, 3 partidos) con
  +0.38 pese a 52.4% de paradas. Peores: Hosseini −2.12, Ward −1.85.
  Equipos: Argentina 1.57 tiros al arco permitidos/partido, Serbia 8.00.
- Límite: modelo ajustado con 486 tiros de un torneo; sin velocidad del
  tiro ni desvíos; 3–7 partidos por portero.

## Pieza 14: clutch ATP (tenis, Sackmann CC BY-NC-SA 4.0)
- Comando: `python3 tennis/src/atp_clutch.py` → `docs/data/atp_clutch.json`.
  31,860 partidos 2015–2026, walkovers fuera, corte 2026-05-25.
  15,239 tiebreaks (set 7-6/6-7), 10,357 sets decisivos.
- Resultados: tiebreak Djokovic 67.4% (178/264, mín. 60), Federer 66.0%
  (ventana parcial), Mensik 65.4% (53/81), Sinner 65.1%; set decisivo Alcaraz 72.4% (71/98,
  mín. 40), Djokovic 70.5%; BP salvados Karlovic 73.5% con delta vs su
  saque +0.000 (es el saque); mayor delta con 500+ enfrentados: Gaston
  +2.9 pts (salva 61.1%, saque 58.2%). Liga: salva 61.1% de BP, saque 63.7%.
- Persistencia split-half (mitades de la ventana): tiebreak r=0.16
  (65 jugadores), delta BP r=0.18 (107), set decisivo r=0.34 (68).
- Límite: sin ajuste por rival/superficie; el dataset no da puntos del
  tiebreak; shrinkage (prior 50) incluido en el JSON.

## Pieza 15: edad del RB (NFL, nflverse 2021–2026)
- Comando: `python3 nfl/src/nfl_rb_aging.py` → `docs/data/nfl_rb_aging.json`.
  67,997 acarreos REG de RB (position_group=RB, sin kneels), 2021-09-09 a
  2026-12-10 (2026 en curso); excluidos 10,411 acarreos QB, 2,418 WR, 557 TE.
- Resultados: EPA/acarreo −0.062 a los 21, −0.016 a los 27, −0.054 a los
  28, −0.080 a los 32; explosivo 10.5% (22) → 8.5% (28); stuff 16.6%
  (27) → 19.0% (32). Edad mediana de la mejor temporada 25.2 (30 RB con
  3+ temporadas de 150+; QB era 27.8). Mejor temporada Gibbs 2024 +0.158
  (250 acarreos, 5.65 yd/acarreo); peor Jeanty 2025 −0.163 (267).
- Intra-RB (consecutivas 150+): al cumplir 23, −0.090 (8 pares); a los
  28, −0.025 (9 pares); resto ruido. Carga previa acumulada vs EPA de la
  temporada: r=+0.13 (selección declarada, no causal).
- Límite: sin ajuste por línea ofensiva ni rival; supervivencia declarada
  (repunte a los 30 = solo quedan los buenos).

## Pieza 16: arsenal y whiff (MLB 2026, Statcast)
- **Hallazgo de acceso:** Statcast Search corta el CSV en 25,000 filas por
  petición (verificado: 1–7 sep 2026 devuelve exactamente 25,000 filas);
  la caché pitch-by-pitch existente solo trae bolas en juego. Se usa el
  leaderboard oficial `pitch-arsenal-stats` (min=1): 3,738 filas
  lanzador×tipo, 711,586 lanzamientos, temporada regular 2026 completa.
  Caché `mlb/cache/pitch_arsenal_2026.csv` (gitignored).
- Comando: `python3 mlb/src/mlb_pitch_arsenal.py` →
  `docs/data/mlb_pitch_arsenal.json`. Cruce EV/xwOBA permitidos desde la
  caché de bolas en juego por id de lanzador (en esa caché `player_name`
  es el bateador; verificado 1 nombre por bateador, ~15 por lanzador).
- Resultados: whiff máximo (mín. 300 del tipo) slider de Mason Miller
  56.3% (571); por tipo splitter 34.4% whiff con 3.2% de uso, slider
  33.3% (13.1%), sinker 13.6% (16.7%, wOBA .360), recta 30.8% de uso y
  21.6% whiff; sinker mejor run value entre tipos comunes (+0.30/100), curva peor (−0.26).
  RV (mín. 500): mejor, sinker de Spencer Miles +2.7/100; peores, sinker de
  Nola y recta de Littell, −2.8. Corregido el 23 dic 2026: el signo se leía al
  revés (positivo = carreras evitadas; r = −0.74 con wOBA en 812 lanzamientos).
  Entropía de arsenal (Seth Lugo 2.81 bits, 5 tipos ≥10%) vs run value:
  r=−0.24 entre 266 lanzadores de 1,000+; Miller lidera whiff de arsenal
  (45.9% ponderado) con RV +1.69, 4.º de 266.
- Límite: agregado oficial de Savant (definiciones suyas); promedios de
  liga ponderados por lanzamientos, no por swings (declarado); sin ajuste
  por conteo/rival/parque; forkball/nudillos con muestra mínima señalada.

## Sitio wave 5 + polish round 2 (15 páginas)
- Nuevas páginas mismo diseño editorial: `docs/porteros.html`,
  `docs/clutch.html`, `docs/rb-edad.html`, `docs/arsenal.html` (+ JS),
  con barras/scatter/curva interactivos, tooltip y foco por teclado,
  tablas ordenables y errores de carga visibles.
- Navegación actualizada en las 15 páginas (4 enlaces nuevos por grupo)
  y 4 tarjetas nuevas en `docs/index.html`.
- Polish round 2 en `docs/style.css`: encabezados de tabla sticky,
  primera columna sticky en móvil, regla superior en KPIs, hover en
  barras, panel de navegación con ancho máximo de viewport, foco visible
  en summaries, print sin tooltips.
- Cifras duras del HTML contrastadas contra los JSON generados.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 5 (todos PASS)
- `python3 tests/test_wc2022_goalkeepers.py`, 486/152, validación mejor
  que baselines y sin fuga (Brier > 0.09), Livaković/Dibu, sumas.
- `python3 tests/test_atp_clutch.py`, cobertura/corte, Djokovic/Alcaraz/
  Karlovic, delta consistente, persistencia.
- `python3 tests/test_nfl_rb_aging.py`, 67,997 acarreos, acantilado a
  los 28, Gibbs, intra-RB y carga.
- `python3 tests/test_mlb_pitch_arsenal.py`, 711,586 lanzamientos suman,
  Miller/splitter/sinker, entropía Lugo y correlación.
- Suite completa waves 1–5 + `node --check` en los 16 JS; servidor local:
  15 páginas y 4 JSON nuevos → HTTP 200; IDs JS presentes en HTML;
  enlaces internos existentes.

## Reproducir wave 5
```bash
python3 football/src/wc2022_goalkeepers.py
python3 tennis/src/atp_clutch.py
python3 nfl/src/nfl_rb_aging.py
python3 mlb/src/mlb_pitch_arsenal.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 6 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social (3 borradores en `content/drafts/wave6-*.md`), sin
datos fabricados. F1 bloqueado por credenciales, NBA por red, odds sin
términos aclarados, posición del restador sin datos en Sackmann: todo
rotulado como metodología/bloqueo, cero números inventados.

## Pieza 17: balón parado y córners (fútbol, StatsBomb WC2022)
- Fuente: StatsBomb open data (no comercial, con atribución). 64 partidos,
  periodos 1-4, caché local. Comando:
  `python3 football/src/wc2022_set_pieces.py` → `docs/data/wc2022_set_pieces.json`.
- Definición propia: córner = pase tipo Corner (569; 2 tiros directos de
  córner aparte, 0.00 xG); ventana de 15 s mismo equipo/periodo atribuida
  al lanzamiento más reciente (sensibilidad 10 s: 0.030 xG/córner; 20 s:
  0.035); penales excluidos. Contraste play_pattern en el JSON
  (From Corner: 223 tiros, 22.76 xG, 17 goles).
- Resultados: 0.0347 xG/córner, 30.1% con tiro, 14 goles (2.5%).
  Outswinging 0.0431 (206) > inswinging 0.0332 (234); straight 0.0624 con
  n=20 y 0 goles (muestra pequeña declarada). Corto/raso 0.017 (109) vs
  al área 0.0389 (460). Zona penal 0.0382 > área chica 0.0323; centro
  lateral 0.0412 >> primer palo 0.0153. Francia 1.84 xG de córner (38),
  Dinamarca 0.068/córner (21); México 57.3% de su xG sin penales de balón
  parado (play_pattern). Lanzadores 10+: Eriksen 0.071, Griezmann/Messi 0.063.
- Tiro libre indirecto ofensivo (x>=60): 616, 0.0132 xG c/u, 9 goles;
  desde x 60-80: 0.0033 y 0 goles. Directo: 46 tiros, 1.99 xG, 2 goles.
  Cabezazos: 50.3% de tiros en ventana de córner vs 10.7% resto.
- Límite: 3-7 partidos/equipo; ventana es convención declarada.

## Pieza 18: atacar el segundo saque (tenis ATP, Sackmann CC BY-NC-SA 4.0)
- Comando: `python3 tennis/src/atp_second_serve.py` →
  `docs/data/atp_second_serve.json`. 30,437 partidos con estadísticas de
  saque 2015-2026; corte con estadísticas 2026-05-17 (1,628 excluidos
  entre walkovers y sin stats). **Posición del restador: SIN DATOS en
  Sackmann**, rotulado en página/JSON; se mide resultado del punto.
- Definición: puntos de segundo = svpt - 1stIn (dobles incluidas);
  ataque = 1 - % ganado al segundo del rival; shrinkage prior 300.
- Resultados: liga sacador 50.8% / restador 49.2% sobre 1,873,461 puntos;
  dobles 9.6% de puntos de segundo. Ataque ventana: Djokovic 55.5%
  (20,767), Nadal 55.1%, Schwartzman 54.5%, Sinner 54.1%. Defensa:
  Federer 58.1% (parcial), Nadal 56.9%, Djokovic 56.3%. Últimos 365 días
  (desde 2025-05-17): Sinner 56.4% ataque y 59.2% defensa (5.3% dobles).
  Hierba defiende mejor (52.1%) que arcilla (50.5%). Riesgo: corr
  DF% vs % ganado = -0.31 (273 jugadores). Persistencia split-half:
  ataque r=0.69, defensa r=0.53 (120 jugadores, mín. 600/mitad).
- Límite: sin ajuste por rival/superficie por jugador.

## Pieza 19: cuota de targets WR (NFL, nflverse 2021-2026)
- Comando: `python3 nfl/src/nfl_wr_target_share.py` →
  `docs/data/nfl_wr_target_share.json`. REG 2021-09-09 a 2026-12-10;
  2026 semanas 1-14 en curso. EPA/CPOE de nflfastR. WR =
  position_group actual; target incluye incompletos/intercepciones.
- Resultados: 58,573 targets WR (59.1% de targets), +0.180 EPA/target,
  62.6% recepción, aDOT 10.74 (cobertura air_yards 99.5%). Cuota máxima
  Smith-Njigba 2026: 36.0% con +0.580 EPA/tgt (120, parcial); 2025: 35.7%.
  Mejor temporada EPA/tgt (mín. 80): Aiyuk 2023 +0.621. Ventana (mín.
  300): Higgins +0.418, Aiyuk +0.413, Nacua +0.401; Moore -0.104.
  Profundidad: profundo 20+ +0.357 (36.9% recepción), intermedio +0.325,
  corto +0.106, detrás de línea -0.143 (83.0% recepción).
- Concentración: cuota WR1 vs EPA/pase equipo r=+0.17, HHI r=+0.26
  (192 equipo-temporadas; correlación declarada). Persistencia (153
  pares): cuota r=0.43, EPA/target r=0.24. Cuota-EPA misma temporada
  r=+0.18 (265 temporadas 80+).
- Límite: EPA/target mezcla QB/cobertura/receptor; sin ajuste.

## Reproducibilidad (nuevo)
- `REPRODUCIBILITY.md`: índice de las 19 piezas (página/script/JSON/
  fuente/corte), comandos completos, diccionario de datos (xG, PSxG
  propio, xT, PPDA, EPA, target share, segundo saque, shrinkage, cortes),
  licencias y bloqueos. README enlaza y suma comandos wave 6.

## Sitio wave 6 + polish round 3 (18 páginas)
- Nuevas: `docs/balon-parado.html`, `docs/segundo-saque.html`,
  `docs/wr-targets.html` (+JS), mismo diseño editorial, barras/scatter/
  tabla ordenable, tooltip y foco por teclado, errores de carga visibles.
- Navegación actualizada en las 18 páginas (3 enlaces nuevos) y 3 tarjetas
  en `docs/index.html`. Cifras duras del HTML contra los JSON.
- `scripts/audit_site.py` (nuevo): enlaces internos/anclas, grafo de nav
  completo, aria-current único y propio, lang/título/meta/h1, IDs
  duplicados, alt, etiquetas de input, svg role=img+aria-label, fetch
  JSON existentes/parseables, IDs JS presentes. Encontró 16 tablas
  legadas sin caption/aria-label: corregidas con aria-label. Resultado:
  18 páginas, 0 errores, 0 avisos en `--strict`.
- Polish round 3: captions de tabla, focus-within en tarjetas,
  `prefers-contrast: more`, `forced-colors`, Escape en nav devuelve el
  foco al summary, scroll-margin en :target, print con URLs del footer
  y tarjetas a 2 columnas. Sin captura visual (sin Chrome/Chromium en la
  VM); revisión visual pendiente del coordinador/Eduardo.

## Tests ejecutados wave 6 (todos PASS)
- `python3 tests/test_wc2022_set_pieces.py`, 569/14, sensibilidad
  monótona, cortes suman, outswing>inswing, corto<área, Francia.
- `python3 tests/test_atp_second_serve.py`, 30,437/corte, liga suma 1,
  Djokovic/Federer/Sinner, riesgo negativo, persistencia, bloqueo rotulado.
- `python3 tests/test_nfl_wr_target_share.py`, 58,573, profundidad suma,
  Smith-Njigba 36.0%, Higgins, persistencia cuota>eficiencia.
- `python3 tests/test_site_audit.py`, audit --strict 0/0.
- Suite completa waves 1-6: 20 archivos de test PASS; `node --check` en
  los 19 JS; servidor local: 3 páginas y 3 JSON nuevos + index → HTTP 200.

## Reproducir wave 6
```bash
python3 football/src/wc2022_set_pieces.py
python3 tennis/src/atp_second_serve.py
python3 nfl/src/nfl_wr_target_share.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 7 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social (3 borradores en `content/drafts/wave7-*.md`), sin
datos fabricados. F1 bloqueado por credenciales, NBA por red, odds sin
términos aclarados: metodología/bloqueo rotulados, cero números
inventados. Atribución en cada página: StatsBomb open data (no
comercial), Sackmann CC BY-NC-SA 4.0, nflverse/nflfastR,
Baseball Savant/Statcast.

## Pieza 20: cambios e impacto (fútbol, StatsBomb WC2022)
- Comando: `python3 football/src/wc2022_substitutions.py` →
  `docs/data/wc2022_substitutions.json`. 587 cambios (547 tácticos, 40
  lesión), mediana 71.8′, estados: 205 perdiendo / 188 empatado / 194
  ganando (marcador por orden de índice, autogoles incluidos).
- Método: dif. xG sin penales 15′ después−antes; línea base rejilla
  50–85′ cada 5′ por equipo-partido y estado (incluye minutos con
  cambio: contraste conservador). Exceso 50–85′: +0.081 perdiendo
  (delta +0.164 vs base +0.083), +0.069 empatado, +0.075 ganando
  (delta −0.008 vs base −0.083), +0.075 total. Sensibilidad: 10′ delta
  total +0.045; primer cambio por bloque de 5′ delta +0.048 (n=402);
  lesión +0.162 (n=40) vs táctico +0.059.
- Suplentes: 30/169 goles de tiro (17.8%); seis con 2 goles (Füllkrug
  1.69 xG, Havertz 1.16…); Lautaro 1.82 xG entrando, 0 goles.
- Límite: selección del técnico no observable; exceso ≠ causalidad.

## Pieza 21: primer saque, trade-off (tenis ATP, Sackmann)
- Comando: `python3 tennis/src/atp_first_serve.py` →
  `docs/data/atp_first_serve.json`. 30,437 partidos, corte 2026-05-17,
  4,915,417 puntos de saque. Liga: p=61.9%, W1=71.7%, W2=50.8%,
  total=63.7% (identidad exacta verificada en test).
- Equilibrio: brecha W1−W2=20.8 pp; +1 pp de p vale +0.21 pp de total
  con W1 fijo; W1 puede caer 0.33 pp antes de no compensar.
- Entre jugadores (246, mín. 5,000): corr p-W1 −0.26, p-total +0.09;
  quintiles de p (57.0→66.4%) con total 62.9–63.9% (plano). Intra-
  jugador (806 pares de temporadas 1,500+): corr Δp-Δtotal +0.17,
  Δp-ΔW1 −0.16, pendientes +0.14/−0.15. Reciente: Sinner 72.6% total.
- Bloqueo rotulado: sin velocidad/colocación ni posición del restador.

## Pieza 22: proxies de línea y sack rate (NFL, nflverse 2021–2026)
- Comando: `python3 nfl/src/nfl_oline_sack_rate.py` →
  `docs/data/nfl_oline_sack_rate.json`. 115,748 dropbacks REG down 1–4
  (543 sin down excluidos), 2021-09-09 a 2026-12-10, 2026 en curso.
- Liga sack% 6.5%, hit% 14.5%, EPA/db +0.029; sack −1.42 EPA vs +0.13
  sin sack. Contexto: 3º/4º y 7+ 10.4% vs 1er down 5.0%; shotgun 6.6%
  vs bajo centro 5.9%.
- Ajuste propio obs/esp por cubeta down×yardas: BUF 2024 0.38 (2.4%),
  TB 2021–22 ~0.45–0.48; NYG 2023 1.93 (12.8%), CHI 2022 1.71.
  Corr equipo-temporada (192): sack%-EPA −0.56, hit%-EPA −0.38,
  sack%-hit% 0.65. Persistencia sack%: QB r=0.49 (101 pares) > equipo
  r=0.40 (160).
- Bloqueo rotulado: sin bloqueos/presión charting en dato abierto;
  sack%/hit% = proxy línea+QB+esquema+rival.

## Pieza 23: bullpen y leverage al contacto (MLB 2026, Statcast caché)
- Comando: `python3 mlb/src/mlb_bullpen_leverage.py` →
  `docs/data/mlb_bullpen_leverage.json`. Caché BIP pieza 5: 123,929
  bolas en juego (sac bunts fuera), 2026-03-25 a 2026-09-27; nombres
  desde caché leaderboard pieza 16.
- **Límite central rotulado:** solo bolas en juego, sin ponches/bases:
  xwOBA condicional a contacto. Rol proxy (primer lanzador con BIP =
  abridor) y leverage proxy propio (alta = 7+, dif ≤2; NO Leverage
  Index), declarados en página/JSON.
- Resultados: bullpen alta 0.350 xwOBA (n=17,948, HR 4.1%, EV 87.7)
  vs abridor total 0.368 (n=71,268, HR 4.7%) y bullpen baja 0.357.
  Relevistas 150+ BIP (118): Tyler Rogers 0.273 (alta 0.250), Morillo
  0.277, Fluharty 0.290. Equipos bullpen alta: SD 0.305, TOR 0.306,
  AZ 0.314. Cuota bullpen por inning: 27% (5º), 56% (6º), 86% (7º),
  99% (9º).

## Sitio wave 7 + polish round 4 + notebooks (22 páginas)
- Nuevas: `docs/cambios.html`, `docs/primer-saque.html`,
  `docs/linea-ofensiva.html`, `docs/bullpen.html` (+JS), mismo diseño
  editorial, barras/scatter/tabla ordenable, tooltip y foco por
  teclado, avisos de proxy/bloqueo visibles, errores de carga visibles.
- Navegación actualizada en las 22 páginas (4 enlaces nuevos) y 4
  tarjetas en `docs/index.html`. Cifras duras del HTML contra los JSON
  (corregido shotgun bajo centro 5.9% tras contraste).
- Polish round 4: `docs/style.css` (notice/kpi tabular, nav-panel con
  scroll y alto máximo, foco en radios, móvil/print) y `docs/common.js`
  (title en encabezados ordenables).
- Notebooks: `notebooks/README.md` (índice) + 4 `.ipynb` de lectura
  sobre los JSON de wave 7 (sin red; script = fuente de verdad).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 7 (todos PASS)
- `python3 tests/test_wc2022_substitutions.py`, 587/64, estados y
  franjas suman, exceso 0.05–0.10 en los tres estados, base con signo
  de efecto marcador, 30/169, Lautaro.
- `python3 tests/test_atp_first_serve.py`, identidad p·W1+(1−p)·W2,
  equilibrio, quintiles planos, intra-jugador, Karlovic/Sinner, bloqueo.
- `python3 tests/test_nfl_oline_sack_rate.py`, 115,748/7,485, coste
  sack, contexto 3º/4º y 7+, BUF/NYG obs/esp, persistencia QB>equipo.
- `python3 tests/test_mlb_bullpen_leverage.py`, 123,929 BIP suman por
  rol, bullpen alta < abridor, Rogers, SD/TOR, cuota por inning, límite.
- Suite completa waves 1–7: 24 archivos de test PASS; `node --check`
  en los 23 JS; `python3 scripts/audit_site.py --strict`: 22 páginas,
  0 errores, 0 avisos; servidor local: index + 4 páginas + 4 JSON
  nuevos → HTTP 200; notebooks JSON válido.

## Reproducir wave 7
```bash
python3 football/src/wc2022_substitutions.py
python3 tennis/src/atp_first_serve.py
python3 nfl/src/nfl_oline_sack_rate.py
python3 mlb/src/mlb_bullpen_leverage.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

# AUDIT, Wave 8 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social (3 borradores en `content/drafts/wave8-*.md`), sin
datos fabricados. F1 bloqueado por credenciales, NBA por red, odds sin
términos aclarados: metodología/bloqueo rotulados, cero números
inventados. Atribución en cada página: StatsBomb open data (no
comercial), Sackmann CC BY-NC-SA 4.0, nflverse/nflfastR,
Baseball Savant/Statcast.

## Pieza 24: acciones defensivas y bloqueos (fútbol, StatsBomb WC2022)
- Comando: `python3 football/src/wc2022_defensive_actions.py` →
  `docs/data/wc2022_defensive.json`. 25,180 acciones (Pressure 16,554,
  Clearance 2,684, Block 2,386, Tackle 2,185, Interception 1,371);
  Ball Recovery 5,821 / Foul 1,775 / Dribbled Past 1,036 aparte.
  Zonas: propio 10,892 / medio 9,461 / rival 4,827.
- Bloqueos: 379/1,430 tiros sin penal bloqueados (26.5%), 20.37 xG
  bloqueado (14.8% del xG sin penales; proxy declarado). Block events
  enlazados: 1,530 pase / 400 tiro / 456 otro. Dinamarca bloqueó 42.9%
  de tiros recibidos, Argentina 37.2% (0.381 xG concedido/partido),
  Arabia Saudita 0.385 xG bloqueado/partido recibiendo 16.3 tiros.
- Presión: pase rival completado 70.8% bajo presión (7,908) vs 83.7%
  libre (60,607); progresión x 3.57 vs 5.93. España 50.9 acciones/100
  pases rivales; Alemania altura x=63.0; Costa Rica 27.7 y 2.356 xG
  concedido/partido. Corr. 32 equipos: acciones/100 vs xG conc. −0.39,
  altura vs xG conc. −0.39, block rate vs xG conc. −0.08 (descriptivo).
- Jugadores (mín. 180′, minutos aprox.): Maeda 45.2 acciones/90
  (40.2 presiones, 181′), Amallah 29.5 (424′); bloqueos/90 Raum 5.03.

## Pieza 25: estilos y matchups (tenis ATP, Sackmann CC BY-NC-SA 4.0)
- Comando: `python3 tennis/src/atp_matchup_styles.py` →
  `docs/data/atp_matchup_styles.json`. 30,437 partidos con stats, corte
  2026-05-17; 293 cualificados (3,000+ saques/restos), 25,983 partidos
  con ambos. Arquetipos por cuartiles in-sample (declarado): base 154,
  sacador 65 (ace% ≥9.51%), restador 65 (resto ≥37.2%), completo 9.
- Residuo vs logística propia de ranking (30,155 partidos, coef. 0.571):
  restador vs sacador +0.86/100 (56.3% victorias, 3,546 dirigidos),
  completo vs base +6.24, completo vs sacador +5.76, sacador vs
  restador −0.60. Zurdo vs diestro −0.55/100 (47.6%, 6,228); +10 cm de
  altura +2.86/100 (56.8%, 9,280).
- Persistencia estilo 2015–20 vs 2021–26 (121 jugadores): ace% r=0.936,
  resto r=0.789. Superficie: sacador 55.4% victorias en hierba, 46.8%
  en arcilla (dirigidos vs todos). Sin velocidad/colocación/charting en
  la fuente: rotulado.

## Pieza 26: zona roja y EPA (NFL, nflverse 2021–2026)
- Comando: `python3 nfl/src/nfl_red_zone_epa.py` →
  `docs/data/nfl_red_zone.json`. 29,023 jugadas REG yardline≤20,
  2021-09-09 a 2026-12-10 (2026 en curso); EPA/jugada +0.032, TD 19.8%,
  pase 50.9%. Fuera: 21–50 +0.028, 51+ −0.011.
- Bandas pase vs carrera EPA: 16–20 +0.015/+0.002; 11–15 +0.054/+0.027;
  6–10 −0.031/+0.095; 1–5 −0.069/+0.136 (TD 42.5% vs 41.9%, turnover
  2.78% vs 0.91%); goal-to-go −0.048/+0.089 (turnover 2.69% vs 0.81%).
  Down: 1º +0.056 (pase 37.9%), 3º +0.004 (pase 69.6%).
- Drives: 10,110 que entran → TD 58.5%, FG 28.4%, vacío 13.1%; por
  entrada 16–20 TD 50.5%, 1–5 TD 82.2%. Equipo-temporada (80+): SF 2026
  +0.391/80.0% TD drive, BAL 2024 +0.337, NYJ 2023 −0.321. QB pases RZ
  (80+): Burrow 2022 +0.325. Persistencia equipo r=0.24 (159 pares).

## Pieza 27: framing del catcher, PROXY (MLB 2026, Statcast caché)
- Comando: `python3 mlb/src/mlb_catcher_framing_proxy.py` →
  `docs/data/mlb_catcher_framing_proxy.json`. **Bloqueo central
  rotulado:** caché BIP pieza 5 = 124,611 filas, 0 lanzamientos tomados
  verificados: NO mide framing ni runs; proxy de localización/contacto.
  Catcher = fielder_2 (111 IDs, sin nombres en caché; ID + equipo).
- 123,869 BIP (sac bunts fuera, 2026-03-25 a 2026-09-27): borde 45.7%
  (xwOBA 0.341), corazón 31.8% (0.413), fuera 13.0% (0.276), resto
  dentro 0.404. Catchers 1,000+ BIP (55): borde 41.7–48.4%, xwOBA
  0.336–0.383; corr. borde-xwOBA +0.09, fuera-xwOBA −0.28.
- Ajuste dentro de pitcher (80 pitchers, 2+ catchers): desviaciones de
  pocos pp, muestras cortas. Split-half (49 catchers): cuota borde
  r=0.076, xwOBA r=0.195. Conclusión publicada: el proxy no persiste;
  framing real exige descargar todos los lanzamientos (pendiente).

## Sitio wave 8 + polish round 5 + notebooks (26 páginas)
- Nuevas: `docs/defensa.html`, `docs/estilos.html`, `docs/zona-roja.html`,
  `docs/framing.html` (+JS), mismo diseño editorial, barras con vistas
  por radio, tabla ordenable, aviso de proxy visible en framing,
  errores de carga visibles.
- Navegación actualizada en las 26 páginas (4 enlaces nuevos) y 4
  tarjetas en `docs/index.html`. Cifras duras del HTML contra los JSON.
- Polish round 5: `docs/style.css` (sub-etiqueta en barras, KPI 2 col.
  móvil, notice/print, balance de titulares) y `docs/common.js`
  (title en radios de controles).
- Notebooks: 4 `.ipynb` nuevos (24–27) + índice actualizado (8 total),
  lectura sobre JSON sin red; script = fuente de verdad.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 8 (todos PASS)
- `python3 tests/test_wc2022_defensive.py`, 25,180/64, tipos y zonas
  suman, 379/1,430, pase presionado < libre, España/Dinamarca/Alemania.
- `python3 tests/test_atp_matchup_styles.py`, 293/25,983, espejos de
  pares suman 1, restador>0, zurdo<0, altura>2, persistencia ace>0.9.
- `python3 tests/test_nfl_red_zone.py`, bandas/downs suman 29,023,
  pase gana 11–15, carrera gana 1–5/goal-to-go, drives 10,110, SF/Burrow.
- `python3 tests/test_mlb_catcher_framing_proxy.py`, 0 tomados,
  localizaciones suman 123,869, corazón>borde>fuera, persistencia <0.2.
- Suite completa waves 1–8: 28 archivos de test PASS; `node --check`
  en los 27 JS; `python3 scripts/audit_site.py --strict`: 26 páginas,
  0 errores, 0 avisos; servidor local: index + 4 páginas + 4 JSON
  nuevos → HTTP 200; 8 notebooks JSON válido.

## Reproducir wave 8
```bash
python3 football/src/wc2022_defensive_actions.py
python3 tennis/src/atp_matchup_styles.py
python3 nfl/src/nfl_red_zone_epa.py
python3 mlb/src/mlb_catcher_framing_proxy.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

# AUDIT, Wave 9 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social (4 borradores en `content/drafts/wave9-*.md`), sin
datos fabricados. F1 bloqueado por credenciales, NBA por red, odds sin
términos aclarados: metodología/bloqueo rotulados, cero números
inventados. Atribución en cada página: StatsBomb open data (no
comercial), Sackmann CC BY-NC-SA 4.0, nflverse (FTN charting +
nflfastR), Baseball Savant/Statcast.

## Pieza 28: formaciones (fútbol, StatsBomb WC2022)
- Comando: `python3 football/src/wc2022_formations.py` →
  `docs/data/wc2022_formations.json`. 64 partidos, 128 salidas
  (4-3-3: 36, 4-2-3-1: 32, 4-4-2: 17, 3-5-2: 11…), 243 Tactical
  Shifts (90 cambian dibujo, 153 solo nombres), 48/64 partidos con
  cambio, mediana primer cambio 60.0'. Segmentos Starting XI/shift;
  xG sin penales (137.88 total) a la formación activa propia/rival;
  duelo/estado en rejilla de 10 s (declarado).
- Minutos casi empatados 4-3-3 (3,275) vs 4-2-3-1 (3,266); xG dif./90
  +0.438 (1.236/0.798) vs +0.154; 4-4-2 −0.198; 4-1-4-1 −1.09 con
  38.2% de minutos perdiendo. Línea de 3 (26.4% minutos) −0.333 vs
  línea de 4 +0.120; duelo 3v4 −0.472 (2,370 min por perspectiva).
- España 100% 4-3-3; Argentina modal 4-4-2 solo 35.2% y +0.901/90.
  Final: Francia 4-2-3-1→4-4-2 al 72.9'; Argentina 3-5-2 desde 115.5'.
- Límite: formación nominal, no posiciones medias; selección/marcador
  confunden el ranking de dibujos (declarado en página).

## Pieza 29: zurdos y altura en profundidad (tenis ATP, Sackmann)
- Comando: `python3 tennis/src/atp_lefty_height.py` →
  `docs/data/atp_lefty_height.json`. 31,870 partidos sin walkovers,
  corte 2026-05-25; residuo vs logística propia de ranking (coef.
  0.574, 31,326 partidos), orientación alfabética.
- Zurdo vs diestro: 7,502 dirigidos, 48.0% victorias, −0.59/100;
  por superficie arcilla −0.72, dura −0.61, hierba −0.11; por era
  2015–20 −1.13, 2021–26 +0.01. Control R vs R ≈ 0.
- Altura: 15+ cm a favor +3.48/100, 10–14 +2.14, 5–9 +0.81 (espejos
  exactos en contra). Absoluta: ace% 5.0% (<183) → 12.1% (193+),
  saque ganado 61.4% → 66.2%, resto 37.3% → 35.0%.
- Modelo conjunto (30,926 partidos, Newton exacto): zurdo −0.06 pp
  (≈0), +10 cm +2.69 pp, altura×arcilla −3.24 (neto ≈ −0.6),
  altura×hierba +3.52 (neto ≈ +6.2), zurdo×hierba +1.03.
- Bug cazado en auditoría: mano vacía pasaba `in "LR"`; corregido a
  tupla y re-ejecutado. Sin velocidad/colocación/revés: rotulado.

## Pieza 30: play-action y EPA (NFL, FTN charting vía nflverse)
- El pbp estándar NO trae play-action (verificado 2021–2026); FTN
  charting (release `ftn_charting`, desde 2022) sí. Descargado a
  `nfl/cache/` (gitignored) 2022–2026 y unido por game/play_id.
- Comando: `python3 nfl/src/nfl_play_action_epa.py` →
  `docs/data/nfl_play_action.json`. 90,163 pases REG chartados,
  cobertura del join 100%, 2022-09-08 a 2026-12-10 (2026 en curso).
- Play-action 19,810 (22.0%): +0.086 EPA vs −0.015 sin engaño;
  CPOE +2.43 vs −0.31; sack 6.2% vs 7.1%; INT 1.9% vs 2.2%; air
  yards 7.73 vs 7.79. Ajuste propio down×distancia×zona: +0.037 vs
  −0.010 (brecha +0.101 → +0.047, no desaparece).
- Por down: 1º 11,847 PA (+0.113, adj +0.051); 3º solo 1,016 PA
  (adj +0.069, el mayor). Shotgun PA +0.080 (8,085) ≈ bajo centro
  +0.090 (11,725); shotgun sin engaño −0.019. RPO +0.041 y screen
  −0.045 aparte, no mezclados.
- Uso equipo-temporada: ATL 2022 38.0%, DET 2024 34.3% (+0.275 EPA),
  LA 2025 34.0% (+0.298); mínimo NO 2023 12.2%. QB PA: Purdy 2023
  +0.537 (96), Lamar 2023–25 arriba. Persistencia uso r=0.32, EPA
  r=0.26 (128 pares).
- Límite: charting humano FTN; selección no experimental; ajuste sin
  rival ni marcador (declarado).

## Pieza 31: robo de base y RE condicional (MLB 2026, caché BIP)
- Comando: `python3 mlb/src/mlb_run_expectancy_steal.py` →
  `docs/data/mlb_run_expectancy.json`. **Bloqueo central rotulado:**
  caché BIP pieza 5 = 123,929 bolas en juego (sac bunts fuera),
  0 eventos de robo, 0 ponches, 0 bases, 0 tomados verificados:
  NO hay robo observado ni RE24 clásica; RE condicional a bola en
  juego + break-even teórico, rotulado en página/JSON/README.
- RE condicional (carreras restantes del medio inning desde el
  marcador, 42,314 medios innings): vacío 0.517/0.279/0.122
  (0/1/2 outs), 1-- 0.908/0.553/0.269, -2- 1.173/0.744/0.418,
  123 2.499/1.731/0.817. Baja con outs en las 24 celdas; nivel sobre
  RE24 clásica como espera el sesgo BIP (declarado).
- Break-even robar 2ª: 70.4% (0 outs, gana +0.265/pierde −0.629),
  69.4% (1), 64.3% (2). Robar 3ª: 74.4/67.4/92.4%. Home: 97.0%
  (0 outs), 79.7% (1). En todos, perder > ganar.

## Sitio wave 9 + polish round 6 + notebooks (30 páginas)
- Nuevas: `docs/formaciones.html`, `docs/zurdos-altura.html`,
  `docs/play-action.html`, `docs/robo-base.html` (+JS), mismo diseño
  editorial, barras con vistas por radio, tabla ordenable, aviso de
  bloqueo visible en robo-base, errores de carga visibles.
- Navegación regenerada en las 30 páginas (4 enlaces nuevos, grafo
  completo) y 4 tarjetas en `docs/index.html`. Cifras duras del HTML
  contra los JSON.
- Polish round 6: `docs/style.css` (scroll de tablas en móvil, KPI/
  barras sin desborde, nav 70vh, print sin controles) y
  `docs/common.js` (cierre de nav al elegir enlace).
- Notebooks: 4 `.ipynb` nuevos (28–31) + índice actualizado (12
  total), lectura sobre JSON sin red; script = fuente de verdad.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 9 (todos PASS)
- `python3 tests/test_wc2022_formations.py`, 128 salidas, 243/90
  shifts, 4-2-3-1 > 4-3-3 > 0 > 4-4-2, línea 3<0<4, duelo espejo,
  España 100%, Argentina modal <40%.
- `python3 tests/test_atp_lefty_height.py`, 31,870/corte, zurdo
  −0.59 y espejo, control R-R ≈ 0, eras, bandas altura espejo,
  ace% 193+ > 2× <183, modelo zurdo ≈ 0 y altura×superficie.
- `python3 tests/test_nfl_play_action.py`, 90,163/join 100%,
  PA +0.086 vs −0.015, ajuste +0.037 vs −0.010, downs suman,
  shotgun PA > 0 > sin engaño, ATL/Purdy.
- `python3 tests/test_mlb_run_expectancy.py`, 123,929 BIP, 0 robos,
  matriz suma y baja con outs, break-evens 70/92/97 y fórmula.
- Suite completa waves 1–9: 32 archivos de test PASS; `node --check`
  en los 31 JS; `python3 scripts/audit_site.py --strict`: 30 páginas,
  0 errores, 0 avisos; servidor local: index + 4 páginas + 4 JSON
  nuevos → HTTP 200; 12 notebooks JSON válido.

## Reproducir wave 9
```bash
python3 football/src/wc2022_formations.py
python3 tennis/src/atp_lefty_height.py
python3 nfl/src/nfl_play_action_epa.py
python3 mlb/src/mlb_run_expectancy_steal.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

# AUDIT, Wave 10 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social (4 borradores en `content/drafts/wave10-*.md`), sin
datos fabricados. F1 bloqueado por credenciales, NBA por red, odds sin
términos aclarados: metodología/bloqueo rotulados, cero números
inventados. Atribución en cada página: StatsBomb open data (no
comercial), Sackmann CC BY-NC-SA 4.0, nflverse/nflfastR,
Baseball Savant/Statcast.

## Pieza 32: árbitros y faltas (fútbol, StatsBomb WC2022)
- Comando: `python3 football/src/wc2022_referee_fouls.py` →
  `docs/data/wc2022_referee_fouls.json`. Árbitro de
  `matches/43/106.json` (cacheado en `football/cache/`, gitignored);
  faltas/tarjetas de eventos periodos 1-4 (tanda fuera).
- 64 partidos, 1,775 faltas (27.73/partido), 224 tarjetas (3.5/partido;
  184 de falta + 40 Bad Behaviour), 23 penales de falta, 178 ventajas,
  77 manos, 415 faltas en contrapresión. Corr. faltas-tarjetas por
  partido r = 0.613. **1 partido sin árbitro en metadata** (España 7-0
  Costa Rica): cuenta en totales, sin nombre inventado; 29 árbitros.
- Oliver 41.33 faltas/partido (3 partidos, 34.53 encogido prior 3,
  residuo +15.29/partido vs esperado leave-one-out por equipos);
  Mateu Lahoz 39.0 (33.37 encogido). Partido máximo: Países
  Bajos-Argentina 59 faltas/13 tarjetas (9 de conducta); final 48/7.
- Zona: tarjetas/100 faltas propio 16.9, medio 9.6, rival 7.6.
  Marcador: perdiendo 14.2, empatando 9.5, ganando 8.6. Cuartos
  39.75 faltas/partido (4 partidos). Países Bajos 19.8 faltas/partido;
  Alemania/Bélgica/Costa Rica 10.33.
- Límite: 1-4 partidos/árbitro, asignación no aleatoria, sin VAR en
  eventos; se mide la falta pitada, no el contacto no pitado.

## Pieza 33: retiros y walkovers (tenis ATP, Sackmann CC BY-NC-SA 4.0)
- Comando: `python3 tennis/src/atp_retirements_walkovers.py` →
  `docs/data/atp_retirements.json`. 32,065 programados, 31,870
  empezados, corte 2026-05-25 (2026 parcial): RET 877 (2.75% de
  empezados), W/O 195 (0.61% de programados), DEF 10 aparte.
- Grand Slam 3.69% RET, Masters 2.60%, ATP 2.66%, Davis 1.82%;
  mejor de 5: 3.37% vs 2.60%. Superficie: dura 2.92%, arcilla 2.50%,
  hierba 2.52%. Edad (exposición jugador-partido): 29-32 años
  1.619/100, 21-24 1.309, 25-28 1.270, 33+ 1.466.
- Marcador al retirarse: perdiendo en sets 535, empatado 295,
  ganando solo 47 (5.4%). Retirado 0.87 años mayor que el rival
  (W/O: 1.60). Beneficiario gana el siguiente partido del torneo
  367/836 (43.9%). Retorno aproximado (fecha de torneo): mediana
  21 días, 41.9% en ≤14, 20.8% en >60 (n=850).
- Jugadores mín. 100 empezados, encogido prior 100: Machac 4.85/100
  (11/155). Sin causa médica en la fuente: rotulado, sin diagnóstico.
- Año máximo 2025 (3.66%), mínimo 2020 (1.72%); sin tendencia limpia.

## Pieza 34: two-minute drill (NFL, nflverse 2021-2026)
- Comando: `python3 nfl/src/nfl_two_minute_drill.py` →
  `docs/data/nfl_two_minute.json`. Ventana half_seconds_remaining
  ≤120 en Q2/Q4, pass/run REG sin spikes/kneels (contados aparte:
  Q4 218 spikes, 1,893 kneels); prórroga fuera. EPA/WPA nflfastR.
- 22,517 jugadas en ventana (Q2 13,932, Q4 8,585), +0.026 EPA.
  Drill Q4 perdiendo por 1-8: 3,707 jugadas, +0.014 EPA (+0.027
  exceso vs cubetas down×distancia×zona fuera de ventana), pase
  83.2%, turnover 5.13% contra 1.82% fuera. Carrera +0.212 (623)
  contra pase -0.025 (3,084): selección declarada.
- Reloj: 120-91 s +0.073 EPA; 30-0 s -0.137, turnover 10.92%,
  WPA -0.0227. Sin timeouts -0.046; con 1, +0.084. Ganando en Q4:
  -0.120 EPA con 15.5% de pase (comprar reloj; EPA no lo valora).
- Drives Q4 drill: 810, anota 39.14% (TD 24.07%, FG 15.06%),
  turnover+downs 43.21%. QB agregado 2021-2026 mín. 60 jugadas
  atribuidas: Prescott +0.278 (71), Geno Smith +0.235 (83).
- Límite: EPA premia yardas aunque el reloj muera; ajuste sin rival;
  2026 en curso (último partido en ventana 2026-12-10).

## Pieza 35: ángulo y sweet spot (MLB 2026, caché Statcast BIP)
- Comando: `python3 mlb/src/mlb_launch_angle_sweet_spot.py` →
  `docs/data/mlb_launch_angle.json`. 123,430 BIP con ángulo+EV
  (sin sac bunts), 2026-03-25 a 2026-09-27; condicional a contacto
  (caché sin ponches/bases, como piezas 23/27/31: rotulado).
- Sweet spot 8-32°: 35.34% del contacto, 0.671 xwOBA contra 0.193
  fuera. Bandas: 8-16° 0.684 (AVG .719), 16-24° 0.657, 24-32° 0.684
  (SLG 1.250, HR 23.42%), <0° 0.163, 40+° 0.043. Pico 2°: 12-14°
  0.773 xwOBA, AVG .809.
- Óptimo por EV (mín. 200 BIP/celda): <85 mph 16-20° (0.728);
  85-100 mph 12-16° (0.842-0.876); 100-105 mph 28-32° (1.310);
  105+ mph 28-32° (1.902). Cuota sweet spot sube con EV: 23.98%
  (<85) a 57.20% (105+).
- Bateadores mín. 250 BIP (224): Kwan 43.01% sweet spot con EV
  media 82.8 y 0.303 xwOBA; Torkelson 42.39% con 89.5 y 0.402.
  Split-half cuota sweet spot r = 0.265 (218 bateadores).
- Chequeo bb_type: línea 0.640 xwOBA, elevado 0.411, rodado 0.230,
  popup 0.031. Sinker: ángulo medio 5.6°; recta 4 costuras 20.1°.

## Sitio wave 10 + polish round 7 + notebooks (34 páginas)
- Nuevas: `docs/arbitros.html`, `docs/retiros.html`,
  `docs/dos-minutos.html`, `docs/angulo.html` (+JS), mismo diseño
  editorial, barras con vistas por radio, tabla ordenable, errores
  de carga visibles.
- Navegación regenerada en las 34 páginas (4 enlaces nuevos, grafo
  completo) y 4 tarjetas en `docs/index.html`. Cifras duras del HTML
  contra los JSON.
- Polish round 7: `docs/style.css` (barras 44px/foco, KPI móvil,
  summary de nav 44px, print) y `docs/common.js` (rel=noopener en
  enlaces externos, clase js, título en barras).
- Notebooks: 4 `.ipynb` nuevos (32-35) + índice actualizado (16
  total), lectura sobre JSON sin red; script = fuente de verdad.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 10 (todos PASS)
- `python3 tests/test_wc2022_referee_fouls.py`, 1,775/224 suman en
  partidos/zonas/minutos, Oliver > Mateu encogido, NED-ARG 59/13,
  propio > rival en tarjetas/100, 1 sin árbitro.
- `python3 tests/test_atp_retirements.py`, 32,065/31,870, RET/W/O
  denominadores, G>A>D, estado de sets suma 877, beneficiario <50%,
  edad 29-32 > 21-24.
- `python3 tests/test_nfl_two_minute.py`, ventana 22,517, drill
  3,707, carrera > pase, último medio minuto negativo, drives 810
  suman 100%, Prescott primero.
- `python3 tests/test_mlb_launch_angle.py`, 123,430 BIP suman en
  bandas, sweet > 3× fuera, pico 12-14°, óptimo EV cambia de banda,
  split-half en rango.
- Suite completa waves 1-10: 36 archivos de test PASS; `node
  --check` en los 35 JS; `python3 scripts/audit_site.py --strict`:
  34 páginas, 0 errores, 0 avisos; servidor local: index + 4
  páginas + 4 JSON nuevos → HTTP 200; 16 notebooks JSON válido.

## Reproducir wave 10
```bash
python3 football/src/wc2022_referee_fouls.py
python3 tennis/src/atp_retirements_walkovers.py
python3 nfl/src/nfl_two_minute_drill.py
python3 mlb/src/mlb_launch_angle_sweet_spot.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

# AUDIT, Wave 11 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social (4 borradores en `content/drafts/wave11-*.md`), sin
datos fabricados. F1 bloqueado por credenciales, NBA por red, odds sin
términos aclarados: metodología/bloqueo rotulados, cero números
inventados. Atribución en cada página: StatsBomb open data (no
comercial), Sackmann CC BY-NC-SA 4.0, nflverse/nflfastR,
Baseball Savant/Statcast.

## Pieza 36: penales y hueco VAR (fútbol, StatsBomb WC2022)
- Comando: `python3 football/src/wc2022_penalties_var.py` →
  `docs/data/wc2022_penalties.json`. **Bloqueo VAR rotulado:** ningún
  tipo de evento VAR en los 64 partidos; no se cuentan revisiones ni
  overturns. Demora falta→tiro = proxy de espera, no identificación.
- 23 penales en juego, 17 goles (73.9%, Wilson 53.5–87.5) vs 18.02
  esperados (xG fijo 0.7835); 9.9% de los 172 goles; Argentina 5 a
  favor, neto +3. Demora mediana 144.4 s, máx 309.7: espera <150 s
  13/13, 150+ s 4/10. Empatado 7/11, ganando 4/4; izquierda 6/6,
  centro 4/7; manos 4 (3 goles). Tanda: 41 lanzamientos, 63.4%,
  primer equipo ganó 2/5 tandas.
- Límite: 23 observaciones; cortes descriptivos.

## Pieza 37: momentum en set decisivo (tenis ATP, Sackmann)
- Comando: `python3 tennis/src/atp_deciding_set_momentum.py` →
  `docs/data/atp_deciding_momentum.json`. Corte 2026-05-25.
  **Auditoría:** intercepto libre capturaba el artefacto de orientación
  por id → forzado a 0 por simetría (coef. 0.587, 30,394 partidos);
  93 partidos Davis con best_of mal registrado (2-0 al "decisivo")
  excluidos; camino BO5 como orden G/P (GPPG/PGPG/PPGG), no marcador.
- 10,036 decisivos: ganador del set previo gana 53.0% vs 50.4%
  esperado, residuo +2.67/100 (SE 0.5). Margen: 6-2 +5.09, tiebreak
  +1.27 (50.2% obs). Arcilla +0.94, dura +3.65. Favorito −3.57, no
  favorito +9.22 (selección declarada). BO5 +4.60 > BO3 +2.40;
  remontada 0-2 +3.95 sin ventaja extra. 1er set BO3: 47.2%.

## Pieza 38: prórroga y primera posesión (NFL, nflverse)
- Comando: `python3 nfl/src/nfl_overtime_coin_toss.py` →
  `docs/data/nfl_overtime.json`. **Bloqueo moneda rotulado:** el pbp no
  trae ganador del sorteo ni elección (verificado en columnas);
  primera posesión = proxy observable. **Auditoría:** drives ofensivos
  = fixed_drive con pass/run; el kickoff tras TD no cuenta posesión
  (antes inflaba drives y ocultaba walk-offs).
- 102 prórrogas 2021–2026 (última 2026-11-29): primera posesión
  60-37-5, 61.9% sin empates (Wilson 51.9–70.9), 0.613 vs 0.556 WP
  nflfastR. Eras 59.1/62.5/63.0%. TD 1er drive 22/23 (pre-2025
  walk-off 14/14; 2025–26 rival poseyó, 8/9); FG 72.2%; despeje 40.5%.
  Ambos poseyeron 84.3%, media 2.43 drives.

## Pieza 39: distancia HR y efecto parque (MLB 2026, caché BIP)
- Comando: `python3 mlb/src/mlb_home_run_park_effects.py` →
  `docs/data/mlb_hr_parks.json`. Condicional a contacto (caché BIP);
  parque = home_team (sin estadio/clima/roof en caché, rotulado);
  4 HR dentro del parque fuera de medias de distancia, declarado.
- 5,570 HR, media 396.7 ft, mediana 398. ATH obs/esp 1.31 (+63.1),
  HOU 1.20 con HR cortos (380.9 ft, residuo −11.3), CHC 1.18; COL
  417.0 ft/residuo +21.2 con obs/esp 1.02; STL 0.70. Correlación
  obs/esp–residuo distancia ≈0. Jalado 7.05 HR/100 BIP, centro 2.93
  a 417.3 ft, opuesto 1.96. Máx 474 ft (×2).

## Sitio wave 11 + polish round 8 + notebooks (38 páginas)
- Nuevas: `docs/penales.html`, `docs/set-decisivo.html`,
  `docs/prorroga.html`, `docs/jonrones.html` (+JS), mismo diseño
  editorial, barras con vistas por radio, tabla ordenable, avisos de
  bloqueo visibles en penales/prórroga, errores de carga visibles.
- Navegación regenerada en las 38 páginas (4 enlaces nuevos, grafo
  completo) y 4 tarjetas en `docs/index.html`. Cifras duras del HTML
  contra los JSON.
- Polish round 8: `docs/style.css` (notice, num tabular, foco nav,
  print) y `docs/common.js` (títulos en barras dinámicas vía
  MutationObserver).
- Notebooks: 4 `.ipynb` nuevos (36–39) + índice actualizado (20
  total), lectura sobre JSON sin red; script = fuente de verdad.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 11 (todos PASS)
- `python3 tests/test_wc2022_penalties.py`, 23/17/172, espera
  13/13 vs 4/10, Argentina neto +3, tanda 41/26, sin tipo VAR.
- `python3 tests/test_atp_deciding_momentum.py`, 10,036, residuo
  +2.67, margen 6-2 > tiebreak, dura > arcilla, favorito <0< no fav.
- `python3 tests/test_nfl_overtime.py`, 102, 60-37-5, TD 22/23,
  walk-off por era, sin columna moneda.
- `python3 tests/test_mlb_hr_parks.py`, 5,570 HR suman por parque,
  ATH/HOU/COL/STL, direcciones, corr ≈0.
- Suite completa waves 1–11: 40 archivos de test PASS; `node
  --check` en los 39 JS; `python3 scripts/audit_site.py --strict`:
  38 páginas, 0 errores, 0 avisos; servidor local: index + 4
  páginas + 4 JSON nuevos → HTTP 200; 20 notebooks JSON válido.

## Reproducir wave 11
```bash
python3 football/src/wc2022_penalties_var.py
python3 tennis/src/atp_deciding_set_momentum.py
python3 nfl/src/nfl_overtime_coin_toss.py
python3 mlb/src/mlb_home_run_park_effects.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 40: transición/contraataque (fútbol WC2022, StatsBomb)
- Comando: `python3 football/src/wc2022_transitions.py` →
  `docs/data/wc2022_transitions.json`. Recuperación = posesión Regular
  Play/From Counter con equipo distinto a la posesión anterior del
  mismo periodo (fuera saques/córner/falta); transición = tiro sin
  penal ≤10 s del inicio de la posesión; sensibilidad 5/8/15/20 s.
  **Auditoría:** posesiones periodo 5 excluidas (Other 226→185);
  asentado definido >15 s o no-recuperación para no solapar ventanas.
- 4,032 recuperaciones, 109 tiros ≤10 s (2.6% de posesiones), 15
  goles, xG/tiro 0.114 vs 0.095 asentado; ≤5 s 0.145, ≤15 s 0.119,
  banda 30+ s 0.084. Zona: ataque 17.5% tiro rápido/0.021 xG por
  recuperación, medio 4.1%/0.0048, defensivo 0.5%/0.0007. Inglaterra
  0.0114, Ecuador 0.0111, Canadá 0 tiros rápidos.

## Pieza 41: break points (tenis ATP, Sackmann)
- Comando: `python3 tennis/src/atp_break_points.py` →
  `docs/data/atp_break_points.json`. Corte 2026-05-25, espejo de
  archivo CC BY-NC-SA 4.0. **Campos verificados:** bpSaved/bpFaced
  agregados por partido; NO hay punto a punto ni estado del juego
  (15-40/30-40) ni tipo de saque en el break point, rotulado en
  página/JSON, cero afirmaciones de ese tipo. Sin RET/W/O.
- 29,582 partidos, 400,702 BP: salvados 61.1% vs 64.0% saque no-BP
  (−2.86/100), conversión +2.86. Superficie cambia nivel, no brecha
  (arcilla conv. 40.1%, hierba salva 63.8%). Sinner salva +0.06
  (n=2,176), Djokovic −2.71 encogido; Kyrgios convierte +5.81
  encogido. Persistencia split-half r=0.18 salvar / 0.20 convertir.

## Pieza 42: goles de campo (NFL, nflverse)
- Comando: `python3 nfl/src/nfl_field_goals.py` →
  `docs/data/nfl_field_goals.json`. Corte 2026-12-10 (2026 en curso).
  **Auditoría:** logística lineal calibraba mal (40–44: −32.6 obs−esp;
  50–54: +25.0) → término cuadrático añadido y declarado; bloqueado
  (119) = fallo con sensibilidad sin bloqueados. **Clima verificado:**
  temp/wind solo en 3,329/6,412 intentos (3,316 de 4,152 outdoor);
  cortes solo con dato, sin imputar.
- 6,412 intentos, 85.3%, media 39.7 yd. Modelo: 30 yd 96.4%, 40
  88.1%, 50 73.4%, 60 58.1%; sin bloqueados 50 yd 75.4%. Media
  38.6 yd (2021) → 40.9 (2026), coef./temporada ajustado +0.041.
  Outdoor −46.2 obs−esp, domo/cerrado +34.3. Dicker +8.4 encogido,
  Fairbairn +7.8, Moody −4.7 (mín. 50).

## Pieza 43: tercera vuelta (MLB 2026, caché BIP)
- Comando: `python3 mlb/src/mlb_times_through_order.py` →
  `docs/data/mlb_tto.json`. **Campos verificados:** n_thruorder_pitcher
  presente por BIP; caché solo hit_into_play (sin ponches/bases/
  tomados, pitch_number del turno) → condicional a contacto rotulado;
  player_name es el bateador (lanzador por id). **Auditoría:** velo
  vacía en celdas pequeñas protegida (StatisticsError en pareado).
- 123,430 BIP (25 mar–27 sep 2026): xwOBA 0.357/0.367/0.376 en
  1ª/2ª/3ª, 4ª+ 0.398 (302 BIP). Pareado 3,977 salidas: +0.019 xwOBA
  (SE 0.005), EV +1.26 mph, velocidad −0.92 mph. Inning 7+ 0.355
  (bullpen). Mezcla: 4-seam 29.7%→26.9%, cambio 10.9%→14.3%.

## Sitio wave 12 + polish round 9 + notebooks (42 páginas)
- Nuevas: `docs/transicion.html`, `docs/break-points.html`,
  `docs/pateadores.html`, `docs/tercera-vuelta.html` (+JS), mismo
  diseño editorial, barras con vistas por radio, tabla ordenable,
  avisos de límite visibles (break points/tercera vuelta), dateline
  «En curso · push en cola» (sin push; remoto sigue en Wave 2).
- Navegación regenerada en las 42 páginas (4 enlaces nuevos, grafo
  completo) y 4 tarjetas en `docs/index.html`. Cifras duras del HTML
  contra los JSON.
- Polish round 9: `docs/style.css` (jerarquía lede/KPI, transición de
  barras con prefers-reduced-motion, control activo subrayado, móvil
  640px, print) y `docs/common.js` (barras enfocables con aria-label).
- Notebooks: 4 `.ipynb` nuevos (40–43) + índice actualizado (24
  total), lectura sobre JSON sin red; script = fuente de verdad.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 12 (todos PASS)
- `python3 tests/test_wc2022_transitions.py`, 4,032 recuperaciones,
  109/15 transición, zonas suman, Inglaterra/Canadá.
- `python3 tests/test_atp_break_points.py`, 400,702 BP, −2.86,
  superficie/era suman, Sinner/Kyrgios, sin estado del juego.
- `python3 tests/test_nfl_field_goals.py`, 6,412/5,466, pred
  50/60, buckets/temporadas suman, Dicker/Moody, clima 3,316.
- `python3 tests/test_mlb_tto.py`, 123,430 BIP, xwOBA por vuelta,
  pareado 3,977, límite condicional.
- Suite completa waves 1–12, `node --check`, audit --strict y HTTP
  local: ver reporte de la wave (42 páginas).

## Reproducir wave 12
```bash
python3 football/src/wc2022_transitions.py
python3 tennis/src/atp_break_points.py
python3 nfl/src/nfl_field_goals.py
python3 mlb/src/mlb_times_through_order.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 44: calibración xG (fútbol WC2022, StatsBomb)
- Comando: `python3 football/src/wc2022_xg_calibration.py` →
  `docs/data/wc2022_xg_calibration.json`. **Auditoría:** 172 goles del
  marcador = 169 goles de tiro + 3 autogoles sin tiro ni xG (eventos
  Own Goal For); calibración sobre 1,453 tiros, principal sin penales
  (1,430). SE binomial por decil; recalibración logística propia.
- Sin penal: 152 goles vs 137.88 xG (+14.1, z≈1.4); Brier 0.0762 vs
  0.0950 tasa base (skill 19.8%), log-loss 0.2665 vs 0.3387, ECE
  0.0156, recalibración a=+0.25/b=1.064. Decil 9: 34 vs 25.15
  (z=1.95); pie izquierdo +11.86 (z=2.15, cortes múltiples, pista no
  sesgo probado). Países Bajos +5.01, Bélgica −2.69; Mbappé sin penal
  6 goles desde 2.67 xG. Penales 17/23 vs 18.02 esperados.

## Pieza 45: especialización por superficie (tenis ATP, Sackmann)
- Comando: `python3 tennis/src/atp_surface_specialization.py` →
  `docs/data/atp_surface_specialization.json`. Corte 2026-05-25,
  espejo CC BY-NC-SA 4.0. **Auditoría:** hierba con mínimo 80 dejaba
  1 jugador (Mannarino) → mínimo 40 declarado (39 cualifican);
  2015 burn-in del Elo sin acumular residuos; split-half mínimo 40
  por mitad dura/arcilla, 20 hierba.
- 31,793 partidos. Arcilla: Darderi +11.86, Musetti +9.84, Ruud
  +9.53; Medvedev −11.18. Hierba: Mannarino +9.03 (arcilla −15.61).
  Contraste arcilla−dura: Djere +16.02, Humbert −17.33. Persistencia
  r=0.424 dura (n=56), 0.252 arcilla (32), 0.223 hierba (10). El Elo
  general absorbe parte del efecto: cota inferior, declarado.

## Pieza 46: dos puntos (NFL, nflverse)
- Comando: `python3 nfl/src/nfl_two_point_decisions.py` →
  `docs/data/nfl_two_point.json`. Corte 2026-12-10. **Verificado:**
  score_differential del intento = marcador tras TD antes de
  convertir. Sin WP contrafactual en caché → EV en PUNTOS rotulado,
  no en victorias. Reusa betas FG pieza 42 (pred. 33 yd 94.65%).
- 8,111 oportunidades: 782 por dos, 48.21% dentro; XP 95.09%
  (6,969/7,329). EV dos 0.964 vs XP 0.951, equilibrio P(2)=47.54%.
  Carrera 58.49% (212) vs pase 44.39% (570), selección declarada.
  Intento: Q1–Q3 4.46%, Q4 ≤5 min 26.37%; abajo 2: 82.6%, arriba 1:
  86.4%, abajo 1: 4.58%. TEN éxito encogido 58.25%, LV 37.89%.

## Pieza 47: platoon (MLB 2026, caché BIP)
- Comando: `python3 mlb/src/mlb_platoon_splits.py` →
  `docs/data/mlb_platoon.json`. **Campos verificados:** stand y
  p_throws por BIP; sin campo ambidiestro → observable 30+ BIP por
  lado (44), proxy declarado y excluido de la tabla de bateadores.
  Condicional a contacto rotulado (sin ponches/bases).
- 123,382 BIP (25 mar–27 sep 2026): manos opuestas 0.369 vs mismo
  lado 0.352 xwOBA (+0.017). Zurdo: 0.346 vs zurdo → 0.372 vs
  diestro (+0.026); diestro: +0.009 contra zurdo. Celda peor
  zurdo-zurdo (EV 86.5, 3.55 HR/100). Mayo brecha encogida −0.103,
  Kurtz +0.082; Marte 0.415 como diestro vs 0.358 como zurdo.

## Sitio wave 13 + polish round 10 + notebooks (46 páginas)
- Nuevas: `docs/calibracion-xg.html`, `docs/superficies.html`,
  `docs/dos-puntos.html`, `docs/platoon.html` (+JS), mismo diseño
  editorial, barras con vistas por radio, tabla ordenable, avisos de
  límite visibles (superficies/dos puntos/platoon), dateline «En
  curso · push en cola» (sin push; remoto sigue en Wave 2).
- Navegación regenerada en las 46 páginas (4 enlaces nuevos, grafo
  completo) y 4 tarjetas en `docs/index.html`. Cifras duras del HTML
  contra los JSON.
- Polish round 10: `docs/style.css` (nav larga con scrollbar-gutter,
  foco en tarjetas, móvil 640px, print) y `docs/common.js`
  (aria-label de sección actual en nav).
- Notebooks: 4 `.ipynb` nuevos (44–47) + índice actualizado (28
  total), lectura sobre JSON sin red; script = fuente de verdad.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 13 (todos PASS)
- `python3 tests/test_wc2022_xg_calibration.py`, 169+3=172, 152 vs
  137.88, Brier skill, deciles suman, Países Bajos/Bélgica/Mbappé.
- `python3 tests/test_atp_surface_specialization.py`, 31,793,
  Darderi/Medvedev/Mannarino, split-half, Djere/Humbert.
- `python3 tests/test_nfl_two_point.py`, 782/377, EV, carrera vs
  pase, abajo 2/arriba 1/abajo 1, FG 33 yd.
- `python3 tests/test_mlb_platoon.py`, 123,382 BIP, +0.017, celdas
  suman, 44 ambidiestros, Mayo, límite condicional.
- Suite completa waves 1–13: 48 archivos de test PASS; `node
  --check` en los 47 JS; `python3 scripts/audit_site.py --strict`:
  46 páginas, 0 errores, 0 avisos; servidor local: index + 4
  páginas + 4 JSON + 4 JS nuevos → HTTP 200; 28 notebooks JSON válido.

## Reproducir wave 13
```bash
python3 football/src/wc2022_xg_calibration.py
python3 tennis/src/atp_surface_specialization.py
python3 nfl/src/nfl_two_point_decisions.py
python3 mlb/src/mlb_platoon_splits.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 14 (2026-12-13)

Todo local; sin push (remoto sigue en Wave 2; piezas 40–51 «En curso ·
push en cola»). Sin gasto, sin publicación social (4 borradores
`content/drafts/wave14-*.md`), sin datos fabricados.

## Verificación de campos (antes de construir)
- Fútbol: pass.type Throw-in 2,617 / Free Kick 1,768 / Goal Kick 1,002 /
  Kick Off 307 / Corner 569 en caché StatsBomb 64 partidos.
- Tenis: el marcador trae puntos del perdedor del tiebreak entre
  paréntesis (7-6(5)=7-5); NO hay secuencia punto a punto ni primer
  sacador → sin mini-breaks, rotulado; solo agregados CC BY-NC-SA,
  espejo con corte 2026-05-25.
- NFL: play_type=punt 11,998 REG con kick_distance/return/touchback/
  inside20/fair/blocked/punter/ep; EP de nflfastR (nflverse CC-BY).
- MLB: hc_x/hc_y + if/of_fielding_alignment presentes en la caché BIP;
  caché SOLO 2026 → comparación pre/post prohibición del shift (2023)
  imposible y no afirmada; condicional a contacto, rotulado.

## Pieza 48: reinicios (fútbol)
- `python3 football/src/wc2022_restarts.py` → `docs/data/wc2022_restarts.json`.
- Banda 0.0029 xG/15 s (5 goles) vs córner 0.0347 (12×); banda
  defensivo neto −0.0007, ofensivo +0.0046; FK ofensivo 0.0132 (9 goles);
  meta corto <20 completa 99.7% neto ≈0 (+0.0017 a 30 s), largo 50+
  completa 35.4% neto +0.0035. Residuo equipo: Suiza +0.78, Inglaterra
  −0.64 (ruido 3–7 partidos, declarado).

## Pieza 49: tiebreaks a fondo (tenis)
- `python3 tennis/src/atp_tiebreak_deep.py` → `docs/data/atp_tiebreak_deep.json`.
- 15,238 TB (1 sin paréntesis excluido), 23.3% extendidos, decisivo
  24.4%. Modelo saque/resto (DP exacta, promedia primer sacador):
  Brier 0.247 vs 0.250 moneda; calibración tímida (decil alto 54.9%
  esp. vs 61.4% obs.). Djokovic 67.4% vs 56.7% esp. (+10.7/100);
  residuo split-half r=0.005 (65 jug., mín. 30/mitad) vs crudo r=0.16.
- Corrección en auditoría: orientar la calibración por ganador del
  partido sesgaba a ~79%; se orienta por nombre alfabético.

## Pieza 50: despejes (NFL)
- `python3 nfl/src/nfl_punt_decisions.py` → `docs/data/nfl_punt_decisions.json`.
- 11,998 despejes: bruto 46.9, neto campo 41.7, touchback 7.3%,
  dentro-20 38.2%, bloqueados 54. Territorio propio neutral 7,672:
  modelo EP pide ir 33.1%, despeje en 86.2% de esos casos, 0.098
  EP/decisión; 4ª y 1 despeje 61.6%, 4ª y 2 93.1%. EP ≠ WP, rotulado.
  Pateador neto residual encogido: Cooke +1.61, Fox +1.56.

## Pieza 51: spray y defensa (MLB)
- `python3 mlb/src/mlb_spray_defense.py` → `docs/data/mlb_spray_defense.json`.
- 123,321 BIP: pull 44.8%; centro 0.409/0.419 xwOBA > pull
  0.378/0.385 > opuesto 0.27. Alineación: Standard 63.6%, shade 26.1%,
  strategic 10.2%. Roletazo pull pareado (173 bateadores): AVG
  0.187→0.179 no estándar, xwOBA 0.222→0.225. Uso equipo: NYY 48.6%,
  MIL 23.9%. Schwarber pull 60.2%.

## Sitio wave 14
- Páginas `docs/reinicios.html`, `docs/tiebreaks.html`,
  `docs/despejes.html`, `docs/spray-defensa.html` (+JS), mismo diseño
  editorial, barras por radio, tablas ordenables, avisos de límite.
- Navegación regenerada en las 50 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 11: `docs/style.css` +
  `docs/common.js`. Notebooks 48–51 + índice (32 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 14 (todos PASS)
- 4 tests nuevos (reinicios/tiebreaks/despejes/spray) + suite completa
  waves 1–14, `node --check` en todos los JS,
  `python3 scripts/audit_site.py --strict`, servidor local HTTP 200
  en páginas/JSON/JS nuevos. Cifras duras del HTML contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin ponches/tomados) y solo
  2026. Tenis: espejo CC BY-NC-SA corte 2026-05-25, agregados.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY.

## Reproducir wave 14
```bash
python3 football/src/wc2022_restarts.py
python3 tennis/src/atp_tiebreak_deep.py
python3 nfl/src/nfl_punt_decisions.py
python3 mlb/src/mlb_spray_defense.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 15 (2026-12-13)

Todo local; sin push (remoto sigue en Wave 2; piezas 40–55 «En curso ·
push en cola»). Sin gasto, sin publicación social (4 borradores
`content/drafts/wave15-*.md`), sin datos fabricados.

## Verificación de campos (antes de construir)
- Fútbol: shot.freeze_frame existe SOLO en tiros (sin tracking continuo
  en open data) → compactez proxy condicionada a conceder el tiro,
  rotulada; frame recortado (media 9.08 rivales de 11).
- Tenis: NO hay puntos ATP otorgados por ronda (solo rank_points
  previos) → defensa de puntos no calculable; pivote a remontada desde
  set abajo. Agregados CC BY-NC-SA, espejo corte 2026-05-25.
- NFL: qb_hit y sack presentes; sin hurries/throwaway charting en pbp
  abierto → proxy rotulado, selección declarada. nflverse CC-BY.
- MLB: pitch_type + balls/strikes + xwOBA/EV en caché BIP; caché solo
  2026 y solo contacto → condicional a contacto, rotulado.

## Pieza 52: compactez defensiva (fútbol)
- `python3 football/src/wc2022_defensive_compactness.py` →
  `docs/data/wc2022_defensive_compactness.json`.
- 1,424 tiros con frame: pocos entre tiro y portería 0.174 xG vs muro
  0.037 (corr. tiro −0.49); bloque hundido 0.137 vs alto 0.060;
  estrecho 0.117 > ancho 0.078; defensor pegado 0.110 > libre 0.086
  (selección). Brasil 0.052 xG/tiro concedido, Serbia 0.146.

## Pieza 53: remontadas (tenis)
- `python3 tennis/src/atp_comeback_set_down.py` → `docs/data/atp_comeback.json`.
- 30,909 set abajo: remonta 19.7%; favorito claro 35.4%, no favorito
  claro 8.8%; 0-2 best-of-5 6.2% (244/3,929); primer set TB 24.5% vs
  18.5%; BO5 22.4% vs BO3 19.0%. Djokovic 50.3% (73/145, encogido 43.7%).

## Pieza 54: presión al QB (NFL)
- `python3 nfl/src/nfl_qb_pressure_proxy.py` → `docs/data/nfl_qb_pressure.json`.
- 110,052 dropbacks: limpio +0.150 EPA (67.3% comp.), golpeado −0.234
  (40.4%, INT 4.3%), sack −1.417. Golpe+sack 15.6%; 3º y 7+ 23.4% vs
  1er down 12.8%. Persistencia QB r=0.64 > equipo 0.45. Residuo bajo
  golpe encogido: Prescott +0.147, Heinicke −0.167.

## Pieza 55: tipo y conteo (MLB)
- `python3 mlb/src/mlb_pitch_type_count.py` → `docs/data/mlb_pitch_type_count.json`.
- 123,869 BIP: recta 0.384 xwOBA (residuo conteo +0.022), cambio 0.334
  (−0.025), splitter 0.336, sweeper 0.341; sinker EV 89.1/HR 3.1%.
  Conteo 3-0 0.463 (245 BIP), 0-2 0.325; adelante bateador 0.389 vs
  dos strikes 0.343.

## Sitio wave 15
- Páginas `docs/compactez.html`, `docs/remontadas.html`,
  `docs/presion-qb.html`, `docs/tipo-conteo.html` (+JS), mismo diseño
  editorial, barras por radio, tablas ordenables, avisos de límite.
- Navegación regenerada en las 54 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 12: `docs/style.css` +
  `docs/common.js`. Notebooks 52–55 + índice (36 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 15 (todos PASS)
- 4 tests nuevos (compactez/remontadas/presión/tipo-conteo) + suite
  completa waves 1–15: 56 archivos PASS; `node --check` en 55 JS;
  `python3 scripts/audit_site.py --strict`: 54 páginas, 0 errores,
  0 avisos; servidor local HTTP 200 en index + 4 páginas + 4 JS +
  4 JSON nuevos. Cifras duras del HTML contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin ponches/tomados) y solo
  2026. Tenis: espejo CC BY-NC-SA corte 2026-05-25, agregados, sin
  puntos por ronda. StatsBomb no comercial, periodo 5 excluido,
  freeze frame solo en tiros. nflverse CC-BY, sin presión charting.

## Reproducir wave 15
```bash
python3 football/src/wc2022_defensive_compactness.py
python3 tennis/src/atp_comeback_set_down.py
python3 nfl/src/nfl_qb_pressure_proxy.py
python3 mlb/src/mlb_pitch_type_count.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 16 (2026-12-13)

Todo local; sin push (remoto sigue en Wave 2; piezas 40–59 «En curso ·
push en cola»). Sin gasto, sin publicación social (4 borradores
`content/drafts/wave16-*.md`), sin datos fabricados.

## Verificación de campos (antes de construir)
- Fútbol: period/minute/second + shot xG/outcome + Own Goal For (3);
  periodo 5 tanda excluida; periodos 3–4 prórroga en 5 partidos.
- Tenis: winner/loser id, fecha, superficie en espejo CC BY-NC-SA
  corte 2026-05-25; Elo secuencial pieza 6/45, agregados por pareja.
- NFL: wp/epa/play_type/qtr/passer en pbp (nflverse CC-BY); WP y EPA
  de nflfastR, no propios; 2026 en curso semanas 1–14.
- MLB: launch_speed/xwOBA/batter en caché BIP; solo 2026 y solo
  contacto → envejecimiento imposible, pivote a forma/consistencia EV.

## Pieza 56: estado del marcador (fútbol)
- `python3 football/src/wc2022_game_state.py` → `docs/data/wc2022_game_state.json`.
- 1,430 tiros sin penal, 172 goles reconstruidos, exposición simétrica
  (+1/−1: 2,074.3 min-equipo). 75'+ perdiendo 4.19 tiros/30, 0.072
  xG/tiro, 0.302 xG/30; liderando 2.98, 0.139, 0.414. +2: 0.426 xG/30;
  −2: 0.230. Prórroga 44 tiros, 3.90/30, 0.342 xG/30 (selección).

## Pieza 57: head-to-head vs Elo (tenis)
- `python3 tennis/src/atp_h2h_residuals.py` → `docs/data/atp_h2h_residuals.json`.
- 28,931 partidos 2016+ (2015 burn-in), 126 parejas 8+: dispersión
  residuo 0.139 < azar binomial 0.144 (exceso 0); split-half alterno
  r=−0.086 (51 parejas 10+). Extremos: Zverev 8-0 Cilic (4.6 esp.),
  Fritz +33.1/100 vs Zverev (14). Resultado nulo, publicado como tal.

## Pieza 58: garbage time (NFL)
- `python3 nfl/src/nfl_garbage_time.py` → `docs/data/nfl_garbage_time.json`.
- 192,048 jugadas: garbage (WP≤5% o ≥95%) 15.09% jugadas, 14.33%
  yardas. Perdiendo feo −0.056 EPA, 77.22% pase, INT 2.85% vs neutral
  +0.016/57.06%/1.98%. QB perdiendo feo −0.084 EPA/db; ganando feo
  +0.086 (selección). Cuota yardas garbage QB máx. DeVito 33.33%.

## Pieza 59: consistencia EV (MLB)
- `python3 mlb/src/mlb_ev_consistency.py` → `docs/data/mlb_ev_consistency.json`.
- 123,430 BIP: media 88.34, mediana 91.2, p90 104.3, skew −1.09.
  Split-half 270 bateadores: p90 r=0.91 > media 0.828 > hard-hit 0.786;
  sd 0.568. Predicción xwOBA otra mitad: p90 0.706, media 0.686,
  sd −0.053. Cruz p90 111.24; Arraez brecha 10.84, xwOBA 0.298.

## Sitio wave 16
- Páginas `docs/estado-marcador.html`, `docs/h2h.html`,
  `docs/garbage-time.html`, `docs/consistencia-ev.html` (+JS), mismo
  diseño editorial, barras por radio, tablas ordenables, avisos.
- Navegación regenerada en las 58 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 13: `docs/style.css` +
  `docs/common.js`. Notebooks 56–59 + índice (40 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 16 (todos PASS)
- 4 tests nuevos (estado/H2H/garbage/EV) + suite completa waves 1–16:
  60 archivos PASS; `node --check` en 59 JS;
  `python3 scripts/audit_site.py --strict`: 58 páginas, 0 errores,
  0 avisos; servidor local HTTP 200 en index + 4 páginas + 4 JS +
  4 JSON nuevos; 40 notebooks JSON válido. Cifras duras del HTML
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin ponches/tomados) y solo
  2026. Tenis: espejo CC BY-NC-SA corte 2026-05-25, agregados.
  StatsBomb no comercial, periodo 5 excluido, freeze frame solo en
  tiros. nflverse CC-BY, sin presión charting.

## Reproducir wave 16
```bash
python3 football/src/wc2022_game_state.py
python3 tennis/src/atp_h2h_residuals.py
python3 nfl/src/nfl_garbage_time.py
python3 mlb/src/mlb_ev_consistency.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 17 (2026-12-13)

Todo local; sin push (remoto sigue en Wave 2; piezas 40–63 «En curso ·
push en cola»). Sin gasto, sin publicación social (4 borradores
`content/drafts/wave17-*.md`), sin datos fabricados.

## Verificación de campos (antes de construir)
- Fútbol: Pass location/end_location/length/outcome/type + Carry
  end_location; xT rejilla pieza 7 reusada; periodo 5 excluido.
- Tenis: winner_rank/loser_rank previos en espejo CC BY-NC-SA corte
  2026-05-25; agregados.
- NFL: FTN trae is_motion/is_no_huddle/qb_location 2022–2026; NO hay
  campo de shift (cabecera verificada) → pieza de motion, rotulada.
  nflverse CC-BY.
- MLB: launch_speed/launch_angle/xwOBA en caché BIP; NO hay etiqueta
  barrel oficial → cuña reconstruida de anclas públicas MLB
  (98:26–30, 99:25–31, 100:24–33, 116:8–50, interpolación lineal),
  declarada. Caché solo 2026 y solo contacto.

## Pieza 60: cambio de orientación y conducciones (fútbol)
- `python3 football/src/wc2022_switch_carries.py` →
  `docs/data/wc2022_switch_carries.json`.
- 62,252 pases abiertos, 53,764 conducciones. Switch |Δy|≥30 (4,912):
  0.0040 xT/intento vs 0.0013 resto, 77.1% acierto, Δx +12.3, tiro
  posterior 14.2%. Diagonal larga 0.0032/intento, 54.0% acierto.
  xT/intento monótono en |Δy|. España 60.0 switches/partido.
  Conduciendo: Musiala 1.44 xT positivo (160), Messi 1.34, Mbappé 1.33.

## Pieza 61: ranking vs Elo (tenis)
- `python3 tennis/src/atp_rank_vs_elo.py` →
  `docs/data/atp_rank_vs_elo.json`.
- 28,455 partidos 2016+: ranking acierta 64.26%, Elo 64.03%;
  desacuerdo 5,299 (18.6%), pick Elo gana 49.39%. Brecha Elo 150+:
  66.13% (248); 0–25: 44.65%; arcilla 46.3%. Pool activo 143:
  Mannarino ranking 45 vs rango Elo 121; Shang 262 vs 74 (regreso).

## Pieza 62: motion pre-snap (NFL)
- `python3 nfl/src/nfl_motion_epa.py` → `docs/data/nfl_motion.json`.
- 157,316 jugadas, join 100%. Uso 37.59% (2022) → 58.54% (2026).
  EPA ajustado con motion +0.004 vs −0.004; pase +0.007/−0.006,
  carrera ~0. Play-action+motion +0.049 vs PA quieto +0.016; pase
  sin engaño −0.011 vs −0.010. Uso equipo persiste r=0.744;
  MIA 2023 79.4%.

## Pieza 63: auditoría barrel (MLB)
- `python3 mlb/src/mlb_barrel_audit.py` →
  `docs/data/mlb_barrel_audit.json`.
- 123,430 BIP: barrel reconstruido 8,801 (7.13%), xwOBA 1.287,
  HR 51.07%. EV≥98 ≤5° fuera: 0.644/HR 9.24%. EV 95–98 ángulo
  26–30°: 0.435. Persistencia split-half barrel% r=0.715 <
  hard-hit 0.786; predicción xwOBA otra mitad 0.674 vs 0.684.
  Judge barrel% 20.26% (153 BIP), Wood 17.51% (337).

## Sitio wave 17
- Páginas `docs/cambio-orientacion.html`, `docs/ranking-elo.html`,
  `docs/motion.html`, `docs/barrel.html` (+JS), mismo diseño
  editorial, barras por radio, tablas ordenables, avisos de límite.
- Navegación regenerada en las 62 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 14: `docs/style.css` +
  `docs/common.js`. Notebooks 60–63 + índice (44 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 17 (todos PASS)
- 4 tests nuevos (switch/ranking-elo/motion/barrel) + suite completa
  waves 1–17: 64 archivos PASS; `node --check` en 63 JS;
  `python3 scripts/audit_site.py --strict`: 62 páginas, 0 errores,
  0 avisos; servidor local HTTP 200 en index + 4 páginas + 4 JS +
  4 JSON nuevos; 44 notebooks JSON válido. Cifras duras del HTML
  contra los JSON (corregido 28,455 partidos ATP en la verificación).

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin ponches/tomados) y solo
  2026, sin etiqueta barrel oficial. Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados. StatsBomb no comercial, periodo 5 excluido.
  nflverse CC-BY, FTN sin shift.

## Reproducir wave 17
```bash
python3 football/src/wc2022_switch_carries.py
python3 tennis/src/atp_rank_vs_elo.py
python3 nfl/src/nfl_motion_epa.py
python3 mlb/src/mlb_barrel_audit.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 18 (2026-12-13)

Todo local; sin push (remoto sigue en Wave 2; piezas 40–67 «En curso ·
push en cola»). Sin gasto, sin publicación social (4 borradores
`content/drafts/wave18-*.md`), sin datos fabricados.

## Verificación de campos (antes de construir)
- Fútbol: Duel Aerial Lost (2,204) + aerial_won en Pass/Clearance/
  Shot/Miscontrol (2,204 exactos, emparejados); 50/50 outcome (236);
  tackle outcome; periodo 5 excluido.
- Tenis: winner_entry/loser_entry Q/WC/LL/PR/SE en espejo CC BY-NC-SA
  corte 2026-05-25; Elo secuencial pieza 6/57/61, agregados.
- NFL: players.csv draft_year/round/pick + rookie_season; join
  passer_player_id=gsis_id 100% en pases 2021 y 2026; pbp
  qb_dropback/qb_epa. Cohortes 2021–2026 (años 1–3 observables).
- MLB: bb_type/pitcher en caché BIP; nombres desde
  pitch_arsenal_2026.csv. Solo 2026 y solo contacto.

## Pieza 64: duelos y segunda jugada (fútbol)
- `python3 football/src/wc2022_duels_second_ball.py` →
  `docs/data/wc2022_duels.json`.
- Aéreo ganado xG neto 10 s +0.0008 vs perdido −0.0008; tackle
  +0.0039 vs −0.0038 (brecha ~5x). 50/50 ganado tiro 5.8% vs 0.7%
  (n=236). Aéreo ganado 56.3% tercio propio, 43.7% rival; ganado en
  rival +0.0096 neto, en propio −0.0061. Lovren 78.1% (32).

## Pieza 65: entrada al cuadro vs Elo (tenis)
- `python3 tennis/src/atp_entry_types.py` →
  `docs/data/atp_entry_types.json`.
- 28,931 partidos 2016+: Q +4.25/100 (5,734 filas), WC −2.33,
  LL −1.04, PR −0.31, directo no sembrado +0.07. Q Masters +7.42,
  arcilla +5.06, césped +0.14; WC arcilla −4.92.

## Pieza 66: QB novato y capital de draft (NFL)
- `python3 nfl/src/nfl_rookie_qb_draft.py` →
  `docs/data/nfl_rookie_qb_draft.json`.
- Años 1–3: pick 1–10 −0.014 EPA/db (12,568), 11–32 −0.021,
  106+ −0.079, no drafteado −0.240. Año 1: 11–32 +0.006 > top-10
  −0.056. Supervivencia año 3: 66.7% vs 6.3% vs 0%. Spearman
  pick–EPA −0.31 (28 QB); Purdy pick 262 +0.191 lidera.

## Pieza 67: rodados vs elevados (MLB)
- `python3 mlb/src/mlb_gb_fb_pitchers.py` →
  `docs/data/mlb_gb_fb_pitchers.json`.
- 123,929 BIP, 135 lanzadores 300+: quintil rodador GB% 49.8%
  xwOBA 0.360/HR 3.68% vs elevado GB% 35.2% 0.371/5.49%;
  HR/elevado 13.5% vs 13.7% plano. GB% vs HR/BIP r=−0.52, vs
  HR/elevado −0.04. Persistencia GB% 0.66 > xwOBA 0.28 > HR% 0.18.

## Sitio wave 18
- Páginas `docs/duelos.html`, `docs/entrada-cuadro.html`,
  `docs/draft-qb.html`, `docs/rodados.html` (+JS), mismo diseño
  editorial, barras por radio, tablas ordenables, avisos de límite.
- Navegación regenerada en las 66 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 15: `docs/style.css` +
  `docs/common.js`. Notebooks 64–67 + índice (48 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 18 (todos PASS)
- 4 tests nuevos (duelos/entrada/draft-qb/rodados) + suite completa
  waves 1–18: 68 archivos PASS; `node --check` en 67 JS;
  `python3 scripts/audit_site.py --strict`: 66 páginas, 0 errores,
  0 avisos; servidor local HTTP 200 en index + 4 páginas + 4 JS +
  4 JSON nuevos; 48 notebooks JSON válido. Cifras duras del HTML
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin ponches/tomados) y solo
  2026, sin etiqueta barrel oficial. Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados. StatsBomb no comercial, periodo 5 excluido.
  nflverse CC-BY, FTN sin shift.

## Reproducir wave 18
```bash
python3 football/src/wc2022_duels_second_ball.py
python3 tennis/src/atp_entry_types.py
python3 nfl/src/nfl_rookie_qb_draft.py
python3 mlb/src/mlb_gb_fb_pitchers.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 19 (2026-12-13)

Todo local; sin push (remoto sigue en Wave 2; piezas 40–71 «En curso ·
push en cola»). Sin gasto, sin publicación social (4 borradores
`content/drafts/wave19-*.md`), sin datos fabricados.

## Verificación de campos (antes de construir)
- Fútbol: possession/possession_team/timestamp/location por evento;
  play_pattern separa origen; xG sin penal separable. Sin tracking.
- Tenis: NO hay fecha exacta de partido, tourney_date es inicio del
  torneo (2024: 33/55 fechas únicas en lunes) y match_num ordena
  rondas; minutes falta en 9.8%. Carga 7/14 = proxy por semana de
  torneo declarado; carga/minutos en torneo exactos.
- NFL: yardline_100/down/goal_to_go/epa/touchdown/turnover en pbp;
  personnel AUSENTE en pbp y FTN (cero afirmaciones 11/12/21); FTN
  qb_location/n_offense_backfield/n_defense_box/is_qb_sneak/
  is_play_action como proxy rotulado.
- MLB: bb_type popup (ángulo medio 65.9°) en caché BIP; sin etiqueta
  infield fly oficial ni ponches: proxy condicional a contacto.

## Pieza 68: velocidad de construcción y directness (fútbol)
- `python3 football/src/wc2022_buildup_speed.py` →
  `docs/data/wc2022_buildup.json`.
- 8,721 posesiones inicio x<80 (de 10,770): xG/posesión 0.0008
  (0–5 s) → 0.0108 (10–20) → 0.0201 (45+ s, tiro 18.1%); xG/tiro
  pico 0.113 en 10–20 s, 0.080 en 30–45 s. Inicio propio rápida
  0.0013 vs elaborada 0.0148. Directness Túnez 3.43 / España 1.45
  (mediana 25.0 s); corr. directness–xG/posesión −0.32, duración
  +0.39. Supervivencia declarada; sensibilidad juego abierto en JSON.

## Pieza 69: carga y fatiga vs Elo (tenis)
- `python3 tennis/src/atp_fatigue_load.py` →
  `docs/data/atp_fatigue.json`.
- 28,931 partidos 2016+: previa proxy-14 0 partidos −1.84/100 vs
  Elo, 3–4 +1.64, 5+ +0.98; diferencial ≥+2 +3.08 vs ≤−2 −3.08;
  un partido más en torneo que el rival +4.08; minutos 500+ −0.80
  (n=852), 1–120 +2.15; Grand Slam plano ≈0. Carga selecciona
  forma; no causalidad.

## Pieza 70: goal-line carrera vs pase (NFL)
- `python3 nfl/src/nfl_goal_line.py` → `docs/data/nfl_goal_line.json`.
- 5,414 jugadas yardline≤3: carrera 57.9%, +0.140 EPA, TD 46.3%,
  TO 0.93%; pase −0.081, TD 35.0%, TO 1.84%. Yarda 3: pase TD
  38.9% > carrera 35.8% pero EPA −0.194 vs +0.175. Sneak +0.500
  (n=275), play-action +0.060 vs −0.177 sin engaño, backfield 2+
  +0.117 (proxy). PHI corre 79.7%, CIN 45.0%. 4ª y gol va 90.6%
  (yarda 1) a 47.4% (yarda 3).

## Pieza 71: popup e infield fly (MLB)
- `python3 mlb/src/mlb_popup_profiles.py` → `docs/data/mlb_popup.json`.
- 123,929 BIP, 9,129 popups (7.4%), xwOBA 0.031, hit 1.7%.
  Persistencia popup% r=0.63 bateador / 0.53 lanzador (xwOBA
  permitido 0.28). Mullins 17.1% vs Wood 1.8%; Lopez induce 14.4%,
  Phillips 2.4%. Sweeper 10.6%, sinker 4.5%. Corr. bateador
  popup–xwOBA −0.22, popup–HR +0.17.

## Sitio wave 19
- Páginas `docs/construccion.html`, `docs/fatiga.html`,
  `docs/goal-line.html`, `docs/popup.html` (+JS), mismo diseño
  editorial, barras por radio, tablas ordenables, avisos de límite.
- Navegación regenerada en las 70 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 16: `docs/style.css` +
  `docs/common.js`. Notebooks 68–71 + índice (52 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 19 (todos PASS)
- 4 tests nuevos (construcción/fatiga/goal-line/popup) + suite
  completa waves 1–19: 72 archivos PASS; `node --check` en 71 JS;
  `python3 scripts/audit_site.py --strict`: 70 páginas, 0 errores,
  0 avisos; servidor local HTTP 200 en index + 4 páginas + 4 JS +
  4 JSON nuevos; 52 notebooks JSON válido. Cifras duras del HTML
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin ponches/tomados) y solo
  2026. Tenis: espejo CC BY-NC-SA corte 2026-05-25, agregados, sin
  fecha exacta de partido. StatsBomb no comercial, periodo 5
  excluido. nflverse CC-BY, FTN sin personnel ni shift.

## Reproducir wave 19
```bash
python3 football/src/wc2022_buildup_speed.py
python3 tennis/src/atp_fatigue_load.py
python3 nfl/src/nfl_goal_line.py
python3 mlb/src/mlb_popup_profiles.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 20 (2026-12-13)

Todo local; sin push (remoto sigue en Wave 2; piezas 40–75 «En curso ·
push en cola»). Sin gasto, sin publicación social (4 borradores
`content/drafts/wave20-*.md`), sin datos fabricados.

## Verificación de campos (antes de construir)
- Fútbol: possession/location + end_location de Pass/Carry; primer
  cruce x>=80 por posesión; periodo 5 excluido. Sin tracking.
- Tenis: NO hay campo venue/indoor en Sackmann (solo tourney_name/
  surface/level). Pivote declarado: proxy por listas de nombres de
  torneo, solo dura; lo no listado se excluye (Shanghai techo
  retráctil, Davis Cup y carpet fuera). Sin fecha exacta de partido.
- NFL: FTN SÍ trae n_blitzers y n_pass_rushers por jugada (conteo
  charting); personnel/shift siguen ausentes (cero afirmaciones
  11/12/21). Anomalías de rango excluidas (577 dropbacks fuera de
  rushers 1–8/blitzers 0–4).
- MLB: release_speed + launch_speed en caché BIP; solo el
  lanzamiento de contacto (sin secuencia: tunneling imposible,
  rotulado). 0-0 es subconjunto de la pieza 55, aquí por velocidad.

## Pieza 72: entradas al último tercio (fútbol)
- `python3 football/src/wc2022_final_third_entries.py` →
  `docs/data/wc2022_final_third.json`.
- 5,153 entradas (47.9% de 10,770 posesiones): canal central 19.3%
  y 0.0265 xG/entrada vs izquierdo 0.0134/derecho 0.0153, tiro
  20.1% vs 13.8/13.3%. Conducción 0.0292 vs pase 0.0134;
  contraataque 0.0645 (n=121). Nace en el tercio 2,049 (0.0246);
  sin entrada 3,568 (~0 xG). Alemania 0.0427/entrada, Australia
  0.0061; corr. entradas/partido–xG/entrada 0.05.

## Pieza 73: bajo techo vs aire libre, proxy (tenis)
- `python3 tennis/src/atp_indoor_proxy.py` →
  `docs/data/atp_indoor.json`.
- 3,172 indoor-proxy / 10,077 outdoor-proxy / 15,682 excluidos de
  28,931 (2016+): saque ganado 65.0% vs 64.0%, aces 9.2% vs 8.8%,
  DF 3.3% vs 4.0%; favorito −1.36 vs −2.30/100 vs Elo. Bublik
  diferencia encogida +14.41, Rune +13.06, Shapovalov −8.02;
  split-half especialista r=0.05 (67), corr. in–out −0.12.

## Pieza 74: blitz y pass rushers FTN (NFL)
- `python3 nfl/src/nfl_blitz_rushers.py` → `docs/data/nfl_blitz.json`.
- 94,732 dropbacks 2022–2026: blitz 28.0%, EPA 0.006 vs 0.034 sin
  blitz (residuo down/distancia −0.017 vs +0.007), sack 8.3% vs
  5.9%, INT 1.9% vs 2.0%. Rushers 5: 0.026 ≈ 4: 0.029; 6+: −0.012.
  2+ blitzers −0.030. Blitz 24.1% (2022) → 31.3% (2026); MIN
  44.9%. Purdy +0.131 vs blitz; Brady/Hurts/Allen negativos.

## Pieza 75: velocidad del lanzamiento y EV (MLB)
- `python3 mlb/src/mlb_pitch_speed_ev.py` →
  `docs/data/mlb_pitch_speed.json`.
- 123,382 BIP: EV medio pico 90.0 mph vs 93–95, 88.2 vs 99+;
  xwOBA 0.373 a 90–93 vs 0.338 a 99+ (HR 4.9% vs 2.5%). Dentro de
  la recta igual (89.8/90.0/88.2). Pendiente EV por bateador:
  Lopez 0.889, Machado 0.779, France −0.253; split-half r=0.44.
  0-0: 20,477 BIP, 80–85 xwOBA 0.382 vs 99+ 0.328.

## Sitio wave 20
- Páginas `docs/tercio-final.html`, `docs/bajo-techo.html`,
  `docs/blitz.html`, `docs/velocidad-lanzamiento.html` (+JS), mismo
  diseño editorial, barras por radio, tablas ordenables, avisos.
- Navegación regenerada en las 74 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 17: `docs/style.css` +
  `docs/common.js`. Notebooks 72–75 + índice (56 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 20 (todos PASS)
- 4 tests nuevos (tercio-final/bajo-techo/blitz/velocidad) + suite
  completa waves 1–20: 76 archivos PASS; `node --check` en 75 JS;
  `python3 scripts/audit_site.py --strict`: 74 páginas, 0 errores,
  0 avisos; servidor local HTTP 200 en index + 4 páginas + 4 JS +
  4 JSON nuevos; 56 notebooks JSON válido. Cifras duras del HTML
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin ponches/tomados) y solo
  2026, sin secuencia/tunneling. Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin fecha exacta ni campo venue. StatsBomb
  no comercial, periodo 5 excluido. nflverse CC-BY, FTN sin
  personnel ni shift.

## Reproducir wave 20
```bash
python3 football/src/wc2022_final_third_entries.py
python3 tennis/src/atp_indoor_proxy.py
python3 nfl/src/nfl_blitz_rushers.py
python3 mlb/src/mlb_pitch_speed_ev.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 21 (2026-12-13)

Todo local; sin push (remoto sigue en Wave 2; piezas 40–79 «En curso ·
push en cola»). Sin gasto, sin publicación social (4 borradores
`content/drafts/wave21-*.md`), sin datos fabricados.

## Verificación de campos (antes de construir)
- Fútbol: Pass SÍ trae cut_back/cross/through_ball/shot_assist/
  goal_assist/height/type y Shot trae key_pass_id: el tipo de
  asistencia está en la fuente. Solapes: cut_back+cross 87,
  through_ball+cross 4 → jerarquía excluyente declarada.
- Tenis: NO hay altitud ni sede en Sackmann (altitud imposible, no
  se afirma). SÍ hay best_of; Bo5 = 4,993 Grand Slam de 5,415
  (confusión formato-torneo declarada). Retiros excluidos (777).
- NFL: pbp trae air_yards/epa/cpoe por intento; sin personnel/shift.
  Solo intentos (sacks/scrambles fuera).
- MLB: EV/LA/events en caché BIP; sin secuencia ni tomados/ponches:
  P(hit) condicional a contacto, declarado. Ángulo por banda ya era
  la pieza 10; aquí modelo propio con calibración temporal.

## Pieza 76: tipos de pase clave (fútbol)
- `python3 football/src/wc2022_shot_assist_types.py` →
  `docs/data/wc2022_shot_assists.json`.
- 1,430 tiros sin penal, 1,039 con pase clave: filtrado 0.222
  xG/tiro (n=43), cutback 0.152 (29, 93.1% primer toque), centro
  0.129 (218), otro 0.071 (749), sin pase clave 0.109. Por 100
  pases: filtrado 3.75, cutback 3.52, centro 2.02. Centro raso
  0.191 vs alto 0.108. Griezmann 2.54 xG asistido, Messi 2.45.

## Pieza 77: formato Bo5 vs Bo3 (tenis)
- `python3 tennis/src/atp_best_of_format.py` →
  `docs/data/atp_format.json`.
- 28,154 partidos 2016+: favorito Bo5 +1.51/100 vs Elo, Bo3 −3.00;
  brecha 100–200: +4.04 vs −3.22. Teoría sets i.i.d. 73.2% contra
  71.3% observado. Set decisivo: favorito 57.7% Bo5 (esp. 66.9%).
  Berrettini diferencia encogida +12.15, Hurkacz −6.30.

## Pieza 78: tiro profundo y agresividad (NFL)
- `python3 nfl/src/nfl_deep_shots.py` → `docs/data/nfl_deep.json`.
- 102,954 intentos 2021–2026: profundo 20+ (11.5%) +0.318 EPA,
  INT 6.1%, completos 36.1%; corto <15 +0.058/INT 1.5%; banda
  15–19 óptima +0.350. Residuo ajustado profundo +0.212. Cuota
  profunda QB persiste r=0.42 (96 pares) > EPA r=0.29; quintiles
  planos (Q1 +0.151, Q5 +0.154). Wilson 2021 18.5% profundo.

## Pieza 79: superficie de hit EV×ángulo (MLB)
- `python3 mlb/src/mlb_hit_probability_surface.py` →
  `docs/data/mlb_hit_surface.json`.
- Logística propia cúbica + crestas 15°/26°, 123,430 BIP, prueba
  temporal (39,559): AUC 0.824, Brier 0.157 (solo EV 0.678, solo
  ángulo 0.768); calibración ≤7.6 pp por decil. 90 mph/15° 65.3%,
  100/15° 75.4%. Celda EV 105+/20–30° .921 observado. Residuo
  bateador split-half r=0.17; Simpson +7.1 pp.

## Sitio wave 21
- Páginas `docs/pase-clave.html`, `docs/formato-sets.html`,
  `docs/tiro-profundo.html`, `docs/superficie-hit.html` (+JS), mismo
  diseño editorial, barras por radio, tablas ordenables, avisos.
- Navegación regenerada en las 78 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 18: `docs/style.css` +
  `docs/common.js`. Notebooks 76–79 + índice (60 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 21 (todos PASS)
- 4 tests nuevos (pase-clave/formato/deep/superficie) + suite
  completa waves 1–21: 80 archivos PASS; `node --check` en 79 JS;
  `python3 scripts/audit_site.py --strict`: 78 páginas, 0 errores,
  0 avisos; servidor local HTTP 200 en index + 4 páginas + 4 JS +
  4 JSON nuevos; 60 notebooks JSON válido. Cifras duras del HTML
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin ponches/tomados) y solo
  2026, sin secuencia/tunneling. Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin fecha exacta, sede ni altitud.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, FTN
  sin personnel ni shift.

## Reproducir wave 21
```bash
python3 football/src/wc2022_shot_assist_types.py
python3 tennis/src/atp_best_of_format.py
python3 nfl/src/nfl_deep_shots.py
python3 mlb/src/mlb_hit_probability_surface.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 22 (2026-12-13)

Todo local; sin push (remoto sigue en Wave 2; piezas 40–83 «En curso ·
push en cola»). Sin gasto, sin publicación social (4 borradores
`content/drafts/wave22-*.md`), sin datos fabricados.

## Verificación de campos (antes de construir)
- Fútbol: Shot/Pass traen body_part; NO hay pie dominante en la
  fuente → proxy propio desde pases con pie (tiros excluidos del
  proxy), sensibilidad de umbral declarada.
- Tenis: score permite aislar tiebreak de set decisivo (7-6 final,
  paréntesis = puntos del perdedor). Super tiebreak [10-x] SOLO en
  Laver/Davis (68 partidos, algunos [1-0]/[0-1]): no es formato del
  tour, excluido y contado; Masters vs Slam va como corte de nivel.
- NFL: FTN trae is_screen_pass; pbp trae yards_after_catch y
  xyac_mean_yardage (completos). Sin personnel/shift.
- MLB: sweet spot 8–32° ya era la pieza 35 (split-half r=0.265);
  aquí persistencia auditada temporal/alterno/mensual/lanzador.
  Caché BIP-only 2026, condicional a contacto.

## Pieza 80: pie débil y definición (fútbol)
- `python3 football/src/wc2022_weak_foot.py` →
  `docs/data/wc2022_weak_foot.json`.
- 1,430 tiros sin penal: débil 218, 0.101 xG/tiro, +1.83
  goles-xG/100 vs dominante 790, 0.084, +1.22 (selección: x medio
  105.0 vs 101.8, más centrado). Débil xG<.05: 0/87 goles,
  −3.22/100; .10–.20: +10.04/100 (39). Sensibilidad 20/60 y 50/65:
  débil +2.42/+1.09. Kramarić 6/9 con la mala, 2 goles; EE. UU.
  cuota débil 41.4%.

## Pieza 81: tiebreak del set final (tenis)
- `python3 tennis/src/atp_final_set_tiebreak.py` →
  `docs/data/atp_final_tiebreak.json`.
- 28,076 evaluados, 9,306 decisivos, 1,628 TB final (17.5%):
  favorito 52.5% vs 58.5% final normal; residuo −12.71 vs −6.72
  (selección declarada). Slam TB 49.2% (118, −17.14), Masters
  54.0% (385, −12.87), arcilla 50.0%. Slam 2023+: perdedor 6.52
  pts vs 5.31 antes, favorito 47.6%. Isner 56 TB, 48.2% vs 62.8%
  esperado.

## Pieza 82: pase pantalla y YAC (NFL)
- `python3 nfl/src/nfl_screen_pass.py` → `docs/data/nfl_screen.json`.
- 8,390 screens/90,876 intentos: EPA −0.046 (residuo −0.060) vs
  corto no-screen −0.021; completos 85.3%, INT 0.58%, YAC 9.55,
  air −3.19, negativo 11.4% vs 1.9%. Vs blitz −0.008 y +1.06 YAC
  sobre esperado; medio −0.148. KC 2026 cuota 16.2% EPA +0.205;
  Mahomes 373 screens +0.150; D.Henry receptor +0.404. Persistencia
  equipo cuota r=0.24, EPA r=0.30 (127 pares).

## Pieza 83: persistencia del sweet spot (MLB)
- `python3 mlb/src/mlb_sweet_spot_persistence.py` →
  `docs/data/mlb_sweet_persistence.json`.
- 123,430 BIP, mitades temporales 218 bateadores: sweet r=0.265
  pendiente 0.271 vs EV r=0.781, ángulo 0.754, xwOBA 0.681, barrel
  0.665. Alterno mismos bateadores r=0.226; mes a mes r=0.131 (975
  pares). Quintiles Q5 41.7%→37.3%, Q1 30.1%→33.8%, xwOBA plano.
  Lanzador sweet permitido r=0.159 vs ángulo 0.666 (99).

## Sitio wave 22
- Páginas `docs/pie-debil.html`, `docs/tiebreak-final.html`,
  `docs/screen.html`, `docs/persistencia-sweet.html` (+JS), mismo
  diseño editorial, barras por radio, tablas ordenables, avisos.
- Navegación regenerada en las 82 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 19: `docs/style.css` +
  `docs/common.js`. Notebooks 80–83 + índice (64 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 22 (todos PASS)
- 4 tests nuevos (pie-débil/tiebreak-final/screen/persistencia) +
  suite completa waves 1–22: 84 archivos PASS; `node --check` en
  83 JS; `python3 scripts/audit_site.py --strict`: 82 páginas, 0
  errores, 0 avisos; servidor local HTTP 200 en index + 4 páginas +
  4 JS + 4 JSON nuevos; 64 notebooks JSON válido. Cifras duras del
  HTML contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin ponches/tomados) y solo
  2026, sin secuencia/tunneling. Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin fecha exacta, sede ni altitud; super
  TB solo Laver/Davis. StatsBomb no comercial, periodo 5 excluido,
  sin pie dominante en la fuente (proxy). nflverse CC-BY, FTN sin
  personnel ni shift.

## Reproducir wave 22
```bash
python3 football/src/wc2022_weak_foot.py
python3 tennis/src/atp_final_set_tiebreak.py
python3 nfl/src/nfl_screen_pass.py
python3 mlb/src/mlb_sweet_spot_persistence.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 23 (2026-12-13)

Todo local; sin push (remoto sigue en Wave 2; piezas 40–87 «En curso ·
push en cola»). Sin gasto, sin publicación social (4 borradores
`content/drafts/wave23-*.md`), sin datos fabricados.

## Verificación de campos (antes de construir)
- Fútbol: Shot trae first_time (True 468, ausente 962, ningún False
  explícito) y technique (Normal 1,087, Half Volley 212, Volley 92,
  otra 39). Cabeza nunca first_time (252). Controlado = ausente.
- Tenis: dirección de saque imposible (ya sabido) y break-back
  también: sin secuencia de puntos/juegos. Hold por número de set
  imposible (sin SvGms por set). Pivote declarado a hold por sets
  JUGADOS. Hold exacto del agregado: breaks = bpFaced−bpSaved;
  SvGms excluye tiebreak.
- NFL: down/ydstogo/first_down/touchdown/play_type/qb_spike/qb_kneel
  en pbp; conversión = first_down o TD.
- MLB: hc_x/hc_y/stand/bb_type en caché BIP; spray y pull>15° como
  pieza 51. Caché BIP-only 2026, condicional a contacto.

## Pieza 84: primer toque vs controlado (fútbol)
- `python3 football/src/wc2022_first_time_shots.py` →
  `docs/data/wc2022_first_time.json`.
- 1,430 tiros sin penal: primer toque 468, 0.135 xG/tiro, 15.2%
  conversión, +1.71 goles-xG/100, presión 7.9% vs controlado 962,
  0.078, 8.4%, +0.64, 20.9%. Bandas: xG .35+ primer toque 28/41
  (+13.69/100) vs controlado 15/32 (−2.02); xG<.05 primer toque
  2/158 (−1.61). Media volea controlada 77 tiros, −2.90/100.
  Suiza cuota primer toque 48.7%, EE. UU. 21.7%.

## Pieza 85: hold por sets jugados (tenis)
- `python3 tennis/src/atp_hold_by_sets.py` →
  `docs/data/atp_hold_sets.json`.
- 27,035 partidos 2016–2026 (retiros 777 y sin stats 1,041 fuera):
  hold liga 79.4% (691,462 juegos). Bo3 2 sets 79.0% vs 3 sets
  80.0%; Bo5 3 sets 78.1% vs 5 sets 79.8% (paridad/selección).
  Hierba 83.3%, dura 80.2%, arcilla 76.2%. Ganador 88.0% vs
  perdedor 70.5%. Isner 92.9%; persistencia anual r=0.749 (944).

## Pieza 86: tercer down por distancia (NFL)
- `python3 nfl/src/nfl_third_down_distance.py` →
  `docs/data/nfl_third_down.json`.
- 39,552 terceros downs REG 2021–2026: 69.3% (3º y 1), 50.6% (3),
  36.5% (7), 28.4% (10), 9.9% (15+). Carrera convierte más hasta
  3º y 9 (7–9: 37.6% vs pase 32.8%; EPA carrera positivo por
  selección declarada); 10+ manda pase 20.8% vs 16.4%. Residuo por
  distancia: Purdy +8.33/100 (458), Burrow +6.03, Z. Wilson −8.55;
  Buffalo +5.81 equipo, Carolina −4.45; persistencia r=0.336 (160).

## Pieza 87: fly jalado y persistencia (MLB)
- `python3 mlb/src/mlb_pulled_fly_persistence.py` →
  `docs/data/mlb_pulled_fly.json`.
- 33,237 flies con spray (123,430 BIP): jalado 28.9%, xwOBA 0.608,
  HR 36.7%, EV 95.1 vs centro 0.444/8.3% y opuesto 0.215/4.9%/88.6.
  Persistencia cuota jalada r=0.611 temporal / 0.615 alterno (135
  bateadores 40+ flies/mitad), mes a mes r=0.438 (212); Q5
  43.7%→39.8%, xwOBA mitad 2 plano entre quintiles. Lanzador
  r=0.060 (30). Paredes 53.1% jalado, Turang 8.5%.

## Sitio wave 23
- Páginas `docs/primer-toque.html`, `docs/hold-saque.html`,
  `docs/tercera-distancia.html`, `docs/fly-jalado.html` (+JS), mismo
  diseño editorial, barras por radio, tablas ordenables, avisos.
- Navegación regenerada en las 86 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 20: `docs/style.css` +
  `docs/common.js`. Notebooks 84–87 + índice (68 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 23 (todos PASS)
- 4 tests nuevos (primer-toque/hold/tercer-down/fly-jalado) + suite
  completa waves 1–23: 88 archivos PASS; `node --check` en 87 JS;
  `python3 scripts/audit_site.py --strict`: 86 páginas, 0 errores,
  0 avisos; servidor local HTTP 200 en index + 4 páginas + 4 JS +
  4 JSON nuevos; 68 notebooks JSON válido. Cifras duras del HTML
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin ponches/tomados) y solo
  2026. Tenis: espejo CC BY-NC-SA corte 2026-05-25, agregados, sin
  secuencia (break-back/dirección saque imposibles). StatsBomb no
  comercial, periodo 5 excluido. nflverse CC-BY.

## Reproducir wave 23
```bash
python3 football/src/wc2022_first_time_shots.py
python3 tennis/src/atp_hold_by_sets.py
python3 nfl/src/nfl_third_down_distance.py
python3 mlb/src/mlb_pulled_fly_persistence.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 24 (2026-12-13)

Todo local; sin push (remoto sigue en Wave 2; piezas 40–91 «En curso ·
push en cola»). Sin gasto, sin publicación social (4 borradores
`content/drafts/wave24-*.md`), sin datos fabricados.

## Verificación de campos (antes de construir)
- Fútbol: possession/possession_team por evento; 1,430 tiros sin penal
  en 1,276 posesiones, 134 múltiples, 154 de orden 2+, mediana 3 s
  entre tiros. «Rebote» = orden 2+ en posesión (rechace/bloqueo
  vivo/poste), rotulado segunda ocasión; periodo 5 y penales fuera.
- Tenis: return/break por superficie ya era pieza 85; pivote a doble
  falta. df/svpt/1stIn/2ndWon presentes; segundos = svpt−1stIn,
  ganado sin DF = 2ndWon/(segundos−DF); 7 anomalías de identidad en
  54,070 jugador-partidos, contadas. Sin secuencia: costo contable,
  cero leverage.
- NFL: no_huddle 0/1 presente (19,203/191,301); play_clock existe
  pero 0 en 269,706/269,706 filas REG (contado, no usado). Segundos
  entre jugadas = proxy de reloj de juego mismo drive/cuarto tras
  jugada con reloj corriendo (incluye duración previa, rotulado).
- MLB: hit_distance_sc en 123,351 BIP; flies con distancia 33,230
  (55 sin). Parque = home_team proxy como pieza jonrones (enlace en
  página); warning track = fly out 380+ ft, umbral editorial con
  sensibilidad 370/390. Caché BIP-only 2026.

## Pieza 88: rebote / segunda ocasión (fútbol)
- `python3 football/src/wc2022_rebound_shots.py` →
  `docs/data/wc2022_rebound.json`.
- 154 tiros 2º+: 0.150 xG/tiro, 11.7% conversión, 18 goles,
  −3.29/100 contra 1er tiro 0.090/10.5%. ≤3 s: 79 tiros, 0.242 xG,
  15 goles; 4–5 s: 0/20. Tras atajada 40 a 0.215/20.0%, tras bloqueo
  85 a 0.112/5.9%, tras poste 0/9. Posesiones de 2 tiros: gol 14.5%
  contra xG suma 0.241 (−9.58/100) y xG máx 0.187 (−4.22): sumar xG
  doble-cuenta. xG .35+ 2ª ocasión 10/20 (−10.78) contra 1er tiro
  +13.43. Japón 22.7% de tiros segunda ocasión; Francia 14.

## Pieza 89: costo de la doble falta (tenis)
- `python3 tennis/src/atp_double_fault_cost.py` →
  `docs/data/atp_double_fault.json`.
- 27,035 partidos 2016–2026: 161,124 DF, 9.6% de segundos, segundo
  ganado 50.8% y sin DF 56.2%; costo 0.562 puntos/DF, 1.67/partido,
  0.131/juego de saque; DF = 10.1% de puntos de saque perdidos.
  Hierba 10.3% y 2.03/partido, arcilla 9.0% y 1.51. Sensibilidad:
  −1 pp DF gana 0.56/100 segundos si el 2º sin DF no cae >0.61 pp.
  Kukushkin 4.5%, Cressy 27.4% (6.70/partido); persistencia r=0.84.

## Pieza 90: tempo y no-huddle (NFL)
- `python3 nfl/src/nfl_tempo_no_huddle.py` → `docs/data/nfl_tempo.json`.
- 191,301 jugadas REG 2021–2026: no-huddle 19,203, EPA 0.043 contra
  0.004, residuo +0.015. Neutral: cuota 7.5%, EPA 0.059, residuo
  +0.036 contra huddle 0.006/0.000. Reloj mediano entre snaps 27 s
  contra 40 s. Tempo neutral 16–25 s residuo +0.014; ≤15 s −0.085.
  3er down no-huddle +0.064. WAS 23.9% neutral, KC 0.4%;
  persistencia cuota r=0.479 (160).

## Pieza 91: warning track (MLB)
- `python3 mlb/src/mlb_warning_track.py` →
  `docs/data/mlb_warning_track.json`.
- 33,230 flies: 5,711 de 380+ ft, 67.9% jonrón, 1,284 warning outs
  (3.86/100 flies; 370+: 2,244; 390+: 617). Banda 375–389: 39.3%
  jonrón/46.8% out; 405+: 91.3% jonrón. Jonrón mediano 399 ft,
  fly out mediano 303 ft. COL 7.15 warning/100 y 56.3% jonrón en
  380+ (mediana HR 422 ft); BOS 2.13; LAD 82.5% en 380+. Baldwin
  12 warning outs. EV 105+ en 380+: 87.8% jonrón contra 38.7% a
  EV 95–99.

## Sitio wave 24
- Páginas `docs/rebote.html`, `docs/doble-falta.html`, `docs/tempo.html`,
  `docs/warning-track.html` (+JS), mismo diseño editorial, barras por
  radio, tablas ordenables, avisos de proxy/modelo.
- Navegación regenerada en las 90 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 21: `docs/style.css` +
  `docs/common.js`. Notebooks 88–91 + índice (72 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 24 (todos PASS)
- 4 tests nuevos (rebote/doble-falta/tempo/warning-track) + suite
  completa waves 1–24: 92 archivos PASS; `node --check` en 91 JS;
  `python3 scripts/audit_site.py --strict`: 90 páginas, 0 errores,
  0 avisos; servidor local HTTP 200 en index + 4 páginas + 4 JS +
  4 JSON nuevos; 72 notebooks y 90 JSON válidos. Cifras duras del
  HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin ponches/tomados) y solo
  2026. Tenis: espejo CC BY-NC-SA corte 2026-05-25, agregados, sin
  secuencia (leverage de DF imposible). StatsBomb no comercial,
  periodo 5 excluido. nflverse CC-BY.

## Reproducir wave 24
```bash
python3 football/src/wc2022_rebound_shots.py
python3 tennis/src/atp_double_fault_cost.py
python3 nfl/src/nfl_tempo_no_huddle.py
python3 mlb/src/mlb_warning_track.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 25 (2026-12-13)

Todo local; sin push (remoto sigue en Wave 2; piezas 40–95 «En curso ·
push en cola»). Sin gasto, sin publicación social (4 borradores
`content/drafts/wave25-*.md`), sin datos fabricados.

## Verificación de campos (antes de construir)
- Fútbol: end_location en 1,430 tiros sin penal, solo 966 con z
  (Goal/Saved/Saved to Post/Off T/Post); Blocked/Wayward sin z. En
  Saved es punto de atajada (x<120): proyección recta a x=120 como
  pieza 13; 62/486 proyectan fuera del marco, contados sin recortar.
- Tenis: ace/df/svpt/1stIn/1stWon/2ndWon/SvGms/bpFaced/bpSaved y
  altura (411 jugador-partidos sin altura). Sin velocidad/dirección/
  secuencia: dominio contable e índice z editorial declarado.
- NFL: qb_scramble presente; posición del corredor vía players.csv
  (35 scrambles con corredor no-QB contados). Diseñada QB incluye
  sneak. 554 snaps abortados («Aborted» en desc) excluidos: no son
  carrera diseñada y contaminaban fumbles/EPA del grupo QB.
- MLB: toque/infield hit imposibles (sin flag de intento ni fielder;
  solo sac_bunt como evento, 682 excluidos). Pivote declarado a
  bb_type=line_drive. Caché BIP-only 2026, condicional a contacto.

## Pieza 92: colocación y dificultad de atajada (fútbol)
- `python3 football/src/wc2022_shot_placement.py` →
  `docs/data/wc2022_placement.json`.
- 486 al arco: pegado al poste |y−40| 3+ 59/89 (66.3%, 0.130 xG/tiro)
  contra centro <1 18/148 (12.2%, 0.136). Lateral-bajo 62.5% gol
  (índice encogido 53.3%); centro-medio/alto ~16.9% encogido. A <1 de
  la esquina 64.3%, a 3+ 11.6%. Raso 39.9% contra alto 24.9%.
  Países Bajos 81.3% esquina y 10/16; Dinamarca 81.8% y 1/11.

## Pieza 93: aces y dominio al saque (tenis)
- `python3 tennis/src/atp_ace_dominance.py` →
  `docs/data/atp_ace_dominance.json`.
- 27,035 partidos 2016–2026: ace% liga 7.9% (347,541 aces), 0.503
  aces/juego de saque, hold 79.4%. Persistencia anual ace% r=0.936
  (715 pares), ace−DF r=0.916, hold r=0.784; Q5 14.2%→14.0% y hold
  t+1 85.3% contra Q1 3.6%→4.0% y 75.8%. Hierba 9.7%/83.3% hold,
  arcilla 5.4%/76.2%. 196+ cm 13.1%/84.4% contra <180 cm 4.1%/74.1%.
  Isner índice máximo: 24.2% aces, +21.51 ace−DF/100, hold 92.9%.

## Pieza 94: scramble QB contra diseñada (NFL)
- `python3 nfl/src/nfl_qb_scramble.py` → `docs/data/nfl_qb_scramble.json`.
- 80,695 carreras REG 2021–2026: scramble 5,696 a +0.404 EPA,
  residuo +0.350, 7.51 yardas, 61.6% éxito; diseñada QB 4,180 a
  +0.191/+0.095; no-QB 70,819 a −0.024/−0.034. Neutral scramble
  +0.398. 3er down scramble +0.547; 4º +1.617 (156). Allen +0.706
  EPA/scramble (262); cuota scramble/dropback persiste r=0.789,
  EPA scramble r=0.265. Selección de jugada rota declarada.

## Pieza 95: línea y persistencia (MLB)
- `python3 mlb/src/mlb_line_drive_persistence.py` →
  `docs/data/mlb_line_drive.json`.
- 123,430 BIP: línea 29,375 (23.8%), xwOBA 0.640, 62.4% hit contra
  fly 0.411 y rodado 0.230. Persistencia cuota línea temporal
  r=0.198/pendiente 0.218 (218), alterno r=0.149, mes a mes r=0.124;
  contexto rodado r=0.668, EV r=0.781. Q5 28.8%→25.3%, Q1
  19.5%→23.4%. Lanzador r=0.051. Kwan 31.3% y Jung 31.2% línea.

## Sitio wave 25
- Páginas `docs/colocacion-tiro.html`, `docs/aces-dominio.html`,
  `docs/scramble-qb.html`, `docs/linea.html` (+JS), mismo diseño
  editorial, barras por radio, tablas ordenables, avisos de
  proyección/índice/selección/pivote.
- Navegación regenerada en las 94 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 22: `docs/style.css` +
  `docs/common.js`. Notebooks 92–95 + índice (76 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 25 (todos PASS)
- 4 tests nuevos (colocación/aces/scramble/línea) + suite completa
  waves 1–25: 96 archivos PASS; `node --check` en 95 JS;
  `python3 scripts/audit_site.py --strict`: 94 páginas, 0 errores,
  0 avisos; servidor local HTTP 200 en index + 4 páginas + 4 JS +
  4 JSON nuevos; 76 notebooks y 94 JSON válidos. Cifras duras del
  HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin ponches/tomados, sin
  flag de toque/infield hit) y solo 2026. Tenis: espejo CC BY-NC-SA
  corte 2026-05-25, agregados, sin secuencia/velocidad/dirección.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY.

## Reproducir wave 25
```bash
python3 football/src/wc2022_shot_placement.py
python3 tennis/src/atp_ace_dominance.py
python3 nfl/src/nfl_qb_scramble.py
python3 mlb/src/mlb_line_drive_persistence.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Verificación de campos wave 26 (pivotes)
- Fútbol: Goal Keeper trae goalkeeper.type/outcome: Keeper Sweeper
  102 (Claim 67/Clear 35), Collected 106, Punch 79, Smother 3
  (periodos 1-4). Sin tracking de posición media/línea: escoba =
  acción registrada. Centros al área: pass.cross fin x>=102 (1,454).
- Tenis: resto de 2º saque imposible (sin posición/velocidad/
  dirección, solo 2ndWon agregado). Pivote a minutos/punto:
  minutes presente, puntos = w_svpt+l_svpt; incluye entre-punto.
- NFL: FTN is_rpo verificado 2022-2026 (TRUE ~5.11% del universo
  run/pass REG con FTN); qb_location S/P/U. Cuota carrera del RPO
  54.2% (2022) -> 77.8% (2026): posible deriva de etiquetado.
- MLB: chase imposible en caché BIP-only (sin tomados/swings, sin
  denominador). Pivote a spray opuesto por conteo (hc_x/hc_y,
  balls/strikes del contacto), condicional a contacto.

## Pieza 96: portero escoba y salidas (fútbol)
- `python3 football/src/wc2022_gk_sweeper_claims.py` ->
  `docs/data/wc2022_gk_sweeper.json`.
- 290 acciones: escoba 102 (Claim 67 a x 10.3, Clear 35 a x 19.0),
  Collected 106, Punch 79. Asegurar (173): 0 tiros rivales en 15 s;
  puño: 20.2% y 0.023 xG/acción; puño In Play Danger 47.4%/0.076.
  Escoba x 18+: Claim 19.2% contra 82-85% a x<12. Arabia Saudí
  2.33 escobas/partido (Al Owais x 19.1); Bounou 8 puños, Dibu 13
  Collected. Selección del puño declarada.

## Pieza 97: minutos por punto (tenis)
- `python3 tennis/src/atp_minutes_per_point.py` ->
  `docs/data/atp_minutes_point.json`.
- 26,478 partidos 2016-2026: 42.3 s/punto; arcilla 43.5, dura
  42.3, hierba 39.6. Persistencia anual r=0.888 (848 pares),
  Q5 46.4->46.2 contra Q1 38.5->39.3. Etcheverry 49.1 y Nadal
  48.7 s/punto; Tomic 35.6. Ritmo jugador vs resto ganado
  r=+0.418, vs ace% r=-0.383 (100+ partidos). Proxy, no peloteo.

## Pieza 98: RPO FTN (NFL)
- `python3 nfl/src/nfl_rpo_value.py` -> `docs/data/nfl_rpo.json`.
- 156,859 jugadas, 8,020 RPO (5.11%, 70.6% carrera): pase +0.042
  EPA/residuo +0.020, INT 0.89% contra 2.15% no-RPO; carrera
  -0.021/-0.043. KC cuota 9.66%, Rams 2.05%; PHI +0.075 EPA.
  Caja 6: 6.87% RPO contra 2.42% caja <=5. Persistencia cuota
  equipo r=0.387. Etiqueta FTN y selección declaradas.

## Pieza 99: campo opuesto y conteo (MLB)
- `python3 mlb/src/mlb_opposite_field_singles.py` ->
  `docs/data/mlb_opposite_field.json`.
- 123,369 BIP con spray: opuesto 26.8%, sencillo 20.5%, xwOBA
  0.271 contra pull 0.382 y centro 0.414. Dos strikes: cuota
  opuesto 28.2% y 6.06 sencillos opuestos/100 BIP; conteo
  favorable 24.0%/3.68. 6,759 sencillos opuestos (línea 48.1%,
  rodado 41.6%). Bichette 43.7% opuesto; persistencia r=0.646.

## Sitio wave 26
- Páginas `docs/portero-escoba.html`, `docs/ritmo-punto.html`,
  `docs/rpo.html`, `docs/opuesto.html` (+JS), mismo diseño
  editorial, barras por radio, tablas ordenables, avisos de
  proxy/pivote/selección/etiqueta.
- Navegación regenerada en las 98 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 23: `docs/style.css`
  + `docs/common.js`. Notebooks 96-99 + índice (80 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 26 (todos PASS)
- 4 tests nuevos (escoba/ritmo/RPO/opuesto) + suite completa
  waves 1-26: 100 archivos PASS; `node --check` en 99 JS;
  `python3 scripts/audit_site.py --strict`: 98 páginas, 0 errores,
  0 avisos; servidor local HTTP 200 en index + 4 páginas + 4 JS +
  4 JSON nuevos; 80 notebooks y 98 JSON válidos. Cifras duras del
  HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin chase: sin tomados ni
  swings) y solo 2026. Tenis: espejo CC BY-NC-SA corte 2026-05-25,
  agregados, sin posición/velocidad de resto. StatsBomb no
  comercial, periodo 5 excluido. nflverse/FTN CC-BY.

## Reproducir wave 26
```bash
python3 football/src/wc2022_gk_sweeper_claims.py
python3 tennis/src/atp_minutes_per_point.py
python3 nfl/src/nfl_rpo_value.py
python3 mlb/src/mlb_opposite_field_singles.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 27 (2026-12-13)

Todo local; sin push (remoto sigue en Wave 2; piezas 40–103 «En curso ·
push en cola»). Sin gasto, sin publicación social (4 borradores
`content/drafts/wave27-*.md`), sin datos fabricados.

## Verificación de campos (antes de construir)
- Fútbol: location 120x80, área x>=102/18<=y<=62. Eventos con balón
  en área: Ball Receipt* 2,639, Pass 1,045, Shot 906, Carry 891,
  Ball Recovery 294, Miscontrol 174, Dribble 139, Dispossessed 96.
  Sin conteo literal de contactos: titular = posesión que toca el
  área (una vez), eventos = proxy rotulado. Patrón «Other» es 88.5%
  penal: se declara y no se compara.
- Tenis: svpt/1stWon/2ndWon por jugador derivan saque ganado y resto
  ganado; DR = resto% / saque perdido%. DR de liga = 1.000 por
  construcción (ambos jugadores agrupados); sin secuencia/leverage.
- NFL: timeout pedido = fila no_play con timeout_team; el de
  challenge fallido va pegado a la jugada (427 excluidos y contados).
  Sin contrafactual: valor = proxy firmado de la jugada siguiente.
- MLB: inning/topbot/xwOBA/delta_run_exp/pitch_number/n_thruorder
  presentes; nombre de lanzador vía pitch_arsenal (101/101 listados).
  BIP-only: daño condicional a contacto, sin K/BB ni carreras.

## Pieza 100: toques en el área (fútbol)
- `python3 football/src/wc2022_penalty_box_touches.py` ->
  `docs/data/wc2022_box_touches.json`.
- 2,438/11,080 posesiones tocan el área (22.0%, 6,187 eventos) y
  concentran 141.9 xG (92.9%): 0.058 xG/posesión y 6.5% gol contra
  0.003/0.2% del tercio sin área. Primer toque central 0.081/8.8%
  contra banda 0.041/5.0%; 5+ eventos 0.118/9.6%. Alemania 104.0
  eventos/partido; Argentina 0.094 xG/posesión al área. Mbappé 137
  eventos, Messi 93 y 0.059 xG/evento. Corr. equipo-partido
  eventos-xG r=0.687, eventos-goles r=0.284.

## Pieza 101: Dominance Ratio (tenis)
- `python3 tennis/src/atp_dominance_ratio.py` ->
  `docs/data/atp_dominance_ratio.json`.
- 27,056 partidos 2016-2026: liga 63.7% saque / 36.3% resto.
  Persistencia anual DR r=0.771 (688 pares; saque 0.812, resto
  0.810, puntos totales 0.741); Q5 1.194->1.176 y 69.5% victorias
  t+1 contra Q1 0.929->0.959 y 44.6%. Federer 1.349, Djokovic
  1.338, Nadal 1.313 (100+); Sinner 1.482 en 2024-2026. Ganador con
  DR mayor 91.9%: chequeo casi tautológico declarado.

## Pieza 102: timeouts (NFL)
- `python3 nfl/src/nfl_timeout_value.py` ->
  `docs/data/nfl_timeouts.json`.
- 11,535 timeouts pedidos en 1,553 partidos REG 2021-2026: 59.0% en
  últimos 2:00 de mitad, 89.3% en Q2/Q4. Residuo firmado jugada
  siguiente +0.048 ofensiva/+0.037 defensiva; banda 2:00-5:00
  +0.119 con WP 27.0% (selección). Icing: FG 50+ 59.4% contra
  69.5% sin (448 icing); 40-49 empate. GB 4.36/partido, DET 3.06.
  Sin usar 2ª mitad acompaña ganar: asociación declarada.

## Pieza 103: primera entrada (MLB)
- `python3 mlb/src/mlb_first_inning_damage.py` ->
  `docs/data/mlb_first_inning.json`.
- 13,555 BIP de 1ª entrada: 0.379 xwOBA, 5.6% HR, 9.1% barrel
  contra 0.355/4.3%/7.4% en 7ª-9ª. Baja 0.388 contra alta 0.369;
  primer lanzamiento en la 1ª 0.402/7.2% HR contra 0.369/4.8% en
  el resto. Abridor proxy 0.379 en la 1ª contra 0.365 en 2ª-6ª;
  persistencia split-half r=0.487 (27 lanzadores). BAL batea 0.419.

## Sitio wave 27
- Páginas `docs/toques-area.html`, `docs/dominancia.html`,
  `docs/timeouts.html`, `docs/primera-entrada.html` (+JS), mismo
  diseño editorial, barras por radio, tablas ordenables, avisos de
  proxy/tautología/selección/contacto.
- Navegación regenerada en las 102 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 24: `docs/style.css`
  + `docs/common.js`. Notebooks 100-103 + índice (84 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 27 (todos PASS)
- 4 tests nuevos (área/dominancia/timeouts/primera entrada) + suite
  completa waves 1-27: 104 archivos PASS; `node --check` en 103 JS;
  `python3 scripts/audit_site.py --strict`: 102 páginas, 0 errores,
  0 avisos; servidor local HTTP 200 en index + 4 páginas + 4 JS +
  4 JSON nuevos; 84 notebooks y 102 JSON válidos. Cifras duras del
  HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin K/BB: daño de la 1ª
  condicional a contacto) y solo 2026. Tenis: espejo CC BY-NC-SA
  corte 2026-05-25, agregados sin secuencia. StatsBomb no
  comercial, periodo 5 excluido. nflverse CC-BY.

## Reproducir wave 27
```bash
python3 football/src/wc2022_penalty_box_touches.py
python3 tennis/src/atp_dominance_ratio.py
python3 nfl/src/nfl_timeout_value.py
python3 mlb/src/mlb_first_inning_damage.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Verificación de campos wave 28
- Fútbol: Pass location/end_location 120x80, outcome ausente =
  completo, type ausente = juego abierto, technique Through Ball
  (75). Sin posiciones rivales por pase: rompelíneas = proxy
  geométrico (dx>=10 cruzando 40/60/80 o entrando al área).
- Tenis: puntos totales desde svpt/1stWon/2ndWon de ambos; sin
  secuencia ni leverage. Índice win ugly = residuo descriptivo.
- NFL: play_type/yards_gained/posteam/defteam/epa/week; sin flag
  explosiva (umbral pase 20+/carrera 10+ declarado); 2026 semanas
  1-14, persistencia solo 2021-2025.
- MLB: pitch_type/pitch_name/launch_speed presentes; nombre de
  lanzador vía pitch_arsenal (132/132). BIP-only: mezcla de
  contactos, no uso; sin whiff.

## Pieza 104: pases progresivos (fútbol)
- `python3 football/src/wc2022_progressive_passes.py` ->
  `docs/data/wc2022_progressive_passes.json`.
- 12,685/47,040 pases completos de juego abierto progresan 10+
  (27.0%, distancia 238,235); rompelíneas proxy 8,159. xG tras
  progresar 0.018 contra 0.015 hacia atrás; entrar al área 0.074
  y 8.9% gol (541); through ball 0.154 y 21.3% (75). Nacer en
  último tercio 0.041 contra tercio propio 0.010. España 2,958
  distancia/partido, Alemania 0.046 xG tras progresar; Gvardiol
  2,763 total, Rodri 634/partido. Corr. distancia-xG r=0.331.

## Pieza 105: win ugly (tenis)
- `python3 tennis/src/atp_win_ugly.py` -> `docs/data/atp_win_ugly.json`.
- Ganador con menos puntos en 1,310/27,058 (4.84%); mediana del
  ganador 54.5% de puntos. Recta jugador-temporada (1,027):
  +1 pp puntos ~ +7.7 pp victorias, r=0.921. Índice win ugly
  persiste r=0.209 (688 pares) contra puntos r=0.741; Q5 índice
  gana 53.6% al año siguiente, Q1 52.4%. Kyrgios/Nishioka +6.7 pp
  (100+), Safiullin -9.5 pp. Hierba 5.21%, arcilla 4.24%.

## Pieza 106: explosivas (NFL)
- `python3 nfl/src/nfl_explosive_persistence.py` ->
  `docs/data/nfl_explosive.json`.
- 18,479/192,048 explosivas (9.62%): 38.8% de yardas positivas y
  38.8% del EPA positivo; pase explosivo +2.094 EPA. Persistencia
  2021-2025 (128 pares): ofensiva r=0.261, defensiva r=0.228,
  pase permitido r=0.071, carrera permitida r=0.348, neto r=0.363.
  Split-half ofensiva r=0.514, defensiva r=0.248. SF 2023 14.96%
  techo; SF 2026 parcial 12.64%/5.68% permitido.

## Pieza 107: contacto duro por tipo (MLB)
- `python3 mlb/src/mlb_hard_hit_by_pitch.py` ->
  `docs/data/mlb_hard_hit_pitch.json`.
- 48,027/123,382 BIP duros (38.93%). Recta 44.31% duro/0.384
  xwOBA, sinker 42.48%/3.10% HR, sweeper 30.44% pero 7.60%
  barrel, cambio 31.82%. Persistencia split-half: total r=0.433
  (99), recta r=0.165 (108), slider r=0.439 (27), cutter r=-0.079
  (18). Leahy 47.23% duro, Roupp 30.23%; Martin cambio +25.7 pp
  contra liga del cambio. Condicional a contacto, sin whiff.

## Sitio wave 28
- Páginas `docs/pases-progresivos.html`, `docs/win-ugly.html`,
  `docs/explosivas.html`, `docs/contacto-duro.html` (+JS), mismo
  diseño editorial, barras por radio, tablas ordenables, avisos de
  proxy/índice/umbral/contacto.
- Navegación regenerada en las 106 páginas (grafo completo, sin
  duplicados en paneles) y 4 tarjetas en `docs/index.html`.
  Polish round 25: `docs/style.css` + `docs/common.js`.
  Notebooks 104-107 + índice (88 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 28 (todos PASS)
- 4 tests nuevos (progresivos/win ugly/explosivas/contacto duro)
  + suite completa waves 1-28: 108 archivos PASS; `node --check`
  en 107 JS; `python3 scripts/audit_site.py --strict`: 106
  páginas, 0 errores, 0 avisos; servidor local HTTP 200 en index
  + 4 páginas + 4 JS + 4 JSON nuevos; 88 notebooks y 106 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin K/BB ni whiff: contacto
  duro condicional a contacto) y solo 2026. Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados sin secuencia.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY.

## Reproducir wave 28
```bash
python3 football/src/wc2022_progressive_passes.py
python3 tennis/src/atp_win_ugly.py
python3 nfl/src/nfl_explosive_persistence.py
python3 mlb/src/mlb_hard_hit_by_pitch.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Verificación de campos wave 29
- Fútbol: under_pressure en Pass/Carry/Miscontrol/Dispossessed;
  outcome ausente = completo; Error rarísimo, no usado. Sin distancia
  al rival: presión = flag del codificador.
- Tenis: marcador da set decisivo (3/5 sets), pero SvGms/bpSaved/
  bpFaced son del partido entero: hold del set aislado imposible,
  pivote proxy con/sin decisivo declarado.
- NFL: yardline_100/pass_attempt/receiver/epa/complete_pass/
  pass_touchdown; posición vía players.csv position_group actual.
- MLB: balls/strikes/launch_speed/bat_speed/swing_length (~96%
  cobertura)/launch_speed_angle presentes; BIP-only 2026.

## Pieza 108: salida tercio propio (fútbol)
- `python3 football/src/wc2022_defensive_third_buildup.py` ->
  `docs/data/wc2022_defensive_third.json`.
- 15,454 pases x<40: 84.0% completado; bajo presión 69.0% contra
  85.7% sin; x<20 bajo presión 57.5%. Errores 2,883: Dispossessed
  0.013 xG rival/15 s y 11.1% tiro contra pase fallado 0.002/3.1%;
  10.718 xG y 13 goles en 15 s. Escape x>=60 75.3%. EE. UU. 87.1%
  bajo presión, Arabia Saudita 48.2%; corr. errores-escape r=-0.315.

## Pieza 109: saque/set decisivo proxy (tenis)
- `python3 tennis/src/atp_deciding_set_serve_proxy.py` ->
  `docs/data/atp_deciding_serve.json`.
- 9,020/27,054 con decisivo; hold partido entero 79.93% con contra
  78.93% sin (Bo3 79.97/78.97, Bo5 79.79/78.85). Ganador sin
  decisivo 90.87%, con 84.03%. Brecha persiste r=0.462 (78);
  Bagnis +10.49 pp, Djokovic -8.77 pp. Proxy agregado con selección.

## Pieza 110: targets zona roja TE/WR (NFL)
- `python3 nfl/src/nfl_red_zone_targets.py` ->
  `docs/data/nfl_red_zone_targets.json`.
- 13,590 targets RZ: TE +0.230 EPA/27.8% TD (25.6% cuota) contra
  WR +0.125/23.4% (56.4%); dentro de 10 TE +0.214/39.3% contra WR
  +0.060/33.2%. HHI-EPA r=-0.005 (160 equipo-temp. 2021-2025);
  persistencia cuota TE r=0.398, HHI r=0.174. Kittle +0.764 (90).

## Pieza 111: dos strikes EV (MLB)
- `python3 mlb/src/mlb_two_strike_ev.py` ->
  `docs/data/mlb_two_strike_ev.json`.
- 123,929 BIP: EV 88.98 (0 strikes) -> 87.62 (2), -1.15 contra <2;
  bat speed 72.06 -> 70.45; xwOBA 0.373 -> 0.343; barrel 8.67% ->
  6.15%. 0-2 fondo 86.10 mph, 3-2 recupera 89.54. Caída mayor
  contra splitter -1.62, cutter -0.09. Condicional a contacto.

## Sitio wave 29
- Páginas `docs/salida-presion.html`, `docs/saque-decisivo.html`,
  `docs/zona-roja-targets.html`, `docs/dos-strikes.html` (+JS),
  mismo diseño editorial, barras por radio, tablas ordenables,
  avisos de flag/proxy/contexto/contacto.
- Navegación regenerada en las 110 páginas (grafo completo, sin
  duplicados en paneles) y 4 tarjetas en `docs/index.html`.
  Polish round 26: `docs/style.css` + `docs/common.js`.
  Notebooks 108-111 + índice (92 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 29 (todos PASS)
- 4 tests nuevos (salida/decisivo/targets RZ/dos strikes)
  + suite completa waves 1-29: 112 archivos PASS; `node --check`
  en 111 JS; `python3 scripts/audit_site.py --strict`: 110
  páginas, 0 errores, 0 avisos; servidor local HTTP 200 en index
  + 4 páginas + 4 JS + 4 JSON nuevos; 92 notebooks y 110 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin K/BB ni whiff: dos
  strikes condicional a contacto) y solo 2026. Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados sin secuencia.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY.

## Reproducir wave 29
```bash
python3 football/src/wc2022_defensive_third_buildup.py
python3 tennis/src/atp_deciding_set_serve_proxy.py
python3 nfl/src/nfl_red_zone_targets.py
python3 mlb/src/mlb_two_strike_ev.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Verificación de campos wave 30 (pivotes)
- Fútbol: shot.body_part Head 252/1,453; key_pass_id enlaza 233.
  pass.height casi sin varianza (High 228, Low 5, Ground 0): altura
  no separa. Pivote a origen (cross/córner/falta/otro/sin pase
  clave), técnica in/out/straight y longitud del pase clave.
- Tenis: profundidad de resto por velocidad imposible (sin
  velocidad/posición/dirección). Pivote a edad pico del saque:
  winner_age/loser_age + ace/df/svpt/1stIn/1stWon/2ndWon/SvGms/bp.
- NFL: FTN sin is_bootleg; is_qb_out_of_pocket e is_play_action
  verificados 2022-2026. Bootleg proxy = PA + fuera; fuera sin PA
  = huida/scramble (selección por presión).
- MLB: bat_speed/swing_length/launch_speed/xwOBA/barrel presentes
  (wave 29); BIP-only 2026, condicional a contacto.

## Pieza 112: cabezazos y centro (fútbol)
- `python3 football/src/wc2022_headed_shots.py` ->
  `docs/data/wc2022_headed.json`.
- 252 cabezazos, 0.106 xG/tiro, 28 goles/26.60 xG; pie 0.104.
  Centro abierto (100): 17 goles vs 10.64 xG; córner (76): 2 vs
  6.74, al arco 10.5%; falta (23) 0.066 xG; sin pase clave (19)
  0.247 xG. Inswinging 0.122 xG (25) vs outswinging 0.072 (45),
  1 gol c/u. Pase clave 35+: 6.4% gol. Giroud 1.01 xG cabeza.

## Pieza 113: edad pico del saque (tenis)
- `python3 tennis/src/atp_serve_age_peak.py` ->
  `docs/data/atp_serve_age.json`.
- 27,053 partidos, 54,106 filas: ace% 21-24 7.99%, 25-28 7.97%
  (meseta), 29-32 7.53%, 37+ 11.42% (supervivencia, hold 82.9%).
  Mejor año ace% mediano 26.7 años (91 jugadores 100+ partidos).
  Grass 33+ ace% 10.77%; arcilla 33+ 5.41%/hold 75.6%.

## Pieza 114: fuera de bolsa / bootleg proxy (NFL)
- `python3 nfl/src/nfl_out_of_pocket_epa.py` ->
  `docs/data/nfl_out_of_pocket.json`.
- 90,163 pases: fuera 14.38% EPA -0.130 vs dentro +0.030;
  bootleg proxy (5,570) 0.000, INT 1.44%, TD 5.76%; fuera sin PA
  -0.228, sack 14.76%; PA dentro +0.119. Cuota fuera 12.14%
  (2022) -> 16.22% (2026), persistencia equipo r=0.628.
  Lamar Jackson 2024 +0.340 EPA fuera (91).

## Pieza 115: bat speed vs EV (MLB)
- `python3 mlb/src/mlb_bat_speed_ev.py` ->
  `docs/data/mlb_bat_speed_ev.json`.
- 118,753 BIP con bat_speed: pendiente EV +0.917 mph/mph bate,
  r=0.441; techo EV 94.39 a 80-82 mph, 93.59 a 82+ (transferencia
  9.70). Swing length U invertida (techo 7.0-7.5 ft, 90.89).
  Rápido+corto EV 92.25 vs rápido+largo 92.18 pero HR 4.80% vs
  8.17%. Condicional a contacto, sin whiff.

## Sitio wave 30
- Páginas `docs/cabezazos.html`, `docs/edad-saque.html`,
  `docs/fuera-bolsa.html`, `docs/velocidad-bate.html` (+JS),
  mismo diseño editorial, barras por radio, tablas ordenables,
  avisos de pivote/supervivencia/proxy/contacto.
- Navegación regenerada en las 114 páginas (grafo completo, sin
  duplicados en paneles) y 4 tarjetas en `docs/index.html`.
  Polish round 27: `docs/style.css` + `docs/common.js`.
  Notebooks 112-115 + índice (96 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 30 (todos PASS)
- 4 tests nuevos (cabezazos/edad saque/fuera bolsa/bat speed)
  + suite completa waves 1-30: 116 archivos PASS; `node --check`
  en 115 JS; `python3 scripts/audit_site.py --strict`: 114
  páginas, 0 errores, 0 avisos; servidor local HTTP 200 en index
  + 4 páginas + 4 JS + 4 JSON nuevos; 96 notebooks y 114 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin K/BB ni whiff: bat
  speed condicional a contacto) y solo 2026. Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados sin velocidad/secuencia.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY.

## Reproducir wave 30
```bash
python3 football/src/wc2022_headed_shots.py
python3 tennis/src/atp_serve_age_peak.py
python3 nfl/src/nfl_out_of_pocket_epa.py
python3 mlb/src/mlb_bat_speed_ev.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Verificación de campos wave 31 (pivotes)
- Fútbol: counter-press/PPDA ya cubiertos (piezas 9/24/108). Pivote a
  field tilt por estado: location x en Pass/Carry, goles tiro + Own
  Goal For; tilt propio con eventos, pareado declarado.
- Tenis: resto derivado del saque rival (svpt/1stWon/2ndWon/SvGms/
  bpSaved/bpFaced del oponente) + edades; sin posición/velocidad.
- NFL: qtr/score_differential/game_seconds_remaining/play_type/epa/
  wp/xpass/pass_oe verificados 2021-2026.
- MLB: swing_length/bat_speed/attack_angle/bb_type verificados;
  BIP-only 2026, condicional a contacto.

## Pieza 116: field tilt por estado (fútbol)
- `python3 football/src/wc2022_field_tilt.py` ->
  `docs/data/wc2022_field_tilt.json`.
- 27,576/122,279 acciones en último tercio. Perdiendo -1: tilt
  58.9% (67.8% desde 60'), 2.60/min, cuota xG 54.5%; ganando +1:
  41.1%/32.2%. Antes del 60' tilt -1 49.7% (sin inclinación).
  Ganando 2+: tilt 52.9%, xG 60.5%. España 81.9%, Costa Rica
  14.6%; corr tilt-cuota xG equipo-partido r=0.48 (128).
  Bug corregido en auditoría: bucket de estado rival invertido en
  tilt ganando/perdiendo por equipo.

## Pieza 117: edad pico del resto (tenis)
- `python3 tennis/src/atp_return_age_peak.py` ->
  `docs/data/atp_return_age.json`.
- 27,053 partidos, 54,106 filas: resto 36.4% meseta 17-36
  (21-24 36.47%, 33-36 36.33%), 37+ 33.63%/break 16.42%.
  Pico nominal 29 años (36.69%); mejor año mediano 27.0 (91).
  Arcilla ~38% vs hierba ~34%: superficie > edad. Djokovic
  42.99% (25-29) -> 41.52% (32+).

## Pieza 118: Q4 pass rate / remontada (NFL)
- `python3 nfl/src/nfl_q4_pass_rate.py` -> `docs/data/nfl_q4_pass.json`.
- 191,301 jugadas, 51,547 en Q4: perdiendo 73.09% pase, empatado
  58.04%, ganando 37.74%. Máximo -16 a -9: 78.93% (+18.81 pp vs
  Q1-Q3); <=-17 baja a 75.07%. <2 min perdiendo 82.99%, ganando
  12.34%. EPA pase perdiendo -0.039 vs carrera +0.048; pass_oe
  -1.32. Persistencia equipo r=0.427; LV 2024 88.85%.

## Pieza 119: swing length vs contacto (MLB)
- `python3 mlb/src/mlb_swing_length_contact.py` ->
  `docs/data/mlb_swing_length.json`.
- 118,753 BIP: EV techo 90.89 a 7.0-7.5 ft, xwOBA techo 0.388 a
  7.5-8.0; 8.5-9.0 EV 82.70/popup 11.94%. Dentro de cuartiles
  bat_speed Q2-Q4 largo pierde EV -1.73/-1.71/-1.15 y gana HR;
  Q1 confunde bat speed (+3.08 dentro del cuartil, declarado).
  Corr longitud-EV 0.188, longitud-attack angle 0.595;
  split-half longitud r=0.98 (264). Condicional a contacto.

## Sitio wave 31
- Páginas `docs/field-tilt.html`, `docs/edad-resto.html`,
  `docs/cuarto-cuarto.html`, `docs/longitud-swing.html` (+JS),
  mismo diseño editorial, barras por radio, tablas ordenables,
  avisos de definición/supervivencia/guion/contacto.
- Navegación regenerada en las 118 páginas (grafo completo, sin
  duplicados en paneles) y 4 tarjetas en `docs/index.html`.
  Polish round 28: `docs/style.css` + `docs/common.js`.
  Notebooks 116-119 + índice (100 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 31 (todos PASS)
- 4 tests nuevos (field tilt/edad resto/Q4/swing length)
  + suite completa waves 1-31: 120 archivos PASS; `node --check`
  en 119 JS; `python3 scripts/audit_site.py --strict`: 118
  páginas, 0 errores, 0 avisos; servidor local HTTP 200 en index
  + 4 páginas + 4 JS + 4 JSON nuevos; 100 notebooks y 118 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin K/BB ni whiff: swing
  length condicional a contacto) y solo 2026. Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados sin velocidad/secuencia.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY.

## Reproducir wave 31
```bash
python3 football/src/wc2022_field_tilt.py
python3 tennis/src/atp_return_age_peak.py
python3 nfl/src/nfl_q4_pass_rate.py
python3 mlb/src/mlb_swing_length_contact.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Verificación de campos wave 32 (pivotes)
- Fútbol: Starting XI lineup ids + Substitution replacement + Shot
  player id verificados. Cambios/impacto ya en pieza 20; pivote a
  cuota xG tardía 75'+ por proxy de despliegue del banquillo
  (suplentes en campo al 75'), no calidad observada.
- Tenis: winner_ht/loser_ht + stats saque/rival verificados
  2016-2026. Altura absoluta 4 bandas ya en zurdos/altura; pivote a
  frontera completa saque/resto/total (6 bandas, superficie, pp/10cm).
- NFL: FTN is_qb_sneak/qb_location/n_offense_backfield/n_defense_box
  verificados 2022-2026; sin personnel ni empujadores. Goal-line ya
  cubierto; pivote a corto yardaje 3ª/4ª y 1-2 con proxy tush push
  (sneak U + backfield>=2) rotulado.
- MLB: bat_speed/launch_speed/release_speed/batter verificados;
  sin flag oficial squared-up. Proxy editorial declarado
  EV>=0.8*(1.23*bat_speed+0.23*pitch_speed); BIP-only 2026.

## Pieza 120: banquillo tardío y cuota xG (fútbol)
- `python3 football/src/wc2022_late_bench_xg.py` ->
  `docs/data/wc2022_late_bench.json`.
- 384 tiros sin penal 75'+, 36.79 xG: suplentes 56.8% y 24/39
  goles; cuota xG suplentes 2.0% (<60') -> 61.7% (90+). Cuota
  tardía media por suplentes al 75': 0-1 53.2%, 2 46.7%, 3 42.8%,
  4-5 55.7% (no monótona, r=0.059). Ganando al 75' 53.9% vs
  perdiendo 46.2%. Alemania 97.3%, Costa Rica 6.2%.

## Pieza 121: altura contra resto (tenis)
- `python3 tennis/src/atp_height_return_tradeoff.py` ->
  `docs/data/atp_height_return.json`.
- 26,688 partidos, 53,376 filas: <178 cm saque 60.4%/resto
  37.8%/total 49.2%; 198+ 67.6%/34.8%/51.0%. Por 10 cm (123
  jugadores 150+): saque +2.50 pp, resto -1.74, total +0.35;
  corr altura-saque 0.642, altura-resto -0.512. Opelka 211 cm
  total 49.7% < Schwartzman 170 cm 50.8%.

## Pieza 122: tush push proxy / corto yardaje (NFL)
- `python3 nfl/src/nfl_tush_push_proxy.py` ->
  `docs/data/nfl_tush_push.json`.
- 8,816 jugadas 3ª/4ª y 1-2 (2022-2026 FTN): proxy 544 conv
  81.8% EPA +0.314; sneak resto 81.1%/+0.289; carrera 67.6%;
  pase 53.5%. Goal-line proxy 63.2% (57) vs sneak resto 79.4%
  (34). PHI 108 sneaks (40.8% de su corto), proxy 99 conv 81.8%.

## Pieza 123: squared-up proxy / ratio EV-bat speed (MLB)
- `python3 mlb/src/mlb_squared_up_proxy.py` ->
  `docs/data/mlb_squared_up.json`.
- 118,753 BIP: ratio mediano 1.272, proxy squared-up 61.2%;
  xwOBA 0.159 (ratio <0.90) -> 0.589 (1.35+). Ratio por bat
  speed 1.322 (<68) -> 1.145 (80+) mientras xwOBA sube
  0.267->0.465. Persistencia split-half ratio r=0.529, proxy
  0.556, bat speed 0.933 (397 bateadores). Condicional a contacto.

## Sitio wave 32
- Páginas `docs/banquillo-tardio.html`, `docs/altura-resto.html`,
  `docs/tush-push.html`, `docs/squared-up.html` (+JS), mismo
  diseño editorial, barras por radio, tablas ordenables, avisos
  de proxy/frontera/contacto.
- Navegación regenerada en las 122 páginas (grafo completo, sin
  duplicados en paneles) y 4 tarjetas en `docs/index.html`.
  Polish round 29: `docs/style.css` + `docs/common.js`.
  Notebooks 120-123 + índice (104 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 32 (todos PASS)
- 4 tests nuevos (banquillo/altura-resto/tush push/squared-up)
  + suite completa waves 1-32: 124 archivos PASS; `node --check`
  en 123 JS; `python3 scripts/audit_site.py --strict`: 122
  páginas, 0 errores, 0 avisos; servidor local HTTP 200 en index
  + 4 páginas + 4 JS + 4 JSON nuevos; 104 notebooks y 122 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin K/BB ni whiff:
  squared-up condicional a contacto) y solo 2026. Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados sin velocidad/secuencia.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY.

## Reproducir wave 32
```bash
python3 football/src/wc2022_late_bench_xg.py
python3 tennis/src/atp_height_return_tradeoff.py
python3 nfl/src/nfl_tush_push_proxy.py
python3 mlb/src/mlb_squared_up_proxy.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Verificación de campos wave 33 (pivotes)
- Fútbol: Shot Goal + Own Goal For + statsbomb_xg verificados; estado/
  prórroga ya cubiertos, pivote a anotar primero vs resultado/xG.
  Resultado en juego sin tanda; avance KO cuenta tanda aparte.
- Tenis: score por sets (6-0/6-1) + Elo pre-partido propio K=32
  verificados; RET/W/O excluidos del conteo de sets.
- NFL: wp/home_wp/vegas_home_wp/score_differential/
  game_seconds_remaining/result verificados 2021-2026. Snapshots
  (uno/partido/ventana) para no multiplicar remontadas.
  Bugs corregidos en auditoría: perspectiva WP del que pierde
  (local vs visitante) invertida en primera corrida, y snapshot
  Q3 caía en fila de medio tiempo sin posteam (n=26); corregidos,
  n=1,553 en las 7 ventanas.
- MLB: events double/triple/home_run + launch_speed verificados;
  BIP-only 2026, XBH por BIP no por PA.

## Pieza 124: primer gol e importancia (fútbol)
- `python3 football/src/wc2022_first_goal.py` ->
  `docs/data/wc2022_first_goal.json`.
- 57 partidos con gol (7 veces 0-0): anotar primero 43-8-6,
  75.4% victorias, 89.5% sin perder. Gol 0-15' 57.1% (5 de 6
  derrotas); 46-60' 7/7. KO 11-4-0, avance 13/15. Perdiendo el
  xG total aún gana 68.2%; primer gol de penal 57.1% (7).
  Argentina anotó primero en 7/7. xG previo detrás 95.2% vs
  liderando 67.7%: ruido de torneo corto, declarado.

## Pieza 125: bagels/breadsticks por brecha Elo (tenis)
- `python3 tennis/src/atp_bagel_breadstick_elo.py` ->
  `docs/data/atp_bagel_elo.json`.
- 30,909 partidos, 81,511 sets: bagel 2.30%/set, breadstick
  8.52%. Total en U: 2.63% parejo, 2.00% brecha 200-299, 2.93%
  con 300+. Favorito 300+ reparte 2.74%, recibe 0.19%,
  breadstick 10.44%. Arcilla 200+ reparte 2.78% vs hierba 1.38%.
  Nadal neto +3.17%/set (41-3).

## Pieza 126: calibración WP / remontadas (NFL)
- `python3 nfl/src/nfl_wp_calibration.py` ->
  `docs/data/nfl_wp_calibration.json`.
- 1,553 partidos REG 2021-2026, 10,871 snapshots. Inicio Q4:
  WP local 55.2% vs real 53.9%, ECE 1.83 pp, Brier 0.130 vs
  Vegas WP 0.124 (Vegas gana en 7 ventanas). Extremos calibrados
  (0-10%: 3.9 vs 3.9); medio sesgado (50-60%: 55.1 vs 47.8).
  Remontada Q4: -1 a -3 37.9% (WP 38.2), -8 a -10 12.6%
  (WP 15.8), -22+ 1/146.

## Pieza 127: XBH por banda EV / persistencia (MLB)
- `python3 mlb/src/mlb_xbh_ev_persistence.py` ->
  `docs/data/mlb_xbh_ev.json`.
- 123,430 BIP: XBH 11.12%; por EV 1.83% (<80) -> 12.67%
  (95-100) -> 47.12% (110+), monótono. A 95+ y 25-35° XBH
  57.64%; a 95+ y <10° 4.39%. Persistencia XBH% r=0.458
  (270 bateadores) vs EV media 0.782; dentro de banda 95+
  0.283, <95 0.143. Murakami 20.23% (257 BIP).
  Condicional a contacto.

## Sitio wave 33
- Páginas `docs/primer-gol.html`, `docs/bagels-elo.html`,
  `docs/wp-calibracion.html`, `docs/xbh-ev.html` (+JS), mismo
  diseño editorial, barras por radio, tablas ordenables,
  avisos de causalidad/Elo/auditoría/contacto.
- Navegación regenerada en las 126 páginas (grafo completo, sin
  duplicados en paneles) y 4 tarjetas en `docs/index.html`.
  Polish round 30: `docs/style.css` + `docs/common.js`.
  Notebooks 124-127 + índice (108 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 33 (todos PASS)
- 4 tests nuevos (primer gol/bagels Elo/WP calibración/XBH EV)
  + suite completa waves 1-33: 128 archivos PASS; `node --check`
  en 127 JS; `python3 scripts/audit_site.py --strict`: 126
  páginas, 0 errores, 0 avisos; servidor local HTTP 200 en index
  + 4 páginas + 4 JS + 4 JSON nuevos; 108 notebooks y 126 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin K/BB ni whiff: XBH
  condicional a contacto) y solo 2026. Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados sin secuencia.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY.

## Reproducir wave 33
```bash
python3 football/src/wc2022_first_goal.py
python3 tennis/src/atp_bagel_breadstick_elo.py
python3 nfl/src/nfl_wp_calibration.py
python3 mlb/src/mlb_xbh_ev_persistence.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Verificación de campos wave 34 (pivotes)
- Fútbol: Shot Goal + Own Goal For + statsbomb_xg con estado previo
  verificados; primer gol/estado ya cubiertos, pivote a puntos desde
  posiciones perdedoras (equipo-partido, déficit máximo, xG perdiendo).
- Tenis: round (R128-F, RR, BR) + tourney_level/surface/best_of +
  RET/W/O/DEF verificados 2015-2026; retiros generales ya en pieza 33,
  pivote a ronda (RET sobre empezados, W/O sobre programados).
- NFL: spread_line/total_line/result verificados 2021-2026; convención
  positivo=local favorito comprobada (corr spread-margen +0.461).
  WP vs Vegas ya en 126; pivote a calibración del spread, proxy de
  cierre declarado (sin casa/hora, sin cuotas/vig).
- MLB: hc_x/hc_y/stand/events/bb_type verificados; triples/sprint
  speed imposibles sin velocidad de corredor, pivote a dobles por
  spray (pull_angle según mano). BIP-only 2026.

## Pieza 128: remontadas / puntos desde perdiendo (fútbol)
- `python3 football/src/wc2022_comeback_points.py` ->
  `docs/data/wc2022_comeback.json`.
- 66 equipo-partidos perdiendo: 8-9-49, 33 puntos, rescate 25.8%.
  Déficit máx. 1: 42.4% (30 pts); 2+: 9.1%, 0 victorias (3 pts).
  Eliminatoria 0-4-11. Ganando el xG total rescata 37.0% vs 18.0%
  perdiéndolo; cuota xG perdiendo r=0.280 con puntos. Japón 6 pts.

## Pieza 129: retiros y walkovers por ronda (tenis)
- `python3 tennis/src/atp_retirement_round.py` ->
  `docs/data/atp_retirement_round.json`.
- 32,065 programados: RET 877 (2.75% empezados), W/O 195 (0.61%).
  RET R128 3.75% -> final 1.09%; W/O pico QF 1.80%, 60.0% en
  R16-QF, 0 en R128. No completado QF 4.84% (máx.), final 1.36%.
  Grand Slam zona media 5.74%.

## Pieza 130: calibración del spread / cierre proxy (NFL)
- `python3 nfl/src/nfl_spread_calibration.py` ->
  `docs/data/nfl_spread_calibration.json`.
- 1,553 REG: favorito gana 66.6%, cubre 49.7%, push 40 (2.6%),
  sesgo +0.24 pts, MAE 9.69, r=0.461. Gana 54.1% (spread corto)
  -> 87.8% (11+); cubre 41.2% en 7-7.5, 55.5% en 11+. Spread
  exacto 3: push 10.4%. Total over 49.0%, sesgo +0.55.

## Pieza 131: dobles por spray (MLB)
- `python3 mlb/src/mlb_doubles_spray.py` ->
  `docs/data/mlb_doubles_spray.json`.
- 123,868 BIP: doble 6.05%; pull 7.22%, opuesto 6.16%, centro
  4.08%. Bandas finas en W: pull extremo 10.34%, centro-opuesto
  2.39%. A 95+ mph opuesto 13.41% > pull 12.47% > centro 7.80%.
  Persistencia doble% r=0.175 vs cuota pull 0.640.
  Condicional a contacto.

## Sitio wave 34
- Páginas `docs/puntos-remontada.html`, `docs/retiros-ronda.html`,
  `docs/spread-calibracion.html`, `docs/dobles-spray.html` (+JS),
  mismo diseño editorial, barras por radio, tablas ordenables,
  avisos de pareado/denominador/proxy/contacto.
- Navegación regenerada en las 130 páginas (grafo completo, sin
  duplicados en paneles) y 4 tarjetas en `docs/index.html`.
  Polish round 31: `docs/style.css` + `docs/common.js`.
  Notebooks 128-131 + índice (112 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 34 (todos PASS)
- 4 tests nuevos (remontadas/retiros-ronda/spread/dobles-spray)
  + suite completa waves 1-34: 132 archivos PASS; `node --check`
  en 131 JS; `python3 scripts/audit_site.py --strict`: 130
  páginas, 0 errores, 0 avisos; servidor local HTTP 200 en index
  + 4 páginas + 4 JS + 4 JSON nuevos; 112 notebooks y 130 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin K/BB ni sprint speed:
  dobles condicional a contacto) y solo 2026. Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados sin secuencia.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY.

## Reproducir wave 34
```bash
python3 football/src/wc2022_comeback_points.py
python3 tennis/src/atp_retirement_round.py
python3 nfl/src/nfl_spread_calibration.py
python3 mlb/src/mlb_doubles_spray.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Verificación de campos wave 35 (pivotes)
- Fútbol: Starting XI position Goalkeeper + Shot xg/outcome/type +
  Own Goal For verificados; solo 2 cambios de portero. PSxG (5) y
  escoba (96) ya cubiertos: pivote a portería a cero vs xGA por
  equipo-partido y binomio portero titular-equipo, Poisson exp(-xGA).
- Tenis: winner_seed/loser_seed + round + tourney_level verificados
  2015-2026; entrada al cuadro (65) ya cubierta, pivote a protección
  de semilla por ronda. Davis Cup sin semillas y Finals RR fuera de
  alcance (G/M/A jugados, W/O excluido, supervivencia declarada).
- NFL: start_time/game_date/div_game/epa verificados 2021-2026; no
  hay weekday/gametime, día desde game_date y primetime proxy
  declarado (inicio >=19:00 ET). Spread/total ya en 130: pivote a
  EPA primetime/divisional con |spread| como control de selección.
- MLB: pitch_type/launch_angle/bb_type verificados; jonrón por
  ubicación imposible sin plate_x/plate_z en caché BIP y EV por mano
  ya en platoon, pivote a ángulo de salida por tipo de lanzamiento.
  BIP-only 2026, condicional a contacto.

## Pieza 132: portería a cero / xGA por portero-equipo (fútbol)
- `python3 football/src/wc2022_clean_sheets.py` ->
  `docs/data/wc2022_clean_sheets.json`.
- 128 equipo-partidos: 40 ceros (31.2%) vs 49.2 esperados Poisson;
  172 GA vs 155.9 xGA. xGA <0.5: cero 53.6%; xGA 2.0+: 13.6%.
  Grupos 35.4% vs eliminatoria 18.8%. Courtois-Bélgica +2.23,
  Lloris +2.15 (1 cero, 4 penales); Argentina 3 ceros y -3.76.

## Pieza 133: semillas y sorpresas por ronda (tenis)
- `python3 tennis/src/atp_seed_upsets.py` ->
  `docs/data/atp_seed_upsets.json`.
- 28,701 G/M/A jugados: sorpresa no sembrado 30.8% (14,669 cruces);
  R128 21.2% -> SF 37.5% -> F 33.8% (supervivencia). Temprana GS
  21.8% vs 250/500 33.8%. Semilla 1-4 cae 26.3%, 5-8 34.8%
  (composición). Campeón no sembrado 24.5%, semilla 1-4 59.4%.

## Pieza 134: primetime / divisional EPA (NFL)
- `python3 nfl/src/nfl_primetime_divisional_epa.py` ->
  `docs/data/nfl_primetime_epa.json`.
- 1,553 REG: primetime proxy 330 partidos, 0.018 EPA/jugada vs
  0.005; divisional 540, 0.001 vs 0.011. Cruce prime+div 0.024,
  div diurno -0.004. Jueves 0.030, lunes 0.002. BUF +0.121 dif.
  EPA noche, NO -0.192. Selección declarada (|spread| 4.98 vs 5.31).

## Pieza 135: ángulo de salida por tipo de lanzamiento (MLB)
- `python3 mlb/src/mlb_launch_angle_pitch_type.py` ->
  `docs/data/mlb_launch_angle_pitch.json`.
- 122,775 BIP: FF ángulo 20.11°/sweet 38.1%/HR 5.42% vs sinker
  5.54°/55.5% rodados/HR 3.10%. Familia cambio 8.61°, xwOBA 0.335;
  rompiente HR 4.95% (sweeper 19.24°). Persistencia ángulo por
  lanzador r=0.690 (135), sweet r=0.103. Condicional a contacto.

## Sitio wave 35
- Páginas `docs/porteria-cero.html`, `docs/semillas.html`,
  `docs/primetime.html`, `docs/angulo-lanzamiento.html` (+JS),
  mismo diseño editorial, barras por radio, tablas ordenables,
  avisos de atribución/supervivencia/proxy/contacto.
- Navegación regenerada en las 134 páginas (grafo completo, sin
  duplicados en paneles) y 4 tarjetas en `docs/index.html`.
  Polish round 32: `docs/style.css` + `docs/common.js`.
  Notebooks 132-135 + índice (116 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 35 (todos PASS)
- 4 tests nuevos (portería-cero/semillas/primetime/ángulo-lanzamiento)
  + suite completa waves 1-35: 136 archivos PASS; `node --check`
  en 135 JS; `python3 scripts/audit_site.py --strict`: 134
  páginas, 0 errores, 0 avisos; servidor local HTTP 200 en index
  + 4 páginas + 4 JS + 4 JSON nuevos; 116 notebooks y 134 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin whiff/K/BB ni ubicación
  del pitcheo: ángulo condicional a contacto) y solo 2026. Tenis:
  espejo CC BY-NC-SA corte 2026-05-25, agregados sin secuencia.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY.

## Reproducir wave 35
```bash
python3 football/src/wc2022_clean_sheets.py
python3 tennis/src/atp_seed_upsets.py
python3 nfl/src/nfl_primetime_divisional_epa.py
python3 mlb/src/mlb_launch_angle_pitch_type.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Verificación de campos wave 36 (pivotes)
- Fútbol: shot.type Free Kick (46) + play_pattern From Free Kick (239)
  + freeze_frame (1,431/1,453 tiros) verificados. Balón parado por
  ventana de 15 s ya cubierto: pivote a nivel tiro (distancia/ángulo,
  barrera proxy geométrica, segunda fase por orden en la posesión).
- Tenis: score por sets + best_of/surface + Elo propio K=32 verificados.
  Remontada por ranking y momentum del decisivo ya cubiertos: pivote a
  residuo contra expectativa Elo previa, margen del primer set y tasa
  de set decisivo.
- NFL: roof/surface/temp/wind verificados 2021-2026. temp/wind vacíos
  bajo techo y faltantes en 201/1,021 outdoors (2022/2026): clima solo
  outdoors con dato (820), selección con |spread|/total_line. Surface
  con espacio final normalizado ("grass " -> grass, 93 partidos).
- MLB: hc_x/hc_y/pitch_type/balls/strikes verificados en caché BIP.
  Spray por sector y ángulo por tipo ya cubiertos: cruce dirección x
  lanzamiento x conteo, BIP-condicional declarado.

## Pieza 136: tiro libre directo contra indirecto (fútbol)
- `python3 football/src/wc2022_direct_indirect_fk.py` ->
  `docs/data/wc2022_direct_indirect_fk.json`.
- Directo 46: 2 goles (4.3%), 0.043 xG/tiro, 45.7% bloqueados, dist.
  28.6, barrera proxy media 4.0; barrera 5+ 0/16 y 56.3% bloqueados.
  Indirecto 239: 27 goles (11.3%), 0.089 xG/tiro; <20 uds. 16.6%.
  Córner contraste 0.103 xG/tiro y -5.76 goles-xG. 2ª fase indirecta
  21 tiros, 9.5%.

## Pieza 137: dependencia del primer set (tenis)
- `python3 tennis/src/atp_first_set_path.py` ->
  `docs/data/atp_first_set_path.json`.
- 30,909 completados: ganar el 1er set vale 80.3% contra 55.5%
  esperado Elo (+24.8 pp). Bo3 81.0%/decisivo 36.3%; Bo5 77.6%/20.1%.
  No favorito Elo -200 que gana el 1º: 53.7%. Margen 6-0/1 86.9%,
  tiebreak 75.6%. Decisivo: el que ganó el 1º lo gana 47.9%.
  Djokovic remonta 50.3% (145), cierra 96.2%.

## Pieza 138: techo, superficie y clima EPA (NFL)
- `python3 nfl/src/nfl_roof_weather_epa.py` ->
  `docs/data/nfl_roof_weather_epa.json`.
- 1,553 REG: bajo techo 490, 0.013 EPA/jugada y 47.4 pts vs exterior
  1,063, 0.005 y 44.1 (total_line 45.9 vs 44.0, selección). Viento
  16+ mph 64 partidos: -0.024 EPA, pase -0.062; frío+viento 11+ 75:
  -0.037. Artificial 0.012 vs grass 0.005 (173 sin superficie).
  SEA +0.125 bajo techo (20 vs 77, selección).

## Pieza 139: spray por lanzamiento y conteo (MLB)
- `python3 mlb/src/mlb_spray_pitch_count.py` ->
  `docs/data/mlb_spray_pitch_count.json`.
- 123,129 BIP (2026-03-25 a 2026-09-27 en caché): pull cambio 55.4%,
  rompiente 52.9%, recta 38.1%; FF ángulo -1.5°, opuesto 35.5%.
  3-0/3-1 pull 47.0%/xwOBA 0.410; dos strikes 43.4%/0.343. Recta
  2 strikes pull 34.2% vs cambio 54.5%. Persistencia pull% bateador
  r=0.681 (174), lanzador r=0.539 (135). Condicional a contacto.

## Sitio wave 36
- Páginas `docs/tiro-libre.html`, `docs/primer-set.html`,
  `docs/techo-clima.html`, `docs/spray-conteo.html` (+JS), mismo
  diseño editorial, barras por radio, tablas ordenables, avisos de
  proxy/selección/contacto.
- Navegación regenerada en las 138 páginas (grafo completo, sin
  duplicados en paneles) y 4 tarjetas en `docs/index.html`.
  Polish round 33: `docs/style.css` + `docs/common.js`.
  Notebooks 136-139 + índice (120 total).
- Sin captura visual (sin Chrome/Chromium en la VM).

## Tests ejecutados wave 36 (todos PASS)
- 4 tests nuevos (tiro-libre/primer-set/techo-clima/spray-conteo)
  + suite completa waves 1-36: 140 archivos PASS; `node --check`
  en 139 JS; `python3 scripts/audit_site.py --strict`: 138
  páginas, 0 errores, 0 avisos; servidor local HTTP 200 en index
  + 4 páginas + 4 JS + 4 JSON nuevos; 120 notebooks y 138 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON
  (corregida una derivada: indirecto 20+ uds. 1/88 = 1.1%).

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only (sin whiff/K/BB: conteo del
  contacto) y solo 2026. Tenis: espejo CC BY-NC-SA corte 2026-05-25,
  agregados sin secuencia. StatsBomb no comercial, periodo 5
  excluido. nflverse CC-BY. NFL temp/wind faltantes en 201 outdoors.

## Reproducir wave 36
```bash
python3 football/src/wc2022_direct_indirect_fk.py
python3 tennis/src/atp_first_set_path.py
python3 nfl/src/nfl_roof_weather_epa.py
python3 mlb/src/mlb_spray_pitch_count.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 37 (2026-12-13)

Todo local; sin push (remoto en Wave 2, lo hace el coordinador). Sin gasto,
sin publicación social (borradores), sin datos fabricados.

## Verificación de campos y pivotes (antes de construir)
- Fútbol: pass.type Goal Kick 1,002 con length/end_location/height/outcome/
  possession verificados. Reinicios (48) ya midió xG por ventana: pivote a
  retención/territorio/xT de la posesión.
- Tenis: NO hay puntos por ronda ni otorgados (solo rank_points previo):
  defensa de puntos no calculable, pivote declarado. SÍ hay minutes exacto
  (90.1% de completados): duración exacta, no proxy; minutos/punto ya es 97.
- NFL: shotgun verificado 2021-2026. Play-action por formación ya es la
  pieza 30 (solo pases FTN): pivote a shotgun vs bajo centro en pase+carrera,
  selección declarada.
- MLB: hit_distance_sc en 124,091/124,611 BIP. HR por parque ya es la 39:
  pivote a persistencia de distancia, BIP-condicional. Corrección: plate_x/
  plate_z SÍ están en caché (124,551 filas; la nota de wave 35 era errónea);
  EV por ubicación queda candidata futura.

## Pieza 140: saque de meta, retención y territorio (fútbol)
- `python3 football/src/wc2022_goal_kick_buildup.py` ->
  `docs/data/wc2022_goal_kick_buildup.json`.
- 1,002 saques: corto <20 (320) completa 99.7%, retiene 60.3% a 30 s,
  último tercio 77.2%, xG posesión 0.0117. Largo 50+ (452) completa 35.4%,
  retiene 38.1%, último tercio 63.3%, xG 0.0079. Raso retiene 60.8% vs
  alto 38.2%. Inglaterra retiene 75.0%; España completa 100% (25);
  Costa Rica 22.9%. Selección declarada, periodo 5 excluido.

## Pieza 141: duración del partido y cola larga (tenis)
- `python3 tennis/src/atp_match_duration.py` ->
  `docs/data/atp_match_duration.json`.
- 27,919 con minutes exacto: media 114.7, mediana 107, p90 169, >180
  7.1%. Bo5 media 158.8 y >180 31.1%; Bo3 104.3 y 1.5%. Min/juego
  arcilla 4.59, hierba 4.09. Era: 110.5 -> 118.6 min con juegos 26.2 ->
  25.7 (min/juego 4.22 -> 4.61). Proxy juegos Bo3 R2 0.789, MAE 11.3.
  CC BY-NC-SA, corte 2026-05-25, agregados.

## Pieza 142: shotgun contra bajo centro (NFL)
- `python3 nfl/src/nfl_shotgun_under_center.py` ->
  `docs/data/nfl_shotgun_under_center.json`.
- 192,048 jugadas REG 2021-2026: shotgun 67.5%. Crudo bajo centro 0.013
  vs shotgun 0.005; ajustado down/distancia/zona +0.006 vs -0.013.
  Pase bajo centro +0.085 (adj +0.065), carrera shotgun +0.033 (adj
  +0.017), pase shotgun -0.006, carrera bajo centro -0.019. A 1-3 yds
  bajo centro gana ajustado. PHI 84.6% shotgun, DET 51.6%. nflverse CC-BY.

## Pieza 143: distancia del batazo y persistencia (MLB)
- `python3 mlb/src/mlb_batted_ball_distance_persistence.py` ->
  `docs/data/mlb_batted_ball_distance.json`.
- 123,420 BIP 2026: media 166.7 ft, mediana 161, p90 354, 400+ 2.5%.
  HR medio 396.5 ft. Persistencia split-half: bateador distancia r=0.724
  (70), solo aire 0.512, cuota 400+ 0.520, lanzador 0.564. Yordan Alvarez
  211.1 ft. CIN 181.7, COL 177.0 (400+ 5.0%), BOS 158.0. BIP-condicional.

## Sitio wave 37
- Páginas `docs/saque-meta.html`, `docs/duracion-partido.html`,
  `docs/shotgun.html`, `docs/distancia-batazo.html` (+JS), mismo diseño
  editorial español, barras por radio, tablas ordenables, avisos de
  selección/pivote/contacto.
- Navegación regenerada en las 142 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 34: `docs/style.css` +
  `docs/common.js`. Notebooks 140-143 + índice (124 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 37 (todos PASS)
- 4 tests nuevos + suite completa: 144 archivos PASS (paralelo, sin
  FAIL); `node --check` en 143 JS; `python3 scripts/audit_site.py
  --strict`: 142 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 124 notebooks y 142 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026. Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados, sin puntos por ronda.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY.

## Reproducir wave 37
```bash
python3 football/src/wc2022_goal_kick_buildup.py
python3 tennis/src/atp_match_duration.py
python3 nfl/src/nfl_shotgun_under_center.py
python3 mlb/src/mlb_batted_ball_distance_persistence.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 38 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social (solo borradores), sin datos fabricados.

## Pieza 144: altura de línea defensiva proxy (fútbol, StatsBomb)
- Verificación: shot.freeze_frame en 1,431 tiros (1,430 sin penal,
  periodos 1-4); pass.freeze_frame en 0 pases: la línea al pase no es
  observable, proxy al tiro declarado. pass.outcome Pass Offside: 224.
  Compactez (pieza 52) ya midió x media de defensores; esta mide el
  segundo rival más profundo (línea de fuera de juego) y la línea de
  atrás CB/FB/WB. Periodo 5 excluido. StatsBomb no comercial.
- Comando: `python3 football/src/wc2022_defensive_line_height.py` ->
  `docs/data/wc2022_defensive_line_height.json`.
- Altura media 9.6 (mediana 9.3); hundida <10 (786) concede 0.1229
  xG/tiro y 13.0% gol; adelantada 15+ (236) 0.0447 y 3.4%.
  r altura-x tirador -0.775 (geometría declarada). Portugal la más
  adelantada al tiro (11.2, 51 tiros), Túnez la más hundida (7.9).
  Fuera de juego: destino medio x=95.2, 22.8% through ball; México
  cayó 4.0/partido, Australia lo provocó 2.5/partido.

## Pieza 145: ritmo y partido largo (tenis, Sackmann CC BY-NC-SA)
- Verificación: minutes/surface/tourney_level/score/round/match_num
  presentes; tourney_date es solo el inicio del torneo: días de
  descanso NO observables, declarado en página/JSON. Minutos por punto
  (97), duración (141) y carga acumulada (61) ya cubiertos; esta aísla
  el partido previo inmediato y la ronda siguiente. Corte 2026-05-25.
- Comando: `python3 tennis/src/atp_long_match_next_round.py` ->
  `docs/data/atp_long_match_next_round.json`.
- Ritmo 27,919 completados: arcilla 4.59 min/juego y 44.3 s/punto;
  hierba 4.09 y 39.6 (mediana más larga por juegos); Grand Slam 4.35
  min/juego, mediana 151 min por formato. Ronda siguiente 23,297
  filas jugador (2016+): previo 180+ min residuo -3.42 pp contra Elo
  (1,706), previo <90 +2.64; diferencial 60+ min más que el rival
  -4.69, 60+ menos +5.51; previo a 5 sets -3.98; contra bye +4.94.

## Pieza 146: hurry-up medido por estado (NFL, nflverse CC-BY)
- Verificación: end_clock_time (pared) presente 2022-2026, 0 en 2021;
  play_clock en 0 siempre. No-huddle (pieza 90) midió la etiqueta y
  segundos de reloj de juego; two-minute (32) la ventana. Esta mide
  segundos de pared entre jugadas del drive por estado marcador x
  tiempo. 2026 en curso.
- Comando: `python3 nfl/src/nfl_hurry_up_tempo_state.py` ->
  `docs/data/nfl_hurry_up_tempo_state.json`.
- 192,048 jugadas, 113,485 con tempo (recorte 5-120 s, 8,893 fuera).
  Perdiendo últimos 2:00: mediana 40.7 s, rápidas <=25 s 20.9%,
  no-huddle 22.3%; neutral 40.9 y 3.1%; ganando 1-8 últimos 5:00
  mediana 51.9 y rápidas 0.3%. Perdiendo a <=25 s +0.053 EPA/50.1%
  éxito contra 35+ s -0.001/43.6% (selección declarada). DAL acelera
  más perdiendo (36.3 s), MIA menos (42.5 s).

## Pieza 147: jonrón/EV por zona del plato (MLB, Statcast BIP)
- Verificación: plate_x/plate_z presentes en 124,551/124,611 filas de
  la caché BIP 2026 (corrección wave 35/37 confirmada), con sz_top/
  sz_bot/zone/stand/pitch_type. BIP-condicional declarado: HR por
  bola en juego, no por lanzamiento ni swing.
- Comando: `python3 mlb/src/mlb_hr_ev_plate_zones.py` ->
  `docs/data/mlb_hr_ev_plate_zones.json`.
- 123,869 BIP: dentro HR 5.31%/EV 90.6, fuera 2.24%/82.0. Rejilla:
  abajo-adentro HR 7.24% (EV 90.9), corazón 6.88% (EV 93.6, xwOBA
  0.425), abajo-afuera 1.90% (ángulo 6.4°), fuera-afuera 0.49%.
  Rompiente en zona HR 6.04% > recta 5.11%. Murakami HR dentro
  15.12%, Schwarber 13.94%.

## Sitio wave 38
- Páginas `docs/linea-defensiva.html`, `docs/partido-largo.html`,
  `docs/hurry-up.html`, `docs/zonas-plato.html` (+JS), mismo diseño
  editorial español, barras por radio, tablas ordenables, avisos de
  proxy/selección/contacto.
- Navegación regenerada en las 146 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 35: `docs/style.css` +
  `docs/common.js`. Notebooks 144-147 + índice (128 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 38 (todos PASS)
- 4 tests nuevos + suite completa: 148 archivos PASS (paralelo, sin
  FAIL); `node --check` en 147 JS; `python3 scripts/audit_site.py
  --strict`: 146 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 128 notebooks y 146 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026. Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados, sin puntos por ronda.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY.

## Reproducir wave 38
```bash
python3 football/src/wc2022_defensive_line_height.py
python3 tennis/src/atp_long_match_next_round.py
python3 nfl/src/nfl_hurry_up_tempo_state.py
python3 mlb/src/mlb_hr_ev_plate_zones.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 39 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social (solo borradores), sin datos fabricados.

## Pieza 148: entradas al área por tipo (fútbol, StatsBomb)
- Verificación/pivote: pase clave (76) condicionó a tiro y toques (100)
  midió recepción; esta usa el denominador completo de pases con destino
  en el área. Cutback = geometría editorial (origen x>=108 ancho, destino
  central y atrás). Periodo 5 excluido. StatsBomb no comercial.
- Comando: `python3 football/src/wc2022_box_entries.py` ->
  `docs/data/wc2022_box_entries.json`.
- 4,233 entradas de 68,515 pases: 27.76% a tiro, 0.0324 xG/entrada.
  Filtrado 0.0552 y gol 8.09% (136); cutback 38.65% a tiro/24.23%
  directo (846); centro 0.0362; raso 0.0446 contra alto 0.0258; punto
  penal 0.0410 contra área chica 0.0247; desde dentro 0.0490 contra
  0.0284. Alemania 56.0/partido y 0.0666 xG/entrada.

## Pieza 149: edad saque/resto por superficie (tenis, Sackmann CC BY-NC-SA)
- Verificación/pivote: edad/superficie (10) fue Elo/especialistas y
  113/117 marginales con bandas; esta estima pico cuadrático por
  superficie, brecha saque-resto banda x superficie e intra-jugador
  25-29 -> 32+ en la misma superficie. Corte 2026-05-25, agregados.
- Comando: `python3 tennis/src/atp_age_surface_serve_return.py` ->
  `docs/data/atp_age_surface_serve_return.json`.
- 54,074 filas: pico resto dura 24.0 años (35.9%), arcilla 21.7 (38.3%);
  saque sin vértice en ninguna superficie (supervivencia: ace 33+ dura
  9.33%, hierba 10.77%). Intra-jugador dura (22): resto -1.64 pp, saque
  -0.26; arcilla (9): -0.73/-0.05; hierba 1 jugador, no interpretado.

## Pieza 150: blitz x presión (NFL, nflverse CC-BY + FTN)
- Verificación: FTN trae 29 columnas (n_blitzers, n_pass_rushers,
  is_throw_away, is_interception_worthy, is_qb_out_of_pocket) y el pbp
  372; NINGÚN campo man/zone coverage: cobertura individual no
  observable, declarado en página/JSON. Presión (54) y blitz (74)
  marginales; esta cruza blitz x estado de presión. 2026 en curso.
- Comando: `python3 nfl/src/nfl_blitz_pressure_interaction.py` ->
  `docs/data/nfl_blitz_pressure.json`.
- 94,732 dropbacks: blitz limpio +0.193 (1) / +0.190 (2+) EPA contra
  +0.152 sin blitz limpio; blitz sack -1.455/-1.514 contra -1.363 sin
  blitz; golpe sin sack -0.237 a -0.272 en todos. Presión por rushers
  10.92% (<=3) a 22.67% (6+). Purdy +0.499 vs blitz limpio.

## Pieza 151: velocidad x ubicación (MLB, Statcast BIP)
- Verificación/pivote: velocidad-EV (75) y zonas del plato (147)
  marginales; plate_x/plate_z/release_speed presentes en la caché BIP
  2026. Cruce dentro de familia; corazón middle-middle editorial.
  BIP-condicional declarado.
- Comando: `python3 mlb/src/mlb_speed_location_damage.py` ->
  `docs/data/mlb_speed_location.json`.
- 123,165 BIP: corazón (16,291) xwOBA 0.425, EV 93.6, HR 6.86%. Recta
  corazón HR 8.01% (<90) a 5.55% (97+), xwOBA 0.436 a 0.422; resto de
  zona HR 5.62% a 3.40%. Rompiente <85 corazón HR 8.77%, cambio <85
  9.58%. Fuera de zona HR ~2.4% a cualquier velocidad de recta.

## Sitio wave 39
- Páginas `docs/entrada-area.html`, `docs/edad-superficie.html`,
  `docs/blitz-presion.html`, `docs/velocidad-ubicacion.html` (+JS),
  mismo diseño editorial español, barras por radio, tablas ordenables,
  avisos de denominador/supervivencia/cobertura/contacto.
- Navegación regenerada en las 150 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 36: `docs/style.css` +
  `docs/common.js`. Notebooks 148-151 + índice (132 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 39 (todos PASS)
- 4 tests nuevos + suite completa: 152 archivos PASS (paralelo, sin
  FAIL); `node --check` en 151 JS; `python3 scripts/audit_site.py
  --strict`: 150 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 132 notebooks y 150 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026. Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados, sin puntos por ronda.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY.

## Reproducir wave 39
```bash
python3 football/src/wc2022_box_entries.py
python3 tennis/src/atp_age_surface_serve_return.py
python3 nfl/src/nfl_blitz_pressure_interaction.py
python3 mlb/src/mlb_speed_location_damage.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 40 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social (solo borradores), sin datos fabricados.

## Pieza 152: centros altura x zona, denominador completo (fútbol, StatsBomb)
- Verificación/pivote: cabezazos (112) condicionó a 252 tiros de cabeza
  y entradas al área (148) a destino en el área; esta usa TODOS los
  pass.cross (1,486, periodos 1-4). technique en 4/1,486: inswinging/
  outswinging no observable, declarado. Periodo 5 excluido.
- Comando: `python3 football/src/wc2022_cross_height_zone.py` ->
  `docs/data/wc2022_cross_height_zone.json`.
- 31.36% a tiro de la posesión, 0.0372 xG/centro, gol 4.51%. Raso
  0.0581 contra bajo 0.0419 y alto 0.0304; raso al área chica 0.0754
  (gol 12.12%, n=66), alto al área chica 0.0273 (16.23% a tiro).
  Canal central 0.0450 contra primer palo 0.0220/segundo 0.0215;
  desde línea de fondo 0.0438 contra tres cuartos 0.0270. Alemania
  0.0866 y 15.67 centros/partido; Costa Rica 0.0063.

## Pieza 153: segundo saque por marcador, proxy (tenis, Sackmann CC BY-NC-SA)
- Verificación: 49 columnas sin velocidad/colocación de saque ni
  secuencia punto a punto: 30-40/break point con segundo NO observable.
  Pivote declarado: estado por marcador final de sets (rutina/tiebreak/
  decisivo), segundo del partido entero. Corte 2026-05-25, agregados.
- Comando: `python3 tennis/src/atp_second_serve_score_state_proxy.py` ->
  `docs/data/atp_second_serve_score_state.json`.
- 54,030 filas: 2º ganado rutina 49.54%, con tiebreak 52.40%,
  decisivo 50.93% (selección: ace 7.26%->8.78%, BP/juego 0.578->0.467).
  Ganador 57.57%->53.07% y perdedor 42.45%->48.87% rutina->decisivo:
  convergencia. DF/segundo 9.91% rutina contra 9.25% con tiebreak.
  Hierba con tiebreak 53.63%. Brecha jugador encogida: Istomin +5.58
  pp, Djokovic -3.78.

## Pieza 154: profundidad x cobertura proxy (NFL, nflverse CC-BY + FTN)
- Verificación: pbp 372 columnas y FTN 29 sin man/zone, shell ni
  separación: cobertura real NO observable, declarado en página/JSON.
  Proxies: is_contested_ball (endógeno), n_defense_box (frente),
  pass_location, blitz. Tiro profundo (78) y targets (20) marginales.
- Comando: `python3 nfl/src/nfl_target_depth_coverage_proxy.py` ->
  `docs/data/nfl_target_depth_coverage.json`.
- 80,473 targets: disputado 2.10% detrás de línea a 25.59% profundo.
  Corto libre +0.163 EPA contra corto disputado -0.248; intermedio
  +0.406/+0.121; profundo +0.365/+0.267. Middle profundo +0.461
  (INT 9.55%, TD 11.18%). Corto vs caja pesada TD 23.95% (selección
  goal-line). Smith-Njigba +1.164 EPA/target profundo.

## Pieza 155: punto de suelta, tunneling no observable (MLB, Statcast BIP)
- Verificación de campos: release_pos_x/y/z en 124,551/124,611,
  extension 124,464, arm_angle 124,193, vx0/vy0/vz0 y pfx en 124,551;
  PERO description=hit_into_play en 124,611/124,611: sin secuencia
  previa del turno, tunneling real NO observable. Pivote: consistencia
  del punto de suelta entre lanzamientos contactados (doble
  condicional declarado). player_name es el bateador; nombres de
  pitcher desde pitch_arsenal_2026.csv por id.
- Comando: `python3 mlb/src/mlb_release_point_consistency.py` ->
  `docs/data/mlb_release_consistency.json`.
- 123,869 BIP, 268 celdas pitcher x tipo (100+), 135 pitchers (300+).
  Dispersión radial Q1 (<0.157 ft) xwOBA 0.362/EV 88.6/HR 4.15% contra
  Q4 (>0.231 ft) 0.366/89.7/4.51%. Centroides recta/rompiente cercanos
  (mediana 0.09 ft) 0.367 contra lejanos (0.208 ft) 0.369. Kelly el
  más consistente (0.137 ft) con xwOBA 0.415; Civale 0.534 ft y 0.360.

## Sitio wave 40
- Páginas `docs/centros-altura.html`, `docs/segundo-marcador.html`,
  `docs/profundidad-cobertura.html`, `docs/punto-suelta.html` (+JS),
  mismo diseño editorial español, barras por radio, tablas ordenables,
  avisos de denominador/proxy/cobertura/tunneling.
- Navegación regenerada en las 154 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 37: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 152-155 + índice (136 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 40 (todos PASS)
- 4 tests nuevos + suite completa: 156 archivos PASS (paralelo, sin
  FAIL); `node --check` en 155 JS; `python3 scripts/audit_site.py
  --strict`: 154 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 136 notebooks y 154 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin secuencia:
  tunneling no observable). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin velocidad ni punto a punto. StatsBomb no
  comercial, periodo 5 excluido. nflverse CC-BY, sin cobertura/
  separación.

## Reproducir wave 40
```bash
python3 football/src/wc2022_cross_height_zone.py
python3 tennis/src/atp_second_serve_score_state_proxy.py
python3 nfl/src/nfl_target_depth_coverage_proxy.py
python3 mlb/src/mlb_release_point_consistency.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 41 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social (solo borradores), sin datos fabricados.

## Pieza 156: tiros lejanos distancia x ángulo, denominador completo (fútbol, StatsBomb)
- Verificación/pivote: calibración xG (44) por xG, colocación (92)
  condicionó al arco, cabezazos (112) a cabeza. Esta usa TODOS los
  tiros sin penal (1,430; 23 penales y 41 de periodo 5 fuera).
- Comando: `python3 football/src/wc2022_long_shots_distance_angle.py` ->
  `docs/data/wc2022_long_shots.json`.
- 48.95% desde 18+ yd (700) a 0.0374 xG/tiro, gol 3.43%; fuera del
  área 542 (37.90%) a 0.0344, gol 2.21%. 25+ yd 0.0220/gol 2.69%;
  6-12 yd 0.1645. Cruce 18-25 yd: ángulo 20-35° 0.0819 contra
  10-20° 0.0473. Gales 73.91% lejos; Polonia 31.03%, Francia 36.00%.
  Mbappé 13 lejanos/3 goles; Messi 16/2.

## Pieza 157: conversión BP por estilo del restador (tenis, Sackmann CC BY-NC-SA)
- Verificación/pivote: break points (41) midió salvados contra nivel
  propio del servidor; esta es el espejo del restador, agregado, sin
  punto a punto ni estado 15-40/30-40. Corte 2026-05-25. Altura en
  99.24% de filas; cuartil de resto al 2º en muestra, declarado.
- Comando: `python3 tennis/src/atp_break_point_conversion_returner_style.py` ->
  `docs/data/atp_bp_conversion_style.json`.
- 367,118 BP: conversión 38.88% contra resto ganado 36.29% (+2.59 pp).
  Bajo (<185 cm) 39.56%, medio 38.93%, alto (193+) 37.77%. Q4 resto
  al 2º 41.00% contra Q1 36.15%; brecha parecida en todos (+2.13 a
  +3.03). Arcilla 40.12%, hierba 36.21%. Kyrgios +6.27 pp; Popyrin -1.09.

## Pieza 158: carga RB touches, semana siguiente (NFL, nflverse CC-BY)
- Verificación de fechas: game_date presente en el 100% de jugadas
  REG 2021-2026 (55/54/56/58/57/43 fechas; 2026 hasta 2026-12-10):
  descanso observable. Sin lesiones/snap counts: EPA/touch proxy,
  supervivencia declarada (solo quien juega el siguiente, 5+ touches).
- Comando: `python3 nfl/src/nfl_rb_workload_next_game.py` ->
  `docs/data/nfl_rb_workload.json`.
- 5,083 pares. Tras 25+ touches: EPA/touch siguiente +0.012, dif.
  -0.011 vs temporada, 19.9 touches siguientes (81.97% repite 15+).
  Tras 0-9: +0.024/+0.040. Acumulado 60+ en 3 partidos: -0.009.
  Descanso corto tras 20+ (n=80): +0.020. Etienne +0.060; A. Jones -0.100.

## Pieza 159: extensión/ángulo del brazo, daño BIP (MLB, Statcast BIP)
- Verificación/pivote: punto de suelta (155) fue dispersión; esta es
  nivel de release_extension (124,464/124,611) y arm_angle (124,193).
  BIP-condicional declarado: sin whiffs donde la extensión pagaría.
- Comando: `python3 mlb/src/mlb_extension_arm_angle_damage.py` ->
  `docs/data/mlb_extension_arm_angle.json`.
- 123,512 BIP. Extensión 6.5+ ft xwOBA 0.361, 5.5-6.0 0.360, 6.0-6.5
  0.362: plano. <5.5 ft 0.376/HR 5.63% con velocidad 78.5 mph
  (selección). Ángulo bajo y alto 0.358/0.358. Rompiente bajo 0.335
  contra 35-50° 0.362. Misiorowski 7.53 ft/0.314; Wrobleski 5.44/0.385.

## Sitio wave 41
- Páginas `docs/tiro-lejano.html`, `docs/conversion-break.html`,
  `docs/carga-rb.html`, `docs/extension-brazo.html` (+JS), mismo
  diseño editorial español, barras por radio, tablas ordenables,
  avisos de denominador/agregado/proxy/BIP-condicional.
- Navegación regenerada en las 158 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 38: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 156-159 + índice (140 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 41 (todos PASS)
- 4 tests nuevos + suite completa: 160 archivos PASS (paralelo, sin
  FAIL); `node --check` en 159 JS; `python3 scripts/audit_site.py
  --strict`: 158 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 140 notebooks y 158 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling no observable). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin velocidad ni punto a punto. StatsBomb no
  comercial, periodo 5 excluido. nflverse CC-BY, sin cobertura/
  separación ni lesiones.

## Reproducir wave 41
```bash
python3 football/src/wc2022_long_shots_distance_angle.py
python3 tennis/src/atp_break_point_conversion_returner_style.py
python3 nfl/src/nfl_rb_workload_next_game.py
python3 mlb/src/mlb_extension_arm_angle_damage.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 42 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social (solo borradores), sin datos fabricados.

## Pieza 160: segunda bola tras la atajada (fútbol, StatsBomb)
- Verificación/pivote: rebote (88) fue tiro de orden 2+ en la posesión
  viniera de donde viniera; esta aísla Saved/Saved to Post (334 de
  1,430 sin penal) y sigue la secuencia 15 s. end_location 334/334.
- Comando: `python3 football/src/wc2022_second_ball_after_save.py` ->
  `docs/data/wc2022_second_ball.json`.
- Ataque con la segunda bola 19.76%, sin bola viva 38.92%, segundo
  tiro 11.68% (39), gol 15 s 2.40% (8). Atajada abierta segundo tiro
  18.33% contra central 7.41%; baja concentra 6/8 goles; xG 0.25+
  atajado deja segundo tiro 22.50%.

## Pieza 161: hold por altura x superficie (tenis, Sackmann CC BY-NC-SA)
- Verificación/pivote: altura-resto (121) fue frontera saque/resto con
  superficie gruesa; esta descompone el hold en 5 bandas x 3
  superficies (BP/game + BP salvados). Corte 2026-05-25, agregados.
- Comando: `python3 tennis/src/atp_hold_height_surface.py` ->
  `docs/data/atp_hold_height_surface.json`.
- 53,350 filas. Prima 198+ contra <183: dura +10.84 pp, arcilla
  +9.32, hierba +9.82; interacción hierba-arcilla +0.50 pp. Nivel por
  superficie: hierba 83.30%, dura 80.28%, arcilla 76.19%.

## Pieza 162: carga WR targets, semana siguiente (NFL, nflverse CC-BY)
- Verificación/pivote: carga RB (158) fue touches; targets WR (20)
  fue cuota. Sin lesiones/snap counts/cobertura: EPA/target proxy,
  supervivencia declarada (siguiente con 3+ targets).
- Comando: `python3 nfl/src/nfl_wr_workload_next_game.py` ->
  `docs/data/nfl_wr_workload.json`.
- 7,611 pares. Tras 14+ targets: 9.1 siguientes, EPA/target +0.226,
  dif. -0.028 vs temporada, 63.73% repite 8+. Acumulado 33+ en 3:
  +0.230/-0.031. Descanso corto tras 11+ (n=62): +0.272.

## Pieza 163: spin rate y daño por tipo (MLB, Statcast BIP)
- Verificación de campos: release_spin_rate presente en 124,356 de
  124,611 filas BIP 2026. BIP-condicional declarado: sin whiffs, el
  canal principal del spin no se ve; spin y velocidad viajan juntos.
- Comando: `python3 mlb/src/mlb_spin_rate_damage.py` ->
  `docs/data/mlb_spin_damage.json`.
- 123,674 BIP, cuartiles dentro de tipo. Recta Q1 xwOBA 0.372 contra
  Q4 0.368; rompiente 0.355/0.353 (HR% 5.38->4.40); cambio
  0.331/0.338 al revés. FF hit% 34.09->32.03 con velo 93.8->95.5.

## Sitio wave 42
- Páginas `docs/segunda-bola.html`, `docs/hold-altura-superficie.html`,
  `docs/carga-wr.html`, `docs/spin-dano.html` (+JS), mismo diseño
  editorial español, barras por radio, tablas ordenables, avisos de
  ventana/proxy/agregado/BIP-condicional.
- Navegación regenerada en las 162 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 39: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 160-163 + índice (144 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 42 (todos PASS)
- 4 tests nuevos + suite completa: 164 archivos PASS (paralelo, sin
  FAIL); `node --check` en 163 JS; `python3 scripts/audit_site.py
  --strict`: 162 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 144 notebooks y 162 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling no observable). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin velocidad ni punto a punto. StatsBomb no
  comercial, periodo 5 excluido. nflverse CC-BY, sin cobertura/
  separación ni lesiones.

## Reproducir wave 42
```bash
python3 football/src/wc2022_second_ball_after_save.py
python3 tennis/src/atp_hold_height_surface.py
python3 nfl/src/nfl_wr_workload_next_game.py
python3 mlb/src/mlb_spin_rate_damage.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 43 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social (solo borradores), sin datos fabricados.

## Pieza 164: pase filtrado, denominador completo (fútbol, StatsBomb)
- Verificación/pivote: pase clave (76) condicionó al tiro asistido,
  entrada al área (148) al destino, progresivos (104) al through ball
  completo (75). Esta usa los 68,515 pases: 254 intentos (0.37%).
- Comando: `python3 football/src/wc2022_through_ball_full_denominator.py`
  -> `docs/data/wc2022_through_ball.json`.
- Completo 31.89%, incompleto 44.88%, fuera de juego 20.08%; tiro
  16.93%, xG 3.75/100 intentos (11.76/100 completos), 15 goles. Otro
  pase desde x≥80: 73.14% completo, 0.53 xG/100. Origen 80-100 paga
  5.72; x<60, 1.57. Messi 8 intentos, 50.00% completos.

## Pieza 165: resto contra sacador zurdo (tenis, Sackmann CC BY-NC-SA)
- Verificación/pivote: posición de resto y dirección del saque NO
  existen en las 49 columnas (sin coordenadas ni wide/body/T): no se
  estiman. Pivote agregado declarado: mano del sacador. Corte
  2026-05-25; zurdos-altura (29) y estilos (25) no midieron el resto
  contra zurdo; conversión BP (157) fue mano del restador.
- Comando: `python3 tennis/src/atp_return_vs_lefty_server.py` ->
  `docs/data/atp_return_lefty_server.json`.
- 53,776 filas. Resto ganado vs zurdo 36.66% contra 36.21% vs diestro;
  al 1º 29.41/28.18, al 2º 48.85/49.25; breaks/game 0.2119/0.2053.
  Brecha por superficie: hierba +0.61 pp, dura +0.44, arcilla +0.17.
  Sin ajuste por calidad del sacador (supervivencia declarada).

## Pieza 166: carga QB dropbacks, semana siguiente (NFL, nflverse CC-BY)
- Verificación/pivote: carga RB (158) touches, WR (162) targets.
  Dropback = pase+sack+scramble (116,291 REG, 5,696 scrambles con
  rusher_player_id). Sin lesiones/snap counts: proxy, supervivencia
  (siguiente con 15+ dropbacks).
- Comando: `python3 nfl/src/nfl_qb_workload_next_game.py` ->
  `docs/data/nfl_qb_workload.json`.
- 2,863 pares. Tras 45+ (n=472): 38.0 siguientes, EPA/dropback
  +0.029, dif. -0.001 vs media, 43.22% repite 40+. Acumulado 125+ en
  3: +0.004. Descanso corto tras 40+ (n=82): -0.025.

## Pieza 167: movimiento pfx y daño (MLB, Statcast BIP)
- Verificación de campos: pfx_x/pfx_z en 124,551 de 124,611 filas BIP
  2026 (pies). Spin (163) fue giro, no movimiento realizado.
  BIP-condicional declarado: sin whiffs.
- Comando: `python3 mlb/src/mlb_pitch_movement_damage.py` ->
  `docs/data/mlb_pitch_movement.json`.
- 123,869 BIP, cuartiles dentro de tipo. Rompiente Q1 xwOBA 0.366
  contra Q4 0.339; cambio 0.346/0.327; recta 0.372/0.367 con HR%
  3.93->4.94 e hit% 34.18->31.69. ST 0.367->0.325.

## Sitio wave 43
- Páginas `docs/pase-filtrado.html`, `docs/resto-zurdo.html`,
  `docs/carga-qb.html`, `docs/movimiento-dano.html` (+JS), mismo
  diseño editorial español, barras por radio, tablas ordenables,
  avisos de denominador/hueco/proxy/BIP-condicional.
- Navegación regenerada en las 166 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 40: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 164-167 + índice (148 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 43 (todos PASS)
- 4 tests nuevos + suite completa: 168 archivos PASS (paralelo, sin
  FAIL); `node --check` en 167 JS; `python3 scripts/audit_site.py
  --strict`: 166 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 148 notebooks y 166 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling no observable). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin velocidad ni punto a punto. StatsBomb no
  comercial, periodo 5 excluido. nflverse CC-BY, sin cobertura/
  separación ni lesiones.

## Reproducir wave 43
```bash
python3 football/src/wc2022_through_ball_full_denominator.py
python3 tennis/src/atp_return_vs_lefty_server.py
python3 nfl/src/nfl_qb_workload_next_game.py
python3 mlb/src/mlb_pitch_movement_damage.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 168: switch estricto denominador completo (fútbol, StatsBomb)
- Verificación/pivote: switch (60) fue |Δy|≥30 en juego abierto sin
  reinicios. Aquí denominador completo (68,515 pases, reinicios
  incluidos) y definición estricta tercio lateral a tercio opuesto;
  xT rejilla pieza 7, no completado = 0 (cota optimista), periodo 5
  excluido.
- Comando: `python3 football/src/wc2022_switch_full_denominator.py` ->
  `docs/data/wc2022_switch_full.json`.
- 1,940 estrictos (2.83%), 78.87% completos, xT/intento 0.0018 contra
  0.0084 del |Δy|≥30 no estricto (n=4,111) y 0.0015 lateral sin
  cruzar. Origen 70–100: 0.0032 y 19.01% tiro en posesión; 100+:
  50.00% completos, xT ~0.

## Pieza 169: hold del sacador zurdo por superficie (tenis, CC BY-NC-SA)
- Verificación/pivote: resto contra zurdo (165) fue el restador;
  hold-altura-superficie (161) por altura. Aquí sacador a nivel game:
  hold descompuesto en BP/game y BP salvados, corte 2026-05-25.
- Comando: `python3 tennis/src/atp_lefty_server_hold_surface.py` ->
  `docs/data/atp_lefty_hold_surface.json`.
- 26,888 partidos. Hold zurdo 78.81% contra diestro 79.47%; brecha
  dura −0.71 pp, arcilla −0.22, hierba −0.48. BP/game 0.5532 contra
  0.5271; BP salvados 61.69% contra 61.05%. Zurdo vs zurdo 77.42%.

## Pieza 170: carga TE targets, semana siguiente (NFL, nflverse CC-BY)
- Verificación/pivote: carga RB (158) touches, WR (162) targets, QB
  (166) dropbacks. TE distinto; su carga de bloqueo no se observa
  (sin snap counts/lesiones): proxy, supervivencia (siguiente 2+).
- Comando: `python3 nfl/src/nfl_te_workload_next_game.py` ->
  `docs/data/nfl_te_workload.json`.
- 4,059 pares, 21,917 targets TE. Tras 10+ (n=221): 7.4 siguientes,
  EPA/target +0.249, dif. +0.045, 43.44% repite 8+. Acumulado 27+ en
  3: 8.3 siguientes, +0.021.

## Pieza 171: VAA proxy desde vx0/vy0/vz0 (MLB, Statcast BIP)
- Verificación de campos: vx0/vy0/vz0+ax/ay/az en 124,551 de 124,611
  filas BIP 2026. VAA proxy: velocidad en y=50 ft, aceleración
  constante hasta y=17/12 ft, atan2(vz,|vy|). BIP-condicional: sin
  whiffs, el canal principal del VAA no se ve.
- Comando: `python3 mlb/src/mlb_vertical_approach_angle_proxy.py` ->
  `docs/data/mlb_vaa_proxy.json`.
- 123,869 BIP. FF VAA −4.86°, CU −9.27°. Recta Q4 plana xwOBA 0.340
  contra Q1 0.382 con plate_z 3.00/2.01; FF alta plana 0.325/0.344,
  FF baja plana 0.431/0.407. Cambio plano peor: 0.346/0.309.

## Sitio wave 44
- Páginas `docs/cambio-estricto.html`, `docs/hold-zurdo-superficie.html`,
  `docs/carga-te.html`, `docs/vaa-proxy.html` (+JS), mismo diseño
  editorial español, barras por radio, tablas ordenables, avisos de
  denominador/agregado/proxy/BIP-condicional.
- Navegación regenerada en las 170 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 41: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 168-171 + índice (152 total). README: secciones 164-171
  (164-167 faltaban) + líneas de reproducción.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 44 (todos PASS)
- 4 tests nuevos + suite completa: 172 archivos PASS (paralelo, sin
  FAIL); `node --check` en 171 JS; `python3 scripts/audit_site.py
  --strict`: 170 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 152 notebooks y 170 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling no observable). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin velocidad ni punto a punto. StatsBomb no
  comercial, periodo 5 excluido. nflverse CC-BY, sin cobertura/
  separación ni lesiones.

## Reproducir wave 44
```bash
python3 football/src/wc2022_switch_full_denominator.py
python3 tennis/src/atp_lefty_server_hold_surface.py
python3 nfl/src/nfl_te_workload_next_game.py
python3 mlb/src/mlb_vertical_approach_angle_proxy.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 172: diagonal larga denominador completo (fútbol, StatsBomb)
- Verificación/pivote: diagonal larga (60) fue ≥35 y |Δy| 20–29 solo en
  juego abierto, mezclada con conducciones; switch estricto (168) tercio
  a tercio. Aquí misma definición, denominador completo (68,515 pases,
  reinicios incluidos), periodo 5 excluido, xT rejilla pieza 7.
- Comando: `python3 football/src/wc2022_diagonal_long_full_denominator.py` ->
  `docs/data/wc2022_diagonal_long_full.json`.
- 1,454 diagonales (2.12%), 52.68% completas, xT/intento 0.0040 contra
  0.0064 del switch |Δy|≥30 y 0.0031 del largo no diagonal. Adelante
  (1,210): 43.31%, xT 0.0055; atrás (244): 99.18%, xT −0.0032; lateral
  imposible por geometría. Reinicio 0.0075 vs abierto 0.0032. Los que
  más intentan son porteros (Martínez 29, Lloris/Ryan 28); Francia 98,
  xT 0.0093.

## Pieza 173: zurdo contra zurdo, agregado (tenis, CC BY-NC-SA)
- Verificación/pivote: resto contra zurdo (165) y hold zurdo (169) fueron
  de un solo lado. Aquí tipo de duelo LL/LR/RR con saque agregado de
  ambos, corte 2026-05-25, sin dirección ni punto a punto.
- Comando: `python3 tennis/src/atp_lefty_vs_lefty_matchup.py` ->
  `docs/data/atp_lefty_vs_lefty.json`.
- 26,888 partidos; LL 498 (1.85%): hold 77.42% contra 79.39% LR y
  79.42% RR; aces 6.84% contra 7.97% RR; BP/game 0.5683 contra 0.5282.
  Zurdo en LL 77.42% contra 79.01% en LR; control diestro 79.77% LR /
  79.42% RR. Brecha LL−RR hierba −2.27 pp (n=51).

## Pieza 174: carga defensiva, tackles proxy (NFL, nflverse CC-BY)
- Verificación de campos: pbp 372 columnas, ningún campo de snap counts
  (snap_like=[]); créditos presentes (solo_tackle_1 112,098 jugadas REG,
  assist_1 47,400, tackle_with_assist_1 13,543). Proxy = créditos de
  tackle DL/LB/DB; siguiente partido acreditado (supervivencia).
- Comando: `python3 nfl/src/nfl_defensive_workload_next_game.py` ->
  `docs/data/nfl_defensive_workload.json`.
- 49,348 pares, 200,719 créditos. Tras 9+ (n=3,296): 6.9 siguientes,
  63.11% repite 6+, dif. +0.020 vs su media. Acumulado 21+ en 3: 7.2,
  +0.011. EPA/crédito DL −0.321, LB −0.128, DB +0.380. Descanso corto
  tras 9+ sin castigo (7.0, +0.004).

## Pieza 175: HAA proxy desde vx0/vy0 (MLB, Statcast BIP)
- Verificación/pivote: VAA (171) fue vertical atan2(vz,|vy|). Aquí
  horizontal atan2(vx,|vy|), análisis por |HAA| (signo según mano),
  campos en 124,551/124,611 filas BIP 2026, BIP-condicional.
- Comando: `python3 mlb/src/mlb_horizontal_approach_angle_proxy.py` ->
  `docs/data/mlb_haa_proxy.json`.
- 123,869 BIP. |HAA| ST 4.03°, SI 0.81°. Recta Q4 xwOBA 0.356 contra Q1
  0.377; rompiente 0.332/0.365; cambio al revés 0.343/0.322. FF al borde
  de lado 0.317–0.318, al centro de lado 0.403. LHP vs LHB 0.346.

## Sitio wave 45
- Páginas `docs/diagonal-larga.html`, `docs/zurdo-zurdo.html`,
  `docs/carga-defensiva.html`, `docs/haa-proxy.html` (+JS), mismo diseño
  editorial español, barras por radio, tablas ordenables, avisos de
  denominador/agregado/proxy/BIP-condicional.
- Navegación regenerada en las 174 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 42: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 172-175 + índice (156 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 45 (todos PASS)
- 4 tests nuevos + suite completa: 176 archivos PASS (paralelo, sin
  FAIL); `node --check` en 175 JS; `python3 scripts/audit_site.py
  --strict`: 174 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 156 notebooks y 174 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling no observable). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin velocidad ni punto a punto. StatsBomb no
  comercial, periodo 5 excluido. nflverse CC-BY, sin cobertura/
  separación ni lesiones.

## Reproducir wave 45
```bash
python3 football/src/wc2022_diagonal_long_full_denominator.py
python3 tennis/src/atp_lefty_vs_lefty_matchup.py
python3 nfl/src/nfl_defensive_workload_next_game.py
python3 mlb/src/mlb_horizontal_approach_angle_proxy.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 176: pase hacia atrás denominador completo (fútbol, StatsBomb)
- Verificación/pivote: progresivos (104) solo completos de juego abierto;
  diagonal (172) dirección dentro de diagonales. Aquí Δx<0 sobre los
  68,515 pases (reinicios incluidos), periodo 5 excluido, xT pieza 7.
- Comando: `python3 football/src/wc2022_backward_pass_full_denominator.py` ->
  `docs/data/wc2022_backward_pass_full.json`.
- 25,805 atrás (37.66%), 93.44% completos, xT −0.0004 contra 0.0035
  adelante; tiro posterior 13.83% contra 12.76%. Retroceso fuerte
  (Δx≤−20, 2,444): 99.14%, xT −0.0042. Origen x 100–121: xT +0.0095.
  España 43.48% atrás, Inglaterra 41.23%, Argentina 40.67%.

## Pieza 177: huella de estilo, revés no observable (tenis, CC BY-NC-SA)
- Verificación de campos: 49 columnas, ningún campo de revés a una/dos
  manos (winner_hand/loser_hand solo R/L/U); no se infiere. Pivote
  agregado: huella saque/resto jugador-superficie, corte 2026-05-25.
- Comando: `python3 tennis/src/atp_style_fingerprint_surface.py` ->
  `docs/data/atp_style_fingerprint.json`.
- 27,038 partidos. Ace% dura–arcilla r=0.942 (202 jugadores), dura–hierba
  0.944; BP salvados 0.517/0.288; resto 0.709. Hold hierba 83.29%, dura
  80.20%, arcilla 76.14%. Tsonga brecha ace dura–arcilla +6.19 pp.

## Pieza 178: carga pass rusher sacks/hits proxy (NFL, nflverse CC-BY)
- Verificación/pivote: carga defensiva (174) fue tackles. Aquí créditos
  sack 1.0/half 0.5/QB hit 1 (sack+hit cuentan ambos), sin snap counts
  (372 columnas), siguiente partido acreditado (supervivencia).
- Comando: `python3 nfl/src/nfl_pass_rusher_workload_next_game.py` ->
  `docs/data/nfl_pass_rusher_workload.json`.
- 9,466 pares. Tras 4+ (n=1,052): 2.37 siguientes, 32.60% repite 3+,
  dif. +0.037. Acumulado 10+ en 3: 2.64, 40.25%. DB 1.56/6.13%.
  Descanso corto tras 3+ sin castigo (2.65, n=113). Bosa 3.62.

## Pieza 179: tempo no disponible, profundidad del turno (MLB, BIP)
- Verificación de campos: 119 columnas, sin timestamp por pitcheo
  (tfs_deprecated/tfs_zulu_deprecated/sv_id vacíos 124,611/124,611; solo
  game_date) y BIP-only sin secuencia: tempo NO observable, declarado.
  Pivote: pitch_number del BIP, BIP-condicional.
- Comando: `python3 mlb/src/mlb_pitch_tempo_unavailable_pa_depth.py` ->
  `docs/data/mlb_pa_depth.json`.
- 123,929 BIP. xwOBA 1er pitcheo 0.372 (HR 5.02%), 4º 0.353, 7+ 0.359.
  Rompiente 0.373→0.345 (4º–6º); recta 0.376→0.371. Kirby brecha
  profundo−1º +0.081, al revés de la liga.

## Sitio wave 46
- Páginas `docs/pase-atras.html`, `docs/huella-estilo.html`,
  `docs/carga-rusher.html`, `docs/profundidad-turno.html` (+JS), mismo
  diseño editorial español, barras por radio, tablas ordenables, avisos
  de denominador/campo ausente/proxy/BIP-condicional.
- Navegación regenerada en las 178 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 43: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 176-179 + índice (160 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 46 (todos PASS)
- 4 tests nuevos + suite completa: 180 archivos PASS (paralelo, sin
  FAIL); `node --check` en 179 JS; `python3 scripts/audit_site.py
  --strict`: 178 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 160 notebooks y 178 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling y tempo no observables). Tenis: espejo CC BY-NC-SA
  corte 2026-05-25, agregados, sin velocidad ni punto a punto ni revés.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin
  cobertura/separación ni lesiones.

## Reproducir wave 46
```bash
python3 football/src/wc2022_backward_pass_full_denominator.py
python3 tennis/src/atp_style_fingerprint_surface.py
python3 nfl/src/nfl_pass_rusher_workload_next_game.py
python3 mlb/src/mlb_pitch_tempo_unavailable_pa_depth.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 180: pase lateral dominante denominador completo (fútbol, StatsBomb)
- Verificación/pivote: atrás (176) signo Δx (su fila lateral fue 0≤Δx<5
  sin Δy); switch (168) tercio-tercio; diagonal (172) longitud≥35. Aquí
  ángulo exhaustivo |Δy|>|Δx| sobre 68,515 pases, periodo 5 excluido.
- Comando: `python3 football/src/wc2022_lateral_pass_full_denominator.py` ->
  `docs/data/wc2022_lateral_pass_full.json`.
- 36,532 laterales (53.32%), 87.49% completos, xT 0.0023; centro 0.0044
  contra banda −0.0002. Ancho |Δy|≥20: 0.0043. España 63.08%, Rodri 75.55%.

## Pieza 181: huella de estilo persistencia split-half (tenis, CC BY-NC-SA)
- Verificación/pivote: huella (177) entre superficies; aquí mitades
  alternas (impares/pares) dentro de superficie, corte 2026-05-25.
- Comando: `python3 tennis/src/atp_style_fingerprint_split_half.py` ->
  `docs/data/atp_style_split_half.json`.
- 27,038 partidos. Dura (271): ace r=0.957, 1º dentro 0.903, resto 0.726,
  BP salvados 0.382; arcilla BP 0.069; hierba resto 0.444 (185, mín. menor).

## Pieza 182: carga secundaria, targets faced proxy (NFL, nflverse CC-BY)
- Verificación de campos: pbp 372 columnas sin defensor del target
  (defender/coverage/nearest: ninguna) y FTN 29 sin id de defensor:
  targets faced NO observables. Proxy pass_defense_1/2 + intercepción,
  solo DB; distinto de tackles (174) y rusher (178).
- Comando: `python3 nfl/src/nfl_secondary_workload_targets_faced_proxy.py` ->
  `docs/data/nfl_secondary_workload.json`.
- 5,262 pares. Tras 3+ (n=631): 1.64 siguientes, 42.95% repite 2+; tras 1:
  1.58, 40.05%. Acumulado 7+ en 3: 1.71, 48.65%. Diggs tras 2+: 2.35.

## Pieza 183: profundidad x tipo, secuencia proxy (MLB, BIP)
- Verificación/pivote: profundidad (179) familia x profundidad; aquí tipo
  individual y cambio de mezcla. Secuencia NO observable (BIP-only, solo
  pitcheo de contacto), declarado; BIP-condicional.
- Comando: `python3 mlb/src/mlb_pa_depth_pitch_type_sequence_proxy.py` ->
  `docs/data/mlb_pa_depth_pitch_type.json`.
- 123,869 BIP con tipo. Sinker 25.61% al 1º -> 17.88% profundo (−7.73 pp);
  cambio 7.43% -> 12.15% (+4.72); FF plano ~31%, xwOBA profundo 0.382.

## Sitio wave 47
- Páginas `docs/pase-lateral.html`, `docs/huella-split-half.html`,
  `docs/carga-secundaria.html`, `docs/profundidad-tipo.html` (+JS), mismo
  diseño editorial español, barras por radio, tablas ordenables, avisos de
  denominador/split-half/proxy/BIP-condicional.
- Navegación regenerada en las 182 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 44: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 180-183 + índice (164 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 47 (todos PASS)
- 4 tests nuevos + suite completa: 184 archivos PASS (paralelo, sin
  FAIL); `node --check` en 183 JS; `python3 scripts/audit_site.py
  --strict`: 182 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 164 notebooks y 182 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling, tempo y secuencia no observables). Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados, sin velocidad ni punto a punto
  ni revés. StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY,
  sin cobertura/separación, targets faced ni lesiones.

## Reproducir wave 47
```bash
python3 football/src/wc2022_lateral_pass_full_denominator.py
python3 tennis/src/atp_style_fingerprint_split_half.py
python3 nfl/src/nfl_secondary_workload_targets_faced_proxy.py
python3 mlb/src/mlb_pa_depth_pitch_type_sequence_proxy.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 184: pase adelante bandas de ángulo denominador completo (fútbol, StatsBomb)
- Verificación/pivote: lateral (180) ambas direcciones; atrás (176) signo
  Δx; progresivos (104) dx≥10 completos. Aquí Δx>0, ángulo atan2(|Δy|,Δx)
  en 6 bandas, resto Δx≤0 reconciliado, periodo 5 excluido.
- Comando: `python3 football/src/wc2022_forward_pass_angle_bands_full_denominator.py` ->
  `docs/data/wc2022_forward_pass_angle.json`.
- 42,102 adelante (61.45%). Recto 0–15° 59.38% completo, xT 0.0030;
  diagonal 45–60° 81.22%, 0.0035 (máximo); 75–90° 87.95%, 0.0024.
  Canadá/Alemania cuota diagonal 34.84%; Pedri 44.35%.

## Pieza 185: huella de estilo por era, persistencia (tenis, CC BY-NC-SA)
- Verificación/pivote: huella (177) entre superficies; split-half (181)
  mitades alternas. Aquí eras en dura 2016–19/2020–22/2023–26 (2026
  parcial, corte 2026-05-25), mín. 1,000 pts saque/resto por jugador-era.
- Comando: `python3 tennis/src/atp_style_fingerprint_era_persistence.py` ->
  `docs/data/atp_style_era.json`.
- 15,884 partidos dura. Ace r=0.902 entre eras extremas (65 jugadores),
  BP salvados 0.406. Hold liga 79.69%→81.20%; Hurkacz ace +7.64 pp.

## Pieza 186: carga línea ofensiva, castigos/sacks proxy (NFL, nflverse CC-BY)
- Verificación de campos: pbp 372 columnas sin snap counts ni
  sacks_allowed/bloqueador (sack_player_id es el defensor);
  penalty_player_id + position_group OL sí acredita castigos OL (5,309).
  Proxy equipo-partido declarado, distinto de la 22 (temporada).
- Comando: `python3 nfl/src/nfl_oline_workload_penalties_sacks_proxy.py` ->
  `docs/data/nfl_oline_workload.json`.
- 2,914 pares. Tras 75+ jugadas sack rate siguiente 5.99% contra 6.75%
  tras <55; tras 5+ sacks 7.42% contra 5.96% tras 0; castigos OL no
  persisten (3+ → 1.74, 0 → 1.69). Taylor 65 castigos OL.

## Pieza 187: mezcla por conteo exacto, BIP (MLB, Statcast)
- Verificación/pivote: tipo x conteo agrupado midió daño; profundidad
  (183) mezcla por pitch_number. Aquí composición/entropía por los 12
  conteos exactos del BIP: mezcla del contacto, no de pitcheos lanzados.
- Comando: `python3 mlb/src/mlb_pitch_mix_count_state_bip.py` ->
  `docs/data/mlb_pitch_mix_count.json`.
- 123,869 BIP. 3-0: FF 60.82%, rectas 94.29%, entropía 1.574 bits;
  0-1 máxima 2.959. Sinker 25.61% (0-0) → 8.19% (0-2), −17.42 pp.

## Sitio wave 48
- Páginas `docs/pase-adelante-angulo.html`, `docs/huella-era.html`,
  `docs/carga-linea-ofensiva.html`, `docs/mezcla-conteo.html` (+JS), mismo
  diseño editorial español, barras por radio, tablas ordenables, avisos de
  denominador/supervivientes/proxy/BIP-condicional.
- Navegación regenerada en las 186 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 45: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 184-187 + índice (168 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 48 (todos PASS)
- 4 tests nuevos + suite completa: 188 archivos PASS (paralelo, sin
  FAIL); `node --check` en 187 JS; `python3 scripts/audit_site.py
  --strict`: 186 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 168 notebooks y 186 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling, tempo y secuencia no observables). Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados, sin velocidad ni punto a punto
  ni revés. StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY,
  sin cobertura/separación, targets faced, snaps, sacks_allowed ni lesiones.

## Reproducir wave 48
```bash
python3 football/src/wc2022_forward_pass_angle_bands_full_denominator.py
python3 tennis/src/atp_style_fingerprint_era_persistence.py
python3 nfl/src/nfl_oline_workload_penalties_sacks_proxy.py
python3 mlb/src/mlb_pitch_mix_count_state_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 188: pase por bandas de longitud, denominador completo (fútbol, StatsBomb)
- Verificación/pivote: diagonal larga (172) longitud+dirección; switch
  (168) tercio a tercio; ángulo (184) dirección. Aquí todos los pases por
  longitud <5/5–10/10–15/15–20/20–30/30+ m, periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_length_bands_full_denominator.py` ->
  `docs/data/wc2022_pass_length.json`.
- 12,774 de 30+ m (18.64%): 62.21% completo, xT 0.0047 (máximo);
  10–15 m 91.24%, 0.0009; 0–5 m 39.91%. Irán largo 27.02%, España 12.49%.

## Pieza 189: huella de estilo por cohorte de edad (tenis, CC BY-NC-SA)
- Verificación/pivote: huella 177/181/185 superficie/split-half/era; edad
  113/117/149 picos univariados. Aquí perfil multivariado en dura por
  cohorte <21/21–24/25–28/29–32/33+ (corte 2026-05-25), supervivientes.
- Comando: `python3 tennis/src/atp_style_fingerprint_age_cohorts.py` ->
  `docs/data/atp_style_age_cohorts.json`.
- 15,882 partidos dura. 33+ ace 9.33%, hold 80.62%, resto 35.40% contra
  35.87% a los 21–24; <21 hold 79.47%. Ace entre cohortes r=0.903–0.948.

## Pieza 190: carga de equipos especiales kicker/punter (NFL, nflverse CC-BY)
- Verificación/pivote: pateadores (42) modelo FG; despejes (50)
  decisiones. Aquí carga FG+XP+kickoff y despejes por partido -> siguiente
  partido del jugador misma temporada; FG% crudo con distancia al lado.
- Comando: `python3 nfl/src/nfl_special_teams_workload_next_game.py` ->
  `docs/data/nfl_special_teams_workload.json`.
- 3,211 pares kicker, 2,829 punter. Tras 12+ patadas FG 84.96% contra
  86.06% tras <6; descanso corto tras 9+ 80.49% (n=126). Punter 8+:
  47.8 yd, inside-20 35.20%.

## Pieza 191: entropía por lanzador al contacto, BIP (MLB, Statcast)
- Verificación/pivote: arsenal (pieza 6) entropía de uso vs run value;
  mezcla por conteo (187) entropía de liga. Aquí entropía por lanzador de
  la mezcla puesta en juego (BIP-condicional), mín. 300 BIP.
- Comando: `python3 mlb/src/mlb_pitcher_entropy_bip.py` ->
  `docs/data/mlb_pitcher_entropy_bip.json`.
- 135 lanzadores. Entropía BIP vs xwOBA r=0.127; contra uso r=0.968
  (brecha −0.019 bits); split-half 0.956. Lugo 2.885 bits, xwOBA 0.386.

## Sitio wave 49
- Páginas `docs/longitud-pase.html`, `docs/huella-edad.html`,
  `docs/carga-equipos-especiales.html`, `docs/entropia-lanzador.html`
  (+JS), mismo diseño editorial español, barras por radio, tablas
  ordenables, avisos de denominador/supervivientes/distancia/BIP.
- Navegación regenerada en las 190 páginas (grafo completo) y 4
  tarjetas en `docs/index.html`. Polish round 46: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 188-191 + índice (172 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 49 (todos PASS)
- 4 tests nuevos + suite completa: 192 archivos PASS (paralelo, sin
  FAIL); `node --check` en 191 JS; `python3 scripts/audit_site.py
  --strict`: 190 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 172 notebooks y 190 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling, tempo y secuencia no observables). Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados, sin velocidad ni punto a punto
  ni revés. StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY,
  sin cobertura/separación, targets faced, snaps, sacks_allowed ni lesiones.

## Reproducir wave 49
```bash
python3 football/src/wc2022_pass_length_bands_full_denominator.py
python3 tennis/src/atp_style_fingerprint_age_cohorts.py
python3 nfl/src/nfl_special_teams_workload_next_game.py
python3 mlb/src/mlb_pitcher_entropy_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 192: velocidad de pase proxy longitud/duración (fútbol, StatsBomb)
- Verificación/pivote: longitud (188) distancia; velocidad de construcción
  duración de posesión. Aquí duration del evento Pass (68,514/68,515),
  proxy rotulado, periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_speed_proxy_duration.py` ->
  `docs/data/wc2022_pass_speed.json`.
- Mediana 13.41 m/s; 15+ (26,209) 74.79%, xT 0.0039; duración mediana
  ~1.3 s en todas las bandas (proxy ≈ longitud). Control 10–20 m:
  11–15 m/s completa 94.25% contra 81.78% a 5–8. España 15.78 m/s media.

## Pieza 193: huella de estilo por cohorte de altura (tenis, CC BY-NC-SA)
- Verificación/pivote: huella 177/181/185/189 superficie/split-half/era/edad;
  altura 121/161 univariados. Aquí perfil multivariado en dura por cohorte
  <180/180–185/186–190/191–195/196+ cm (corte 2026-05-25).
- Comando: `python3 tennis/src/atp_style_fingerprint_height_cohorts.py` ->
  `docs/data/atp_style_height_cohorts.json`.
- 15,657 partidos dura. 196+ ace 13.94%, hold 85.07%, resto 34.63%;
  <180 ace 4.58%, hold 74.55%, resto 36.90%. r altura-ace 0.697,
  altura-resto -0.323 (315 jugadores); 2º saque plano 50.13–51.01%.

## Pieza 194: carga del retornador y partido siguiente (NFL, nflverse CC-BY)
- Verificación/pivote: equipos especiales (190) kicker/punter; despejes
  (50) decisiones. Aquí retornos punt+kickoff con id por partido ->
  siguiente partido en que vuelve a retornar, misma temporada.
- Comando: `python3 nfl/src/nfl_returner_workload_next_game.py` ->
  `docs/data/nfl_returner_workload.json`.
- 4,352 pares. Tras 4+ retornos 13.52 yd/retorno contra 16.96 tras 1,
  pero dentro de tipo sin caída (punt 7.46→7.81, kickoff 23.31→23.79):
  composición. Fair catch/touchback sin id fuera (subconteo).

## Pieza 195: entropía enfrentada por bateador al contacto, BIP (MLB, Statcast)
- Verificación/pivote: entropía lanzador (191) espejo; mezcla por conteo
  (187) liga. Aquí entropía por bateador de tipos puestos en juego
  (BIP-condicional), mín. 300 BIP.
- Comando: `python3 mlb/src/mlb_batter_pitch_entropy_faced_bip.py` ->
  `docs/data/mlb_batter_entropy_bip.json`.
- 178 bateadores, entropía 2.478–3.114 bits. Vs xwOBA r=0.248,
  split-half 0.557. Harper 3.114 bits, xwOBA 0.431; Trout 2.510 y 0.462.

## Sitio wave 50
- Páginas `docs/velocidad-pase.html`, `docs/huella-altura.html`,
  `docs/carga-retornador.html`, `docs/entropia-bateador.html` (+JS), mismo
  diseño editorial español, barras por radio, tablas ordenables, avisos de
  proxy/altura reportada/subconteo/BIP-condicional.
- Navegación regenerada en las 194 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 47: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 192-195 + índice (176 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 50 (todos PASS)
- 4 tests nuevos + suite completa: 196 archivos PASS (paralelo, sin
  FAIL); `node --check` en 195 JS; `python3 scripts/audit_site.py
  --strict`: 194 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 176 notebooks y 194 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling, tempo y secuencia no observables). Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados, sin velocidad ni punto a punto
  ni revés. StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY,
  sin cobertura/separación, targets faced, snaps, sacks_allowed ni lesiones.

## Reproducir wave 50
```bash
python3 football/src/wc2022_pass_speed_proxy_duration.py
python3 tennis/src/atp_style_fingerprint_height_cohorts.py
python3 nfl/src/nfl_returner_workload_next_game.py
python3 mlb/src/mlb_batter_pitch_entropy_faced_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 196: bandas de duración del pase (fútbol, StatsBomb)
- Verificación/pivote: velocidad proxy (192) cociente longitud/duración;
  longitud (188) distancia. Aquí duration cruda por bandas, controles
  10–20 m y 20–30 m, periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_duration_bands.py` ->
  `docs/data/wc2022_pass_duration.json`.
- Mediana 1.34 s; 3+ s (4,207) completa 44.05% (54.1 m); <0.5 s 26.84%.
  Control 10–20 m: 1–1.5 s 93.70% contra 2–3 s 76.41%. España mediana 1.22 s.

## Pieza 197: huella de estilo por cohorte de mano (tenis, CC BY-NC-SA)
- Verificación/pivote: huella 177/181/185/189/193; zurdo univariado
  165/169/173. Aquí perfil multivariado zurdos vs diestros en dura
  (corte 2026-05-25), U/vacío excluidos.
- Comando: `python3 tennis/src/atp_style_fingerprint_handedness_cohorts.py` ->
  `docs/data/atp_style_handedness_cohorts.json`.
- 15,799 partidos dura. Zurdos ace 7.90%, hold 79.62%, altura media 185.2 cm;
  diestros ace 8.94%, hold 80.33%, 187.8 cm. Brechas L−R: ace −1.04 pp,
  1º dentro +0.81, 2º ganado +0.48. Calificados 44 vs 272.

## Pieza 198: carga del gunner, tackles ST proxy (NFL, nflverse CC-BY)
- Verificación/pivote: equipos especiales (190) kicker/punter; retornador
  (194); defensiva (174) tackles totales. Sin designación gunner ni snaps
  ST (372 columnas): proxy = créditos de tackle en punt/kickoff.
- Comando: `python3 nfl/src/nfl_gunner_st_tackles_workload_proxy.py` ->
  `docs/data/nfl_gunner_workload.json`.
- 8,706 pares; 15,646 créditos ST. Tras 3+ repite 2+ el 26.85% contra
  22.17% tras 1; acumulado 5+ en 3 -> 1.37 siguientes. Bellore 71 ST (92.21%).

## Pieza 199: entropía por conteo y bateador al contacto, BIP (MLB, Statcast)
- Verificación/pivote: entropía bateador (195) global; mezcla por conteo
  (187) liga por estado exacto. Aquí entropía por bateador en cubetas
  excluyentes 0-0/adelante/atrás/parejo (BIP-condicional).
- Comando: `python3 mlb/src/mlb_batter_entropy_by_count_bip.py` ->
  `docs/data/mlb_batter_entropy_count.json`.
- Liga adelante 2.597 bits/xwOBA 0.382 contra atrás 2.968/0.340. 170/178
  bateadores estrechan adelante; Tucker +0.114 único Δ 0.10+. r adelante
  0.461, atrás −0.074, persistencia 0.216.

## Sitio wave 51
- Páginas `docs/duracion-pase.html`, `docs/huella-mano.html`,
  `docs/carga-gunner.html`, `docs/entropia-conteo-bateador.html` (+JS), mismo
  diseño editorial español, barras por radio, tablas ordenables, avisos de
  duration registrada/mano reportada/proxy gunner/BIP-condicional.
- Navegación regenerada en las 198 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 48: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 196-199 + índice (180 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 51 (todos PASS)
- 4 tests nuevos + suite completa: 200 archivos PASS (paralelo, sin
  FAIL); `node --check` en 199 JS; `python3 scripts/audit_site.py
  --strict`: 198 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 180 notebooks y 198 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling, tempo y secuencia no observables). Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados, sin velocidad ni punto a punto
  ni revés. StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY,
  sin cobertura/separación, targets faced, snaps, sacks_allowed ni lesiones.

## Reproducir wave 51
```bash
python3 football/src/wc2022_pass_duration_bands.py
python3 tennis/src/atp_style_fingerprint_handedness_cohorts.py
python3 nfl/src/nfl_gunner_st_tackles_workload_proxy.py
python3 mlb/src/mlb_batter_entropy_by_count_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 200: zona del receptor del pase (fútbol, StatsBomb)
- Verificación/pivote: área (148), último tercio, xT (7), red de pases.
  Aquí denominador completo por zona destino tercio x canal 3x3,
  receptor nombrado y receptores calificados; periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_recipient_zone_value.py` ->
  `docs/data/wc2022_pass_recipient_zone.json`.
- Ataque central 5,705: acierto 47.38%, xT 0.0160/intento, 3.51 xG/100;
  canales ataque 73.71/73.01% y xT 0.0024/0.0015. Mbappé 0.0101 xT/rec.

## Pieza 201: huella de superficie año a año (tenis, CC BY-NC-SA)
- Verificación/pivote: huella 177 agrupada, 181 split-half, 185 era,
  cohortes 189/193/197. Aquí jugador-año-superficie (mín. 400/400),
  pares consecutivos y brecha Hard−Clay/Grass (corte 2026-05-25).
- Comando: `python3 tennis/src/atp_style_fingerprint_surface_transition_yoy.py`
  -> `docs/data/atp_style_surface_transition.json`.
- 3,060 perfiles. Ace YoY Hard r=0.887 (1,050), Clay 0.838, Grass 0.829;
  brecha Hard−Clay ace +2.57 pp persiste r=0.368 (597); hold Clay 0.469.

## Pieza 202: long snapper/holder, chequeo y proxy (NFL, nflverse CC-BY)
- Verificación/pivote: equipos especiales (190), retornador (194), gunner
  (198). Chequeo: 0 columnas snap/holder/long en 372 pbp; proxy declarado
  continuidad kicker-punter (punter modal, holder no verificado).
- Comando: `python3 nfl/src/nfl_long_snapper_holder_proxy_pair_continuity.py`
  -> `docs/data/nfl_snapper_holder_proxy.json`.
- 6,034 FG con punter, 231 parejas. Dentro de distancia pareja 10+ vs
  0–9 plano; cambio de punter solo 92 FG (92.39%, ruido); snaps proxy plano.

## Pieza 203: entropía por conteo y lanzador, BIP (MLB, Statcast)
- Verificación/pivote: entropía lanzador (191) global; bateador por
  conteo (199) espejo; mezcla por conteo (187) liga. Aquí por lanzador
  en cubetas excluyentes (BIP-condicional, mín. 300/50).
- Comando: `python3 mlb/src/mlb_pitcher_entropy_by_count_bip.py` ->
  `docs/data/mlb_pitcher_entropy_count.json`.
- Liga adelante 2.968 bits/xwOBA 0.340 contra atrás 2.597/0.382.
  101/135 abren 0.10+; persistencia 0.725, Δ vs ΔxwOBA r=0.067.

## Sitio wave 52
- Páginas `docs/zona-receptor.html`, `docs/huella-transicion.html`,
  `docs/snapper-holder-proxy.html`, `docs/entropia-conteo-lanzador.html`
  (+JS), mismo diseño editorial español, barras por radio, tablas
  ordenables, avisos de destino/supervivientes/proxy/BIP.
- Navegación regenerada en las 202 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 49: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 200-203 + índice (184 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 52 (todos PASS)
- 4 tests nuevos + suite completa: 204 archivos PASS (paralelo, sin
  FAIL); `node --check` en 203 JS; `python3 scripts/audit_site.py
  --strict`: 202 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 184 notebooks y 202 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling, tempo y secuencia no observables). Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados, sin velocidad ni punto a punto
  ni revés. StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY,
  sin cobertura/separación, targets faced, snaps, sacks_allowed ni lesiones.

## Reproducir wave 52
```bash
python3 football/src/wc2022_pass_recipient_zone_value.py
python3 tennis/src/atp_style_fingerprint_surface_transition_yoy.py
python3 nfl/src/nfl_long_snapper_holder_proxy_pair_continuity.py
python3 mlb/src/mlb_pitcher_entropy_by_count_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 204: zona de origen del pase (fútbol, StatsBomb)
- Verificación/pivote: zona del receptor (200) destino 3x3, área (148),
  xT (7). Aquí denominador completo por zona de ORIGEN tercio x canal,
  pasadores calificados; periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_origin_zone_value.py` ->
  `docs/data/wc2022_pass_origin_zone.json`.
- Ataque central origen 2,411: xT 0.0024/intento, tiro 29.03%, 3.91
  xG/100; canales ataque xT 0.0054/0.0062. Griezmann 0.0095 xT/pase.

## Pieza 205: huella por cohorte de ranking (tenis, CC BY-NC-SA)
- Verificación/pivote: huella 177/181/185/189/193/197/201 (superficie,
  split-half, era, edad, altura, mano, transición). Aquí ranking al
  partido Top10/11-32/33-64/65-100/101+ en dura (corte 2026-05-25).
- Comando: `python3 tennis/src/atp_style_fingerprint_ranking_cohorts.py`
  -> `docs/data/atp_style_ranking_cohorts.json`.
- 15,714 partidos. Hold Top10 86.58% contra 101+ 76.54% (+10.04 pp),
  resto +3.63 pp, ace +2.69 pp; monotonía en las 5 cohortes.

## Pieza 206: continuidad kicker-punter en despejes (NFL, nflverse CC-BY)
- Verificación/pivote: proxy snapper/holder (202) midió FG%; carga ST
  (190). Aquí resultado = despeje, kicker modal FG/XP del partido,
  control por yardline_100. El kicker no participa: marcador de unidad.
- Comando: `python3 nfl/src/nfl_kicker_punter_continuity_punts.py` ->
  `docs/data/nfl_kicker_punter_punts.json`.
- 11,821 despejes con pareja, 247 parejas. Kicker nuevo bruto 46.9 yd
  (n=173) igual que mismo; pareja nueva neto 41.7 vs 43.0 a 60+.

## Pieza 207: entropía por entrada, BIP (MLB, Statcast)
- Verificación/pivote: entropía 191/195 global, 199/203 por conteo,
  mezcla 187. Aquí por entrada 1-9/10+ y fases por lanzador
  (BIP-condicional, mín. 300/50; composición abridor/relevista).
- Comando: `python3 mlb/src/mlb_pitch_entropy_by_inning_bip.py` ->
  `docs/data/mlb_pitch_entropy_inning.json`.
- 123,869 BIP. 1ª entrada 2.773 bits, 9ª 2.867; fases 2.824/2.851/
  2.846 planas; solo 14 lanzadores con Δ, persistencia r=0.821.

## Sitio wave 53
- Páginas `docs/zona-origen.html`, `docs/huella-ranking.html`,
  `docs/continuidad-despejes.html`, `docs/entropia-entrada.html`
  (+JS), mismo diseño editorial español, barras por radio, tablas
  ordenables, avisos de origen/ranking-resultado/unidad/BIP.
- Navegación regenerada en las 206 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 50: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 204-207 + índice (188 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 53 (todos PASS)
- 4 tests nuevos + suite completa: 208 archivos PASS (paralelo, sin
  FAIL); `node --check` en 207 JS; `python3 scripts/audit_site.py
  --strict`: 206 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 188 notebooks y 206 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling, tempo y secuencia no observables). Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados, sin velocidad ni punto a punto
  ni revés. StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY,
  sin cobertura/separación, targets faced, snaps, sacks_allowed ni lesiones.

## Reproducir wave 53
```bash
python3 football/src/wc2022_pass_origin_zone_value.py
python3 tennis/src/atp_style_fingerprint_ranking_cohorts.py
python3 nfl/src/nfl_kicker_punter_continuity_punts.py
python3 mlb/src/mlb_pitch_entropy_by_inning_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 208: matriz origen-destino del pase (fútbol, StatsBomb)
- Verificación/pivote: zona receptor (200) y zona origen (204) fueron
  marginales 3x3. Aquí matriz conjunta 9x9, tercio/canal y entropía
  condicional del destino; periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_origin_destination_matrix.py`
  -> `docs/data/wc2022_pass_matrix.json`.
- Canal B ataque -> ataque-central xT 0.0246/intento (1,589); misma zona
  30,401 (44.37%); ataque->ataque 12,980 (85.50% del origen).

## Pieza 209: huella por cohorte de siembra (tenis, CC BY-NC-SA)
- Verificación/pivote: huella por ranking (205), resultado por siembra
  (133), huella 177/181/185/189/193/197/201. Aquí siembra del cuadro
  1-4/5-8/9-16/17-32/sin siembra en dura (corte 2026-05-25).
- Comando: `python3 tennis/src/atp_style_fingerprint_seed_cohorts.py`
  -> `docs/data/atp_style_seed_cohorts.json`.
- 15,884 partidos. Hold 1-4 86.31% contra sin siembra 78.17% (+8.14 pp);
  ace no monótono (9-16 10.05% > 5-8 9.79%): tamaño de cuadro.

## Pieza 210: continuidad y yardas de retorno (NFL, nflverse CC-BY)
- Verificación/pivote: continuidad en despejes (206) bruto/neto proxy;
  decisión (50), carga retornador/gunner (194/198). Aquí solo el
  componente return_yards, control por bruto y yardline_100.
- Comando: `python3 nfl/src/nfl_punt_continuity_return_yards.py`
  -> `docs/data/nfl_punt_continuity_return.json`.
- 11,767 despejes con pareja. Pareja nueva 3.87 yd de retorno, 60+
  juntos 4.11; kicker distinto 4.42 (n=173). El bruto manda (~6.6 a 50+).

## Pieza 211: entropía por estado de bases, BIP (MLB, Statcast)
- Verificación/pivote: entropía 191/195 global, 199/203 conteo, 207
  entrada. Campos on_1b/on_2b/on_3b verificados (119 columnas). Aquí
  8 estados/4 grupos y Δ por lanzador (BIP-condicional, mín. 300/50).
- Comando: `python3 mlb/src/mlb_pitch_entropy_by_base_state_bip.py`
  -> `docs/data/mlb_pitch_entropy_base_state.json`.
- 123,869 BIP. Vacías 2.822 bits, posición anotadora 2.922, llenas
  2.906; 68 lanzadores estrechan y 67 abren; persistencia r=0.925.

## Sitio wave 54
- Páginas `docs/matriz-pase.html`, `docs/huella-semilla.html`,
  `docs/retorno-despejes.html`, `docs/entropia-bases.html` (+JS), mismo
  diseño editorial español, barras por radio, tablas ordenables, avisos
  de matriz/siembra/retorno/BIP.
- Navegación regenerada en las 210 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 51: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 208-211 + índice (192 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 54 (todos PASS)
- 4 tests nuevos + suite completa: 212 archivos PASS (paralelo, sin
  FAIL); `node --check` en 211 JS; `python3 scripts/audit_site.py
  --strict`: 210 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 192 notebooks y 210 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling, tempo y secuencia no observables). Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados, sin velocidad ni punto a punto
  ni revés. StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY,
  sin cobertura/separación, targets faced, snaps, sacks_allowed ni lesiones.

## Reproducir wave 54
```bash
python3 football/src/wc2022_pass_origin_destination_matrix.py
python3 tennis/src/atp_style_fingerprint_seed_cohorts.py
python3 nfl/src/nfl_punt_continuity_return_yards.py
python3 mlb/src/mlb_pitch_entropy_by_base_state_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 212: entropía de la matriz por equipo (fútbol, StatsBomb)
- Verificación/pivote: matriz (208) fue conjunta 9x9 de liga; su tabla de
  equipos solo traía marginal de destino. Aquí por equipo H(origen,destino),
  H(destino|origen) e información mutua; periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_matrix_entropy_by_team.py`
  -> `docs/data/wc2022_pass_matrix_entropy_team.json`.
- Irán 5.367 bits (41.3 celdas efectivas), España 5.034 (32.8); liga 5.257.
  Pases vs entropía conjunta r=-0.602: avanzar cierra la matriz.

## Pieza 213: huella por cohorte de entrada (tenis, CC BY-NC-SA)
- Verificación/pivote: entrada al cuadro (65) fue resultado; siembra (209)
  otro eje. Aquí huella saque/resto por directa/Q/WC/LL/PR/otros en dura
  (corte 2026-05-25).
- Comando: `python3 tennis/src/atp_style_fingerprint_entry_cohorts.py`
  -> `docs/data/atp_style_entry_cohorts.json`.
- 15,884 partidos. Hold directa 80.81%, PR 79.79%, WC 77.61%, Q 77.53%,
  LL 75.14% (−5.67 pp); Q resta mejor que WC, WC saca más aces.

## Pieza 214: hang time hueco + caída proxy (NFL, nflverse CC-BY)
- Verificación/pivote: cero columnas hang/flight/air_time en las 372 del
  pbp 2021-2026; hueco declarado, sin inventar. Pivote a zona de caída
  proxy yardline_100 − kick_distance, validada contra inside_twenty
  (99.74% en 1–20); distinto de 50/206/210/194/198.
- Comando: `python3 nfl/src/nfl_punt_hang_time_field_check_landing_proxy.py`
  -> `docs/data/nfl_punt_landing_proxy.json`.
- 11,944 despejes. Caída 1–5 posición final 6.5; endzone (882) 79.3 con
  touchback 98.98%; misma caída concede más retorno desde campo propio.

## Pieza 215: entropía por outs, BIP (MLB, Statcast)
- Verificación/pivote: entropía 191/195 global, 199/203 conteo, 207
  entrada, 211 bases. Campo outs_when_up verificado (119 columnas). Aquí
  0/1/2 outs, cruce con bases y Δ por lanzador (BIP-condicional).
- Comando: `python3 mlb/src/mlb_pitch_entropy_by_outs_bip.py`
  -> `docs/data/mlb_pitch_entropy_outs.json`.
- 123,869 BIP. 0/1/2 outs: 2.834/2.873/2.857 bits (pico en 1 out por
  composición de bases); 80 abren y 55 estrechan; persistencia r=0.942.

## Sitio wave 55
- Páginas `docs/entropia-matriz.html`, `docs/huella-entrada.html`,
  `docs/caida-despeje.html`, `docs/entropia-outs.html` (+JS), mismo diseño
  editorial español, barras por radio, tablas ordenables, avisos de
  matriz/entrada/hueco-hang-time/BIP.
- Navegación regenerada en las 214 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 52: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 212-215 + índice (196 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 55 (todos PASS)
- 4 tests nuevos + suite completa: 216 archivos PASS (paralelo, sin
  FAIL); `node --check` en 215 JS; `python3 scripts/audit_site.py
  --strict`: 214 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 196 notebooks y 214 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling, tempo y secuencia no observables). Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados, sin velocidad ni punto a punto
  ni revés. StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY,
  sin hang time/cobertura/separación, targets faced, snaps, sacks_allowed
  ni lesiones.

## Reproducir wave 55
```bash
python3 football/src/wc2022_pass_matrix_entropy_by_team.py
python3 tennis/src/atp_style_fingerprint_entry_cohorts.py
python3 nfl/src/nfl_punt_hang_time_field_check_landing_proxy.py
python3 mlb/src/mlb_pitch_entropy_by_outs_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 216: entropía del pase por jugador (fútbol, StatsBomb)
- Verificación/pivote: equipo (212) ya traía pasadores 300+ en conjunta
  cruda. Aquí exceso contra el propio equipo, línea por posición modal y
  split-half por partidos; periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_entropy_by_player.py`
  -> `docs/data/wc2022_pass_entropy_player.json`.
- 87 jugadores 200+. Nadie supera a su equipo: Amrabat −0.155 bits el
  máximo; split-half r=0.875 (65); exceso condicional vs xT r=−0.290.

## Pieza 217: huella por cohorte de ronda (tenis, CC BY-NC-SA)
- Verificación/pivote: campo `round` verificado; retiros/sorpresas por
  ronda fueron resultado, siembra/entrada (209/213) otros ejes. Aquí
  huella R128–F + RR en dura (corte 2026-05-25).
- Comando: `python3 tennis/src/atp_style_fingerprint_round_cohorts.py`
  -> `docs/data/atp_style_round_cohorts.json`.
- 15,882 partidos. Hold R128 78.99% a final 82.56%; RR 79.28%.
  Tardía−temprana: hierba +2.54 pp, dura +1.74, tierra +0.24.

## Pieza 218: persistencia de la caída por punter (NFL, nflverse CC-BY)
- Verificación/pivote: caída agregada (214) traía punters solo en
  promedio total; sin hang time (cero columnas, hueco sigue). Aquí
  residuo vs esperado por banda de origen, split-half y año a año.
- Comando: `python3 nfl/src/nfl_punt_landing_punter_persistence.py`
  -> `docs/data/nfl_punt_landing_persistence.json`.
- 11,944 despejes, 42 punters. Caída residual r=0.800 split-half y
  0.504 año a año; touchback 0.070/−0.033; posición final 0.175/0.013.

## Pieza 219: entropía por diferencia de marcador, BIP (MLB, Statcast)
- Verificación/pivote: entropía 207 entrada, 211 bases, 215 outs.
  Campos bat_score/fld_score/bat_score_diff verificados en 119 columnas
  y fila a fila (123,869). BIP-condicional declarado.
- Comando: `python3 mlb/src/mlb_pitch_entropy_by_score_diff_bip.py`
  -> `docs/data/mlb_pitch_entropy_score_diff.json`.
- 123,869 BIP. Ganando por 5+ 3.041 bits vs perdiendo por 5+ 2.791:
  EP 4.00% y FA 2.22% (composición de posición), no estrategia;
  21 de 35 lanzadores estrechan en paliza; persistencia r=0.942.

## Sitio wave 56
- Páginas `docs/entropia-jugador.html`, `docs/huella-ronda.html`,
  `docs/persistencia-caida.html`, `docs/entropia-marcador.html` (+JS),
  mismo diseño editorial español, barras por radio, tablas ordenables,
  avisos de exceso/ronda/residuo/BIP.
- Navegación regenerada en las 218 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 53: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 216-219 + índice (200 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 56 (todos PASS)
- 4 tests nuevos + suite completa: 220 archivos PASS (paralelo, sin
  FAIL); `node --check` en 219 JS; `python3 scripts/audit_site.py
  --strict`: 218 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 200 notebooks y 218 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling, tempo y secuencia no observables). Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados, sin velocidad ni punto a punto
  ni revés. StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY,
  sin hang time/cobertura/separación, targets faced, snaps, sacks_allowed
  ni lesiones.

## Reproducir wave 56
```bash
python3 football/src/wc2022_pass_entropy_by_player.py
python3 tennis/src/atp_style_fingerprint_round_cohorts.py
python3 nfl/src/nfl_punt_landing_punter_persistence.py
python3 mlb/src/mlb_pitch_entropy_by_score_diff_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 220: entropía del pase por posición exacta (fútbol, StatsBomb)
- Verificación/pivote: equipo (212), jugador (216) con línea modal de 4.
  Aquí posición exacta del evento (23), exceso vs línea/liga, pares
  izquierda/derecha; periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_entropy_by_position.py`
  -> `docs/data/wc2022_pass_entropy_position.json`.
- 68,515 pases. Pivotes 5.128/5.126/5.119 bits; carrileros 3.676/3.542;
  portero conjunta 3.483, condicional 2.849 (máxima); exceso vs línea
  contra xT/pase r=−0.562 (21 posiciones 500+).

## Pieza 221: huella por cohorte de tamaño de cuadro (tenis, CC BY-NC-SA)
- Verificación/pivote: campo `draw_size` verificado, sin uso previo como
  cohorte; siembra/entrada/ronda (209/213/217) otros ejes. Huella en dura
  por cohorte ≤16/24–32/48–64/96–128 (corte 2026-05-25).
- Comando: `python3 tennis/src/atp_style_fingerprint_draw_size_cohorts.py`
  -> `docs/data/atp_style_draw_size_cohorts.json`.
- 15,884 partidos. Hold 24–32 80.83% vs 96–128 79.53% (−1.30 pp) y
  ≤16 79.30%; cuadro 128 79.25%, cuadro 4 77.45%; tierra invierte
  (+0.47 pp). Selección por nivel de torneo, no efecto del cuadro.

## Pieza 222: caída del despeje por techo y clima (NFL, nflverse CC-BY)
- Verificación/pivote: caída agregada (214), persistencia por punter
  (218), techo/clima en EPA (138). Aquí caída proxy por techo/viento/
  temperatura con residuo vs origen; sin hang time (hueco sigue).
- Comando: `python3 nfl/src/nfl_punt_landing_weather_roof.py`
  -> `docs/data/nfl_punt_landing_weather_roof.json`.
- 11,944 despejes. Frío <40 °F caída residual +1.91 yd (gross 44.7);
  techo cerrado final residual −1.47 vs aire libre +0.59; viento 16+
  touchback residual +2.75 pp. Clima conocido en 6,474/8,378 exteriores.

## Pieza 223: entropía por leverage proxy, BIP (MLB, Statcast)
- Verificación/pivote: marginales entrada/bases/outs/marcador
  (207/211/215/219); bullpen (23) fue rol. Proxy pre-declarado
  entrada+cercanía+outs (0–5), NO Leverage Index; BIP-condicional.
- Comando: `python3 mlb/src/mlb_pitch_entropy_leverage_proxy_bip.py`
  -> `docs/data/mlb_pitch_entropy_leverage.json`.
- 123,869 BIP. Alta 2.786 bits vs media 2.897 y baja 2.845; score 5
  2.784; EP desaparece en alta. Solo 5 lanzadores califican al Δ
  (300+ BIP, 50+ por grupo): no se afirma persistencia.

## Sitio wave 57
- Páginas `docs/entropia-posicion.html`, `docs/huella-cuadro.html`,
  `docs/caida-clima.html`, `docs/entropia-leverage.html` (+JS), mismo
  diseño editorial español, barras por radio, tablas ordenables,
  avisos de posición/cuadro/clima/proxy.
- Navegación regenerada en las 222 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 54: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 220-223 + índice (204 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 57 (todos PASS)
- 4 tests nuevos + suite completa: 224 archivos PASS (paralelo, sin
  FAIL); `node --check` en 223 JS; `python3 scripts/audit_site.py
  --strict`: 222 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 204 notebooks y 222 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling, tempo y secuencia no observables). Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados, sin velocidad ni punto a punto
  ni revés. StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY,
  sin hang time/cobertura/separación, targets faced, snaps, sacks_allowed
  ni lesiones.

## Reproducir wave 57
```bash
python3 football/src/wc2022_pass_entropy_by_position.py
python3 tennis/src/atp_style_fingerprint_draw_size_cohorts.py
python3 nfl/src/nfl_punt_landing_weather_roof.py
python3 mlb/src/mlb_pitch_entropy_leverage_proxy_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 224: entropía del pase por formación activa (fútbol, StatsBomb)
- Verificación/pivote: formaciones 28 (minutos/xG), entropía equipo/
  jugador/posición 212/216/220. Aquí pase a formación activa (Starting
  XI + Tactical Shift); periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_entropy_by_formation.py`
  -> `docs/data/wc2022_pass_entropy_formation.json`.
- 68,515 pases. 4-4-2 5.343 bits, 3-5-2 5.288, 4-3-3 5.204; línea de 3
  5.269 vs 4 5.249; tras cambio 5.274 vs inicial 5.237; entropía vs
  acierto r=−0.658 (9 formaciones 1,000+).

## Pieza 225: huella por cohorte indoor proxy (tenis, CC BY-NC-SA)
- Verificación/pivote: bajo-techo 73 (residuo Elo), huellas por otros
  ejes. Listas declaradas de 73 sin cambio; sin venue en la fuente,
  no listado excluido; corte 2026-05-25.
- Comando: `python3 tennis/src/atp_style_fingerprint_indoor_proxy_cohorts.py`
  -> `docs/data/atp_style_indoor_proxy_cohorts.json`.
- 3,094 indoor / 9,750 outdoor. Hold 81.67% vs 79.88% (+1.79 pp), ace
  +0.41, DF −0.64; Tour Finals 84.65%; ace jugador r=0.948 (133).

## Pieza 226: caída del despeje por marcador (NFL, nflverse CC-BY)
- Verificación/pivote: caída 214/218/222; marcador en EPA/tempo 58/146.
  Aquí residuo vs origen por score_differential; sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_score_state.py`
  -> `docs/data/nfl_punt_landing_score_state.json`.
- 11,944 despejes. Perdiendo 15+ gross 48.7, final resid −1.80 (Q4
  −2.24); ganando 1–7 touchback resid +1.36 pp, final +0.85.

## Pieza 227: entropía por parque proxy, BIP (MLB, Statcast)
- Verificación/pivote: marginales de estado 207/211/215/219/223;
  parques jonrones/distancia 39/143. Parque = home_team declarado;
  BIP-condicional.
- Comando: `python3 mlb/src/mlb_pitch_entropy_by_park_bip.py`
  -> `docs/data/mlb_pitch_entropy_park.json`.
- 123,869 BIP, 30 parques. TOR 2.928 bits, TB 2.764, liga 2.855;
  split-half r=0.279; entropía vs xwOBA r=0.097.

## Sitio wave 58
- Páginas `docs/entropia-formacion.html`, `docs/huella-indoor.html`,
  `docs/caida-marcador.html`, `docs/entropia-parque.html` (+JS), mismo
  diseño editorial español, barras por radio, tablas ordenables,
  avisos de dibujo/proxy/marcador/parque.
- Navegación regenerada en las 226 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 55: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 224-227 + índice (208 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 58 (todos PASS)
- 4 tests nuevos + suite completa: 228 archivos PASS (paralelo, sin
  FAIL); `node --check` en 227 JS; `python3 scripts/audit_site.py
  --strict`: 226 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 208 notebooks y 226 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling, tempo y secuencia no observables). Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados, sin velocidad ni punto a punto
  ni revés. StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY,
  sin hang time/cobertura/separación, targets faced, snaps, sacks_allowed
  ni lesiones.

## Reproducir wave 58
```bash
python3 football/src/wc2022_pass_entropy_by_formation.py
python3 tennis/src/atp_style_fingerprint_indoor_proxy_cohorts.py
python3 nfl/src/nfl_punt_landing_score_state.py
python3 mlb/src/mlb_pitch_entropy_by_park_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 228: entropía del pase por estado del marcador (fútbol, StatsBomb)
- Verificación/pivote: estado del marcador fue tiros/xG; entropía equipo/
  jugador/posición/formación 212/216/220/224. Aquí diferencial previo por
  pase (172 goles en orden de evento); periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_entropy_by_game_state.py`
  -> `docs/data/wc2022_pass_entropy_game_state.json`.
- 68,515 pases. +1 5.281 bits (acierto 80.29%), empatado 5.252,
  ≥+2 5.200 (85.68%), ≤−2 5.236; colapsado 5.246/5.252/5.256;
  entropía vs acierto r=−0.941 (5 estados, cautela).

## Pieza 229: huella por mes de inicio declarado (tenis, CC BY-NC-SA)
- Verificación/pivote: huellas por otros ejes 177-225; ninguna por
  calendario. Mes = mes de tourney_date, fecha de inicio DECLARADA del
  torneo (sin fecha por partido en la fuente); corte 2026-05-25.
- Comando: `python3 tennis/src/atp_style_fingerprint_month_cohorts.py`
  -> `docs/data/atp_style_month_cohorts.json`.
- 27,055 partidos. Jun hold 83.66% (hierba 100%), Abr 75.82% (tierra
  96.71%), Nov 82.29%, Dic 82.02% (200 partidos); cuota tierra vs hold
  r=−0.772; solo-dura Nov 82.33% vs Ago 78.96%; jugador ace r=0.973.

## Pieza 230: caída del despeje por cuarto y reloj (NFL, nflverse CC-BY)
- Verificación/pivote: caída 214/218/222/226 (226 con cruce Q4 grueso).
  Aquí qtr + quarter_seconds_remaining con residuo vs origen; sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_quarter_time.py`
  -> `docs/data/nfl_punt_landing_quarter_time.json`.
- 11,944 despejes. Gross Q1 47.3, Q4 46.5; caída resid. −0.20 a +0.18
  por cuarto; Q4 últimos 2:00 gross 44.9, final resid. +0.93 (341);
  prórroga caída resid. +1.72 (73, n chico).

## Pieza 231: entropía local vs visitante, BIP (MLB, Statcast)
- Verificación/pivote: parque 227 fue sede proxy (home_team); aquí lado
  que lanza por inning_topbot (Top=local, Bot=visitante), espejo bateador
  declarado sin duplicar; BIP-condicional.
- Comando: `python3 mlb/src/mlb_pitch_entropy_home_away_bip.py`
  -> `docs/data/mlb_pitch_entropy_home_away.json`.
- 123,869 BIP. Local 2.852 bits (62,926) vs visitante 2.859 (60,943);
  xwOBA 0.361/0.363; casa-fuera por equipo r=0.863 (30); solo 10/30
  abren más en casa, brecha media −0.009; AZ +0.102, PHI −0.085.

## Sitio wave 59
- Páginas `docs/entropia-estado.html`, `docs/huella-mes.html`,
  `docs/caida-cuarto.html`, `docs/entropia-local.html` (+JS), mismo
  diseño editorial español, barras por radio, tablas ordenables,
  avisos de estado/inicio declarado/reloj/lado.
- Navegación regenerada en las 230 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 56: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 228-231 + índice (212 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 59 (todos PASS)
- 4 tests nuevos + suite completa: 232 archivos PASS (paralelo, sin
  FAIL); `node --check` en 231 JS; `python3 scripts/audit_site.py
  --strict`: 230 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 212 notebooks y 230 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling, tempo y secuencia no observables). Tenis: espejo
  CC BY-NC-SA corte 2026-05-25, agregados, sin velocidad ni punto a punto
  ni revés. StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY,
  sin hang time/cobertura/separación, targets faced, snaps, sacks_allowed
  ni lesiones.

## Reproducir wave 59
```bash
python3 football/src/wc2022_pass_entropy_by_game_state.py
python3 tennis/src/atp_style_fingerprint_month_cohorts.py
python3 nfl/src/nfl_punt_landing_quarter_time.py
python3 mlb/src/mlb_pitch_entropy_home_away_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 232: entropía del pase por banda de minuto (fútbol, StatsBomb)
- Verificación/pivote: 228 estado con cruce de fase gruesa; aquí marginal
  por reloj, bandas 15' + 90+ reg. + prórroga por periodo; periodo 5 fuera.
- Comando: `python3 football/src/wc2022_pass_entropy_by_minute_band.py`
  -> `docs/data/wc2022_pass_entropy_minute_band.json`.
- 68,515 pases. 90+ 5.322 bits (4,043, acierto 75.74%), 15–29 5.206,
  75–89 5.268, prórroga 2 5.159 (733); banda vs entropía r=0.865 (7);
  España brecha tardía +0.206, México −0.189.

## Pieza 233: huella por nivel de torneo (tenis, CC BY-NC-SA), pivote
- Verificación/pivote: trimestre de temporada = agregación del mes de
  inicio declarado de 229, duplicado rechazado. Pivote a tourney_level
  verificado (G/M/A/D/F/O); corte 2026-05-25.
- Comando: `python3 tennis/src/atp_style_fingerprint_level_cohorts.py`
  -> `docs/data/atp_style_level_cohorts.json`.
- 27,055 partidos. Hold G 79.32%, M 79.32%, A 79.55%, D 77.18%,
  F 82.78% (222), O 77.86% (60); solo-dura A 80.66% vs G 79.55%;
  jugador hold G vs A r=0.823, ace r=0.962 (215).

## Pieza 234: caída por banda de origen (NFL, nflverse CC-BY)
- Verificación/pivote: 214 cruce origen grueso × caída; 218/222/226/230
  origen como residuo. Aquí curva marginal fina por yardline_100; sin
  hang time (cero columnas en 372).
- Comando: `python3 nfl/src/nfl_punt_landing_field_position_bands.py`
  -> `docs/data/nfl_punt_landing_field_position.json`.
- 11,944 despejes. Origen 41–50 dentro de 10 51.10%, final 22.3;
  31–40 dentro 53.81% pero touchback 25.11% y final 26.6 (223);
  81–100 gross 50.5, final 43.2; origen ≤20 sin despejes, 21–30 n=3.

## Pieza 235: entropía por día de semana, BIP (MLB, Statcast), pivote
- Verificación de campos: cero columnas día/noche/hora de inicio en las
  119 del caché (solo game_date); hueco declarado, pivote a día de
  semana de game_date. BIP-condicional.
- Comando: `python3 mlb/src/mlb_pitch_entropy_weekday_bip.py`
  -> `docs/data/mlb_pitch_entropy_weekday.json`.
- 123,869 BIP. Lunes 2.864 bits, jueves 2.839; finde 2.857 vs semana
  2.854 (+0.003); xwOBA finde 0.358 vs 0.363; equipo semana-finde
  r=0.716 (30); LAA +0.171, AZ −0.096.

## Sitio wave 60
- Páginas `docs/entropia-minuto.html`, `docs/huella-nivel.html`,
  `docs/caida-origen.html`, `docs/entropia-semana.html` (+JS), mismo
  diseño editorial español, barras por radio, tablas ordenables,
  avisos de reloj/nivel/origen/hueco día-noche.
- Navegación regenerada en las 234 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 57: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 232-235 + índice (216 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 60 (todos PASS)
- 4 tests nuevos + suite completa: 236 archivos PASS (paralelo, sin
  FAIL); `node --check` en 235 JS; `python3 scripts/audit_site.py
  --strict`: 234 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 216 notebooks y 234 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia: tunneling, tempo y secuencia no observables; sin campo
  día/noche). Tenis: espejo CC BY-NC-SA corte 2026-05-25, agregados,
  sin velocidad ni punto a punto ni revés. StatsBomb no comercial,
  periodo 5 excluido. nflverse CC-BY, sin hang time/cobertura/separación,
  targets faced, snaps, sacks_allowed ni lesiones.

## Reproducir wave 60
```bash
python3 football/src/wc2022_pass_entropy_by_minute_band.py
python3 tennis/src/atp_style_fingerprint_level_cohorts.py
python3 nfl/src/nfl_punt_landing_field_position_bands.py
python3 mlb/src/mlb_pitch_entropy_weekday_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 236: entropía del pase, diferencial × minuto (fútbol, StatsBomb)
- Verificación/pivote: 228 marginal por estado, 232 marginal por minuto;
  aquí interacción pre-declarada temprano 0–59 vs tarde 75+ reg.
- Comando: `python3 football/src/wc2022_pass_entropy_state_minute_interaction.py`
  -> `docs/data/wc2022_pass_entropy_state_minute.json`.
- 68,515 pases. Perdiendo 5.210→5.295 (+0.085), empatado +0.049,
  ganando 5.247→5.236 (−0.011); interacción +0.096 bits. ≥+2 tarde
  5.158 bits, acierto 86.88%; ≤−2 tarde 5.269, 81.05%.

## Pieza 237: huella entrada × superficie (tenis, CC BY-NC-SA)
- Verificación/pivote: huella por entrada previa solo-dura (sin LL en el
  contraste por superficie); superficie marginal aparte. Interacción
  completa directa/Q/WC/LL × dura/tierra/hierba.
- Comando: `python3 tennis/src/atp_style_fingerprint_entry_surface.py`
  -> `docs/data/atp_style_entry_surface.json`.
- 27,038 partidos. LL dura hold 75.14% (−5.67 pp vs directa), tierra
  −3.93, hierba −3.05 (n=128); WC hierba −4.31; Q uniforme ~−3.
  Ace vs hold entre celdas r=0.917.

## Pieza 238: caída por diferencial con control de origen (NFL, CC-BY)
- Verificación/pivote: 226 cubetas con origen grueso ≤50/51+; 234 curva
  marginal por origen. Aquí bandas simétricas finas + interacción
  grande (≥+9 vs ≤−9) dentro de pin/medio/bombazo.
- Comando: `python3 nfl/src/nfl_punt_landing_score_bands_origin_control.py`
  -> `docs/data/nfl_punt_landing_score_bands_origin.json`.
- 11,944 despejes. ≤−15 gross 48.7, final resid. −1.80; ≥+15 gross
  45.7, final +0.17; empate +0.43. Interacción final: pin +1.41,
  medio +2.35, bombazo +0.72 yd, con caída resid. casi igual.

## Pieza 239: entropía por mes, BIP (MLB, Statcast)
- Verificación/pivote: 235 día de semana, 213 entrada; mes de game_date
  no usado como eje. Marzo desde 25 y septiembre hasta 27, parciales.
- Comando: `python3 mlb/src/mlb_pitch_entropy_by_month_bip.py`
  -> `docs/data/mlb_pitch_entropy_month.json`.
- 123,869 BIP. Abril 2.874 bits, julio 2.867, septiembre 2.818;
  persistencia equipo mitades r=0.594 (30), adyacentes 0.222–0.669;
  Atlanta +0.234, Tampa Bay −0.161.

## Sitio wave 61
- Páginas `docs/entropia-estado-minuto.html`,
  `docs/huella-entrada-superficie.html`,
  `docs/caida-diferencial-origen.html`, `docs/entropia-mes.html` (+JS),
  mismo diseño editorial español, barras por radio, tablas ordenables,
  avisos de interacción/selección/hang-time/BIP.
- Navegación regenerada en las 238 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 58: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 236-239 + índice (220 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 61 (todos PASS)
- 4 tests nuevos + suite completa: 240 archivos PASS (paralelo, sin
  FAIL); `node --check` en 239 JS; `python3 scripts/audit_site.py
  --strict`: 238 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos; 220 notebooks y 238 JSON
  válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones.

## Reproducir wave 61
```bash
python3 football/src/wc2022_pass_entropy_state_minute_interaction.py
python3 tennis/src/atp_style_fingerprint_entry_surface.py
python3 nfl/src/nfl_punt_landing_score_bands_origin_control.py
python3 mlb/src/mlb_pitch_entropy_by_month_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 240: entropía por posesión (fútbol, StatsBomb)
- Verificación: possession/possession_team en cada evento; 228 estado,
  232 minuto, 236 interacción. Ordinal del pase + longitud de la posesión.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_sequence.py`
  -> `docs/data/wc2022_pass_entropy_possession.json`.
- 68,515 pases, 10,457 posesiones. Pico 4º–5º pase 5.268 bits; 10º+
  5.130, acierto 84.70%. Larga 8+: tarde +0.044 bits, acierto −7.06 pp.
  Posesión de 1 pase: 4.987 bits, acierto 45.16% (selección declarada).

## Pieza 241: huella entrada × nivel (tenis, CC BY-NC-SA)
- Verificación: tourney_level G/M/A/D/F (O excluido); 237 entrada×
  superficie, 233 nivel marginal. D/F sin Q/WC/LL: 6 celdas ausentes
  declaradas, no cero; LL-G celda chica marcada.
- Comando: `python3 tennis/src/atp_style_fingerprint_entry_level.py`
  -> `docs/data/atp_style_entry_level.json`.
- 26,995 partidos. LL-G hold 73.91% (−6.07 pp vs directa, n=159);
  Q-G −4.82, Q-M −2.66; directa F 82.89%, directa D 77.18%.

## Pieza 242: caída viento × origen, control bajo techo (NFL, CC-BY)
- Verificación/pivote: wind/temp/roof/weather existen (372 cols); 222 ya
  hizo bandas marginales de viento/techo-frío, pivote a interacción
  viento×origen + control dome/closed + retorno sin TB + faltantes.
- Comando: `python3 nfl/src/nfl_punt_landing_wind_origin_control.py`
  -> `docs/data/nfl_punt_landing_wind_origin.json`.
- 11,944 despejes (6,474 aire libre con viento, 3,566 bajo techo).
  Caída resid. plana (+0.05→+0.12); final resid. +0.43→+1.44 yd.
  Pin 15+ +3.93 (TB resid. +5.75 pp, n=103), pin techo −2.26;
  viento faltante exteriores 2026 65.64%, 2022 45.77%. Sin hang
  time ni dirección útil del viento.

## Pieza 243: entropía conteo × outs, BIP (MLB, Statcast)
- Verificación: balls/strikes/outs_when_up en 119 columnas; marginales
  por conteo y outs (215) distintas de la interacción 12×3.
- Comando: `python3 mlb/src/mlb_pitch_entropy_count_outs_bip.py`
  -> `docs/data/mlb_pitch_entropy_count_outs.json`.
- 123,869 BIP. Brecha 2 strikes−bateador: 0.843 bits (0 outs), 0.596
  (1), 0.560 (2); interacción −0.283. 3-0·0 outs 1.007 bits, FF
  76.19% (n=63); entropía vs xwOBA r=−0.771 (36 celdas).

## Sitio wave 62
- Páginas `docs/entropia-posesion.html`, `docs/huella-entrada-nivel.html`,
  `docs/caida-viento-origen.html`, `docs/entropia-conteo-outs.html` (+JS),
  mismo diseño editorial español, barras por radio, tablas ordenables,
  avisos de selección/celdas ausentes/faltantes/BIP.
- Navegación regenerada en las 242 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 59: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 240-243 + índice (224 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 62 (todos PASS)
- 4 tests nuevos + suite completa: 244 archivos PASS (paralelo, sin
  FAIL); `node --check` en 243 JS; `python3 scripts/audit_site.py
  --strict`: 242 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18762); 224
  notebooks y 242 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones; viento sin dirección útil y
  con faltantes por año/techo.

## Reproducir wave 62
```bash
python3 football/src/wc2022_pass_entropy_possession_sequence.py
python3 tennis/src/atp_style_fingerprint_entry_level.py
python3 nfl/src/nfl_punt_landing_wind_origin_control.py
python3 mlb/src/mlb_pitch_entropy_count_outs_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 244: entropía por origen de la posesión (fútbol, StatsBomb)
- Verificación/pivote: zona-origen era de cada pase y 240 el ordinal; aquí
  cada pase hereda tercio×canal del primer evento con ubicación de su
  posesión (Starting XI sin ubicación: 64 posesiones, se toma el primero
  localizado). Periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_origin.py`
  -> `docs/data/wc2022_pass_entropy_possession_origin.json`.
- 68,515 pases, 10,457 posesiones. Nace en ataque 4.799 bits contra
  defensivo 5.249 (−0.450), acierto −3.79 pp; tiro 22.89% contra 7.77%,
  2.47 xG/100 posesiones contra 0.84. Central +0.163 bits contra canal.

## Pieza 245: huella entrada × ronda (tenis, CC BY-NC-SA)
- Verificación/pivote: round R128–F; 237 entrada×superficie, 241
  entrada×nivel, ronda marginal distinta. RR 2,681 y BR excluidos/contados.
- Comando: `python3 tennis/src/atp_style_fingerprint_entry_round.py`
  -> `docs/data/atp_style_entry_round.json`.
- 25,275 partidos. LL hold −5.09 pp vs directa temprana y −5.09 tardía
  (interacción 0.00, n tardía 349); Q −3.21→−3.96 (−0.75), WC
  −3.91→−2.96 (+0.95). Supervivencia declarada; corte 2026-05-25.

## Pieza 246: caída temperatura × origen, control bajo techo (NFL, CC-BY)
- Verificación/pivote: 222 clima marginal y 242 viento×origen; aquí
  temperatura ≤32/33–49/50–69/70+ °F × pin/medio/bombazo + control
  dome/closed y faltantes (exteriores 2026 65.64%).
- Comando: `python3 nfl/src/nfl_punt_landing_temp_origin_control.py`
  -> `docs/data/nfl_punt_landing_temp_origin.json`.
- 11,944 despejes (6,474 aire libre con temp, 3,566 bajo techo). Caída
  resid. frío +2.66 yd vs calor −0.86. Final frío−calor: bombazo +3.59,
  medio +1.29, pin −2.45 (TB resid. −5.97 pp, n frío pin 68). Sin hang
  time (0 columnas).

## Pieza 247: entropía bases × outs, BIP (MLB, Statcast)
- Verificación/pivote: on_1b/2b/3b/outs_when_up en 119 columnas; bases
  marginal, 215 outs (cruce grueso) y 243 conteo×outs distintos. Aquí
  8 estados × 0/1/2 outs.
- Comando: `python3 mlb/src/mlb_pitch_entropy_base_outs_bip.py`
  -> `docs/data/mlb_pitch_entropy_base_outs.json`.
- 123,869 BIP. RISP−vacías 0.136 bits (0 outs), 0.090 (1), 0.074 (2);
  interacción −0.062. Llenas−vacías +0.177→−0.019, interacción −0.196.
  BIP-condicional declarado.

## Sitio wave 63
- Páginas `docs/entropia-origen-posesion.html`,
  `docs/huella-entrada-ronda.html`, `docs/caida-temperatura-origen.html`,
  `docs/entropia-bases-outs.html` (+JS), mismo diseño editorial español,
  barras por radio, tablas ordenables, avisos de selección/supervivencia/
  hang-time/BIP.
- Navegación regenerada en las 246 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 60: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 244-247 + índice (228 total).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 63 (todos PASS)
- 4 tests nuevos + suite completa: 248 archivos PASS (paralelo, sin
  FAIL); `node --check` en 247 JS; `python3 scripts/audit_site.py
  --strict`: 246 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18763); 228
  notebooks y 246 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones; temperatura del partido con
  faltantes por año/techo.

## Reproducir wave 63
```bash
python3 football/src/wc2022_pass_entropy_possession_origin.py
python3 tennis/src/atp_style_fingerprint_entry_round.py
python3 nfl/src/nfl_punt_landing_temp_origin_control.py
python3 mlb/src/mlb_pitch_entropy_base_outs_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 248: entropía por desenlace de la posesión (fútbol, StatsBomb)
- Verificación/pivote: 240 ordinal/longitud, 244 nacimiento; aquí cada pase
  hereda el desenlace futuro (tiro/sin tiro). Selección/look-ahead declarada
  en página, JSON y script; campo possession_outcome ausente en la caché
  (verificado: present=false), desenlace derivado de eventos Shot 1-4.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_outcome.py`
  -> `docs/data/wc2022_pass_entropy_possession_outcome.json`.
- 68,515 pases, 10,457 posesiones. Con tiro 5.162 bits vs sin tiro 5.245
  (-0.083), acierto +7.87 pp; solo 1º pase -0.149 (no es longitud); nace en
  ataque -0.188, nace atrás +0.070. Periodo 5 excluido.

## Pieza 249: huella entrada × cuadro (tenis, CC BY-NC-SA)
- Verificación/pivote: draw_size 2-128; 221 cuadro marginal solo dura,
  237/241/245 entrada x superficie/nivel/ronda. Bandas de 221, todas las
  superficies; Q/WC/LL en ≤16 ausentes declaradas (3 celdas), no cero.
- Comando: `python3 tennis/src/atp_style_fingerprint_entry_draw_size.py`
  -> `docs/data/atp_style_entry_draw_size.json`.
- 27,055 partidos, corte 2026-05-25. Q hold -3.26 pp (24-32) -> -4.13
  (96-128), interacción -0.87; WC +0.05 plano; LL peor 48-64 (-6.51, n=202).

## Pieza 250: caída precipitación textual × origen (NFL, CC-BY), pivote
- Verificación de campos: cero columnas de precipitación/hang en las 372
  del pbp; solo `weather` texto libre del partido. Pivote declarado:
  clasificar condición previa a " Temp:" (lluvia/nieve/niebla/amenaza/
  seco/sin condición, reglas explícitas; amenaza/pronóstico no es
  precipitación) x pin/medio/bombazo + control bajo techo.
- Comando: `python3 nfl/src/nfl_punt_landing_precip_origin_control.py`
  -> `docs/data/nfl_punt_landing_precip_origin.json`.
- 11,944 despejes. Lluvia (n=718) final -0.05 yd vs seco; pin +0.94 vía
  touchback. Nieve +5.60 yd pero n=82, viento 12.1 mph/31.6 °F: confusión
  y celdas chicas declaradas. Sin hang time ni cantidad de precipitación.

## Pieza 251: entropía marcador × outs, BIP (MLB, Statcast)
- Verificación/pivote: bat_score_diff/outs_when_up en 119 columnas,
  diff recalculado fila a fila (0 discrepancias); 219 marcador marginal,
  243/247 conteo/bases x outs. Signo = perspectiva del bateo, declarado.
- Comando: `python3 mlb/src/mlb_pitch_entropy_score_diff_outs_bip.py`
  -> `docs/data/mlb_pitch_entropy_score_diff_outs.json`.
- 123,869 BIP. Ganando 5+ menos cerrado +0.247 bits (0 outs), +0.206 (2),
  interacción -0.041; perdiendo 5+ -0.031/-0.039: asimetría de signo
  (EP/FA en paliza a favor). BIP-condicional declarado.

## Sitio wave 64
- Páginas `docs/entropia-desenlace-posesion.html`,
  `docs/huella-entrada-cuadro.html`, `docs/caida-precipitacion-origen.html`,
  `docs/entropia-marcador-outs.html` (+JS), mismo diseño editorial español,
  barras por radio, tablas ordenables, avisos de selección/ausentes/
  texto-no-sensor/BIP.
- Navegación regenerada en las 250 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 61: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 248-251 + índice (232 total). Borradores wave64 sin publicar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 64 (todos PASS)
- 4 tests nuevos + suite completa: 252 archivos PASS (paralelo, sin
  FAIL); `node --check` en 251 JS; `python3 scripts/audit_site.py
  --strict`: 250 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18764); 232
  notebooks y 250 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones; precipitación solo como texto
  `weather` del partido, sin cantidad ni momento.

## Reproducir wave 64
```bash
python3 football/src/wc2022_pass_entropy_possession_outcome.py
python3 tennis/src/atp_style_fingerprint_entry_draw_size.py
python3 nfl/src/nfl_punt_landing_precip_origin_control.py
python3 mlb/src/mlb_pitch_entropy_score_diff_outs_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 252: entropía por duración total de la posesión (fútbol, StatsBomb)
- Verificación/pivote: 240 ordinal/longitud, 244 nacimiento, 248 desenlace;
  aquí banda de duración total heredada por cada pase, selección/look-ahead
  declarada. Timestamp reinicia por periodo: 74 posesiones cruzan periodo
  en el id y se truncan al periodo inicial.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_duration.py`
  -> `docs/data/wc2022_pass_entropy_possession_duration.json`.
- 68,515 pases, 10,457 posesiones. <5 s 4.861 bits, pico 5.286 a 10-20 s,
  40+ s 5.207; solo 1º pase 40+ menos <5 = +0.106 contra +0.346 con todos;
  acierto 54.54% vs 88.74%. Periodo 5 excluido.

## Pieza 253: huella entrada × temporada de inicio (tenis, CC BY-NC-SA)
- Verificación/pivote: huella-mes marginal (mes de inicio declarado, sin
  fecha por partido), 237/241/245/249 entrada x superficie/nivel/ronda/
  cuadro. Temporadas Ene-Mar/Abr-Jun/Jul-Sep/Oct-Dic + solo-dura; Q/WC/LL
  solo-dura Abr-Jun ausentes declaradas (3 celdas), no cero.
- Comando: `python3 tennis/src/atp_style_fingerprint_entry_season.py`
  -> `docs/data/atp_style_entry_season.json`.
- 27,055 partidos, corte 2026-05-25. Q hold -3.85 pp Ene-Mar -> -2.17
  Oct-Dic (interacción +1.68); WC empeora a -4.30 Oct-Dic; LL -6.67
  Ene-Mar (solo dura -7.68). Calendario = superficie/nivel, declarado.

## Pieza 254: caída superficie × origen (NFL, CC-BY)
- Verificación de campo: `surface` sí existe en las 372 columnas del pbp:
  grass 5,802; artificial 4,814 (fieldturf/matrixturf/sportturf/astroturf/
  a_turf); vacío 1,328, con 982 en 2026 (66.58%): faltante concentrado
  declarado, no imputado. Sensibilidad aire libre + control bajo techo.
- Comando: `python3 nfl/src/nfl_punt_landing_surface_origin_control.py`
  -> `docs/data/nfl_punt_landing_surface_origin.json`.
- 11,944 despejes. Pin artificial final -2.47 yd vs grass vía touchback
  -4.07 pp (caída +0.90 yd más lejos de la end zone); aire libre -1.34;
  medio/bombazo aire libre +0.09/+0.54: parte era techo. Sin hang time.

## Pieza 255: entropía fase de entrada × marcador, BIP (MLB, Statcast)
- Verificación/pivote: inning/bat_score_diff en 119 columnas (extras 10+
  1,464 BIP); 213 entrada marginal, 219 marcador marginal, 251 marcador x
  outs. Signo = perspectiva del bateo, declarado; extras celda chica.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_score_diff_bip.py`
  -> `docs/data/mlb_pitch_entropy_inning_score_diff.json`.
- 123,869 BIP. Ganando 5+ menos cerrado +0.001 bits en 1-3, -0.030 en
  4-6, +0.348 en 7-9 (interacción +0.347; EP 7.26%/FA 4.10% tarde);
  perdiendo 5+ tarde +0.001. BIP-condicional declarado.

## Sitio wave 65
- Páginas `docs/entropia-duracion-posesion.html`,
  `docs/huella-entrada-temporada.html`, `docs/caida-superficie-origen.html`,
  `docs/entropia-entrada-marcador.html` (+JS), mismo diseño editorial
  español, barras por radio, tablas ordenables, avisos de selección/
  ausentes/faltante/BIP.
- Navegación regenerada en las 254 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 62: `docs/style.css` +
  `docs/common.js`; nav-current corregido al grupo de cada página.
  Notebooks 252-255 + índice (236 total). Borradores wave65 sin publicar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 65 (todos PASS)
- 4 tests nuevos + suite completa: 256 archivos PASS (paralelo, sin
  FAIL); `node --check` en 255 JS; `python3 scripts/audit_site.py
  --strict`: 254 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18765); 236
  notebooks y 254 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones; superficie sin dato concentrada
  en 2026 (66.58%).

## Reproducir wave 65
```bash
python3 football/src/wc2022_pass_entropy_possession_duration.py
python3 tennis/src/atp_style_fingerprint_entry_season.py
python3 nfl/src/nfl_punt_landing_surface_origin_control.py
python3 mlb/src/mlb_pitch_entropy_inning_score_diff_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 256: entropía por velocidad de la posesión (fútbol, StatsBomb)
- Verificación/pivote: 240 ordinal/longitud, 244 nacimiento, 248 desenlace,
  252 duración total; aquí velocidad = pases/duración total heredada por
  cada pase, selección/look-ahead y mecánica declaradas. Duración 0:
  159 posesiones/pases excluidos (velocidad indefinida). Timestamp
  reinicia por periodo: 74 posesiones cruzan periodo y se truncan.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_speed.py`
  -> `docs/data/wc2022_pass_entropy_possession_speed.json`.
- 68,356 pases analizados, 10,298 posesiones. <0.20 pases/s 5.398 bits,
  0.60+ 4.449 (brecha -0.949; solo 1º pase -0.857; 3+ pases -1.031);
  acierto 77.93% vs 63.99%, tiro 19.92% vs 1.43%. Periodo 5 excluido.

## Pieza 257: huella entrada × cohorte de edad (tenis, CC BY-NC-SA)
- Verificación/pivote: huella-edad marginal en dura y 237/241/245/249/253
  entrada x superficie/nivel/ronda/cuadro/temporada. Cohortes
  <21/21-24/25-28/29-32/33+ por edad al partido; sin celdas ausentes;
  LL <21 (n=79) y LL 33+ (n=123) chicas declaradas.
- Comando: `python3 tennis/src/atp_style_fingerprint_entry_age.py`
  -> `docs/data/atp_style_entry_age.json`.
- 27,053 partidos, corte 2026-05-25. WC hold -5.63 pp a los 21-24 ->
  -1.66 a los 29-32 (interacción +3.97); LL -8.26 a los 33+ (solo dura
  -8.96); Q -4.08 -> -2.52. Supervivencia/composición declaradas.

## Pieza 258: caída techo/estadio × superficie (NFL, CC-BY)
- Verificación de campo: `stadium`, `stadium_id`, `game_stadium`, `roof`
  y `surface` existen en las 372 columnas; 45 estadios con despejes.
  222 techo/clima marginal, 254 superficie x origen; aquí interacción
  techo (outdoors 8,091/open 287/closed 1,470/dome 2,096) x superficie
  (grass 5,802/artificial 4,814/sin dato 1,328).
- Comando: `python3 nfl/src/nfl_punt_landing_roof_surface.py`
  -> `docs/data/nfl_punt_landing_roof_surface.json`.
- 11,944 despejes. Interacción bajo techo menos fuera: final -1.02 yd,
  caída +1.21 yd; grass bajo techo caída resid. -1.62 yd e inside10
  +6.94 pp (n=590, 4 estadios); closed artificial-grass final -2.17.
  Sin hang time; colinealidad techo/superficie declarada.

## Pieza 259: entropía bases × marcador, BIP (MLB, Statcast)
- Verificación/pivote: outs x marcador YA publicado como pieza 251
  (243 conteo x outs, 247 bases x outs, 255 entrada x marcador); pivote
  declarado a 8 estados de bases x 7 bandas de marcador, cruce nuevo.
  Signo = perspectiva del bateo; 19/56 celdas <500 BIP marcadas chicas.
- Comando: `python3 mlb/src/mlb_pitch_entropy_base_score_diff_bip.py`
  -> `docs/data/mlb_pitch_entropy_base_score_diff.json`.
- 123,869 BIP. RISP-vacías +0.098 bits en cerrado, +0.108 ganando por 5+,
  +0.107 perdiendo por 5+ (interacción +0.010); el nivel sube con el
  signo (vacías 2.792 cerrado -> 2.999 ganando por 5+). BIP-condicional.

## Sitio wave 66
- Páginas `docs/entropia-velocidad-posesion.html`,
  `docs/huella-entrada-edad.html`, `docs/caida-techo-superficie.html`,
  `docs/entropia-bases-marcador.html` (+JS), mismo diseño editorial
  español, barras por radio, tablas ordenables, avisos de selección/
  composición/colinealidad/pivote/BIP.
- Navegación regenerada en las 258 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 63: `docs/style.css` +
  `docs/common.js`. Notebooks 256-259 + índice (240 total). Borradores
  wave66 sin publicar. README: secciones 252-259 (252-255 faltaban).
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 66 (todos PASS)
- 4 tests nuevos + suite completa: 260 archivos PASS (paralelo, sin
  FAIL); `node --check` en 259 JS; `python3 scripts/audit_site.py
  --strict`: 258 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18766); 240
  notebooks y 258 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones; superficie sin dato concentrada
  en 2026.

## Reproducir wave 66
```bash
python3 football/src/wc2022_pass_entropy_possession_speed.py
python3 tennis/src/atp_style_fingerprint_entry_age.py
python3 nfl/src/nfl_punt_landing_roof_surface.py
python3 mlb/src/mlb_pitch_entropy_base_score_diff_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 260: entropía por directividad de la posesión (fútbol, StatsBomb)
- Verificación/pivote: 68 directness por equipo en u/s, 240 longitud, 252
  duración, 256 velocidad (pases/s); aquí directividad = progresión neta
  total/pases heredada por cada pase, selección/look-ahead y mecánica
  declaradas. Naciendo en ataque la brecha se invierte.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_directness.py`
  -> `docs/data/wc2022_pass_entropy_possession_directness.json`.
- 68,515 pases, 10,457 posesiones. 6+ u/pase 5.347 bits, <0 5.168
  (brecha +0.179; solo 1º pase +0.876; 3+ pases +0.124; nace ataque
  -1.387); acierto 74.96% vs 79.74%, tiro 9.90% vs 17.28%. Periodo 5 excluido.

## Pieza 261: huella entrada × cohorte de altura (tenis, CC BY-NC-SA)
- Verificación/pivote: huella-altura marginal en dura (193, cohortes
  reutilizadas) y 237/241/245/249/253/257 entrada x
  superficie/nivel/ronda/cuadro/temporada/edad. Altura winner_ht/loser_ht;
  484 partidos sin altura de algún lado excluidos; sin celdas ausentes;
  LL 191-195 (n=193) y 196+ (n=100) chicas declaradas.
- Comando: `python3 tennis/src/atp_style_fingerprint_entry_height.py`
  -> `docs/data/atp_style_entry_height.json`.
- 26,688 partidos, corte 2026-05-25. Q hold -1.94 pp en <180 cm -> -3.92
  en 196+ (interacción -1.98; solo dura -4.22); WC -3.80 -> -2.52;
  LL -5.84 a 191-195. Composición declarada.

## Pieza 262: caída divisional × origen (NFL, CC-BY), pivote de altitud
- Verificación de campo: altitud NO soportada, cero columnas de
  altitud/elevación/latitud/longitud/coordenadas en las 372 del pbp
  (`altitude_columns_found: []`); hay stadium sin coordenadas y no se
  inventa tabla externa. Pivote a `div_game` x origen (pin/medio/bombazo).
- Comando: `python3 nfl/src/nfl_punt_landing_division_origin.py`
  -> `docs/data/nfl_punt_landing_division_origin.json`.
- 11,944 despejes (4,190 divisionales). Pin div-no div final -0.79 yd
  (touchback -1.55 pp), medio -0.29, bombazo +0.37; interacción +1.16 yd.
  Sin hang time; temporada inestable declarada.

## Pieza 263: entropía conteo × marcador, BIP (MLB, Statcast)
- Verificación/pivote: 243 conteo x outs, 251 marcador x outs, 255 entrada
  x marcador, 259 bases x marcador; aquí 12 conteos x 7 bandas, cruce
  nuevo. Signo = perspectiva del bateo; 15/84 celdas <500 BIP chicas.
- Comando: `python3 mlb/src/mlb_pitch_entropy_count_score_diff_bip.py`
  -> `docs/data/mlb_pitch_entropy_count_score_diff.json`.
- 123,869 BIP. 2-0 strikes +0.265 bits en cerrado, +0.077 ganando por 5+,
  +0.318 perdiendo por 5+ (interacción -0.188); nivel 0 strikes 2.916
  ganando por 5+ vs 2.517 perdiendo. BIP-condicional.

## Sitio wave 67
- Páginas `docs/entropia-directividad-posesion.html`,
  `docs/huella-entrada-altura.html`, `docs/caida-divisional-origen.html`,
  `docs/entropia-conteo-marcador.html` (+JS), mismo diseño editorial
  español, barras por radio, tablas ordenables, avisos de selección/
  composición/pivote/BIP.
- Navegación regenerada en las 262 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 64: `docs/style.css` +
  `docs/common.js`. Notebooks 260-263 + índice (244 total). Borradores
  wave67 sin publicar. README: secciones 260-263 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 67 (todos PASS)
- 4 tests nuevos + suite completa: 264 archivos PASS (paralelo, sin
  FAIL); `node --check` en 263 JS; `python3 scripts/audit_site.py
  --strict`: 262 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18767); 244
  notebooks y 262 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio; superficie sin dato concentrada en 2026.

## Reproducir wave 67
```bash
python3 football/src/wc2022_pass_entropy_possession_directness.py
python3 tennis/src/atp_style_fingerprint_entry_height.py
python3 nfl/src/nfl_punt_landing_division_origin.py
python3 mlb/src/mlb_pitch_entropy_count_score_diff_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 264: entropía por ancho de posesión (fútbol, StatsBomb)
- Verificación/pivote: 240 longitud, 252 duración, 256 velocidad, 260
  directividad (progresión neta/pase). Ancho = max(y)-min(y) de orígenes y
  destinos de la posesión; look-ahead y mecánica con H declarados (la
  posesión larga satura: 13.08 pases/posesión a 72+ vs 1.95 estrecha).
- Comando: `python3 football/src/wc2022_pass_entropy_possession_width.py`
  -> `docs/data/wc2022_pass_entropy_possession_width.json`.
- 68,515 pases, 10,457 posesiones. Campana: 40-60 u 5.354 bits, <20
  4.511, 72+ 5.175; solo 1º pase pico 40-60 (5.159); nace en ataque
  estrecha 1.988. Periodo 5 excluido.

## Pieza 265: huella entrada × mano (tenis, CC BY-NC-SA)
- Verificación/pivote: huella-mano marginal en dura (197) y 237/241/245/
  249/253/257/261 entrada x superficie/nivel/ronda/cuadro/temporada/edad/
  altura. Mano winner_hand/loser_hand; 212 exclusiones por mano ausente;
  sin celdas ausentes; LL zurdo n=131 chica declarada.
- Comando: `python3 tennis/src/atp_style_fingerprint_entry_handedness.py`
  -> `docs/data/atp_style_entry_handedness.json`.
- 26,904 partidos, corte 2026-05-25. Q hold -1.89 pp zurdo vs -3.59
  diestro (interacción +1.70); WC -4.65 vs -3.42 (-1.23; solo dura -5.11
  vs -2.92); LL -4.66 vs -5.08. Composición declarada.

## Pieza 266: caída conferencia × origen (NFL, CC-BY)
- Verificación de campo: cero columnas de conferencia/división en las 372
  del pbp (`conference_columns_found: []`); conferencia derivada de
  `posteam` con mapeo explícito declarado en script y JSON (32/32 códigos,
  alineación estándar AFC/NFC). Distinto de 234/258/262.
- Comando: `python3 nfl/src/nfl_punt_landing_conference_origin.py`
  -> `docs/data/nfl_punt_landing_conference_origin.json`.
- 11,944 despejes (AFC 6,154, NFC 5,790). Pin AFC-NFC final +0.43 yd pese
  a caída -0.41 (touchback +1.31 pp, inside-10 +2.65), medio +0.32,
  bombazo +0.18; interacción -0.25. Sin hang time; techo/temporada
  composición e inestabilidad declaradas.

## Pieza 267: entropía bases × conteo, BIP (MLB, Statcast)
- Verificación/pivote: 243 conteo x outs, 247 bases x outs, 259 bases x
  marcador, 263 conteo x marcador; aquí 8 estados x 12 conteos, cruce
  nuevo. 54/96 celdas <500 BIP chicas; sin celdas ausentes.
- Comando: `python3 mlb/src/mlb_pitch_entropy_base_count_bip.py`
  -> `docs/data/mlb_pitch_entropy_base_count.json`.
- 123,869 BIP. RISP-vacías +0.315 bits con 0 strikes, +0.030 con 2
  (interacción -0.285); 2-0 strikes vacías +0.328, RISP +0.043.
  BIP-condicional.

## Sitio wave 68
- Páginas `docs/entropia-ancho-posesion.html`,
  `docs/huella-entrada-mano.html`, `docs/caida-conferencia-origen.html`,
  `docs/entropia-bases-conteo.html` (+JS), mismo diseño editorial
  español, barras por radio, tablas ordenables, avisos de selección/
  composición/mapeo/BIP.
- Navegación regenerada en las 266 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 65: `docs/style.css` +
  `docs/common.js`. Notebooks 264-267 + índice (248 total). Borradores
  wave68 sin publicar. README: secciones 264-267 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 68 (todos PASS)
- 4 tests nuevos + suite completa: 268 archivos PASS (paralelo, sin
  FAIL); `node --check` en 267 JS; `python3 scripts/audit_site.py
  --strict`: 266 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18768); 248
  notebooks y 266 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio ni columna de conferencia/división (mapeo posteam declarado);
  superficie sin dato concentrada en 2026.

## Reproducir wave 68
```bash
python3 football/src/wc2022_pass_entropy_possession_width.py
python3 tennis/src/atp_style_fingerprint_entry_handedness.py
python3 nfl/src/nfl_punt_landing_conference_origin.py
python3 mlb/src/mlb_pitch_entropy_base_count_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 268: entropía profundidad de la posesión (fútbol, StatsBomb)
- Verificación/pivote: 264 ancho lateral, 260 directividad; aquí rango
  vertical max(x)−min(x), bandas <20/20-50/50-80/80-100/100+ u.
  Look-ahead/mecánica declarados; periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_depth.py`
  -> `docs/data/wc2022_pass_entropy_possession_depth.json`.
- 68,515 pases, 10,457 posesiones. Sube y satura: 80-100 u 5.335 bits,
  <20 4.379, 100+ 5.305; solo 1º pase pico 50-80 (5.130), 100+ 4.825;
  nace en ataque corta 2.543.

## Pieza 269: huella entrada × ranking (tenis, CC BY-NC-SA)
- Verificación/pivote: huella-ranking marginal en dura (205) y
  237/241/245/249/253/257/261/265 entrada x superficie/nivel/ronda/
  cuadro/temporada/edad/altura/mano. Cohorte Top 32/33-100/101+ por
  winner_rank/loser_rank; 324 exclusiones por ranking ausente; LL Top 32
  ausente declarada; Q/WC Top 32 chicas (n=17/37).
- Comando: `python3 tennis/src/atp_style_fingerprint_entry_rank.py`
  -> `docs/data/atp_style_entry_rank.json`.
- 26,791 partidos, corte 2026-05-25. Dentro de cohorte Q 101+ +0.52 pp
  de hold y WC +0.17 contra directo de la misma cohorte; solo LL paga
  (-1.42 en 33-100, -1.82 en 101+; solo dura -2.32/-2.15).

## Pieza 270: caída fase de temporada × origen (NFL, CC-BY)
- Verificación de campo: `week` presente en las 372 columnas del pbp
  (semanas 1-18 REG). Fase temprana 1-6/media 7-12/tardía 13-18 x origen;
  distinto de 234/238/242/246/250/254/258/262/266.
- Comando: `python3 nfl/src/nfl_punt_landing_week_phase_origin.py`
  -> `docs/data/nfl_punt_landing_week_phase_origin.json`.
- 11,944 despejes (temprana 4,275, media 4,058, tardía 3,611). Bombazo
  tardía-temprana caída residual +1.47 yd y final +0.60, pin -0.03,
  interacción +0.63; clima (72.6→45.8 °F) y 2026 parcial (716 tempranos,
  111 tardíos) composición declarada. Sin hang time.

## Pieza 271: entropía entrada × bases, BIP (MLB, Statcast)
- Verificación/pivote: 207/211 marginales, 247 bases x outs, 255 entrada
  x marcador, 259 bases x marcador, 267 bases x conteo; aquí fase
  1-3/4-6/7-9/10+ x 8 estados, cruce nuevo. 7/32 celdas <500 BIP (extras);
  sin celdas ausentes.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_base_bip.py`
  -> `docs/data/mlb_pitch_entropy_inning_base.json`.
- 123,869 BIP. RISP-vacías +0.151 bits en 1-3, +0.082 en 7-9
  (interacción -0.069); extras +0.301 con vacías n=80 chica/ghost runner.
  BIP-condicional.

## Sitio wave 69
- Páginas `docs/entropia-profundidad-posesion.html`,
  `docs/huella-entrada-ranking.html`, `docs/caida-fase-origen.html`,
  `docs/entropia-entrada-bases.html` (+JS), mismo diseño editorial
  español, barras por radio, tablas ordenables, avisos de selección/
  composición/BIP.
- Navegación regenerada en las 270 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 66: `docs/style.css` +
  `docs/common.js`. Notebooks 268-271 + índice (252 total). Borradores
  wave69 sin publicar. README: secciones 268-271 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 69 (todos PASS)
- 4 tests nuevos + suite completa: 272 archivos PASS (sin FAIL);
  `node --check` en 271 JS; `python3 scripts/audit_site.py --strict`:
  270 páginas, 0 errores, 0 avisos; servidor local HTTP 200 en index +
  4 páginas + 4 JS + 4 JSON nuevos (puerto 18769); 252 notebooks y 270
  JSON válidos. Cifras duras del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio ni columna de conferencia/división; superficie sin dato
  concentrada en 2026.

## Reproducir wave 69
```bash
python3 football/src/wc2022_pass_entropy_possession_depth.py
python3 tennis/src/atp_style_fingerprint_entry_rank.py
python3 nfl/src/nfl_punt_landing_week_phase_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_base_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 272: entropía área de la posesión (fútbol, StatsBomb)
- Verificación/pivote: 264 ancho, 268 profundidad; aquí rectángulo
  envolvente ancho × profundidad (u², esquinas no pisadas declaradas,
  no convex hull), bandas <500/500-1500/1500-3000/3000-5000/5000+.
  Look-ahead/mecánica declarados; periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_area.py`
  -> `docs/data/wc2022_pass_entropy_possession_area.json`.
- 68,515 pases, 10,457 posesiones. Sube de golpe y se aplana:
  1,500-3,000 5.299 bits, <500 4.408, 5,000+ 5.275; solo 1º pase pico
  500-1,500 (5.241), 5,000+ 5.050; nace en ataque chica 2.482.

## Pieza 273: huella entrada × siembra (tenis, CC BY-NC-SA)
- Verificación de campo/pivote: siembra marginal en dura (209) y entrada
  x ranking (269); Q/LL nunca sembrados y WC sembrado n=19, así que
  9/20 celdas ausentes por construcción, declaradas sin imputar.
  Contraste sin siembra + pool WC sembrado chico.
- Comando: `python3 tennis/src/atp_style_fingerprint_entry_seed.py`
  -> `docs/data/atp_style_entry_seed.json`.
- 27,055 partidos, corte 2026-05-25. Sin siembra Q -1.08, WC -1.37 y
  LL -2.76 pp de hold contra directa; WC sembrado 81.08% (+4.70 contra
  WC sin, -1.95 contra directa sembrada, n=19).

## Pieza 274: caída año de temporada × origen (NFL, CC-BY)
- Verificación/pivote: 234/242/246/250/254/258/262/266/270 origen x
  otros ejes; aquí año 2021-2026 x origen con pendiente OLS anual
  (ponderada y sin ponderar, con y sin 2026) y contraste 2025-2021.
- Comando: `python3 nfl/src/nfl_punt_landing_season_origin_trend.py`
  -> `docs/data/nfl_punt_landing_season_origin_trend.json`.
- 11,944 despejes (2026 parcial 1,475, semana media 6.9). Caída residual
  bombazo -0.330 y medio -0.255 yd/año, final sin 2026 casi plano
  (bombazo -0.015); interacción final 2025-2021 -0.93 yd; medio
  touchback +1.79 pp, pin dentro-de-10 -6.23 pp. Sin hang time.

## Pieza 275: entropía día de semana × entrada, BIP (MLB, Statcast)
- Verificación/pivote: 235 día marginal (sin campo día/noche), 207
  entrada marginal, 271 entrada x bases; aquí día x fase
  1-3/4-6/7-9/10+, pools fin de semana/entre semana. 7/28 celdas
  <500 BIP (extras); sin celdas ausentes.
- Comando: `python3 mlb/src/mlb_pitch_entropy_weekday_inning_bip.py`
  -> `docs/data/mlb_pitch_entropy_weekday_inning.json`.
- 123,869 BIP. Fin de semana menos entre semana +0.013 bits en 1-3,
  -0.008 en 7-9 (interacción -0.021); lunes 7-9 menos 1-3 +0.083,
  domingo -0.023. BIP-condicional.

## Sitio wave 70
- Páginas `docs/entropia-area-posesion.html`,
  `docs/huella-entrada-siembra.html`, `docs/caida-temporada-origen.html`,
  `docs/entropia-dia-entrada.html` (+JS), mismo diseño editorial
  español, barras por radio, tablas ordenables, avisos de selección/
  ausentes/composición/BIP.
- Navegación regenerada en las 274 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 67: `docs/style.css` +
  `docs/common.js`. Notebooks 272-275 + índice (256 total). Borradores
  wave70 sin publicar. README: secciones 272-275 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 70 (todos PASS)
- 4 tests nuevos + suite completa: 276 archivos PASS (paralelo, sin
  FAIL); `node --check` en 275 JS; `python3 scripts/audit_site.py
  --strict`: 274 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18770); 256
  notebooks y 274 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio ni columna de conferencia/división; superficie sin dato
  concentrada en 2026.

## Reproducir wave 70
```bash
python3 football/src/wc2022_pass_entropy_possession_area.py
python3 tennis/src/atp_style_fingerprint_entry_seed.py
python3 nfl/src/nfl_punt_landing_season_origin_trend.py
python3 mlb/src/mlb_pitch_entropy_weekday_inning_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 276: entropía compactez de posesión, área/pase (fútbol, StatsBomb)
- Verificación/pivote: 272 área total, 264 ancho, 268 profundidad, 240
  longitud; aquí área del rectángulo / pases (u²/pase), bandas
  <100/100-250/250-500/500-1000/1000+. Mecánica en dos sentidos y
  look-ahead declarados; extremos cortos (2.26 y 3.04 pases/posesión),
  bandas medias ~8.8.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_compactness.py`
  -> `docs/data/wc2022_pass_entropy_possession_compactness.json`.
- 68,515 pases, 10,457 posesiones. Entropía monótona: <100 4.213,
  250-500 5.227, 1000+ 5.421 bits (+1.208 extremos); acierto pico
  100-250 89.28%, muy dispersa 55.11%; tiro pico media 13.80%.

## Pieza 277: huella entrada × ranking del rival (tenis, CC BY-NC-SA)
- Verificación/pivote: 269 ranking propio, 273 siembra propia, 205
  ranking marginal; aquí entrada propia x ranking del rival
  (1-10/11-32/33-100/101+). Todas las celdas pobladas; LL vs Top 10
  n=111 chica; sin ranking del rival 284 excluidos y contados.
- Comando: `python3 tennis/src/atp_style_fingerprint_entry_opponent_rank.py`
  -> `docs/data/atp_style_entry_opponent_rank.json`.
- 27,055 partidos, corte 2026-05-25. Vs Top 10 brecha hold Q -3.23,
  WC -1.98, LL -6.73 pp; vs 101+ WC -4.68 (interacción WC +2.70);
  directa 75.24% vs Top 10 contra 81.79% vs 101+. Selección declarada.

## Pieza 278: caída tipo de partido × origen (NFL, CC-BY)
- Verificación/pivote: piezas previas filtraron REG; season_type solo
  REG/POST en 372 columnas, POST 2021-2025 472 no bloqueados, POST
  2026 ausente y REG 2026 parcial (1,475) fuera del contraste.
  Esperado REG 2021-2025 por origen de 5 yd.
- Comando: `python3 nfl/src/nfl_punt_landing_game_type_origin.py`
  -> `docs/data/nfl_punt_landing_game_type_origin.json`.
- 10,469 REG vs 472 POST. POST-REG final residual pin -1.04 yd
  (n=81, dentro-de-10 +8.11 pp), medio -0.41, bombazo +1.11 (caída
  +1.86, gross -1.8, -18.9 °F); interacción +2.15 yd. Sin hang time.

## Pieza 279: entropía mes × entrada, BIP (MLB, Statcast)
- Verificación/pivote: 239 mes marginal, 207 entrada marginal, 275
  día x entrada; aquí mes (mar-sep, marzo parcial 3,698 BIP, sin
  octubre) x fase 1-3/4-6/7-9/10+, pools mar-jun vs jul-sep.
  7/28 celdas <500 BIP (extras); sin celdas ausentes.
- Comando: `python3 mlb/src/mlb_pitch_entropy_month_inning_bip.py`
  -> `docs/data/mlb_pitch_entropy_month_inning.json`.
- 123,869 BIP. Segunda-primera mitad -0.006 bits en 1-3, -0.027 en
  4-6, +0.004 en 7-9 (interacción +0.010); agosto 7-9-1-3 +0.074,
  septiembre -0.038. BIP-condicional.

## Sitio wave 71
- Páginas `docs/entropia-compactez-posesion.html`,
  `docs/huella-entrada-ranking-rival.html`, `docs/caida-playoff-origen.html`,
  `docs/entropia-mes-entrada.html` (+JS), mismo diseño editorial
  español, barras por radio, tablas ordenables, avisos de selección/
  celda chica/composición/BIP.
- Navegación regenerada en las 278 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 68: `docs/style.css` +
  `docs/common.js`. Notebooks 276-279 + índice (260 total). Borradores
  wave71 sin publicar. README: secciones 276-279 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 71 (todos PASS)
- 4 tests nuevos + suite completa: 280 archivos PASS (paralelo, sin
  FAIL); `node --check` en 279 JS; `python3 scripts/audit_site.py
  --strict`: 278 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18771); 260
  notebooks y 278 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio ni columna de conferencia/división; superficie sin dato
  concentrada en 2026.

## Reproducir wave 71
```bash
python3 football/src/wc2022_pass_entropy_possession_compactness.py
python3 tennis/src/atp_style_fingerprint_entry_opponent_rank.py
python3 nfl/src/nfl_punt_landing_game_type_origin.py
python3 mlb/src/mlb_pitch_entropy_month_inning_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 280: entropía perímetro proxy de posesión (fútbol, StatsBomb)
- Verificación/pivote: 264 ancho, 268 profundidad, 272 área, 276
  área/pase; aquí perímetro proxy 2*(ancho+profundidad), bandas
  <120/120-200/200-280/280-340/340+ u. Mecánica/look-ahead y forma
  (razón ancho/profundidad) declarados; no es recorrido ni hull.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_perimeter.py`
  -> `docs/data/wc2022_pass_entropy_possession_perimeter.json`.
- 68,515 pases, 10,457 posesiones. H satura: <120 4.500, pico 120-200
  5.295, 340+ 5.261 bits (+0.761 extremos, medio-grande 0.000); tiro
  10.99% -> 19.97%, 1.94 -> 15.99 pases/posesión.

## Pieza 281: huella entrada x edad del rival (tenis, CC BY-NC-SA)
- Verificación/pivote: 257 edad propia (mismas cohortes), 277 ranking
  del rival; aquí edad del rival (<21/21-24/25-28/29-32/33+). Todas las
  celdas pobladas; 2 chicas (LL extremos); sin edad del rival 2 excluidos.
- Comando: `python3 tennis/src/atp_style_fingerprint_entry_opponent_age.py`
  -> `docs/data/atp_style_entry_opponent_age.json`.
- 27,055 partidos, corte 2026-05-25. Vs 33+ brecha hold Q -4.12, WC
  -4.27, LL -4.31 pp (n=159); vs <21 LL -5.83 (n=88); interacción Q
  -0.31; directa veterano-joven +0.66. Supervivencia declarada.

## Pieza 282: caída ronda de playoff x origen (NFL, CC-BY)
- Verificación/pivote: 278 agregó POST; week verificado POST solo
  19-22 (6/4/2/1 partidos/temporada = WC/Div/Conf/SB), 472 POST,
  11/12 celdas chicas; pool temprano/tardío legible. Esperado REG
  2021-2025 por origen de 5 yd; REG 2026 parcial fuera, POST 2026 ausente.
- Comando: `python3 nfl/src/nfl_punt_landing_playoff_round_origin.py`
  -> `docs/data/nfl_punt_landing_playoff_round_origin.json`.
- Tardío-temprano final residual medio +5.37 yd (n=50/185), pin -1.01,
  bombazo +0.77; Conferencia +2.72 (n=71), Div pin -4.21 (n=23), SB pin
  n=6. Sin hang time.

## Pieza 283: entropía mes x bases, BIP (MLB, Statcast)
- Verificación/pivote: 239 mes, 211 bases, 271 entrada x bases, 279
  mes x entrada; aquí mes (mar-sep, marzo parcial, sin octubre) x pool
  vacías/solo 1ª/RISP, pools mar-jun vs jul-sep. 0/21 celdas <500;
  mes x 8 estados 19/56 chicas.
- Comando: `python3 mlb/src/mlb_pitch_entropy_month_base_bip.py`
  -> `docs/data/mlb_pitch_entropy_month_base.json`.
- 123,869 BIP. RISP-vacías +0.099 bits en ambas mitades (interacción
  0.000); segunda-primera -0.013 vacías/RISP; marzo +0.169, junio
  +0.068. BIP-condicional.

## Sitio wave 72
- Páginas `docs/entropia-perimetro-posesion.html`,
  `docs/huella-entrada-edad-rival.html`, `docs/caida-ronda-playoff-origen.html`,
  `docs/entropia-mes-bases.html` (+JS), mismo diseño editorial español,
  barras por radio, tablas ordenables, avisos de selección/celda
  chica/composición/BIP.
- Navegación regenerada en las 282 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 69: `docs/style.css` +
  `docs/common.js`. Notebooks 280-283 + índice (264 total). Borradores
  wave72 sin publicar. README: secciones 280-283 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 72 (todos PASS)
- 4 tests nuevos + suite completa: 284 archivos PASS (paralelo, sin
  FAIL); `node --check` en 283 JS; `python3 scripts/audit_site.py
  --strict`: 282 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18772); 264
  notebooks y 282 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio ni columna de conferencia/división; superficie sin dato
  concentrada en 2026.

## Reproducir wave 72
```bash
python3 football/src/wc2022_pass_entropy_possession_perimeter.py
python3 tennis/src/atp_style_fingerprint_entry_opponent_age.py
python3 nfl/src/nfl_punt_landing_playoff_round_origin.py
python3 mlb/src/mlb_pitch_entropy_month_base_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 284: entropía forma de la posesión ancho/profundidad (fútbol, StatsBomb)
- Verificación/pivote: 264 ancho, 268 profundidad, 272 área, 276
  área/pase, 280 perímetro; aquí razón ancho/profundidad
  (<0.4/0.4-0.7/0.7-1.0/1.0-1.5/1.5+), 13 pases profundidad cero
  excluidos. Look-ahead y mezcla con tamaño declarados; sensibilidad
  perímetro medio 120-280.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_shape.py`
  -> `docs/data/wc2022_pass_entropy_possession_shape.json`.
- 68,502 pases, 10,444 posesiones. Pico 0.4-0.7 5.331 bits; muy
  vertical 5.050, muy ancha 5.032 (ancha-vertical -0.018, equilibrada-
  ancha +0.213); tiro 15.71% vs 6.08%; 1º pase muy ancha 4.596.

## Pieza 285: huella entrada x altura del rival (tenis, CC BY-NC-SA)
- Verificación/pivote: 261 altura propia (mismas cohortes), 277 ranking
  del rival, 281 edad del rival; aquí altura del rival
  (<180/180-185/186-190/191-195/196+ cm). Todas las celdas pobladas;
  3 chicas (LL); sin altura del rival 416 excluidos.
- Comando: `python3 tennis/src/atp_style_fingerprint_entry_opponent_height.py`
  -> `docs/data/atp_style_entry_opponent_height.json`.
- 27,055 partidos, corte 2026-05-25. Brecha hold Q -5.19 vs <180 y
  -2.14 vs 196+ (interacción +3.05); WC -4.02/-1.99 (+2.03); LL
  -6.27 vs 180-185. Composición declarada.

## Pieza 286: caída primetime proxy x origen (NFL, CC-BY)
- Verificación de campo: sin columna primetime/weekday/gametime en
  372; start_time completo en despejes (0 sin hora), proxy >=19:00 ET
  (domingo 16:25 fuera, no ventana TV). REG 2021-2025, esperado
  no-primetime por origen de 5 yd; 2026 parcial fuera, POST sensibilidad.
- Comando: `python3 nfl/src/nfl_punt_landing_primetime_origin.py`
  -> `docs/data/nfl_punt_landing_primetime_origin.json`.
- 2,159 primetime vs 8,310 no. Caída prime-no medio +0.75, bombazo
  +0.83, pin +0.03 yd; final -0.03/-0.30/-0.28; interacción final
  -0.02 (caída +0.80). Sin hang time.

## Pieza 287: entropía mes x outs, BIP (MLB, Statcast)
- Verificación/pivote: 239 mes, 215 outs, 279 mes x entrada, 283 mes
  x bases; aquí mes (mar-sep, marzo parcial, sin octubre) x outs 0/1/2,
  pools mar-jun vs jul-sep. 0/21 celdas <500; mes x outs x bases 6/63
  chicas.
- Comando: `python3 mlb/src/mlb_pitch_entropy_month_outs_bip.py`
  -> `docs/data/mlb_pitch_entropy_month_outs.json`.
- 123,869 BIP. 2-0 outs +0.028 bits primera mitad, +0.018 segunda
  (interacción -0.010); pico 1 out; septiembre +0.003, marzo +0.099.
  BIP-condicional.

## Sitio wave 73
- Páginas `docs/entropia-forma-posesion.html`,
  `docs/huella-entrada-altura-rival.html`, `docs/caida-primetime-origen.html`,
  `docs/entropia-mes-outs.html` (+JS), mismo diseño editorial español,
  barras por radio, tablas ordenables, avisos de selección/celda
  chica/composición/BIP.
- Navegación regenerada en las 286 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 70: `docs/style.css` +
  `docs/common.js`. Notebooks 284-287 + índice (268 total). Borradores
  wave73 sin publicar. README: secciones 284-287 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 73 (todos PASS)
- 4 tests nuevos + suite completa: 288 archivos PASS (paralelo, sin
  FAIL); `node --check` en 287 JS; `python3 scripts/audit_site.py
  --strict`: 286 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18773); 268
  notebooks y 286 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio ni columna de conferencia/división/primetime; superficie sin
  dato concentrada en 2026.

## Reproducir wave 73
```bash
python3 football/src/wc2022_pass_entropy_possession_shape.py
python3 tennis/src/atp_style_fingerprint_entry_opponent_height.py
python3 nfl/src/nfl_punt_landing_primetime_origin.py
python3 mlb/src/mlb_pitch_entropy_month_outs_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 288: entropía zona del centroide de la posesión (fútbol, StatsBomb)
- Verificación/pivote: 244 nacimiento, 264/268/272/276/280/284 rectángulo;
  aquí centroide medio (x,y) de puntos de pase, zona 3x3 heredada.
  Look-ahead y mezcla con tamaño declarados (perímetro r=0.979).
- Comando: `python3 football/src/wc2022_pass_entropy_possession_centroid.py`
  -> `docs/data/wc2022_pass_entropy_possession_centroid.json`.
- 68,515 pases, 10,457 posesiones, 9/9 zonas. Medio central 5.230 bits;
  ataque lateral 2.764-2.863; ataque-defensivo -0.355, tiro +24.80 pp;
  central-lateral +0.384.

## Pieza 289: huella entrada x mano del rival (tenis, CC BY-NC-SA)
- Verificación/pivote: 265 mano propia, 277 ranking, 281 edad, 285 altura
  del rival; aquí mano del rival R/L. 1 celda chica (LL-zurdo); sin mano
  rival R/L 157 excluidos.
- Comando: `python3 tennis/src/atp_style_fingerprint_entry_opponent_handedness.py`
  -> `docs/data/atp_style_entry_opponent_handedness.json`.
- 27,055 partidos, corte 2026-05-25. WC -5.09 vs zurdo y -3.33 vs diestro
  (interacción -1.76); Q -3.50/-3.30; LL solo-dura -6.83. Composición
  declarada.

## Pieza 290: caída día de semana derivado x origen (NFL, CC-BY)
- Verificación de campo: sin columna weekday/primetime/gametime en 372;
  día derivado de game_date, fecha de start_time 0 mismatches en 12,416.
  REG 2021-2025, esperado domingo por origen de 5 yd; 2026 parcial fuera.
- Comando: `python3 nfl/src/nfl_punt_landing_weekday_origin.py`
  -> `docs/data/nfl_punt_landing_weekday_origin.json`.
- Jueves 740 final resid -0.86, lunes 735 +0.67, sábado+otros 365 -0.57
  vs domingo 8,629; bombazo jueves-domingo -1.05, pin lunes +2.63.
  Sin hang time.

## Pieza 291: entropía mes x conteo, BIP (MLB, Statcast)
- Verificación/pivote: 239 mes, 243 conteo x outs, 279/283/287 cruces de
  mes; aquí mes (mar-sep, marzo parcial, sin octubre) x pool de conteo
  (2 strikes/bateador/temprano incl. 2-1). 1/21 celdas <500; mes x 12
  conteos 19/84 chicas.
- Comando: `python3 mlb/src/mlb_pitch_entropy_month_count_bip.py`
  -> `docs/data/mlb_pitch_entropy_month_count.json`.
- 123,869 BIP. 2 strikes-bateador +0.686 bits primera mitad, +0.629
  segunda (interacción -0.057); agosto +0.608 mínima. BIP-condicional.

## Sitio wave 74
- Páginas `docs/entropia-centroide-posesion.html`,
  `docs/huella-entrada-mano-rival.html`, `docs/caida-dia-origen.html`,
  `docs/entropia-mes-conteo.html` (+JS), mismo diseño editorial español,
  barras por radio, tablas ordenables, avisos de selección/celda
  chica/composición/BIP.
- Navegación regenerada en las 290 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 71: `docs/style.css` +
  `docs/common.js`. Notebooks 288-291 + índice (272 total). Borradores
  wave74 sin publicar. README: secciones 288-291 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 74 (todos PASS)
- 4 tests nuevos + suite completa: 292 archivos PASS (paralelo, sin
  FAIL); `node --check` en 291 JS; `python3 scripts/audit_site.py
  --strict`: 290 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18774); 272
  notebooks y 290 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio ni columna de conferencia/división/primetime/weekday;
  superficie sin dato concentrada en 2026.

## Reproducir wave 74
```bash
python3 football/src/wc2022_pass_entropy_possession_centroid.py
python3 tennis/src/atp_style_fingerprint_entry_opponent_handedness.py
python3 nfl/src/nfl_punt_landing_weekday_origin.py
python3 mlb/src/mlb_pitch_entropy_month_count_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 292: entropía zona final de la posesión (fútbol, StatsBomb)
- Verificación/pivote: 244 nacimiento, 248 desenlace, 288 centroide; aquí
  zona 3x3 del último evento localizado. Pivote: cualquier equipo mezcla
  coordenadas del rival (defensivo central tiro 52.6%); se usa el último
  evento del equipo en posesión. Look-ahead declarado.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_end_zone.py`
  -> `docs/data/wc2022_pass_entropy_possession_end_zone.json`.
- 68,515 pases, 10,457 posesiones, 9/9 zonas. Ataque central 5.205 bits,
  tiro 41.63%; defensivo lateral 4.448-4.594; ataque-defensivo +0.283,
  tiro +17.83 pp; central-lateral +0.067.

## Pieza 293: huella entrada x siembra del rival (tenis, CC BY-NC-SA)
- Verificación/pivote: 273 siembra propia, 277 ranking, 281 edad, 285
  altura, 289 mano del rival; aquí banda de siembra del rival
  (1-4/5-8/9-16/17+/sin, semilla 33 en 17+). 6 celdas chicas.
- Comando: `python3 tennis/src/atp_style_fingerprint_entry_opponent_seed.py`
  -> `docs/data/atp_style_entry_opponent_seed.json`.
- 27,055 partidos, corte 2026-05-25. WC -1.73 vs sembrado 1-4 y -4.02 vs
  sin siembra (interacción +2.29); Q -2.28/-3.17; LL chica. Composición
  declarada.

## Pieza 294: caída descanso proxy derivado x origen (NFL, CC-BY)
- Verificación de campo: sin columna rest/bye/days en 372; descanso
  derivado de días desde el partido anterior del equipo en la misma
  temporada (primer partido excluido, sin cruzar receso). REG 2021-2025,
  esperado normal 7 días por origen de 5 yd; 2026 parcial fuera.
- Comando: `python3 nfl/src/nfl_punt_landing_rest_days_origin.py`
  -> `docs/data/nfl_punt_landing_rest_days_origin.json`.
- Corto 1,611 final resid -0.75, largo 1,575 +0.24 (pin +2.13), bye+ 546
  +0.43 vs normal 6,101; 1 celda chica (bye pin n=79). Sin hang time.

## Pieza 295: entropía día de semana x bases, BIP (MLB, Statcast)
- Verificación/pivote: 275 día x entrada, 283 mes x bases, 211 bases
  marginal; aquí día (game_date) x pool vacías/solo 1ª/RISP, pools entre
  semana vs fin de semana. 0/21 celdas <500; día x 8 estados 21/56 chicas.
- Comando: `python3 mlb/src/mlb_pitch_entropy_weekday_base_bip.py`
  -> `docs/data/mlb_pitch_entropy_weekday_base.json`.
- 123,869 BIP. RISP-vacías +0.102 bits entre semana, +0.092 fin de semana
  (interacción -0.010); lunes +0.122 máxima. BIP-condicional.

## Sitio wave 75
- Páginas `docs/entropia-zona-final-posesion.html`,
  `docs/huella-entrada-siembra-rival.html`, `docs/caida-descanso-origen.html`,
  `docs/entropia-dia-bases.html` (+JS), mismo diseño editorial español,
  barras por radio, tablas ordenables, avisos de selección/celda
  chica/composición/BIP.
- Navegación regenerada en las 294 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 72: `docs/style.css` +
  `docs/common.js`. Notebooks 292-295 + índice (276 total). Borradores
  wave75 sin publicar. README: secciones 292-295 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 75 (todos PASS)
- 4 tests nuevos + suite completa: 296 archivos PASS (paralelo, sin
  FAIL); `node --check` en 295 JS; `python3 scripts/audit_site.py
  --strict`: 294 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18775); 276
  notebooks y 294 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio ni columna de conferencia/división/primetime/weekday/rest;
  superficie sin dato concentrada en 2026.

## Reproducir wave 75
```bash
python3 football/src/wc2022_pass_entropy_possession_end_zone.py
python3 tennis/src/atp_style_fingerprint_entry_opponent_seed.py
python3 nfl/src/nfl_punt_landing_rest_days_origin.py
python3 mlb/src/mlb_pitch_entropy_weekday_base_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 296: entropía transición inicio→fin de la posesión (fútbol, StatsBomb)
- Verificación/pivote: 244 nacimiento, 248 desenlace, 288 centroide, 292
  zona final; aquí tercio del primer evento localizado del equipo en
  posesión → tercio del último (9 transiciones). Cruce zona 3×3×3×3
  descartado por celdas chicas; canal inicio→fin como sensibilidad.
  Look-ahead/mecánica declarados; ataque→defensivo n=28 posesiones.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_transition.py`
  -> `docs/data/wc2022_pass_entropy_possession_transition.json`.
- 68,515 pases, 10,457 posesiones. Defensivo→ataque 5.328 bits, tiro
  17.25%; ataque→ataque 4.618, tiro 24.91%; fin ataque−defensivo +0.736
  naciendo en defensivo, −0.594 naciendo en ataque; perímetro r=0.960.

## Pieza 297: huella entrada x entrada del rival (tenis, CC BY-NC-SA)
- Verificación/pivote: 277 ranking, 281 edad, 285 altura, 289 mano, 293
  siembra del rival; aquí entrada del rival (matriz 4×4 de perspectivas
  espejo). 6 celdas chicas (LL contra LL n=30).
- Comando: `python3 tennis/src/atp_style_fingerprint_entry_opponent_entry.py`
  -> `docs/data/atp_style_entry_opponent_entry.json`.
- 27,055 partidos, corte 2026-05-25. WC −5.73 pp vs rival Q, −3.48 vs
  directa (interacción +2.25); Q −3.35/−2.96 plana; LL −4.88/−5.77.
  Composición declarada.

## Pieza 298: caída diferencial de descanso proxy x origen (NFL, CC-BY)
- Verificación de campo: sin columna rest/bye/days en 372; diferencial
  propio menos defteam receptor, días desde el partido anterior de cada
  equipo en la misma temporada (primer partido excluido, 752; sin cruzar
  receso). REG 2021-2025, esperado parejo (0) por origen de 5 yd con
  respaldo de estrato en 2 despejes; 2026 parcial fuera.
- Comando: `python3 nfl/src/nfl_punt_landing_rest_diff_origin.py`
  -> `docs/data/nfl_punt_landing_rest_diff_origin.json`.
- 9,833 despejes, parejo n=6,027, 0 celdas chicas. Pin final +3.35 yd
  desventaja fuerte y +2.27 ventaja fuerte vs parejo (touchback +2.95/
  +1.99 pp); medio/bombazo casi planos. Sin hang time.

## Pieza 299: entropía día de semana x outs, BIP (MLB, Statcast)
- Verificación/pivote: 215 outs, 275 día x entrada, 287 mes x outs, 295
  día x bases; aquí día (game_date) x outs (outs_when_up), pools entre
  semana vs fin de semana. 0/21 celdas <500; día x outs x bases 1/63 chica.
- Comando: `python3 mlb/src/mlb_pitch_entropy_weekday_outs_bip.py`
  -> `docs/data/mlb_pitch_entropy_weekday_outs.json`.
- 123,869 BIP. 2−0 outs +0.017 bits entre semana, +0.035 fin de semana
  (interacción +0.018); domingo +0.064, martes −0.005. BIP-condicional.

## Sitio wave 76
- Páginas `docs/entropia-transicion-posesion.html`,
  `docs/huella-entrada-entrada-rival.html`,
  `docs/caida-diferencial-descanso-origen.html`,
  `docs/entropia-dia-outs.html` (+JS), mismo diseño editorial español,
  barras por radio, tablas ordenables, avisos de selección/celda
  chica/composición/BIP.
- Navegación regenerada en las 298 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 73: `docs/style.css` +
  `docs/common.js`. Notebooks 296-299 (280 total). Borradores
  wave76 sin publicar. README: secciones 296-299 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 76 (todos PASS)
- 4 tests nuevos + suite completa: 300 archivos PASS (paralelo, sin
  FAIL); `node --check` en 299 JS; `python3 scripts/audit_site.py
  --strict`: 298 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18776); 280
  notebooks y 298 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio ni columna de conferencia/división/primetime/weekday/rest;
  superficie sin dato concentrada en 2026.

## Reproducir wave 76
```bash
python3 football/src/wc2022_pass_entropy_possession_transition.py
python3 tennis/src/atp_style_fingerprint_entry_opponent_entry.py
python3 nfl/src/nfl_punt_landing_rest_diff_origin.py
python3 mlb/src/mlb_pitch_entropy_weekday_outs_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 77 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social, sin datos fabricados. F1: ver bloqueos.

## Pieza 300: entropía por transición de canal de la posesión (fútbol)
- StatsBomb open data (no comercial, atribución), periodo 5 excluido.
  68,515 pases, 10,457 posesiones. Canal (tercios de y) primer→último
  evento localizado del equipo en posesión; distinta de 296 (tercio;
  canal era sensibilidad), 244/288/292. Look-ahead/mecánica declarados,
  espejo A/B reportado.
- Central→central 5.311 bits (tiro 20.29%); lateral mismo 4.872/4.825
  (tiro 3.68/2.46%); lateral→central tiro 33.95% con entropía pool
  5.192, −0.002 vs mismo canal; lateral→opuesto +0.057, tiro 7.13%.
  Perímetro vs entropía r=0.859 (9).
- Comando: `python3 football/src/wc2022_pass_entropy_possession_channel_transition.py`
  → `docs/data/wc2022_pass_entropy_possession_channel_transition.json`.

## Pieza 301: huella superficie × entrada del rival (tenis)
- Sackmann CC BY-NC-SA 4.0, corte 2026-05-25. 27,038 partidos
  (dura 15,884 / arcilla 8,350 / hierba 2,804; Carpet 18 y vacía 51
  excluidas; 795 perspectivas entrada rival otra fuera). Distinta de
  237 (entrada propia×superficie) y 297 (entrada×entrada rival).
  1 celda chica (hierba·LL n=128).
- Brecha hold vs rival directa: WC +4.95 pp arcilla, +3.55 dura,
  +0.67 hierba (interacción hierba −2.88); Q +2.44/+2.39/+3.40
  estable; LL +3.60/+3.21/+2.15. Arcilla−dura vs directa −4.22 pp.
  Solo entrada propia directa confirma (WC +4.79/+1.05).
- Comando: `python3 tennis/src/atp_style_fingerprint_surface_opponent_entry.py`
  → `docs/data/atp_style_surface_opponent_entry.json`.

## Pieza 302: caída ventana de inicio start_time × origen (NFL)
- nflverse CC-BY, REG 2021–2025, 10,469 despejes. **Verificación:**
  sin columnas travel/timezone/tz/latitude/longitude/coord/city/hang
  en 372 (`travel_timezone_coord_columns_found=[]`); sin coordenadas
  no se calcula viaje/huso ni se inventa mapa externo. Pivote: ventana
  start_time ET (mañana <13 / temprana 13–15 base n=5,433 / tardía
  16–18 / noche ≥19; internacionales 09:xx, oeste nunca 13:xx en los
  datos; 0 sin start_time, 0 fecha distinta). Distinta de 286/290.
  Respaldo esperado estrato en 2 despejes. 3 celdas chicas (mañana).
- Pin final vs temprana: mañana −5.94 yd (n=37, chica), tardía +3.67
  (n=392, TB 22.2%, caída resid. −1.27 vs temprana en contraste),
  noche +0.67; medio/bombazo −0.19 a −2.89. Sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_start_window_origin.py`
  → `docs/data/nfl_punt_landing_start_window_origin.json`.

## Pieza 303: entropía día de semana × conteo, BIP (MLB)
- Statcast caché BIP-only 2026, 123,869 BIP. Pools de conteo de 291;
  distinta de 291 (mes×conteo), 299 (día×outs), 275/295. 0/21 celdas
  chicas; día×12 conteos 12/84 chicas.
- 2 strikes−bateador +0.662 bits entre semana, +0.655 fin de semana
  (interacción −0.007); fin−entre +0.025 bateador / +0.018 2 strikes /
  −0.005 temprano. Miércoles +0.726, lunes +0.610; domingo 2 strikes
  2.915 máximo. Entropía vs xwOBA r=−0.867 (21).
- Comando: `python3 mlb/src/mlb_pitch_entropy_weekday_count_bip.py`
  → `docs/data/mlb_pitch_entropy_weekday_count.json`.

## Sitio wave 77
- Nuevas páginas `docs/entropia-canal-posesion.html`,
  `docs/huella-superficie-entrada-rival.html`,
  `docs/caida-ventana-inicio-origen.html`, `docs/entropia-dia-conteo.html`
  (+JS), mismo diseño editorial español, barras por radio, tablas
  ordenables, avisos de selección/composición/celda chica/BIP.
- Navegación regenerada en las 302 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 74: `docs/style.css` +
  `docs/common.js`. Notebooks 300-303 (284 total). Borradores
  wave77 sin publicar. README: secciones 300-303 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 77 (todos PASS)
- 4 tests nuevos + suite completa: 304 archivos PASS (paralelo, sin
  FAIL); `node --check` en 303 JS; `python3 scripts/audit_site.py
  --strict`: 302 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18777); 284
  notebooks y 302 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio ni columna de conferencia/división/primetime/weekday/rest/
  viaje/huso; superficie sin dato concentrada en 2026.

## Reproducir wave 77
```bash
python3 football/src/wc2022_pass_entropy_possession_channel_transition.py
python3 tennis/src/atp_style_fingerprint_surface_opponent_entry.py
python3 nfl/src/nfl_punt_landing_start_window_origin.py
python3 mlb/src/mlb_pitch_entropy_weekday_count_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 78 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social, sin datos fabricados. F1: ver bloqueos.

## Pieza 304: entropía por número de switches de la posesión (fútbol)
- StatsBomb open data (no comercial, atribución), periodo 5 excluido.
  68,515 pases, 10,457 posesiones, 1,940 switches estrictos. Distinta de
  60/168 (switch a nivel pase) y 300 (canal inicio→fin). Look-ahead y
  mecánica declarados; distribución 0/1/2/3/4/5 = 8,803/1,411/208/28/6/1.
- 0 switches 5.141 bits, 1 switch 5.339 (+0.198, tiro 13.47%), 2+ 5.295
  (−0.044 vs 1, tiro 14.40%, 18.26 pases/posesión); 3+ 5.231 (35 poss).
  Solo 1º pase 2+ cae a 4.811. Perímetro vs entropía r=0.703 (4 exactos).
- Comando: `python3 football/src/wc2022_pass_entropy_possession_switch_count.py`
  → `docs/data/wc2022_pass_entropy_possession_switch_count.json`.

## Pieza 305: huella nivel × entrada del rival (tenis)
- Sackmann CC BY-NC-SA 4.0, corte 2026-05-25. 26,995 partidos
  (G 4,874 / M 5,854 / A 14,734 / D 1,311 / F 222; O 63 excluido; 776
  perspectivas entrada rival otra fuera). Distinta de 241/301/297.
  D/F sin rival Q/WC/LL: 6 ausentes declaradas. 1 celda chica (G·LL n=159).
- Brecha hold vs rival directa: Q +3.33 pp G, +2.77 M, +1.66 A
  (interacción G +1.67); WC estable +3.79/+3.62/+3.30; LL +4.63 G (chica).
  Solo entrada propia directa confirma (Q +3.10 G vs +1.71 A).
- Comando: `python3 tennis/src/atp_style_fingerprint_level_opponent_entry.py`
  → `docs/data/atp_style_level_opponent_entry.json`.

## Pieza 306: caída local/visitante designado × origen (NFL)
- nflverse CC-BY, REG 2021–2025, 10,469 despejes. Local = posteam =
  home_team (designado; incluye sede neutral/internacional, sin
  coordenadas para separarla; sensibilidad sin mañana <13 ET). En 302
  fue solo sensibilidad sin origen. Respaldo esperado estrato en 2
  despejes. 0 celdas chicas.
- Visitante−local final: pin −0.13 yd, medio −0.24, bombazo +0.99
  (caída +0.59; interacción bombazo−pin +1.12); sin mañana bombazo +1.01.
  Sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_home_away_origin.py`
  → `docs/data/nfl_punt_landing_home_away_origin.json`.

## Pieza 307: entropía día de semana × marcador, BIP (MLB)
- Statcast caché BIP-only 2026, 123,869 BIP. Pools de marcador por
  bat_score_diff; distinta de 251/255/259/263 y cruces de día
  275/295/299/303. 0/35 celdas chicas; día×7 bandas 0/49.
- Ganando 5+−cerrado +0.221 bits entre semana, +0.204 fin de semana
  (interacción −0.017); perdiendo 5+−cerrado −0.035/−0.041. Lunes
  ganando 5+ 3.093 máximo. Entropía vs xwOBA r=0.013 (35).
- Comando: `python3 mlb/src/mlb_pitch_entropy_weekday_score_bip.py`
  → `docs/data/mlb_pitch_entropy_weekday_score.json`.

## Sitio wave 78
- Nuevas páginas `docs/entropia-switches-posesion.html`,
  `docs/huella-nivel-entrada-rival.html`,
  `docs/caida-local-visitante-origen.html`, `docs/entropia-dia-marcador.html`
  (+JS), mismo diseño editorial español, barras por radio, tablas
  ordenables, avisos de selección/composición/celda chica/BIP.
- Navegación regenerada en las 306 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 75: `docs/style.css` +
  `docs/common.js`. Notebooks 304-307 (288 total). Borradores
  wave78 sin publicar. README: secciones 304-307 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 78 (todos PASS)
- 4 tests nuevos + suite completa: 308 archivos PASS (paralelo, sin
  FAIL); `node --check` en 307 JS; `python3 scripts/audit_site.py
  --strict`: 306 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18778); 288
  notebooks y 306 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio ni columna de conferencia/división/primetime/weekday/rest/
  viaje/huso; superficie sin dato concentrada en 2026.

## Reproducir wave 78
```bash
python3 football/src/wc2022_pass_entropy_possession_switch_count.py
python3 tennis/src/atp_style_fingerprint_level_opponent_entry.py
python3 nfl/src/nfl_punt_landing_home_away_origin.py
python3 mlb/src/mlb_pitch_entropy_weekday_score_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 308: entropía por tasa de switches de la posesión (fútbol)
- StatsBomb no comercial, periodo 5 excluido. 68,515 pases, 10,457
  posesiones. Tasa = switches estrictos/pases de la posesión (distinta del
  conteo 304; look-ahead/mecánica declarados: tasa alta exige posesión
  corta). Bandas 0/(0,10%]/(10,20%]/>20%: 8,803/719/575/360 posesiones.
- Entropía 5.141/5.230/5.390/5.447 bits (alta−0 +0.306), pero tiro
  17.39% en (0,10%] contra 7.22% en >20%. Banda fina (0,5%] cae a 5.113;
  con posesión 5+ pases la alta baja a 5.280 (57 poss). Tasa vs entropía
  r=0.843, entropía vs tiro r=−0.669 (5 bandas finas).
- Comando: `python3 football/src/wc2022_pass_entropy_possession_switch_rate.py`
  → `docs/data/wc2022_pass_entropy_possession_switch_rate.json`.

## Pieza 309: huella ronda × entrada del rival (tenis)
- Sackmann CC BY-NC-SA 4.0, corte 2026-05-25. 27,052 partidos (inicial
  7,499 / media 13,413 / final 4,363 / RR 1,777; BR 4 excluido; 795
  perspectivas entrada rival otra fuera). Distinta de 217/305. RR sin
  rival Q/WC/LL: 3 ausentes declaradas. 1 celda chica (final·LL n=123).
- Brecha hold vs rival directa: Q +2.81 pp inicial, +2.36 media, +1.34
  final (interacción −1.47); WC +3.47/+3.86/+2.02 (interacción −1.45);
  LL +3.62/+2.81/+2.63 (final chica). Solo entrada propia directa confirma
  (Q +2.78 inicial vs +1.34 final).
- Comando: `python3 tennis/src/atp_style_fingerprint_round_opponent_entry.py`
  → `docs/data/atp_style_round_opponent_entry.json`.

## Pieza 310: caída sede neutral × origen (NFL)
- nflverse CC-BY, REG 2021–2025, 10,469 despejes. Campo location
  (Home/Neutral) verificado en 372 columnas; distinta de 306 (local
  designado). Neutral: 208 despejes, 26 partidos; 3 celdas chicas
  (pin n=37, medio n=91, bombazo n=80). Sin respaldo de estrato.
- Neutral−Home final: pin −7.48 yd (caída +0.16, TB −9.10 pp), medio
  −1.32, bombazo −2.30 (caída −1.82). Dentro de neutral el designado
  casi no mueve. POST neutral pin +4.74 con n=8: ruido. Sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_neutral_origin.py`
  → `docs/data/nfl_punt_landing_neutral_origin.json`.

## Pieza 311: entropía mes × marcador, BIP (MLB)
- Statcast caché BIP-only 2026, 123,869 BIP. Pools de marcador por
  bat_score_diff; distinta de cruces mes 279/283/287/291, marcador
  251/255/259/263 y día×marcador 307. Marzo parcial/sin octubre;
  2/35 celdas chicas, mes×7 bandas 4/49.
- Ganando 5+−cerrado +0.194 bits primera mitad, +0.239 segunda
  (interacción +0.045); agosto +0.343 (3.156 máximo), septiembre +0.075.
  Perdiendo 5+−cerrado −0.029/−0.043. Entropía vs xwOBA r=0.035 (35).
- Comando: `python3 mlb/src/mlb_pitch_entropy_month_score_bip.py`
  → `docs/data/mlb_pitch_entropy_month_score.json`.

## Sitio wave 79
- Nuevas páginas `docs/entropia-tasa-switches-posesion.html`,
  `docs/huella-ronda-entrada-rival.html`,
  `docs/caida-sede-neutral-origen.html`, `docs/entropia-mes-marcador.html`
  (+JS), mismo diseño editorial español, barras por radio, tablas
  ordenables, avisos de selección/composición/celda chica/BIP.
- Navegación regenerada en las 310 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 76: `docs/style.css` +
  `docs/common.js`. Notebooks 308-311 (292 total). Borradores
  wave79 sin publicar. README: secciones 308-311 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 79 (todos PASS)
- 4 tests nuevos + suite completa: 312 archivos PASS (paralelo, sin
  FAIL); `node --check` en 311 JS; `python3 scripts/audit_site.py
  --strict`: 310 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18779); 292
  notebooks y 310 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio ni columna de conferencia/división/primetime/weekday/rest/
  viaje/huso; superficie sin dato concentrada en 2026.

## Reproducir wave 79
```bash
python3 football/src/wc2022_pass_entropy_possession_switch_rate.py
python3 tennis/src/atp_style_fingerprint_round_opponent_entry.py
python3 nfl/src/nfl_punt_landing_neutral_origin.py
python3 mlb/src/mlb_pitch_entropy_month_score_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 80 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social, sin datos fabricados. F1: ver bloqueos.

## Pieza 312: entropía por cuota hacia atrás de la posesión (fútbol, StatsBomb)
- Verificación/pivote: 176 pase atrás a nivel pase, 304/308 switches
  conteo/tasa; aquí cuota Δx<0/pases de la posesión (mediana 33.3%),
  bandas 0/(0,25%]/(25,40%]/>40%, heredada por pase. Look-ahead y
  mecánica declarados; periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_backward_share.py`
  → `docs/data/wc2022_pass_entropy_possession_backward_share.json`.
- 68,515 pases, 10,457 posesiones, 25,805 hacia atrás: cuota 0 5.104
  bits (2,867 posesiones, tiro 7.50%), (0,25%] 5.245 (1,290), (25,40%]
  5.234 (2,464), >40% 5.200 (3,836, tiro 14.31%, acierto 87.83%).
  Banda fina (15,30%] 5.259; cuota estricta Δx≤-5 >40% 5.269.

## Pieza 313: huella cuadro × entrada del rival (tenis ATP)
- Verificación/pivote: draw_size 2–128 bandas 221/249; 249 entrada
  propia × cuadro, 309 ronda × entrada rival; aquí pool de cuadro ×
  entrada DEL rival. ≤16 sin Q/WC/LL (3 ausentes), sin filtro de ronda
  (BR entra; 27,055 vs 27,052 de 309). Sackmann CC BY-NC-SA, corte
  2026-05-25.
- Comando: `python3 tennis/src/atp_style_fingerprint_draw_opponent_entry.py`
  → `docs/data/atp_style_draw_opponent_entry.json`.
- Brecha hold rival Q +1.62 pp (24–32), +3.21 (48–64), +2.91 (96–128),
  interacción +1.29; WC +3.44/+3.50/+3.43 plano; LL +3.72 en grande.
  0 celdas chicas en el cruce principal.

## Pieza 314: caída neutral internacional (proxy) × origen (NFL)
- Verificación/pivote: 310 Neutral total (208/26), 302 ventana mañana;
  sin ciudad/país en 372 columnas. Proxy interno: estadio neutral que
  nunca alberga Home en REG 2021–2025 = internacional (197 despejes,
  24 partidos, 10 nombres); estadio que sí alberga Home (EverBank,
  Ford Field) = doméstica (11, 2 reubicados). Mañana <13 ET captura
  21/24 internacionales (180 despejes), pierde 3 nocturnas de América.
  POST sin internacional (Super Bowl doméstica): proxy consistente.
  nflverse CC-BY; sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_international_neutral_origin.py`
  → `docs/data/nfl_punt_landing_international_neutral_origin.json`.
- Intl−Home final: pin −7.45 yd (n=34, chica; caída −0.28, TB −8.59 pp,
  inside-10 +9.89 pp), medio −1.16 (n=88), bombazo −2.67 (n=75);
  interacción bombazo−pin +4.78. 6 celdas chicas.

## Pieza 315: entropía entrada × conteo, BIP (MLB 2026)
- Verificación/pivote: entrada × marcador/bases (255/271), conteo ×
  outs/marcador/bases (243/263/267), mes/día × conteo (291/303);
  entrada × conteo no existía. Fase 1–3/4–6/7–9/10+ × pool de conteo
  (291/303). BIP-only 2026, condicional a contacto.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_count_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_count.json`.
- 123,869 BIP: 2 strikes − temprano +0.124 bits (1–3), +0.068 (4–6),
  +0.001 (7–9), −0.064 (extras); interacción 7+ vs 1–6 −0.097;
  bateador −0.601/−0.604 por mitad. 1/12 celdas chicas; fase × 12
  conteos 15/48 chicas.

## Sitio wave 80
- Nuevas páginas: `docs/entropia-cuota-atras-posesion.html`,
  `docs/huella-cuadro-entrada-rival.html`,
  `docs/caida-internacional-origen.html`,
  `docs/entropia-entrada-conteo.html` (+JS), mismo diseño editorial
  español, barras por radio, tablas ordenables, avisos de
  selección/composición/celda chica/BIP/proxy.
- Navegación regenerada en las 314 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 77: `docs/style.css` +
  `docs/common.js`. Notebooks 312-315 (296 total). Borradores
  wave80 sin publicar. README: secciones 312-315 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 80 (todos PASS)
- 4 tests nuevos + suite completa: 316 archivos PASS (paralelo, sin
  FAIL); `node --check` en 315 JS; `python3 scripts/audit_site.py
  --strict`: 314 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18780); 296
  notebooks y 314 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio ni columna de conferencia/división/primetime/weekday/rest/
  viaje/huso; superficie sin dato concentrada en 2026.

## Reproducir wave 80
```bash
python3 football/src/wc2022_pass_entropy_possession_backward_share.py
python3 tennis/src/atp_style_fingerprint_draw_opponent_entry.py
python3 nfl/src/nfl_punt_landing_international_neutral_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_count_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 81 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social, sin datos fabricados. F1: ver bloqueos.

## Pieza 316: entropía por cuota hacia adelante de la posesión (fútbol, StatsBomb)
- Verificación/pivote: 312 cuota atrás; no es espejo exacto: 608 pases
  laterales Δx=0 (0.89%) y bandas distintas (mediana adelante 66.7%,
  2,792 posesiones al 100% contra 2,867 con cuota atrás 0). Bandas
  <50%/[50,65%)/[65,80%)/≥80%, heredada por pase. Look-ahead y mecánica
  declarados; periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_forward_share.py`
  → `docs/data/wc2022_pass_entropy_possession_forward_share.json`.
- 68,515 pases, 10,457 posesiones, 42,102 hacia adelante: <50% 5.174
  bits (1,645 posesiones, tiro 15.26%), [50,65%) 5.211, [65,80%) 5.256,
  ≥80% 5.195 (acierto 63.98%, xT/pase 0.0035). Banda fina ≥85% 5.130;
  cuota estricta Δx≥5 [65,80%) 5.307; solo 1º pase se invierte (≥80%
  5.058 arriba).

## Pieza 317: huella temporada × entrada del rival (tenis ATP)
- Verificación/pivote: 253 entrada propia × temporada, 297/301/305/309/313
  superficie/nivel/ronda/cuadro × entrada rival; temporada × entrada del
  rival no existía. Pools de 253 (Ene–Mar/Abr–Jun/Jul–Sep/Oct–Dic).
  Sackmann CC BY-NC-SA, corte 2026-05-25.
- Comando: `python3 tennis/src/atp_style_fingerprint_season_opponent_entry.py`
  → `docs/data/atp_style_season_opponent_entry.json`.
- Brecha hold rival Q +1.81 pp (Ene–Mar), +3.01 (Abr–Jun), +2.53
  (Jul–Sep), +2.01 (Oct–Dic), interacción Abr–Jun +1.20; WC +3.65 →
  +1.96 en Oct–Dic (interacción −1.69); LL Oct–Dic +1.31 celda chica
  (n=167). 1 celda chica en el cruce principal.

## Pieza 318: caída internacional de mañana (proxy) × origen (NFL)
- Verificación/pivote: 314 internacional total (197), 302 ventana mañana
  (208); aquí el cruce estadio-proxy × mañana <13 ET: internacional
  mañana 180 despejes/21 partidos contra Home esperado por origen e
  internacional resto 17/3 (nocturnas de América, celda chica declarada,
  no titular). nflverse CC-BY; sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_international_morning_origin.py`
  → `docs/data/nfl_punt_landing_international_morning_origin.json`.
- Mañana−Home final: pin −6.67 yd (n=31, chica; caída −0.33, TB −7.59
  pp, inside-10 +9.73 pp), medio −1.33 (n=83), bombazo −2.78 (n=66,
  caída −2.14); interacción bombazo−pin +3.89. 9 celdas chicas.

## Pieza 319: entropía entrada × outs, BIP (MLB 2026)
- Verificación/pivote: entrada × conteo/marcador/bases (315/255/271),
  outs × conteo/bases/mes/día (243/287/295); entrada × outs no existía.
  Fase 1–3/4–6/7–9/10+ × outs 0/1/2 (outs_when_up). BIP-only 2026,
  condicional a contacto.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_outs_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_outs.json`.
- 123,869 BIP: 2 outs − 0 outs +0.059 bits (1–3), 0.000 (4–6), +0.013
  (7–9), −0.075 (extras, celda chica 430 BIP); 1 out pica temprano
  +0.079; interacción 7+ vs 1–6 −0.020. 1/12 celdas chicas; fase × 12
  conteos 15/48 chicas.

## Sitio wave 81
- Nuevas páginas: `docs/entropia-cuota-adelante-posesion.html`,
  `docs/huella-temporada-entrada-rival.html`,
  `docs/caida-internacional-manana-origen.html`,
  `docs/entropia-entrada-outs.html` (+JS), mismo diseño editorial
  español, barras por radio, tablas ordenables, avisos de
  selección/composición/celda chica/BIP/proxy.
- Navegación regenerada en las 318 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 78: `docs/style.css` +
  `docs/common.js`. Notebooks 316-319 (300 total). Borradores
  wave81 sin publicar. README: secciones 316-319 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 81 (todos PASS)
- 4 tests nuevos + suite completa: 320 archivos PASS (paralelo, sin
  FAIL); `node --check` en 319 JS; `python3 scripts/audit_site.py
  --strict`: 318 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18781); 300
  notebooks y 318 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio ni columna de conferencia/división/primetime/weekday/rest/
  viaje/huso; superficie sin dato concentrada en 2026.

## Reproducir wave 81
```bash
python3 football/src/wc2022_pass_entropy_possession_forward_share.py
python3 tennis/src/atp_style_fingerprint_season_opponent_entry.py
python3 nfl/src/nfl_punt_landing_international_morning_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_outs_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 82 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social, sin datos fabricados. F1: ver bloqueos.

## Pieza 320: entropía por cuota lateral de la posesión (fútbol, StatsBomb)
- Verificación/pivote: 312 cuota atrás, 316 cuota adelante, 180 lateral
  dominante a nivel pase; cuota lateral de la posesión no existía. Lateral
  dominante |Δy|>|Δx| (36,532 pases, 53.32%, mediana de cuota 50.0%),
  bandas <25%/[25,40%)/[40,55%)/≥55%, heredada por pase. No es residuo de
  312+316 (lateral exacto Δx=0: 608). Look-ahead/mecánica; periodo 5 fuera.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_lateral_share.py`
  → `docs/data/wc2022_pass_entropy_possession_lateral_share.json`.
- 68,515 pases, 10,457 posesiones: <25% 5.066 bits (tiro 4.56%),
  [25,40%) 5.177, [40,55%) 5.231 (pico), ≥55% 5.221 (acierto 86.56%,
  tiro 15.67%). Estricta |Δy|>|Δx|+5 ≥55% 5.274; fina <15% 4.967.

## Pieza 321: huella edad propia × entrada del rival (tenis ATP)
- Verificación/pivote: 257 entrada propia × edad propia, 281 entrada
  propia × edad del rival, 317 temporada × entrada rival; edad propia ×
  entrada del rival no existía. Cohortes de 257 (<21/21–24/25–28/29–32/
  33+). Sackmann CC BY-NC-SA, corte 2026-05-25.
- Comando: `python3 tennis/src/atp_style_fingerprint_age_opponent_entry.py`
  → `docs/data/atp_style_age_opponent_entry.json`.
- Brecha hold rival WC +4.22 pp (<21) → +2.76 (29–32), interacción −1.46,
  repunte 33+ +3.38; Q estable +2.06 → +2.52 → +2.22 (interacción +0.16).
  2 celdas chicas (LL <21 n=88, 33+ n=159).

## Pieza 322: caída internacional (proxy) × año, tendencia (NFL)
- Verificación/pivote: 314 internacional total × origen (197), 318 mañana;
  tendencia por año no existía. Proxy estadio-sin-Home, residual contra
  Home esperado por origen, pendiente OLS sin ponderar y ponderada por n,
  pool 2021–22 contra 2024–25, año × origen. nflverse CC-BY; sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_international_year_origin.py`
  → `docs/data/nfl_punt_landing_international_year_origin.json`.
- Final intl−Home por año: +0.09 (2021, n=14), −3.92, −2.97, −3.58, −2.24
  (2025); pendiente ponderada +0.003 yd/año (sin ponderar −0.432, manda
  2021); pool temprano −2.89 contra tardío −2.71 (+0.18). 5 celdas
  anuales y 15 año×origen chicas; pin se da vuelta en 2025 (+7.58, n=10).

## Pieza 323: entropía entrada exacta × bases, BIP (MLB 2026)
- Verificación/pivote: 271 ya era fase (1–3/4–6/7–9/10+) × bases; pivote
  declarado a entrada exacta 1–9 (+extras) × pool vacías/solo 1ª/RISP con
  pendiente por entrada y pools de fase como puente. BIP-only 2026,
  condicional a contacto.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_exact_base_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_exact_base.json`.
- 123,869 BIP: RISP−vacías +0.192 bits (1ª), +0.030 (4ª), +0.022 (7ª),
  +0.102 (9ª), +0.301 extras (vacías n=80, chica); pendiente brecha
  −0.0115 bits/entrada, vacías +0.0077, RISP −0.0039. 2/30 celdas chicas.

## Sitio wave 82
- Nuevas páginas: `docs/entropia-cuota-lateral-posesion.html`,
  `docs/huella-edad-entrada-rival.html`, `docs/caida-internacional-ano.html`,
  `docs/entropia-entrada-exacta-bases.html` (+JS), mismo diseño editorial
  español, barras por radio, tablas ordenables, avisos de
  selección/composición/celda chica/BIP/proxy.
- Navegación regenerada en las 322 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 79: `docs/style.css` +
  `docs/common.js`. Notebooks 320-323 (304 total). Borradores
  wave82 sin publicar. README: secciones 320-323 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 82 (todos PASS)
- 4 tests nuevos + suite completa: 324 archivos PASS (paralelo, sin
  FAIL); `node --check` en 323 JS; `python3 scripts/audit_site.py
  --strict`: 322 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18782); 304
  notebooks y 322 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio ni columna de conferencia/división/primetime/weekday/rest/
  viaje/huso; superficie sin dato concentrada en 2026.

## Reproducir wave 82
```bash
python3 football/src/wc2022_pass_entropy_possession_lateral_share.py
python3 tennis/src/atp_style_fingerprint_age_opponent_entry.py
python3 nfl/src/nfl_punt_landing_international_year_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_base_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 83 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social, sin datos fabricados. F1: ver bloqueos.

## Pieza 324: entropía por cuota diagonal de la posesión (fútbol, StatsBomb)
- Verificación/pivote: 172 diagonal larga a nivel pase, 312/316/320 cuotas
  atrás/adelante/lateral de la posesión; cuota diagonal de la posesión no
  existía. Diagonal 30–60° (0.577≤|Δy|/|Δx|≤1.732; 21,145 pases, 30.86%,
  13,349 adelante, mediana de cuota 27.3%), bandas <15%/[15,30%)/[30,45%)/
  ≥45%, heredada por pase. Look-ahead/mecánica; periodo 5 fuera.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_diagonal_share.py`
  → `docs/data/wc2022_pass_entropy_possession_diagonal_share.json`.
- 68,515 pases, 10,457 posesiones: <15% 5.249 bits (3.34 pases/posesión),
  [15,30%) 5.207 (valle, 10.09 pases/posesión), [30,45%) 5.231, ≥45%
  5.295 (acierto 80.35%). Una U por composición; estrecha 40–50° ≥45%
  cae a 5.181; posesión 5+ ≥45% 5.261 con tiro 15.18%.

## Pieza 325: huella altura propia × entrada del rival (tenis ATP)
- Verificación/pivote: 261 entrada propia × altura propia, 285 entrada
  propia × altura del rival, 321 edad propia × entrada rival; altura
  propia × entrada del rival no existía. Cohortes de 193/261
  (<180/180–185/186–190/191–195/196+ cm); 419 perspectivas sin altura
  excluidas. Sackmann CC BY-NC-SA, corte 2026-05-25.
- Comando: `python3 tennis/src/atp_style_fingerprint_height_opponent_entry.py`
  → `docs/data/atp_style_height_opponent_entry.json`.
- Brecha hold rival WC +4.78 pp (<180) → +3.03 (196+), interacción −1.75;
  Q +2.92 → +1.99 (interacción −0.93); LL ruidoso (+3.17 → +3.77).
  Hold directa 73.45% → 83.98%. 3 celdas chicas (LL extremos).

## Pieza 326: caída internacional (proxy) × pool de estadio (NFL)
- Verificación/pivote: 314 internacional total × origen (197), 318 mañana,
  322 tendencia por año; pool por estadio no existía. Pools por tamaño sin
  mapa externo contra Home esperado por origen; pool × origen, cada
  estadio y dejar-fuera-Tottenham. nflverse CC-BY; sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_international_stadium_pool_origin.py`
  → `docs/data/nfl_punt_landing_international_stadium_pool_origin.json`.
- Final intl−Home: Tottenham −2.07 yd (n=87, 10 partidos, 44.16%),
  Wembley −4.05 (36), Frankfurt −0.77 (22; caída −2.97, TB 13.64%),
  resto pool −4.09 (52, 7 estadios; caída +0.12). Sin Tottenham −3.41.
  4 pools y 12 celdas pool×origen chicas.

## Pieza 327: entropía entrada exacta × outs, BIP (MLB 2026)
- Verificación/pivote: 319 ya era fase (1–3/4–6/7–9/10+) × outs y 323
  entrada exacta × bases; pivote declarado a entrada exacta 1–9
  (+extras) × outs con pendiente por entrada y pools de fase como
  puente. BIP-only 2026, condicional a contacto.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_exact_outs_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_exact_outs.json`.
- 123,869 BIP: 2 outs−0 outs +0.143 bits (1ª), +0.033 (2ª), −0.008 (4ª),
  −0.006 (9ª), −0.075 extras (2 outs n=430, chica); pendiente brecha
  −0.0106 bits/entrada, 0 outs +0.0118 (atípico 1ª: 2.666). 1/30 celdas
  chicas.

## Sitio wave 83
- Nuevas páginas: `docs/entropia-cuota-diagonal-posesion.html`,
  `docs/huella-altura-entrada-rival.html`,
  `docs/caida-internacional-estadio.html`,
  `docs/entropia-entrada-exacta-outs.html` (+JS), mismo diseño editorial
  español, barras por radio, tablas ordenables, avisos de
  selección/composición/celda chica/BIP/proxy.
- Navegación regenerada en las 326 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 80: `docs/style.css` +
  `docs/common.js`. Notebooks 324-327 (308 total). Borradores
  wave83 sin publicar. README: secciones 324-327 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 83 (todos PASS)
- 4 tests nuevos + suite completa: 328 archivos (paralelo; el único FAIL
  inicial fue test_site_audit por aria-current de las páginas clonadas,
  corregido y re-ejecutado PASS); `node --check` en 327 JS;
  `python3 scripts/audit_site.py --strict`: 326 páginas, 0 errores,
  0 avisos; servidor local HTTP 200 en index + 4 páginas + 4 JS + 4 JSON
  nuevos (puerto 18783); 308 notebooks y 326 JSON válidos. Cifras duras
  del HTML contrastadas contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio ni columna de conferencia/división/primetime/weekday/rest/
  viaje/huso; superficie sin dato concentrada en 2026.

## Reproducir wave 83
```bash
python3 football/src/wc2022_pass_entropy_possession_diagonal_share.py
python3 tennis/src/atp_style_fingerprint_height_opponent_entry.py
python3 nfl/src/nfl_punt_landing_international_stadium_pool_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_outs_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 84 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social, sin datos fabricados. F1: ver bloqueos.

## Pieza 328: entropía por cuota larga de la posesión (fútbol, StatsBomb)
- Verificación/pivote: longitud 30+ a nivel pase ya existía (12,774 pases,
  9,586 hacia adelante) y 312/316/320/324 cuotas atrás/adelante/lateral/
  diagonal de la posesión; cuota larga (30+ entre pases de la posesión,
  mediana 17.65%) no existía. Bandas 0/(0,20%]/(20,40%]/>40%, heredada.
  Look-ahead/mecánica; periodo 5 fuera.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_long_share.py`
  → `docs/data/wc2022_pass_entropy_possession_long_share.json`.
- 68,515 pases, 10,457 posesiones: 0 = 4.752 bits (3,318 posesiones),
  (0,20%] 5.154 (tiro 14.33%), (20,40%] 5.416, >40% 5.588 (acierto
  59.72%, 2.59 pases/posesión). Rampa +0.836; umbral 25+ 4.545→5.575;
  banda fina (25,50%] pica 5.512 y >50% baja a 5.433.

## Pieza 329: huella mano propia × entrada del rival (tenis ATP)
- Verificación/pivote: entrada propia × mano propia, entrada propia × mano
  del rival y 321/325 edad/altura propia × entrada rival ya existían; mano
  propia × entrada del rival no. 299 perspectivas sin mano excluidas.
  Sackmann CC BY-NC-SA, corte 2026-05-25.
- Comando: `python3 tennis/src/atp_style_fingerprint_hand_opponent_entry.py`
  → `docs/data/atp_style_hand_opponent_entry.json`.
- Brecha hold rival WC +3.01 pp zurdo → +3.59 diestro (interacción −0.58);
  Q +2.21 → +2.35 (−0.14); LL zurdo +4.05 (n=181, única celda chica).
  Hold directa 78.26% zurdo contra 78.95% diestro.

## Pieza 330: caída internacional (proxy) × designado × origen (NFL)
- Verificación/pivote: 306 designado total × origen, 314 internacional
  total × origen, 326 pool de estadio; el cruce intl × designado × origen
  con diferencia-en-diferencias contra el designado equivalente en Home no
  existía como pieza (solo sensibilidad sin contraste Home). nflverse
  CC-BY; sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_international_designated_origin.py`
  → `docs/data/nfl_punt_landing_international_designated_origin.json`.
- Final intl−Home: local designado −1.92 yd (n=94), visitante designado
  −3.65 (n=103), DiD −1.73; por origen pin −2.44, medio −1.65, bombazo
  −1.71. DiD de caída solo −0.26 (pierde en retorno/touchback). 6 celdas
  intl designado × origen chicas.

## Pieza 331: entropía entrada exacta × pool de marcador, BIP (MLB 2026)
- Verificación/pivote: 255 ya era fase (1–3/4–6/7–9/10+) × marcador y
  323/327 entrada exacta × bases/outs; pivote declarado a entrada exacta
  1–9 (+extras) × pool de marcador con pendiente por entrada y pools de
  fase como puente. BIP-only 2026, condicional a contacto.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_exact_score_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_exact_score.json`.
- 123,869 BIP: ganando 5+−cerrado −0.005 bits (1ª), −0.038 (6ª), +0.433
  (8ª), +0.430 (9ª; EP 13.64%, jugador de posición); perdiendo 5+ nunca se
  abre (+0.035 en 9ª). Pendiente ganando 5+ +0.0462 contra cerrado
  −0.0094. 9/50 celdas chicas.

## Sitio wave 84
- Nuevas páginas: `docs/entropia-cuota-larga-posesion.html`,
  `docs/huella-mano-entrada-rival.html`,
  `docs/caida-internacional-designado-origen.html`,
  `docs/entropia-entrada-exacta-marcador.html` (+JS), mismo diseño editorial
  español, barras por radio, tablas ordenables, avisos de
  selección/composición/celda chica/BIP/proxy.
- Navegación regenerada en las 330 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 81: `docs/style.css` +
  `docs/common.js`. Notebooks 328-331 (312 total). Borradores
  wave84 sin publicar. README: secciones 328-331 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 84 (todos PASS)
- 4 tests nuevos + suite completa: 332 archivos PASS (paralelo, sin
  FAIL); `node --check` en 331 JS; `python3 scripts/audit_site.py
  --strict`: 330 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18784); 312
  notebooks y 330 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio ni columna de conferencia/división/primetime/weekday/rest/
  viaje/huso; superficie sin dato concentrada en 2026.

## Reproducir wave 84
```bash
python3 football/src/wc2022_pass_entropy_possession_long_share.py
python3 tennis/src/atp_style_fingerprint_hand_opponent_entry.py
python3 nfl/src/nfl_punt_landing_international_designated_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_score_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 85 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social, sin datos fabricados. F1: ver bloqueos.

## Pieza 332: entropía por cuota corta de la posesión (fútbol, StatsBomb)
- Verificación/pivote: bandas de longitud a nivel pase y 312/316/320/324/328
  cuotas atrás/adelante/lateral/diagonal/larga de la posesión; cuota corta
  (<10, 12,598 pases, mediana de cuota 11.11%) no existía. Bandas
  <20%/[20,35%)/[35,50%)/≥50%, heredada por pase. Look-ahead/mecánica;
  periodo 5 fuera.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_short_share.py`
  → `docs/data/wc2022_pass_entropy_possession_short_share.json`.
- 68,515 pases, 10,457 posesiones: <20% 5.345 bits, [20,35%) 5.162,
  [35,50%) 4.994 (tiro 16.41%, el mayor), ≥50% 4.502 (acierto 73.93%,
  3.29 pases/posesión). Rampa −0.843, espejo de la larga (328); umbral <8
  5.304→4.300; cuota media vs entropía r=−0.977 (bandas finas).

## Pieza 333: huella entrada propia × mano del rival × superficie (tenis ATP)
- Verificación/pivote: entrada propia × mano del rival ya era la pieza 289
  (duplicado verificado, no se repitió); pivote al cruce triple con
  superficie (dura/arcilla/hierba), brecha contra directa contra la misma
  mano en la misma superficie, 289 como puente. 7/24 celdas chicas.
  Sackmann CC BY-NC-SA, corte 2026-05-25.
- Comando: `python3 tennis/src/atp_style_fingerprint_entry_opponent_hand_surface.py`
  → `docs/data/atp_style_entry_opponent_hand_surface.json`.
- 27,055 partidos: WC contra zurdo −5.14 pp en dura (n=225, interacción
  −2.22) contra −3.55 en arcilla (n=164 chica, +0.02); Q −4.41 dura
  (−1.30), −2.56 arcilla (+0.70). Hierba/LL celdas chicas declaradas.

## Pieza 334: caída internacional × fase de semana × origen (NFL, nflverse)
- Verificación/pivote: fase de semana × origen total y 314/318/322/326/330
  internacional total/mañana/año/estadio/designado; internacional × fase
  (temprana 1–6/media 7–12/tardía 13–18) × origen no existía. Cobertura:
  intl solo semanas 1–11, fase tardía ausente declarada. 6 celdas intl
  fase × origen chicas; sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_international_week_phase_origin.py`
  → `docs/data/nfl_punt_landing_international_week_phase_origin.json`.
- 197 despejes intl, 24 partidos: temprana −2.68 yd contra Home de la
  misma fase (n=110), media −2.98 (n=87), DiD −0.30 (caída DiD −0.68).
  Pin media −13.67 (n=14, touchback −17.51 pp) celda chica; ventanas
  finas en U: 1–4 −5.16, 5–6 −1.43, 7–9 −1.58, 10–12 −4.27 yd.

## Pieza 335: entropía entrada exacta × pool de conteo, BIP (MLB, Statcast)
- Verificación/pivote: 315 fase de entrada × conteo (exacta solo
  sensibilidad) y 323/327/331 entrada exacta × bases/outs/marcador;
  entrada exacta 1–9 × pool de conteo como primaria no existía. Pool
  2 strikes/bateador/temprano-neutro, BIP-condicional declarado.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_exact_count_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_exact_count.json`.
- 123,869 BIP: 2 strikes−temprano +0.191 bits (1ª), +0.020 (4ª), −0.018
  (8ª), −0.056 (9ª), pendiente de brecha −0.0225 bits/entrada; bateador
  −0.587→−0.629 constante. 1/30 celdas chicas (extras bateador, 79 BIP).

## Sitio wave 85
- Nuevas páginas: `docs/entropia-cuota-corta-posesion.html`,
  `docs/huella-entrada-mano-rival-superficie.html`,
  `docs/caida-internacional-fase-origen.html`,
  `docs/entropia-entrada-exacta-conteo.html` (+JS), mismo diseño editorial
  español, barras por radio, tablas ordenables, avisos de
  selección/composición/celda chica/BIP/proxy/ausencia.
- Navegación regenerada en las 334 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 82: `docs/style.css` +
  `docs/common.js`. Notebooks 332-335 (316 total). Borradores
  wave85 sin publicar. README: secciones 332-335 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 85 (todos PASS)
- 4 tests nuevos + suite completa: 336 archivos PASS (paralelo, sin
  FAIL); `node --check` en 335 JS; `python3 scripts/audit_site.py
  --strict`: 334 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en index + 4 páginas + 4 JS + 4 JSON nuevos (puerto 18785); 316
  notebooks y 334 JSON válidos. Cifras duras del HTML contrastadas
  contra los JSON.

## Bloqueos (sin cambio)
- F1: credenciales sin inyectar, cero números. NBA: red. Odds:
  términos no aclarados. MLB: BIP-only y solo 2026 (sin whiffs ni
  secuencia; sin campo día/noche). Tenis: espejo CC BY-NC-SA corte
  2026-05-25, agregados, sin venue/indoor/altitud/sede ni velocidad.
  StatsBomb no comercial, periodo 5 excluido. nflverse CC-BY, sin hang
  time/cobertura/separación ni lesiones, sin altitud/coordenadas de
  estadio ni columna de conferencia/división/primetime/weekday/rest/
  viaje/huso; superficie sin dato concentrada en 2026.

## Reproducir wave 85
```bash
python3 football/src/wc2022_pass_entropy_possession_short_share.py
python3 tennis/src/atp_style_fingerprint_entry_opponent_hand_surface.py
python3 nfl/src/nfl_punt_landing_international_week_phase_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_count_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 86 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social, sin datos fabricados. F1: ver bloqueos.

## Pieza 336: entropía por cuota media de la posesión (fútbol, StatsBomb)
- Verificación/pivote: 328 cuota larga (30+) y 332 cuota corta (<10) de la
  posesión, igual que 312/316/320/324; cuota media (10–<30, 43,143 pases,
  mediana de cuota 60.00%) no existía como pieza: es el residuo
  1−corta−larga, declarado, con bandas propias
  <35%/[35,55%)/[55,75%)/≥75%. Look-ahead/mecánica; periodo 5 fuera.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_medium_share.py`
  → `docs/data/wc2022_pass_entropy_possession_medium_share.json`.
- 68,515 pases, 10,457 posesiones: <35% 5.277 bits (acierto 61.95%),
  [35,55%) 5.309 (pico), [55,75%) 5.229 (tiro 12.85%, el mayor), ≥75%
  5.135 (acierto 87.15%). U invertida; media estrecha 12–<25
  5.303→5.085; cuota media vs entropía r=−0.546 (bandas finas).

## Pieza 337: huella entrada del rival × mano del rival (tenis ATP)
- Verificación/pivote: 289 entrada propia × mano del rival, 329 mano
  propia × entrada del rival y 333 entrada propia × mano del rival ×
  superficie; el cruce con ambos atributos del rival no existía. Brecha
  contra rival directa de la misma mano. 1/8 celdas chicas (LL zurdo
  n=131), 7/24 en sensibilidad por superficie. Sackmann CC BY-NC-SA,
  corte 2026-05-25.
- Comando: `python3 tennis/src/atp_style_fingerprint_opponent_entry_opponent_hand.py`
  → `docs/data/atp_style_opponent_entry_opponent_hand.json`.
- 27,055 partidos: contra Q zurdo +1.14 pp de hold contra +2.58 diestro
  (interacción −1.44; dura −1.54, arcilla −1.89); WC +3.01 contra +3.62
  (−0.61; dura +0.01). LL zurdo +4.08 con n=131, celda chica declarada.

## Pieza 338: caída internacional × descanso × origen (NFL, nflverse)
- Verificación/pivote: descanso × origen total y 314/318/322/326/330/334
  internacional total/mañana/año/estadio/designado/fase; internacional ×
  descanso (corto ≤6/normal 7/largo 8–13/bye+ 14+ días desde el partido
  anterior del posteam, proxy de game_date) × origen no existía. Sin
  anterior en la misma temporada excluido y contado (752 despejes).
  Celdas intl chicas/ausentes declaradas; sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_international_rest_origin.py`
  → `docs/data/nfl_punt_landing_international_rest_origin.json`.
- 188 despejes intl con anterior, 22 partidos: 180 con 7 días exactos
  (21 partidos) y −2.88 yd contra Home del mismo descanso (pin −6.48,
  n=31); 8 con 8 días (1 partido, +1.88, celda chica, DiD +4.76 no
  interpretado); corto y bye+ ausentes, no cero.

## Pieza 339: entropía triple entrada exacta × bases × outs, BIP (MLB)
- Verificación/pivote: 323 entrada exacta × bases y 327 entrada exacta ×
  outs; el triple entrada exacta 1–9 (+extras) × pool de bases
  (vacías/solo 1ª/RISP) × outs (0/1/2) como primaria no existía.
  BIP-condicional declarado; pools de fase y pares como puente.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_exact_base_outs_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_exact_base_outs.json`.
- 123,869 BIP, 90 celdas, 10 chicas: brecha RISP−vacías +0.332 bits en
  la 1ª con 0 outs, +0.080 con 1 out, +0.116 con 2 outs (interacción
  −0.216), plana en la 9ª (+0.093/+0.126/+0.088); pendiente de brecha
  0 outs −0.0225 bits/entrada, interacción +0.0163; extras +0.44
  (ghost runner).

## Sitio wave 86
- Nuevas páginas: `docs/entropia-cuota-media-posesion.html`,
  `docs/huella-entrada-rival-mano-rival.html`,
  `docs/caida-internacional-descanso-origen.html`,
  `docs/entropia-entrada-exacta-bases-outs.html` (+JS), mismo diseño
  editorial español, barras por radio, tablas ordenables, avisos de
  selección/composición/celda chica/BIP/proxy/ausencia.
- Navegación regenerada en las 338 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Polish round 83: `docs/style.css` +
  `docs/common.js`. Notebooks 336-339 (320 total). Borradores
  wave86 sin publicar. README: secciones 336-339 + reproducir.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 86 (todos PASS)
- 4 tests nuevos + suite completa: 340 archivos PASS, 0 FAIL;
  `node --check` en 339 JS, 0 FAIL; `python3 scripts/audit_site.py
  --strict`: 338 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en `/`, las 4 páginas nuevas y sus 4 JSON.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 86
```bash
python3 football/src/wc2022_pass_entropy_possession_medium_share.py
python3 tennis/src/atp_style_fingerprint_opponent_entry_opponent_hand.py
python3 nfl/src/nfl_punt_landing_international_rest_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_base_outs_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 340: entropía por varianza de longitud de la posesión (fútbol)
- Verificación/pivote: 328/332/336 cuotas larga/corta/media y 312/316/320/324
  otras cuotas; la varianza poblacional de pass.length por posesión
  (dispersión) no existía. Bandas <25/[25,75)/[75,150)/≥150; posesión de
  1 pase = varianza 0 declarada con sensibilidad sin ellas; look-ahead.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_length_variance.py`
  → `docs/data/wc2022_pass_entropy_possession_length_variance.json`.
- 68,515 pases, 10,457 posesiones: 4.924 → 5.012 → 5.200 → 5.448 bits
  (+0.524); tiro pica en [75,150) con 15.21% y baja a 9.83% en ≥150;
  banda fina ≥250 = 5.515; sin 1 pase, baja = 4.652.

## Pieza 341: huella entrada propia × superficie × entrada del rival (tenis)
- Verificación/pivote: entrada del rival × superficie YA existía y 337 traía
  entrada rival × mano rival × superficie como sensibilidad; pivote al
  triple entrada propia × superficie × entrada del rival como primaria.
  48 celdas, 28 chicas (<200) marcadas, 0 ausentes; corte 2026-05-25.
- Comando: `python3 tennis/src/atp_style_fingerprint_own_entry_surface_opponent_entry.py`
  → `docs/data/atp_style_own_entry_surface_opponent_entry.json`.
- 27,038 partidos: directa contra WC +4.79 pp de hold en arcilla, +3.74
  dura, +1.05 hierba (interacción hierba−dura −2.69); contra Q estable
  (+2.73/+2.47/+3.37); propio LL en dura −5.68 pp contra directa.

## Pieza 342: caída internacional × techo × origen (NFL, nflverse)
- Verificación/pivote: techo × origen total y 314/318/322/326/330/334/338
  internacional total/mañana/año/estadio/designado/fase/descanso;
  internacional × techo (roof) × origen no existía. Celdas chicas/ausentes
  declaradas; sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_international_roof_origin.py`
  → `docs/data/nfl_punt_landing_international_roof_origin.json`.
- 197 despejes intl, 24 partidos: 185 outdoors (22 partidos) −3.41 yd
  contra Home outdoors, pin −7.62 (n=32); cerrado 7 y domo 5 (1 partido
  cada uno, DiD no interpretado); open ausente, no cero.

## Pieza 343: entropía triple entrada exacta × marcador × outs, BIP (MLB)
- Verificación/pivote: 331 entrada exacta × marcador, 327 entrada exacta ×
  outs y 339 triple con bases; el triple con marcador como primaria no
  existía. BIP-condicional declarado; pools de fase y pares como puente;
  pendiente 0 outs contaminada por 1ª entrada n=2, no titularizada.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_exact_score_outs_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_exact_score_outs.json`.
- 123,869 BIP, 149 celdas, 62 chicas, 1 ausente: 7–9 ganando 5+ brecha
  +0.336/+0.354/+0.353 bits por outs (interacción +0.017); perdiendo 5+
  plana (−0.048/+0.046/+0.009); temprano sin apertura.

## Sitio wave 87 + polish round 84 (interactivo/visual, humanizado)
- Nuevas páginas: `docs/entropia-varianza-longitud-posesion.html`,
  `docs/huella-entrada-superficie-entrada-rival.html`,
  `docs/caida-internacional-techo-origen.html`,
  `docs/entropia-entrada-exacta-marcador-outs.html` (+JS), mismo diseño
  editorial español, barras por radio, tablas ordenables, avisos de
  selección/composición/celda chica/BIP/proxy/ausencia.
- Navegación regenerada en las 342 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`. Notebooks 340-343 (324 total). Borradores wave87
  sin publicar. README: secciones 340-343 + reproducir.
- Polish mayor (steer Eduardo, Impeccable, sin gradientes morados):
  hero en index con contadores animados (342/324/344/5, cifras reales del
  repo) y ticker de titulares reales con pausa; catálogo buscable (tecla
  /), filtrable por deporte y mínimo de cifras, ordenable, con sparklines
  de las cifras ya publicadas en cada tarjeta (lazy); visual lead en cada
  página (idea en una frase desde el veredicto + diagrama de cifras clave
  con números grandes); metodología plegable («Cómo lo calculé y qué no
  dice esto»); tema claro/oscuro persistente; nav fija + progreso de
  lectura; reveals al scroll y barras animadas; tooltip que sigue al
  cursor/foco; filtro de barras por magnitud; pasar vistas en reproducción
  con pausa; descargas CSV de tabla y PNG del gráfico desde el DOM;
  favicon editorial; fuentes/licencias en el footer de las 342 páginas;
  móvil, teclado y prefers-reduced-motion respetados.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera muletillas
  (búsqueda de «cabe destacar/sin duda/en resumen…» en 342 páginas: cero)
  y contrastes escenificados en el copy nuevo; cifras, fechas, fuentes y
  disclaimers sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 87 (todos PASS)
- 4 tests nuevos + suite completa: 344 archivos PASS, 0 FAIL;
  `node --check` en 343 JS, 0 FAIL; `python3 scripts/audit_site.py
  --strict`: 342 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en `/`, las 4 páginas nuevas, sus 4 JSON, favicon, common.js y style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 87
```bash
python3 football/src/wc2022_pass_entropy_possession_length_variance.py
python3 tennis/src/atp_style_fingerprint_own_entry_surface_opponent_entry.py
python3 nfl/src/nfl_punt_landing_international_roof_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_score_outs_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 88 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social, sin datos fabricados. F1: ver bloqueos.

## Pieza 344: entropía por longitud media de la posesión (fútbol)
- Verificación/pivote: 328/332/336 cuotas larga/corta/media, 340 varianza
  (dispersión) y 312/316/320/324 otras cuotas; la media de pass.length por
  posesión (nivel) no existía. Bandas <14/[14,19)/[19,25)/≥25 (mediana
  21.08). Look-ahead/mecánica; periodo 5 fuera.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_length_mean.py`
  → `docs/data/wc2022_pass_entropy_possession_length_mean.json`.
- 68,515 pases, 10,457 posesiones: 4.363 → 5.004 → 5.264 → 5.612 bits
  (+1.249); acierto ≥25 68.31% contra 87.02% en [14,19); tiro pica en el
  medio (13.52%/13.46%); fina ≥27 = 5.634; sin 1 pase, 4.377 → 5.609.

## Pieza 345: huella entrada propia × superficie × mano propia (tenis)
- Verificación/pivote: «entrada propia × superficie del rival» es
  duplicado (la superficie es del partido, igual para ambos; 237 entrada
  propia × superficie, 301 superficie × entrada rival, 341/333 triples
  con superficie); pivote al triple con mano propia. 7/24 celdas chicas,
  0 ausentes; sin mano excluido y contado (210). Corte 2026-05-25.
- Comando: `python3 tennis/src/atp_style_fingerprint_own_entry_surface_own_hand.py`
  → `docs/data/atp_style_own_entry_surface_own_hand.json`.
- 26,888 partidos: Q zurdo −1.57 pp de hold en dura y −2.85 en arcilla
  contra Q diestro −3.57/−3.25; WC zurdo −5.11 en dura contra WC diestro
  −2.92. Q zurdo en hierba +0.52 con n=87, celda chica no titularizada.

## Pieza 346: caída internacional × superficie × origen (NFL)
- Verificación/pivote: superficie × origen total y 314/318/322/326/330/
  334/338/342 internacional total/mañana/año/estadio/designado/fase/
  descanso/techo; internacional × superficie (grass/artificial/sin dato)
  × origen no existía. Sin dato declarado, no imputado; celdas chicas/
  ausentes declaradas; sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_international_surface_origin.py`
  → `docs/data/nfl_punt_landing_international_surface_origin.json`.
- 197 despejes intl, 24 partidos: grass 110 (13 partidos) −1.66 yd contra
  Home grass, pin −3.84 (n=21); sin dato 87 (11 partidos) −5.85, leído
  como faltante y no como piso (DiD −4.19 no interpretado como efecto);
  artificial ausente, no cero.

## Pieza 347: entropía triple entrada exacta × bases × marcador, BIP (MLB)
- Verificación/pivote: 323 entrada exacta × bases, 331 entrada exacta ×
  marcador, 339 triple con outs y 343 triple marcador × outs; el triple
  con bases × marcador como primaria no existía. BIP-condicional
  declarado; pools de fase y pares como puente; pendientes sin
  titularizar por celdas tempranas mínimas.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_exact_base_score_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_exact_base_score.json`.
- 123,869 BIP, 148 celdas, 69 chicas, 2 ausentes: 7–9 ganando 5+ brecha
  +0.316/+0.304/+0.409 bits por bases (interacción +0.093), temprano
  −0.155; RISP−vacías 7–9: cerrado −0.012, ganando 5+ +0.081.

## Sitio wave 88 + polish round 85
- Nuevas páginas: `docs/entropia-media-longitud-posesion.html`,
  `docs/huella-entrada-superficie-mano-propia.html`,
  `docs/caida-internacional-superficie-origen.html`,
  `docs/entropia-entrada-exacta-bases-marcador.html` (+JS), mismo diseño
  editorial español, barras por radio, tablas ordenables, avisos de
  selección/composición/celda chica/BIP/proxy/ausencia.
- Navegación regenerada en las 346 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`; hero actualizado a 346/328/348 con ticker de
  titulares reales de la wave. Notebooks 344-347 (328 total). Borradores
  wave88 sin publicar. README: secciones 344-347 + reproducir.
- Polish 85: se mantiene el estándar de la 84 (hero con contadores y
  ticker, catálogo buscable/filtrable/ordenable con sparklines de las
  cifras de cada tarjeta, visual lead con idea en una frase y diagrama
  de cifras clave con números grandes, metodología plegable, tema
  claro/oscuro persistente, nav fija + progreso de lectura, reveals,
  tooltip, filtro de barras, pasar vistas, descargas CSV/PNG, favicon,
  fuentes/licencias en el footer) y se añade botón «↑ Arriba» tras
  lectura larga (`docs/common.js` + `docs/style.css`), con foco
  visible, móvil y prefers-reduced-motion.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas: cero) y contrastes
  escenificados en el copy nuevo; cifras, fechas, fuentes y disclaimers
  sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 88 (todos PASS)
- 4 tests nuevos + suite completa: 348 archivos PASS, 0 FAIL;
  `node --check` en 347 JS, 0 FAIL; `python3 scripts/audit_site.py
  --strict`: 346 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en `/`, las 4 páginas nuevas, sus 4 JSON, favicon, common.js y style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 88
```bash
python3 football/src/wc2022_pass_entropy_possession_length_mean.py
python3 tennis/src/atp_style_fingerprint_own_entry_surface_own_hand.py
python3 nfl/src/nfl_punt_landing_international_surface_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_base_score_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

# AUDIT, Wave 89 (2026-12-13)

Todo local; sin push (lo hace el coordinador una vez). Sin gasto, sin
publicación social, sin datos fabricados. F1: ver bloqueos.

## Pieza 348: entropía por longitud mediana de la posesión (fútbol)
- Verificación/pivote: 344 media, 340 varianza, 328/332/336 cuotas; la
  mediana por posesión (centro robusto) no existía. Bandas <13/[13,18)/
  [18,24)/≥24 (mediana de medianas 18.63). Look-ahead/mecánica; periodo 5
  fuera.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_length_median.py`
  → `docs/data/wc2022_pass_entropy_possession_length_median.json`.
- 68,515 pases, 10,457 posesiones: 4.718 → 5.124 → 5.304 → 5.593 bits
  (+0.875; media +1.249); acierto ≥24 65.69% contra 86.29% en [13,18);
  tiro pica en [13,18) (12.90%); fina ≥25 = 5.600; sin 1 pase,
  4.733 → 5.602.

## Pieza 349: huella entrada propia × superficie × edad del rival (tenis)
- Verificación/pivote: «entrada propia × superficie × mano del rival» YA
  era la 333 (duplicado verificado); pivote al triple con cohorte de edad
  del rival (<25/25–29/30+). 12/36 celdas chicas, 0 ausentes; sin edad
  excluido y contado (14). Corte 2026-05-25.
- Comando: `python3 tennis/src/atp_style_fingerprint_own_entry_surface_opponent_age.py`
  → `docs/data/atp_style_own_entry_surface_opponent_age.json`.
- 27,036 partidos: Q en dura −2.97 pp de hold contra rival <25 y −3.48
  ante 30+; WC en arcilla −3.57 contra jóvenes y −3.21 ante 30+; directa
  contra <25 cuesta −0.76 en dura y −1.03 en arcilla contra 30+.

## Pieza 350: caída internacional × clima-texto × origen (NFL)
- Verificación/pivote: precipitación-texto × origen total y 314–346
  internacional total/mañana/año/estadio/designado/fase/descanso/techo/
  superficie ya existían; internacional × condición del texto `weather`
  × origen no existía. Amenaza no es precipitación; celdas chicas/ausentes
  declaradas; sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_international_weather_text_origin.py`
  → `docs/data/nfl_punt_landing_international_weather_text_origin.json`.
- 197 despejes intl, 24 partidos: seco 154 (18 partidos) −2.81 yd contra
  Home seco; lluvia 31 (3 partidos) −3.07, DiD lluvia−seco −0.26 (caída
  +0.83); sin condición 12 (faltante); nieve/niebla/amenaza ausentes.
  Pin con lluvia −16.07 con n=4, no titularizado.

## Pieza 351: entropía triple entrada exacta × conteo × outs, BIP (MLB)
- Verificación/pivote: 335 entrada exacta × conteo, 327 entrada exacta ×
  outs, 339/343/347 triples con bases/marcador; el triple conteo × outs
  no existía. BIP-condicional declarado; pools de fase y pares como
  puente; extras mínimos sin titularizar.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_exact_count_outs_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_exact_count_outs.json`.
- 123,869 BIP, 90 celdas, 36 chicas, 0 ausentes: brecha 2 strikes −
  temprano en 1–3 +0.178 bits con 0 outs y +0.093 con 2 (interacción
  −0.085), en 7–9 +0.051/−0.039 (−0.090); bateador 2−0 outs +0.317 en 4–6.

## Sitio wave 89 + polish round 86 + carpeta madre por deporte
- Nuevas páginas: `docs/entropia-mediana-longitud-posesion.html`,
  `docs/huella-entrada-superficie-edad-rival.html`,
  `docs/caida-internacional-clima-texto-origen.html`,
  `docs/entropia-entrada-exacta-conteo-outs.html` (+JS), mismo diseño
  editorial español, barras por radio, tablas ordenables, avisos de
  selección/composición/celda chica/BIP/proxy/ausencia.
- Reestructura carpeta madre (steer Eduardo 09:58 CST): monorepo con
  sub-proyecto por deporte (football/nfl/mlb/tennis/f1/nba, cada uno con
  README propio; f1/nba ya existían) y landing/catálogo por sección en el
  sitio: `docs/seccion-futbol.html` (89 enlaces), `seccion-nfl.html` (88),
  `seccion-mlb.html` (85), `seccion-tenis.html` (87), `seccion-f1.html`
  (1, método) y `seccion-nba.html` (0, bloqueado declarado). Enlace
  «★ Sección …» al frente de cada grupo de la navegación en las 356
  páginas (grupo NBA nuevo) y fila de secciones en el hero del index.
  README madre con tabla de estructura. **URLs preservadas:** ninguna
  página publicada se movió ni se borró (sin borrados en git status; las
  4 HTML trackeadas siguen presentes); las landings solo enlazan.
- Navegación regenerada en las 356 páginas (grafo completo) y 4 tarjetas
  en `docs/index.html`; hero actualizado a 350/332/352 con ticker de
  titulares reales de la wave. Notebooks 348-351 (332 total). Borradores
  wave89 sin publicar. README: estructura + secciones 348-351 + reproducir.
- Polish 86: se mantiene el estándar de la 85 (hero con contadores y
  ticker, catálogo buscable/filtrable/ordenable con sparklines, visual
  lead con idea en una frase y cifras grandes, metodología plegable, tema
  claro/oscuro persistente, nav fija + progreso de lectura, reveals,
  tooltip, filtro de barras, pasar vistas, descargas CSV/PNG, botón
  «↑ Arriba», favicon, fuentes/licencias en el footer) y se añade botón
  «Copiar enlace» junto a la dateline de cada análisis (`docs/common.js`
  + `docs/style.css`), con aviso aria-live, fallback sin clipboard,
  foco visible y oculto en impresión.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas y las 6 landings: cero) y
  contrastes escenificados en el copy nuevo; cifras, fechas, fuentes y
  disclaimers sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 89 (todos PASS)
- 4 tests nuevos + suite completa: 352 archivos PASS, 0 FAIL;
  `node --check` en 351 JS, 0 FAIL; `python3 scripts/audit_site.py
  --strict`: 356 páginas, 0 errores, 0 avisos; servidor local HTTP 200
  en `/`, las 4 páginas nuevas, las 6 landings de sección, sus 4 JSON,
  favicon, common.js y style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 89
```bash
python3 football/src/wc2022_pass_entropy_possession_length_median.py
python3 tennis/src/atp_style_fingerprint_own_entry_surface_opponent_age.py
python3 nfl/src/nfl_punt_landing_international_weather_text_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_count_outs_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

# AUDIT, Wave 90 (2026-12-13)

## Pieza 352: entropía por longitud máxima de la posesión (fútbol)
- Verificación/pivote: 348 mediana, 344 media, 340 varianza y 328/332/336
  cuotas ya existían; el máximo de pass.length por posesión no existía.
  Look-ahead/mecánica del extremo declarados; periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_length_max.py`
  → `docs/data/wc2022_pass_entropy_possession_length_max.json`.
- 68,515 pases, 10,457 posesiones: máximo <25 4.545 bits, [25,40) 5.067,
  [40,55) 5.298, ≥55 5.467 (+0.922); tiro pica en [25,40) 14.76% y baja
  a 8.76% en ≥55, acierto 78.30%. Sin 1 pase: 4.552 → 5.442.

## Pieza 353: huella entrada × superficie × altura del rival (tenis)
- Verificación/pivote: 349 edad rival, 345 mano propia, 341 entrada rival,
  333 mano rival y 285 entrada × altura rival sin superficie ya existían;
  el triple con superficie no existía. Celdas chicas/ausentes declaradas.
- Comando: `python3 tennis/src/atp_style_fingerprint_own_entry_surface_opponent_height.py`
  → `docs/data/atp_style_own_entry_surface_opponent_height.json`.
- 26,675 partidos, corte 2026-05-25, 11/36 celdas chicas, 0 ausentes,
  sin altura rival 570 excluidos: Q dura −3.94 pp contra rival <186 cm y
  −3.09 ante 191+; WC dura −4.11 contra rival bajo; directa dura hold
  −1.91 y resto +3.36 contra rival bajo. Composición, no causal.

## Pieza 354: caída internacional × viento × origen (NFL)
- Verificación/pivote: 242 viento × origen total y 314–350 internacional
  total/mañana/año/estadio/designado/fase/descanso/techo/superficie/
  clima-texto ya existían; internacional × banda de viento × origen no
  existía. Sin viento = faltante, no calma; sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_international_wind_origin.py`
  → `docs/data/nfl_punt_landing_international_wind_origin.json`.
- 197 despejes intl, 24 partidos: 112 sin viento registrado (14 partidos,
  56.9%), calma 13 (2) −6.33 yd contra Home misma banda, 5–9 mph 45 (5)
  −1.23, 10–14 mph 27 (3) −0.62; 15+ mph ausente. DiD contra calma
  descansa en 2 partidos: declarado, no titularizado.

## Pieza 355: entropía triple entrada exacta × conteo × marcador, BIP (MLB)
- Verificación/pivote: 335 entrada exacta × conteo, 331 entrada exacta ×
  marcador, 343/347/351 triples con outs/bases ya existían; el triple
  conteo × marcador no existía. BIP-condicional declarado; pools de fase
  y pares como puente; extras mínimos sin titularizar.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_exact_count_score_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_exact_count_score.json`.
- 123,869 BIP, 150 celdas, 78 chicas, 1 ausente: brecha 2 strikes −
  temprano en 7–9 +0.056 bits en cerrado y −0.102 ganando 5+
  (interacción −0.158); ganando 5+ contra cerrado +0.381/+0.525/+0.223
  según conteo.

## Sitio wave 90 + polish round 87 + carpeta madre
- Nuevas páginas: `docs/entropia-maxima-longitud-posesion.html`,
  `docs/huella-entrada-superficie-altura-rival.html`,
  `docs/caida-internacional-viento-origen.html`,
  `docs/entropia-entrada-exacta-conteo-marcador.html` (+JS), mismo diseño
  editorial español, barras por radio, tablas ordenables, avisos de
  selección/composición/celda chica/BIP/proxy/faltante/ausencia.
- Landings de sección actualizadas con conteos y enlaces: Fútbol 90,
  NFL 89, MLB 86, Tenis 88, F1 1 (método), NBA 0 (bloqueado declarado);
  veredicto y KPI reciente de cada landing apuntan a la pieza nueva.
  **URLs preservadas:** ninguna página publicada se movió ni se borró
  (sin borrados en git status); las landings solo enlazan.
- Navegación regenerada en las 360 páginas (grafo completo, 4 enlaces
  nuevos en su grupo) y 4 tarjetas en `docs/index.html`; hero actualizado
  a 354/336/356 con ticker de titulares reales de la wave. Notebooks
  352-355 (336 total). Borradores wave90 sin publicar. README: secciones
  352-355 + reproducir.
- Polish 87: se mantiene el estándar de la 86 (hero con contadores y
  ticker, catálogo buscable/filtrable/ordenable con sparklines, visual
  lead con idea en una frase y cifras grandes, metodología plegable, tema
  claro/oscuro persistente, nav fija + progreso de lectura, reveals,
  tooltip, filtro de barras, pasar vistas, descargas CSV/PNG, botones
  «↑ Arriba» y «Copiar enlace», favicon, fuentes/licencias en el footer)
  y se añade botón «Imprimir» junto a la dateline de cada análisis
  (`docs/common.js` + `docs/style.css`), con foco visible y oculto en
  impresión.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas y las 4 landings tocadas:
  cero) y contrastes escenificados en el copy nuevo; cifras, fechas,
  fuentes y disclaimers sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 90 (todos PASS)
- 4 scripts re-ejecutados OK; 4 tests nuevos + suite completa: 356
  archivos PASS, 0 FAIL (la auditoría cazó un fetch NFL con nombre de
  JSON viejo, corregido y re-verificado); `node --check` en 355 JS,
  0 FAIL; `python3 scripts/audit_site.py --strict`: 360 páginas,
  0 errores, 0 avisos; servidor local HTTP 200 en `/`, las 4 páginas
  nuevas, las 6 landings de sección, sus 4 JSON, favicon, common.js y
  style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 90
```bash
python3 football/src/wc2022_pass_entropy_possession_length_max.py
python3 tennis/src/atp_style_fingerprint_own_entry_surface_opponent_height.py
python3 nfl/src/nfl_punt_landing_international_wind_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_count_score_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

# AUDIT, Wave 91 (2026-12-13)

## Pieza 356: entropía por longitud mínima de la posesión (fútbol)
- Verificación/pivote: 352 máximo, 348 mediana, 344 media, 340 varianza y
  328/332/336 cuotas ya existían; el mínimo de pass.length por posesión
  no existía. Look-ahead/mecánica del extremo corto declarados; periodo 5
  excluido.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_length_min.py`
  → `docs/data/wc2022_pass_entropy_possession_length_min.json`.
- 68,515 pases, 10,457 posesiones: mínimo <6 5.106 bits, [6,9) 5.197,
  [9,15) 5.309, ≥15 5.525 (+0.419); acierto 61.12% en ≥15 contra 85.83%
  en [6,9), 52.82% de posesiones de 1 pase. Sin 1 pase: 5.108 → 5.569.

## Pieza 357: huella entrada × superficie × altura propia (tenis)
- Verificación/pivote: 353 altura rival, 349 edad rival, 345 mano propia,
  341 entrada rival y 285 entrada × altura rival ya existían; el triple
  con altura propia no existía. Celdas chicas declaradas.
- Comando: `python3 tennis/src/atp_style_fingerprint_own_entry_surface_own_height.py`
  → `docs/data/atp_style_own_entry_surface_own_height.json`.
- 26,675 partidos, corte 2026-05-25, 13/36 celdas chicas, 0 ausentes,
  sin altura de algún jugador 473 excluidos: Q dura −2.16 pp si mide
  <186 cm y −4.14 si mide 191+; WC dura −2.87/−2.67; directa dura hold
  −5.93 y resto +1.39 midiendo <186 contra 191+. Composición, no causal.

## Pieza 358: caída internacional × temperatura × origen (NFL)
- Verificación/pivote: 246 temperatura × origen total, 354 internacional
  × viento y 314–350 internacional total/mañana/año/estadio/designado/
  fase/descanso/techo/superficie/clima-texto ya existían; internacional
  × banda de temperatura × origen no existía. Sin registro = faltante,
  no templado; sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_international_temp_origin.py`
  → `docs/data/nfl_punt_landing_international_temp_origin.json`.
- 197 despejes intl, 24 partidos: 112 sin temperatura registrada (14
  partidos, 56.9%), templado 50–69 °F 78 (9) −1.66 yd contra Home misma
  banda, fresco 33–49 °F 7 (1 partido) −3.76; frío ≤32 y calor 70+ °F
  ausentes. DiD fresco contra templado descansa en 1 partido: declarado,
  no titularizado.

## Pieza 359: entropía triple entrada exacta × bases × conteo, BIP (MLB)
- Verificación/pivote: 339 bases × outs, 347 bases × marcador, 351
  conteo × outs, 355 conteo × marcador, 323 entrada exacta × bases, 335
  entrada exacta × conteo y bases × conteo total ya existían; el triple
  bases × conteo no existía. BIP-condicional declarado; pools de fase y
  pares como puente; extras con ghost runner sin titularizar.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_exact_base_count_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_exact_base_count.json`.
- 123,869 BIP, 90 celdas, 34 chicas, 0 ausentes: brecha RISP − vacías en
  conteo de bateador +0.588 bits en 1–3 y +0.572 en 7–9; con 2 strikes
  +0.008 en 7–9 (interacción −0.095).

## Sitio wave 91 + polish round 88 + carpeta madre
- Nuevas páginas: `docs/entropia-minima-longitud-posesion.html`,
  `docs/huella-entrada-superficie-altura-propia.html`,
  `docs/caida-internacional-temperatura-origen.html`,
  `docs/entropia-entrada-exacta-bases-conteo.html` (+JS), mismo diseño
  editorial español, barras por radio, tablas ordenables, avisos de
  selección/composición/celda chica/BIP/proxy/faltante/ausencia.
- Landings de sección actualizadas con conteos y enlaces: Fútbol 91,
  NFL 90, MLB 87, Tenis 89, F1 1 (método), NBA 0 (bloqueado declarado);
  veredicto y KPI reciente de cada landing apuntan a la pieza nueva.
  **URLs preservadas:** ninguna página publicada se movió ni se borró
  (sin borrados en git status); las landings solo enlazan.
- Navegación regenerada en las 364 páginas (grafo completo, 4 enlaces
  nuevos en su grupo) y 4 tarjetas en `docs/index.html`; hero actualizado
  a 358/340/360 con ticker de titulares reales de la wave. Notebooks
  356-359 (340 total). Borradores wave91 sin publicar. README: secciones
  356-359 + reproducir.
- Polish 88: se mantiene el estándar de la 87 (hero con contadores y
  ticker, catálogo buscable/filtrable/ordenable con sparklines, visual
  lead con idea en una frase y cifras grandes, metodología plegable, tema
  claro/oscuro persistente, nav fija + progreso de lectura, reveals,
  tooltip, filtro de barras, pasar vistas, descargas CSV/PNG, botones
  «↑ Arriba», «Copiar enlace» e «Imprimir», favicon, fuentes/licencias en
  el footer) y se añade enlace «Catálogo» junto a la dateline de cada
  análisis (`docs/common.js` + `docs/style.css`), de vuelta al catálogo
  buscable del inicio, con foco visible y oculto en impresión.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas y las 4 landings tocadas:
  cero) y contrastes escenificados en el copy nuevo; cifras, fechas,
  fuentes y disclaimers sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 91 (todos PASS)
- 4 scripts ejecutados OK; 4 tests nuevos + suite completa: 360
  archivos PASS, 0 FAIL; `node --check` en 359 JS, 0 FAIL;
  `python3 scripts/audit_site.py --strict`: 364 páginas, 0 errores,
  0 avisos; servidor local HTTP 200 en `/`, las 4 páginas nuevas, las 6
  landings de sección, sus 4 JSON, favicon, common.js y style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 91
```bash
python3 football/src/wc2022_pass_entropy_possession_length_min.py
python3 tennis/src/atp_style_fingerprint_own_entry_surface_own_height.py
python3 nfl/src/nfl_punt_landing_international_temp_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_base_count_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

# AUDIT, Wave 92 (2026-12-13)

## Pieza 360: entropía por IQR de longitud de la posesión (fútbol)
- Verificación/pivote: 356 mínimo, 352 máximo, 348 mediana, 344 media, 340
  varianza y 328/332/336 cuotas ya existían; el IQR (p75−p25) de
  pass.length por posesión no existía. Look-ahead/mecánica del IQR=0 en
  posesión de 1 pase declarados; periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_length_iqr.py`
  → `docs/data/wc2022_pass_entropy_possession_length_iqr.json`.
- 68,515 pases, 10,457 posesiones: IQR <4 5.004 bits, [4,9) 5.054,
  [9,14) 5.209, ≥14 5.453 (+0.449); acierto pica en [9,14) 85.87% y cae
  a 77.95% en ≥14; sin 1 pase la banda baja 4.728 (rampa +0.725).

## Pieza 361: huella entrada × superficie × edad propia (tenis)
- Verificación/pivote: 357 altura propia, 353 altura rival, 349 edad
  rival, 345 mano propia, 341 entrada rival y 285 entrada × altura rival
  ya existían; el triple con edad propia no existía. Celdas chicas
  declaradas.
- Comando: `python3 tennis/src/atp_style_fingerprint_own_entry_surface_own_age.py`
  → `docs/data/atp_style_own_entry_surface_own_age.json`.
- 27,036 partidos, corte 2026-05-25, 12/36 celdas chicas, 0 ausentes,
  sin edad de algún jugador 11 excluidos: WC dura −5.10 pp si tiene <25
  y −1.28 con 25–29; Q dura −4.18 con 30+; directa dura hold 81.19%
  joven contra 80.68% con 30+. Composición, no causal.

## Pieza 362: caída internacional × designado × clima-texto × origen (NFL)
- Verificación/pivote: internacional × ventana de inicio ya era la 318
  (mañana <13 ET) sobre la 302 (ventana total); se pivota a designado ×
  clima: 330 designado sin clima y 350 clima sin designado ya existían;
  el triple designado × condición × origen contra Home del mismo
  designado no existía. Amenaza no es precipitación; sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_international_designated_weather_origin.py`
  → `docs/data/nfl_punt_landing_international_designated_weather_origin.json`.
- 197 despejes intl, 24 partidos: lluvia visitante designado −5.63 yd
  (16, 3 partidos) contra local −0.36 (15, 3), DiD −5.27 declarado sin
  titularizar; seco −3.53 (81) contra −2.01 (73), DiD −1.52;
  nieve/niebla/amenaza ausentes en ambos designados.

## Pieza 363: entropía triple entrada exacta × outs × mitad, BIP (MLB)
- Verificación/pivote: entrada exacta × outs × marcador ya era la 343;
  duplicado verificado. Se pivota a la mitad (alta/baja), dimensión no
  cruzada en triple; 319 entrada exacta × outs y home/away total ya
  existían. BIP-condicional y selección de la baja de la 9ª declarados;
  pools de fase y pares como puente; extras con ghost runner sin
  titularizar.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_exact_outs_half_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_exact_outs_half.json`.
- 123,869 BIP, 60 celdas, 6 chicas (extras), 0 ausentes: brecha
  baja − alta en la 9ª −0.145/−0.207/−0.173 bits por outs y en la 8ª
  +0.187/+0.116/+0.171; pool 1–3 −0.019 en los tres outs.

## Sitio wave 92 + polish round 89 + carpeta madre
- Nuevas páginas: `docs/entropia-iqr-longitud-posesion.html`,
  `docs/huella-entrada-superficie-edad-propia.html`,
  `docs/caida-internacional-designado-clima-origen.html`,
  `docs/entropia-entrada-exacta-outs-mitad.html` (+JS), mismo diseño
  editorial español, barras por radio, tablas ordenables, avisos de
  selección/composición/celda chica/BIP/proxy/faltante/ausencia.
- Landings de sección actualizadas con conteos y enlaces: Fútbol 92,
  NFL 91, MLB 88, Tenis 90, F1 1 (método), NBA 0 (bloqueado declarado);
  veredicto y KPI reciente de cada landing apuntan a la pieza nueva.
  **URLs preservadas:** ninguna página publicada se movió ni se borró
  (sin borrados en git status); las landings solo enlazan.
- Navegación regenerada en las 368 páginas (grafo completo, 4 enlaces
  nuevos en su grupo) y 4 tarjetas en `docs/index.html`; hero actualizado
  a 362/344/364 con ticker de titulares reales de la wave. Notebooks
  360-363 (344 total). Borradores wave92 sin publicar. README: secciones
  360-363 + reproducir.
- Polish 89: se mantiene el estándar de la 88 (hero con contadores y
  ticker, catálogo buscable/filtrable/ordenable con sparklines, visual
  lead con idea en una frase y cifras grandes, metodología plegable, tema
  claro/oscuro persistente, nav fija + progreso de lectura, reveals,
  tooltip, filtro de barras, pasar vistas, descargas CSV/PNG, botones
  «↑ Arriba», «Copiar enlace» e «Imprimir», enlace «Catálogo», favicon,
  fuentes/licencias en el footer) y se añade tiempo de lectura estimado
  junto a la dateline de cada análisis (`docs/common.js` +
  `docs/style.css`), calculado del texto del main (~200 palabras/min,
  mínimo 1), con aria-label y oculto en impresión.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas y las 4 landings tocadas:
  cero) y contrastes escenificados en el copy nuevo; cifras, fechas,
  fuentes y disclaimers sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 92 (todos PASS)
- 4 scripts ejecutados OK; 4 tests nuevos + suite completa: 364
  archivos PASS, 0 FAIL; `node --check` en 363 JS, 0 FAIL;
  `python3 scripts/audit_site.py --strict`: 368 páginas, 0 errores,
  0 avisos; servidor local HTTP 200 en `/`, las 4 páginas nuevas, las 6
  landings de sección, sus 4 JSON, favicon, common.js y style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 92
```bash
python3 football/src/wc2022_pass_entropy_possession_length_iqr.py
python3 tennis/src/atp_style_fingerprint_own_entry_surface_own_age.py
python3 nfl/src/nfl_punt_landing_international_designated_weather_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_outs_half_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

# AUDIT, Wave 93 (2026-12-13)

## Pieza 364: entropía por rango de longitud de la posesión (fútbol)
- Verificación/pivote: 360 IQR, 356 mínimo, 352 máximo, 348 mediana, 344
  media, 340 varianza y 328/332/336 cuotas ya existían; el rango total
  (máx−mín) de pass.length por posesión no existía. Look-ahead/mecánica
  del rango=0 en posesión de 1 pase declarados; periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_length_range.py`
  → `docs/data/wc2022_pass_entropy_possession_length_range.json`.
- 68,515 pases, 10,457 posesiones: rango <10 4.891 bits, [10,25) 5.007,
  [25,40) 5.193, ≥40 5.379 (+0.488); acierto y tiro pican en [25,40)
  85.17%/13.48% y caen a 82.01%/11.22% en ≥40; sin 1 pase la banda baja
  4.516 (rampa +0.863).

## Pieza 365: huella entrada propia × nivel × superficie (tenis)
- Verificación/pivote: entrada propia × superficie × edad rival ya era la
  349; duplicado verificado. Se pivota al triple con nivel (G/M/A):
  361 edad propia, 357/353 altura, 345 mano propia, 341 entrada rival y
  los pares entrada×nivel / entrada×superficie ya existían. D/F/O
  excluidos y contados; M hierba ausente estructural; celdas chicas
  declaradas.
- Comando: `python3 tennis/src/atp_style_fingerprint_own_entry_level_surface.py`
  → `docs/data/atp_style_own_entry_level_surface.json`.
- 25,462 partidos en G/M/A, corte 2026-05-25, 11/32 celdas chicas, 4
  ausentes: Q dura −4.63 pp en G contra −3.20 en A; Q arcilla G −6.48;
  WC dura −4.14 en A contra −2.52 en M. Composición, no causal.

## Pieza 366: caída internacional × designado × viento × origen (NFL)
- Verificación/pivote: 362 designado × clima-texto, 354 viento sin
  designado y 330 designado sin viento ya existían; el triple designado ×
  banda de viento × origen contra Home del mismo designado y banda no
  existía. Sin viento registrado es faltante, no calma; sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_international_designated_wind_origin.py`
  → `docs/data/nfl_punt_landing_international_designated_wind_origin.json`.
- 197 despejes intl, 24 partidos, 112 sin viento registrado: sin viento
  visitante designado −4.97 yd (56, 14 partidos) contra local −1.24 (56,
  14), DiD −3.73; 5–9 mph DiD +1.84; 10–14 DiD +5.29 declarado sin
  titularizar (3 partidos por lado); 15+ mph ausente en ambos designados.

## Pieza 367: entropía triple entrada exacta × bases × mitad, BIP (MLB)
- Verificación/pivote: 363 outs × mitad, 359/351/347 triples de bases con
  conteo/marcador/outs y 323 entrada exacta × bases ya existían; el
  triple con la mitad no existía. BIP-condicional, selección de la baja
  de la 9ª y ghost runner en extras declarados; pools de fase y pares
  como puente.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_exact_base_half_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_exact_base_half.json`.
- 123,869 BIP, 60 celdas, 4 chicas (extras), 0 ausentes: RISP − vacías
  1–3 +0.165 bits alta / +0.135 baja, interacción por mitad casi nula;
  baja − alta en la 9ª −0.177/−0.158/−0.162 por bases y en la 8ª
  +0.150/+0.144/+0.162.

## Sitio wave 93 + polish round 90 + carpeta madre
- Nuevas páginas: `docs/entropia-rango-longitud-posesion.html`,
  `docs/huella-entrada-nivel-superficie.html`,
  `docs/caida-internacional-designado-viento-origen.html`,
  `docs/entropia-entrada-exacta-bases-mitad.html` (+JS), mismo diseño
  editorial español, barras por radio, tablas ordenables, avisos de
  selección/composición/celda chica/BIP/proxy/faltante/ausencia.
- Landings de sección actualizadas con conteos y enlaces: Fútbol 93,
  NFL 92, MLB 89, Tenis 91, F1 1 (método), NBA 0 (bloqueado declarado);
  veredicto y KPI reciente de cada landing apuntan a la pieza nueva.
  **URLs preservadas:** ninguna página publicada se movió ni se borró
  (sin borrados en git status); las landings solo enlazan.
- Navegación regenerada en las 372 páginas (grafo completo, 4 enlaces
  nuevos en su grupo) y 4 tarjetas en `docs/index.html`; hero actualizado
  a 366/348/368 con ticker de titulares reales de la wave. Notebooks
  364-367 (348 total). Borradores wave93 sin publicar. README: secciones
  364-367 + reproducir.
- Polish 90: se mantiene el estándar de la 89 (hero con contadores y
  ticker, catálogo buscable/filtrable/ordenable con sparklines, visual
  lead con idea en una frase y cifras grandes, metodología plegable, tema
  claro/oscuro persistente, nav fija + progreso de lectura, reveals,
  tooltip, filtro de barras, pasar vistas, descargas CSV/PNG, botones
  «↑ Arriba», «Copiar enlace» e «Imprimir», enlace «Catálogo», tiempo de
  lectura, favicon, fuentes/licencias en el footer) y se añade enlace
  «Sección …» junto a la dateline de cada análisis (`docs/common.js` +
  `docs/style.css`), de vuelta a la landing de su deporte en la carpeta
  madre, con aria-label, foco visible y oculto en impresión.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas y las 4 landings tocadas:
  cero) y contrastes escenificados en el copy nuevo; cifras, fechas,
  fuentes y disclaimers sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 93 (todos PASS)
- 4 scripts ejecutados OK; 4 tests nuevos + suite completa: 368
  archivos PASS, 0 FAIL; `node --check` en 367 JS, 0 FAIL;
  `python3 scripts/audit_site.py --strict`: 372 páginas, 0 errores,
  0 avisos; servidor local HTTP 200 en `/`, las 4 páginas nuevas, las 6
  landings de sección, sus 4 JSON, favicon, common.js y style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 93
```bash
python3 football/src/wc2022_pass_entropy_possession_length_range.py
python3 tennis/src/atp_style_fingerprint_own_entry_level_surface.py
python3 nfl/src/nfl_punt_landing_international_designated_wind_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_base_half_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 368: entropía por desviación estándar de longitud de la posesión (fútbol)
- Verificación/pivote: 364 rango, 360 IQR, 356 mínimo, 352 máximo, 348
  mediana, 344 media y 340 varianza ya existían; la DE poblacional con
  bandas redondas <5/[5,9)/[9,13)/≥13 no existía. Honesto y declarado:
  raíz de la varianza de 340, mismo orden de posesiones; lo nuevo son
  los cortes en unidades del pase. Look-ahead/mecánica DE=0 en posesión
  de 1 pase declarados; periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_length_std.py`
  → `docs/data/wc2022_pass_entropy_possession_length_std.json`.
- 68,515 pases, 10,457 posesiones: DE <5 4.924 bits, [5,9) 5.020,
  [9,13) 5.224, ≥13 5.468 (+0.544); acierto pica en [5,9) 87.58% y
  tiro en [9,13) 15.00%; ≥13 acierto 76.63%/tiro 9.44%; sin 1 pase la
  banda baja 4.652 (rampa +0.816).

## Pieza 369: huella entrada propia × nivel × mano propia (tenis)
- Verificación/pivote: 365 nivel × superficie, 361 edad propia, 357/353
  altura, 345 entrada × superficie × mano propia y 341 entrada rival ya
  existían; el triple con nivel y mano propia sin superficie no existía.
  D/F/O y mano desconocida (67) excluidos y contados; celdas chicas
  declaradas; superficie mezclada en la celda.
- Comando: `python3 tennis/src/atp_style_fingerprint_own_entry_level_own_hand.py`
  → `docs/data/atp_style_own_entry_level_own_hand.json`.
- 25,462 partidos en G/M/A, corte 2026-05-25, 8/24 celdas chicas, 0
  ausentes: Q diestro −5.24 pp en G contra Q zurdo −2.26 (n=129,
  chica); interacción zurdo−diestro del Q +2.98/+1.98/+1.31 en G/M/A;
  WC diestro plano −3.63/−3.66/−3.64; WC zurdo G −9.07 (n=43) declarado
  sin titularizar. Composición, no causal.

## Pieza 370: caída internacional × designado × temperatura × origen (NFL)
- Verificación/pivote: 366 designado × viento, 362 designado ×
  clima-texto, 358 temperatura sin designado y 330 designado sin
  temperatura ya existían; el triple designado × banda de temperatura ×
  origen contra Home del mismo designado y banda no existía. Sin
  temperatura registrada es faltante, no templado; sin hang time.
- Comando: `python3 nfl/src/nfl_punt_landing_international_designated_temp_origin.py`
  → `docs/data/nfl_punt_landing_international_designated_temp_origin.json`.
- 197 despejes intl, 24 partidos, 112 sin temperatura registrada:
  templado 50–69 °F visitante designado −1.07 yd (41, 9 partidos)
  contra local −2.31 (37, 9), DiD +1.24; sin temperatura visitante
  −4.97 (56, 14) contra local −1.24 (56, 14), DiD −3.73; fresco
  33–49 °F 7 despejes/1 partido declarado sin titularizar; frío ≤32 y
  calor 70+ °F ausentes en ambos designados.

## Pieza 371: entropía triple entrada exacta × conteo × mitad, BIP (MLB)
- Verificación/pivote: 367 bases × mitad, 363 outs × mitad, 359/355/351
  triples de conteo con bases/marcador/outs y 335 entrada exacta ×
  conteo ya existían; el triple con la mitad no existía. BIP-condicional,
  selección de la baja de la 9ª y ghost runner en extras declarados;
  pools de fase y pares como puente.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_exact_count_half_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_exact_count_half.json`.
- 123,869 BIP, 60 celdas, 24 chicas, 0 ausentes: 2 strikes − temprano
  1–3 +0.123 bits alta / +0.126 baja, 7–9 +0.013/−0.017; baja − alta
  en la 9ª −0.610 bateador / −0.191 temprano / −0.100 2 strikes y en
  la 8ª +0.262/+0.193/+0.084.

## Sitio wave 94 + polish round 91 + carpeta madre
- Nuevas páginas: `docs/entropia-desviacion-longitud-posesion.html`,
  `docs/huella-entrada-nivel-mano-propia.html`,
  `docs/caida-internacional-designado-temperatura-origen.html`,
  `docs/entropia-entrada-exacta-conteo-mitad.html` (+JS), mismo diseño
  editorial español, barras por radio, tablas ordenables, avisos de
  selección/composición/celda chica/BIP/proxy/faltante/ausencia.
- Landings de sección actualizadas con conteos y enlaces: Fútbol 94,
  NFL 93, MLB 90, Tenis 92, F1 1 (método), NBA 0 (bloqueado declarado);
  veredicto y KPI reciente de cada landing apuntan a la pieza nueva.
  **URLs preservadas:** ninguna página publicada se movió ni se borró
  (sin borrados en git status); las landings solo enlazan.
- Navegación regenerada en las 376 páginas (grafo completo, 4 enlaces
  nuevos en su grupo) y 4 tarjetas en `docs/index.html`; hero actualizado
  a 370/352/372 con ticker de titulares reales de la wave. Notebooks
  368-371 (352 total). Borradores wave94 sin publicar. README: secciones
  368-371 + reproducir.
- Polish 91: se mantiene el estándar de la 90 (hero con contadores y
  ticker, catálogo buscable/filtrable/ordenable con sparklines, visual
  lead con idea en una frase y cifras grandes, metodología plegable, tema
  claro/oscuro persistente, nav fija + progreso de lectura, reveals,
  tooltip, filtro de barras, pasar vistas, descargas CSV/PNG, botones
  «↑ Arriba», «Copiar enlace» e «Imprimir», enlaces «Catálogo» y
  «Sección …», tiempo de lectura, favicon, fuentes/licencias en el
  footer) y se añade enlace «Método» junto a la dateline de cada
  análisis (`docs/common.js` + `docs/style.css`), salto directo a la
  sección de metodología y límites de la propia página, con aria-label,
  foco visible y oculto en impresión.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas y las 4 landings tocadas:
  cero) y contrastes escenificados en el copy nuevo; cifras, fechas,
  fuentes y disclaimers sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 94 (todos PASS)
- 4 scripts ejecutados OK; 4 tests nuevos + suite completa: 372
  archivos PASS, 0 FAIL; `node --check` en 371 JS, 0 FAIL;
  `python3 scripts/audit_site.py --strict`: 376 páginas, 0 errores,
  0 avisos; servidor local HTTP 200 en `/`, las 4 páginas nuevas, las 6
  landings de sección, sus 4 JSON, favicon, common.js y style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 94
```bash
python3 football/src/wc2022_pass_entropy_possession_length_std.py
python3 tennis/src/atp_style_fingerprint_own_entry_level_own_hand.py
python3 nfl/src/nfl_punt_landing_international_designated_temp_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_count_half_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Sitio wave 95 + polish round 92 + URLs limpias por deporte
- Nuevas páginas canónicas: `docs/futbol/entropia-cv-longitud-posesion.html`,
  `docs/tenis/huella-entrada-nivel-mano-rival.html`,
  `docs/nfl/caida-internacional-designado-superficie-origen.html`,
  `docs/mlb/entropia-entrada-exacta-marcador-mitad.html` (+JS en su
  carpeta), mismo diseño editorial español, barras por radio, tablas
  ordenables, avisos de selección/composición/celda chica/BIP/proxy/
  faltante/ausencia. Verificación de duplicado: las 4 propuestas eran
  nuevas (CV distinto de DE/varianza y no monótono; mano rival distinta
  de mano propia 369; designado×superficie distinto de superficie 346;
  marcador×mitad distinto de conteo/bases/outs×mitad), sin pivote.
- URLs limpias (steer Eduardo 2026-12-13): cada deporte en su subruta
  con landing/catálogo en su `index.html`, Fútbol 95 análisis, NFL 94,
  MLB 91, Tenis 93, F1 1 (método), NBA 0 (bloqueado declarado); raíz
  `docs/index.html` = home con hero, secciones y catálogo buscable;
  análisis Nº 1 en `docs/futbol/xg-final.html` (JS `futbol/app.js`).
  381 páginas canónicas (raíz + 380 de deporte) con navegación completa
  reescrita a rutas relativas, enlace «★ Inicio · catálogo», canonical
  absoluto por página, JS de cada análisis en su carpeta con fetch a
  `../data/`, y `common.js`/`style.css`/`favicon.svg` compartidos en
  raíz. **URLs viejas preservadas:** 379 stubs en cada URL plana
  anterior (incl. `seccion-*.html`) con meta refresh, rel=canonical,
  enlace visible y hash preservado; la raíz sigue resolviendo como
  home y enlaza al análisis Nº 1 en su nueva casa.
- Landings de sección actualizadas con conteos y enlaces (Fútbol 95,
  NFL 94, MLB 91, Tenis 93, F1 1, NBA 0) y aviso de URLs limpias;
  veredicto y KPI reciente de cada landing apuntan a la pieza nueva.
  Hero de la raíz a 374/356/376 con ticker de titulares reales de la
  wave y 4 tarjetas nuevas en el catálogo (+ tarjeta del Nº 1).
  Notebooks 372-375 (356 total). Borradores wave95 sin publicar, con
  URLs limpias. README: mapa de URLs, secciones 372-375 + reproducir.
- Polish 92: se mantiene el estándar de la 91 (hero con contadores y
  ticker, catálogo buscable/filtrable/ordenable con sparklines, visual
  lead con idea en una frase y cifras grandes, metodología plegable,
  tema claro/oscuro persistente, nav fija + progreso de lectura,
  reveals, tooltip, filtro de barras, pasar vistas, descargas CSV/PNG,
  botones «↑ Arriba», «Copiar enlace» e «Imprimir», enlaces «Catálogo»,
  «Sección …» y «Método», tiempo de lectura, favicon, fuentes/licencias
  en el footer) y se añaden migas de pan Inicio / Sección bajo la
  dateline en las subrutas de deporte (`docs/common.js` +
  `docs/style.css`), con aria-label, foco visible y oculto en
  impresión; «Catálogo» y «Sección …» resuelven contra la URL real.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas, las 4 landings tocadas
  y la raíz: cero) y contrastes escenificados en el copy nuevo;
  cifras, fechas, fuentes y disclaimers sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 95 (todos PASS)
- 4 scripts ejecutados OK; 4 tests nuevos + suite completa: 376
  archivos PASS, 0 FAIL; `node --check` en 375 JS, 0 FAIL;
  `python3 scripts/audit_site.py --strict`: 381 páginas canónicas +
  379 stubs, 0 errores, 0 avisos; servidor local HTTP 200 en `/`, las
  6 landings de deporte, las 4 páginas nuevas, stubs de muestra
  (incl. `seccion-*.html`), sus 4 JSON, favicon, common.js y style.css;
  verificación exhaustiva de stubs: cada URL plana vieja resuelve a su
  canónica.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 95
```bash
python3 football/src/wc2022_pass_entropy_possession_length_cv.py
python3 tennis/src/atp_style_fingerprint_own_entry_level_opponent_hand.py
python3 nfl/src/nfl_punt_landing_international_designated_surface_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_score_half_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/common.js docs/*/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 376: entropía por asimetría de longitud de la posesión (fútbol)
- Verificación/pivote: 372 CV, 368 DE, 364 rango, 360 IQR, 356 mínimo, 352
  máximo, 348 mediana, 344 media y 340 varianza ya existían; la asimetría
  poblacional m3/m2^1.5 con bandas negativa/[0,0.5)/[0.5,1.0)/≥1.0 no
  existía. Look-ahead/mecánica asimetría=0 en posesión de 1-2 pases
  declarados; periodo 5 excluido.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_length_skew.py`
  → `docs/data/wc2022_pass_entropy_possession_length_skew.json`.
- 68,515 pases, 10,457 posesiones: negativa 5.171 bits/acierto 79.10%,
  [0,0.5) 5.276 (39.78% de 1 pase, mecánica; sin ellas 5.231),
  [0.5,1.0) 5.252/83.12%, ≥1.0 5.242/85.67%/tiro 13.13%; rampa
  negativa→≥1.0 +0.071 bits; r mediana-entropía 0.142 (bandas finas).

## Pieza 377: huella entrada propia × nivel × edad rival (tenis)
- Verificación/pivote: 373 mano rival, 369 mano propia, 365 superficie,
  361 edad propia y entrada×superficie×edad rival ya existían; el triple
  entrada×nivel (G/M/A)×edad rival (<25/25-29/30+) no existía.
- Comando: `python3 tennis/src/atp_style_fingerprint_own_entry_level_opponent_age.py`
  → `docs/data/atp_style_own_entry_level_opponent_age.json`.
- 25,462 partidos G/M/A (corte 2026-05-25): Q en G −6.50 pp hold contra
  rival 30+ (n=232) contra −3.36 contra <25 (n=288), interacción −3.14;
  WC en G −5.34 contra 30+ (n=72, chica); en A casi plano; 11/36 celdas
  chicas, 0 ausentes.

## Pieza 378: caída internacional × designado × techo × origen (NFL)
- Verificación/pivote: 374 superficie, 370 temperatura, 366 viento, 362
  clima-texto, internacional×techo sin designado y 330 designado ya
  existían; designado×techo (outdoors/open/closed/dome)×origen no.
- Comando: `python3 nfl/src/nfl_punt_landing_international_designated_roof_origin.py`
  → `docs/data/nfl_punt_landing_international_designated_roof_origin.json`.
- 197 despejes intl, 24 partidos: outdoors (185) local designado −2.54 yd
  (91/22) contra visitante −4.23 (94/22), DiD −1.69; closed 7 y dome 5 en
  un partido cada uno, open ausente; celdas bajo techo declaradas sin
  titularizar. Sin hang time.

## Pieza 379: entropía entrada exacta × marcador × platoon, BIP (MLB)
- Verificación/pivote: entrada exacta×outs×mitad, ×bases×conteo y
  ×marcador×conteo (355) YA existían, igual que 375 marcador×mitad, 371
  conteo×mitad, 367 bases×mitad y 363 outs×mitad; se pivota a platoon
  (mismo lado stand=p_throws contra lado contrario), que no existía.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_exact_score_platoon_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_exact_score_platoon.json`.
- 123,869 BIP, 100 celdas: ganando 5+−cerrado 7–9 +0.401 bits mismo lado
  /+0.318 contrario, 1–3 +0.045/−0.049; contrario−mismo cerrado 7–9
  +0.102 contra ganando 5+ +0.019; 8ª mismo +0.521; 28/100 chicas,
  0 ausentes.

## Sitio wave 96 + polish round 93 + URLs limpias por deporte
- Nuevas páginas canónicas: `docs/futbol/entropia-asimetria-longitud-posesion.html`,
  `docs/tenis/huella-entrada-nivel-edad-rival.html`,
  `docs/nfl/caida-internacional-designado-techo-origen.html`,
  `docs/mlb/entropia-entrada-exacta-marcador-platoon.html` (+JS en su
  carpeta), mismo diseño editorial español, barras por radio, tablas
  ordenables, avisos de selección/composición/celda chica/BIP/proxy/
  faltante/ausencia. Verificación de duplicado: fútbol/tenis/NFL nuevos;
  MLB marcador×conteo ya existía (355) y se pivotó a platoon.
- URLs limpias: Fútbol 96 análisis, NFL 95, MLB 92, Tenis 94, F1 1
  (método), NBA 0 (bloqueado declarado); raíz = home con catálogo.
  385 páginas canónicas con navegación completa reescrita a rutas
  relativas y canonical absoluto por página. **URLs viejas preservadas:**
  383 stubs en cada URL plana (incl. `seccion-*.html` y las 4 nuevas) con
  meta refresh, rel=canonical, enlace visible y hash preservado.
- Landings de sección actualizadas con conteos y enlaces (Fútbol 96,
  NFL 95, MLB 92, Tenis 94, F1 1, NBA 0); veredicto y KPI reciente de
  cada landing apuntan a la pieza nueva. Hero de la raíz a 378/360/380
  con ticker de titulares reales de la wave y 4 tarjetas nuevas en el
  catálogo. Notebooks 376-379 (360 total). Borradores wave96 sin
  publicar, con URLs limpias. README: mapa de URLs, secciones 376-379 +
  reproducir. Calendario: wave 96.
- Polish 93: se mantiene el estándar de la 92 (hero con contadores y
  ticker, catálogo buscable/filtrable/ordenable con sparklines, visual
  lead con idea en una frase y cifras grandes, metodología plegable,
  tema claro/oscuro persistente, nav fija + progreso de lectura, reveals,
  tooltip, filtro de barras, pasar vistas, descargas CSV/PNG, botones
  «↑ Arriba», «Copiar enlace» e «Imprimir», enlaces «Catálogo»,
  «Sección …» y «Método», migas Inicio/Sección, tiempo de lectura,
  favicon, fuentes/licencias en el footer) y se añade la tercera miga de
  pan con el análisis actual (aria-current="page") en subrutas de deporte
  (`docs/common.js` + `docs/style.css`), oculta en impresión vía
  .breadcrumb; en la landing de sección no se añade.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas, las 4 landings tocadas y
  la raíz: cero) y contrastes escenificados en el copy nuevo; cifras,
  fechas, fuentes y disclaimers sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 96 (todos PASS)
- 4 scripts ejecutados OK; 4 tests nuevos + suite completa: 380
  archivos PASS, 0 FAIL; `node --check` en 379 JS, 0 FAIL;
  `python3 scripts/audit_site.py --strict`: 385 páginas canónicas +
  383 stubs, 0 errores, 0 avisos; servidor local HTTP 200 en `/`, las
  6 landings de deporte, las 4 páginas nuevas, stubs de muestra
  (incl. `seccion-futbol.html` y las 4 planas nuevas), sus 4 JSON,
  favicon, common.js y style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 96
```bash
python3 football/src/wc2022_pass_entropy_possession_length_skew.py
python3 tennis/src/atp_style_fingerprint_own_entry_level_opponent_age.py
python3 nfl/src/nfl_punt_landing_international_designated_roof_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_score_platoon_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/common.js docs/*/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 380: entropía curtosis de longitud de la posesión (fútbol)
- Verificación/pivote: 376 asimetría, 372 CV, 368 DE, 364 rango, 360
  IQR, 356 mínimo, 352 máximo, 348 mediana, 344 media y 340 varianza ya
  existían; la curtosis en exceso m4/m2^2−3 por posesión, bandas <−1 /
  [−1,0) / [0,1) / ≥1, no existía.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_length_kurtosis.py`
  → `docs/data/wc2022_pass_entropy_possession_length_kurtosis.json`.
- 68,515 pases, 10,457 posesiones: <−1 5.256 bits/acierto 76.23%,
  [−1,0) 5.222/84.02%, [0,1) 5.289 con 62.84% de 1 pase (mecánica),
  ≥1 5.206/87.79%/tiro 14.19%/16.06 pases por posesión; sin 1 pase
  [0,1) baja a 5.224; r mediana curtosis-entropía −0.143.

## Pieza 381: huella entrada propia × nivel × altura rival (tenis)
- Verificación/pivote: 377 edad rival, 373 mano rival, 369 mano propia,
  365 superficie, 361 edad propia y entrada×superficie×altura rival ya
  existían; el triple entrada×nivel×altura rival (<186/186–190/191+ cm),
  sin superficie, no existía.
- Comando: `python3 tennis/src/atp_style_fingerprint_own_entry_level_opponent_height.py`
  → `docs/data/atp_style_own_entry_level_opponent_height.json`.
- 25,462 partidos G/M/A, 36 celdas: Q en G −5.30 pp contra rival <186
  (n=405) y −4.13 contra 191+ (n=300), interacción +1.17; las nueve
  interacciones positivas; 13/36 chicas, 0 ausentes; corte 2026-05-25.

## Pieza 382: caída internacional designado × descanso × origen (NFL)
- Verificación/pivote: designado×clima ya existía (362 clima-texto, 366
  viento, 370 temperatura, 374 superficie, 378 techo), igual que
  internacional×descanso sin designado y 330 designado; se pivota al
  triple internacional×designado×descanso proxy×origen, que no existía.
- Comando: `python3 nfl/src/nfl_punt_landing_international_designated_rest_origin.py`
  → `docs/data/nfl_punt_landing_international_designated_rest_origin.json`.
- Intl con anterior 188 despejes/22 partidos: normal 180 (local
  designado −1.53 yd n=86/21, visitante −4.11 n=94/21, DiD −2.58),
  largo 8 en 1 partido, corto/bye+ ausentes; 752 sin anterior fuera.

## Pieza 383: entropía entrada exacta × bases × platoon, BIP (MLB)
- Verificación/pivote: 379 marcador×platoon, entrada exacta×bases sin
  platoon, bases×conteo y 367 bases×mitad ya existían; el triple
  entrada exacta×bases (vacías/solo 1ª/RISP)×platoon no existía.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_exact_base_platoon_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_exact_base_platoon.json`.
- 123,869 BIP, 60 celdas: contrario−mismo 7–9 +0.080 bits vacías,
  +0.113 solo 1ª, +0.120 RISP; RISP−vacías 7–9 +0.053 mismo/+0.093
  contrario; 4/60 chicas, 0 ausentes.

## Sitio wave 97 + polish round 94 + URLs limpias por deporte
- Nuevas páginas canónicas: `docs/futbol/entropia-curtosis-longitud-posesion.html`,
  `docs/tenis/huella-entrada-nivel-altura-rival.html`,
  `docs/nfl/caida-internacional-designado-descanso-origen.html`,
  `docs/mlb/entropia-entrada-exacta-bases-platoon.html` (+JS en su
  carpeta), mismo diseño editorial español, barras por radio, tablas
  ordenables, avisos de selección/mecánica/composición/celda chica/
  BIP/proxy/ausencia. Verificación de duplicado: fútbol/tenis/MLB
  nuevos; NFL designado×clima ya existía y se pivotó a descanso.
- URLs limpias: Fútbol 97 análisis, NFL 96, MLB 93, Tenis 95, F1 1
  (método), NBA 0 (bloqueado declarado); raíz = home con catálogo.
  389 páginas canónicas con navegación completa (los 4 enlaces nuevos
  insertados en las 385 previas) y canonical absoluto por página.
  **URLs viejas preservadas:** 387 stubs en cada URL plana (incl.
  `seccion-*.html` y las 4 nuevas) con meta refresh, rel=canonical,
  enlace visible y hash preservado.
- Landings de sección actualizadas con conteos y enlaces (Fútbol 97,
  NFL 96, MLB 93, Tenis 95, F1 1, NBA 0); veredicto y KPI reciente de
  cada landing apuntan a la pieza nueva. Hero de la raíz a 382/364/384
  con ticker de titulares reales de la wave y 4 tarjetas nuevas en el
  catálogo. Notebooks 380-383 (364 total). Borradores wave97 sin
  publicar, con URLs limpias. README: mapa de URLs, secciones 380-383.
  Calendario: wave 97.
- Polish 94: se mantiene el estándar de la 93 (hero con contadores y
  ticker, catálogo buscable/filtrable/ordenable con sparklines, visual
  lead con idea en una frase y cifras grandes, metodología plegable,
  tema claro/oscuro persistente, nav fija + progreso de lectura, reveals,
  tooltip, filtro de barras, pasar vistas, descargas CSV/PNG, botones
  «↑ Arriba», «Copiar enlace» e «Imprimir», enlaces «Catálogo»,
  «Sección …» y «Método», migas Inicio/Sección/Análisis, tiempo de
  lectura, favicon, fuentes/licencias en el footer) y la miga del
  análisis actual lleva el título completo en `title` con
  `data-polish="94"` (`docs/common.js`) y se trunca con elipsis en
  pantallas angostas (`docs/style.css`); oculta en impresión vía
  .breadcrumb.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas, las 4 landings tocadas y
  la raíz: cero) y contrastes escenificados en el copy nuevo; cifras,
  fechas, fuentes y disclaimers sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 97 (todos PASS)
- 4 scripts ejecutados OK; 4 tests nuevos + suite completa: 384
  archivos PASS, 0 FAIL; `node --check` en 383 JS, 0 FAIL;
  `python3 scripts/audit_site.py --strict`: 389 páginas canónicas +
  387 stubs, 0 errores, 0 avisos; servidor local HTTP 200 en `/`, las
  6 landings de deporte, las 4 páginas nuevas, stubs de muestra
  (incl. `seccion-futbol.html` y las 4 planas nuevas), sus 4 JSON,
  favicon, common.js y style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 97
```bash
python3 football/src/wc2022_pass_entropy_possession_length_kurtosis.py
python3 tennis/src/atp_style_fingerprint_own_entry_level_opponent_height.py
python3 nfl/src/nfl_punt_landing_international_designated_rest_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_base_platoon_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/common.js docs/*/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 384: entropía varianza de duración de la posesión (fútbol)
- Verificación/pivote: la entropía por longitud del pase ya existía
  (340 varianza, 344 media, 348 mediana, 352 máximo, 356 mínimo, 360
  IQR, 364 rango, 368 DE, 372 CV, 376 asimetría, 380 curtosis) y 252
  cubrió la duración total; se pivota a la varianza poblacional de los
  intervalos entre pases consecutivos (timestamp, s²), bandas <1 /
  [1,4) / [4,9) / ≥9, que no existía.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_duration_variance.py`
  → `docs/data/wc2022_pass_entropy_possession_duration_variance.json`.
- 68,515 pases, 10,457 posesiones: <1 5.238 bits/acierto 72.72%
  (mecánica, 3,060 con varianza 0), [1,4) 5.213/86.04%, [4,9)
  5.266/tiro 19.39%, ≥9 5.364/76.43%/tiro 15.14% (370 posesiones);
  sin 1 pase la banda baja marca 5.200; r mediana varianza-entropía
  0.957 en bandas finas, mecánica declarada.

## Pieza 385: huella entrada propia × nivel × edad propia (tenis)
- Verificación/pivote: 381 altura rival, 377 edad rival, 373 mano
  rival, 369 mano propia, 365 superficie, 361 edad propia marginal y
  entrada×superficie×edad propia ya existían; el triple
  entrada×nivel×edad propia (<25/25–29/30+), sin superficie, no existía.
- Comando: `python3 tennis/src/atp_style_fingerprint_own_entry_level_own_age.py`
  → `docs/data/atp_style_own_entry_level_own_age.json`.
- 25,462 partidos G/M/A, 36 celdas: WC en A −6.04 pp con <25
  (n=1,040) y −2.62 con 30+ (n=516), interacción +3.42; Q en G
  −5.44 y −6.03 (30+ chica); 12/36 chicas, 0 ausentes; corte 2026-05-25.

## Pieza 386: caída internacional designado × fase de semana × origen (NFL)
- Verificación/pivote: designado×clima/descanso ya existía (362
  clima-texto, 366 viento, 370 temperatura, 374 superficie, 378 techo,
  382 descanso), igual que internacional×fase sin designado; el triple
  internacional×designado×fase de semana (temprana 1–6/media
  7–12/tardía 13–18)×origen no existía.
- Comando: `python3 nfl/src/nfl_punt_landing_international_designated_week_phase_origin.py`
  → `docs/data/nfl_punt_landing_international_designated_week_phase_origin.json`.
- Intl 197 despejes/24 partidos: temprana 110 (local designado
  −2.65 yd n=55/14, visitante −2.70 n=55/14, DiD −0.05), media 87
  (local −0.64 n=39/10, visitante −4.91 n=48/10, DiD −4.27), tardía
  ausente declarada.

## Pieza 387: entropía entrada exacta × conteo × platoon, BIP (MLB)
- Verificación/pivote: 383 bases×platoon, 379 marcador×platoon,
  entrada exacta×conteo sin platoon y conteo×bases ya existían; el
  triple entrada exacta×conteo (temprano/bateador/2 strikes)×platoon
  no existía.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_exact_count_platoon_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_exact_count_platoon.json`.
- 123,869 BIP, 60 celdas: contrario−mismo 7–9 +0.186 bits temprano,
  +0.086 bateador, +0.020 con 2 strikes; 2 strikes−temprano 7–9
  +0.115 mismo/−0.051 contrario; 19/60 chicas, 0 ausentes.

## Sitio wave 98 + polish round 95 + URLs limpias por deporte
- Nuevas páginas canónicas: `docs/futbol/entropia-varianza-duracion-posesion.html`,
  `docs/tenis/huella-entrada-nivel-edad-propia.html`,
  `docs/nfl/caida-internacional-designado-fase-semana-origen.html`,
  `docs/mlb/entropia-entrada-exacta-conteo-platoon.html` (+JS en su
  carpeta), mismo diseño editorial español, barras por radio, tablas
  ordenables, avisos de pivote/mecánica/composición/celda
  chica/BIP/ausencia. Verificación de duplicado: fútbol pivotado de
  longitud a duración; tenis/NFL/MLB triples nuevos.
- URLs limpias: Fútbol 98 análisis, NFL 97, MLB 94, Tenis 96, F1 1
  (método), NBA 0 (bloqueado declarado); raíz = home con catálogo.
  393 páginas canónicas con navegación completa (los 4 enlaces nuevos
  insertados en las 389 previas) y canonical absoluto por página.
  **URLs viejas preservadas:** 391 stubs en cada URL plana (incl.
  `seccion-*.html` y las 4 nuevas) con meta refresh, rel=canonical,
  enlace visible y hash preservado.
- Landings de sección actualizadas con conteos y enlaces (Fútbol 98,
  NFL 97, MLB 94, Tenis 96, F1 1, NBA 0); veredicto y KPI reciente de
  cada landing apuntan a la pieza nueva. Hero de la raíz a 386/368/388
  con ticker de titulares reales de la wave y 4 tarjetas nuevas en el
  catálogo. Notebooks 384-387 (368 total). Borradores wave98 sin
  publicar, con URLs limpias. README: mapa de URLs, secciones 384-387.
  Calendario: wave 98.
- Polish 95: se mantiene el estándar de la 94 (hero con contadores y
  ticker, catálogo buscable/filtrable/ordenable con sparklines, visual
  lead con idea en una frase y cifras grandes, metodología plegable,
  tema claro/oscuro persistente, nav fija + progreso de lectura, reveals,
  tooltip, filtro de barras, pasar vistas, descargas CSV/PNG, botones
  «↑ Arriba», «Copiar enlace» e «Imprimir», enlaces «Catálogo»,
  «Sección …» y «Método», migas Inicio/Sección/Análisis con título
  completo y elipsis en pantallas angostas, tiempo de lectura, favicon,
  fuentes/licencias en el footer) y el skip-link mueve el foco al
  contenido (`main tabindex=-1`, `data-polish="95"` en
  `docs/common.js`, sin outline visible en `docs/style.css`); oculta
  en impresión vía .skip-link.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas, las 4 landings tocadas y
  la raíz: cero) y contrastes escenificados en el copy nuevo; cifras,
  fechas, fuentes y disclaimers sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 98 (todos PASS)
- 4 scripts ejecutados OK; 4 tests nuevos + suite completa: 388
  archivos PASS, 0 FAIL; `node --check` en 387 JS, 0 FAIL;
  `python3 scripts/audit_site.py --strict`: 393 páginas canónicas +
  391 stubs, 0 errores, 0 avisos; servidor local HTTP 200 en `/`, las
  6 landings de deporte, las 4 páginas nuevas, stubs de muestra
  (incl. `seccion-futbol.html` y las 4 planas nuevas), sus 4 JSON,
  favicon, common.js y style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 98
```bash
python3 football/src/wc2022_pass_entropy_possession_duration_variance.py
python3 tennis/src/atp_style_fingerprint_own_entry_level_own_age.py
python3 nfl/src/nfl_punt_landing_international_designated_week_phase_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_count_platoon_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/common.js docs/*/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 388: entropía intervalo medio de la posesión (fútbol)
- Verificación/pivote: 384 cubrió la varianza de los intervalos entre
  pases y 252 la duración total; la media del intervalo entre pases
  consecutivos (timestamp, s), bandas <2 / [2,3) / [3,4) / ≥4, no existía.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_interval_mean.py`
  → `docs/data/wc2022_pass_entropy_possession_interval_mean.json`.
- 68,515 pases, 10,457 posesiones: <2 4.920 bits/acierto 65.81%
  (mecánica, 1,725 de un pase valen 0; sin ellas 4.657/74.33%),
  [2,3) 5.151/84.46%, [3,4) 5.275/85.48%/tiro 13.52%, ≥4
  5.447/76.03%/tiro 15.43% (1,607 posesiones); r entropía-tiro
  0.946 en bandas finas, mecánica declarada.

## Pieza 389: huella entrada propia × nivel × altura propia (tenis)
- Verificación/pivote: 385 edad propia, 381 altura rival, 377 edad
  rival, 373 mano rival, 369 mano propia, 365 superficie y
  entrada×superficie×altura propia ya existían; el triple
  entrada×nivel×altura propia (<186/186–190/191+ cm), sin superficie,
  no existía.
- Comando: `python3 tennis/src/atp_style_fingerprint_own_entry_level_own_height.py`
  → `docs/data/atp_style_own_entry_level_own_height.json`.
- 25,462 partidos G/M/A, 36 celdas: Q en M −0.81 pp con <186
  (n=719) y −3.56 con 191+ (n=337), interacción −2.75; Q en G
  −3.70/−5.13; WC en A plano −3.18/−3.67; 14/36 chicas, 0 ausentes;
  corte 2026-05-25.

## Pieza 390: caída internacional designado × pool de estadio × origen (NFL)
- Verificación/pivote: el pool de estadio sin designado ya existía,
  igual que designado×fase/clima/descanso (362–386); el cruce
  internacional×designado×pool de estadio (Tottenham/Wembley/
  Frankfurt/resto)×origen, contra Home del mismo designado, no existía.
- Comando: `python3 nfl/src/nfl_punt_landing_international_designated_stadium_pool_origin.py`
  → `docs/data/nfl_punt_landing_international_designated_stadium_pool_origin.json`.
- Intl 197 despejes/24 partidos: Frankfurt local +10.82 yd (n=10/2
  partidos), visitante −10.44 (n=12/2), DiD −21.26 (celda chica, no
  titular de efecto); Tottenham DiD +1.27, Wembley +1.60, resto
  −0.39; 22/24 celdas chicas, 2 ausentes declaradas.

## Pieza 391: entropía entrada exacta × outs × platoon, BIP (MLB)
- Verificación/pivote: 387 conteo×platoon, 383 bases×platoon, 379
  marcador×platoon, entrada exacta×outs sin platoon y outs×mitad ya
  existían; el triple entrada exacta×outs (0/1/2)×platoon no existía.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_exact_outs_platoon_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_exact_outs_platoon.json`.
- 123,869 BIP, 60 celdas: contrario−mismo 7–9 +0.096 bits con 0
  outs, +0.127 con 1 out, +0.062 con 2 outs; 2 outs−0 7–9
  +0.041 mismo/+0.007 contrario; 6/60 chicas, 0 ausentes.

## Sitio wave 99 + polish round 96 + URLs limpias por deporte
- Nuevas páginas canónicas: `docs/futbol/entropia-intervalo-medio-posesion.html`,
  `docs/tenis/huella-entrada-nivel-altura-propia.html`,
  `docs/nfl/caida-internacional-designado-estadio-origen.html`,
  `docs/mlb/entropia-entrada-exacta-outs-platoon.html` (+JS en su
  carpeta), mismo diseño editorial español, barras por radio, tablas
  ordenables, avisos de pivote/mecánica/composición/celda
  chica/BIP/ausencia. Verificación de duplicado: los cuatro cruces
  eran nuevos (pivotes declarados arriba).
- URLs limpias: Fútbol 99 análisis, NFL 98, MLB 95, Tenis 97, F1 1
  (método), NBA 0 (bloqueado declarado); raíz = home con catálogo.
  397 páginas canónicas con navegación completa (los 4 enlaces nuevos
  insertados en las 393 previas) y canonical absoluto por página.
  **URLs viejas preservadas:** 395 stubs en cada URL plana (incl.
  `seccion-*.html` y las 4 nuevas) con meta refresh, rel=canonical,
  enlace visible y hash preservado.
- Landings de sección actualizadas con conteos y enlaces (Fútbol 99,
  NFL 98, MLB 95, Tenis 97, F1 1, NBA 0); veredicto y KPI reciente de
  cada landing apuntan a la pieza nueva. Hero de la raíz a 390/372/392
  con ticker de titulares reales de la wave y 4 tarjetas nuevas en el
  catálogo. Notebooks 388-391 (372 total). Borradores wave99 sin
  publicar, con URLs limpias. README: mapa de URLs, secciones 388-391.
  Calendario: wave 99.
- Polish 96: se mantiene el estándar de la 95 (hero con contadores y
  ticker, catálogo buscable/filtrable/ordenable con sparklines, visual
  lead con idea en una frase y cifras grandes, metodología plegable,
  tema claro/oscuro persistente, nav fija + progreso de lectura, reveals,
  tooltip, filtro de barras, pasar vistas, descargas CSV/PNG, botones
  «↑ Arriba», «Copiar enlace» e «Imprimir», enlaces «Catálogo»,
  «Sección …» y «Método», migas Inicio/Sección/Análisis con título
  completo y elipsis en pantallas angostas, tiempo de lectura, favicon,
  fuentes/licencias en el footer, skip-link con foco al contenido) y el
  summary de cada grupo de navegación anuncia `aria-expanded`
  sincronizado al abrir/cerrar (`data-polish="96"` en `docs/common.js`,
  foco visible en `docs/style.css`); oculta en impresión.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas, las 4 landings tocadas y
  la raíz: cero) y contrastes escenificados en el copy nuevo; cifras,
  fechas, fuentes y disclaimers sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 99 (todos PASS)
- 4 scripts ejecutados OK; 4 tests nuevos + suite completa: 392
  archivos PASS, 0 FAIL; `node --check` en 391 JS, 0 FAIL;
  `python3 scripts/audit_site.py --strict`: 397 páginas canónicas +
  395 stubs, 0 errores, 0 avisos; servidor local HTTP 200 en `/`, las
  6 landings de deporte, las 4 páginas nuevas, stubs de muestra
  (incl. `seccion-futbol.html` y las 4 planas nuevas), sus 4 JSON,
  favicon, common.js y style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 99
```bash
python3 football/src/wc2022_pass_entropy_possession_interval_mean.py
python3 tennis/src/atp_style_fingerprint_own_entry_level_own_height.py
python3 nfl/src/nfl_punt_landing_international_designated_stadium_pool_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_outs_platoon_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/common.js docs/*/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 392: entropía intervalo mediano de la posesión (fútbol)
- Verificación/pivote: 388 cubrió la media del intervalo entre pases y
  384 su varianza; la mediana del intervalo entre pases consecutivos
  (timestamp, s), bandas <2 / [2,3) / [3,4) / ≥4, no existía.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_interval_median.py`
  → `docs/data/wc2022_pass_entropy_possession_interval_median.json`.
- 68,515 pases, 10,457 posesiones: <2 5.003 bits/acierto 70.70%
  (mecánica, 1,725 de un pase valen 0; sin ellas 4.852/76.80%),
  [2,3) 5.181/85.97%, [3,4) 5.357/83.00%/tiro 13.54%, ≥4
  5.436/73.39%/tiro 14.82% (1,208 posesiones); r entropía-tiro
  0.931 en bandas finas, mecánica declarada.

## Pieza 393: huella entrada propia × cuadro × superficie (tenis)
- Verificación/pivote: entrada propia × nivel × mano propia ya era la
  369 (duplicado verificado); se pivota al triple entrada propia ×
  cohorte de cuadro (chico ≤32 / mediano 48–64 / grande 96–128) ×
  superficie (dura/arcilla/hierba), que no existía.
- Comando: `python3 tennis/src/atp_style_fingerprint_own_entry_draw_surface.py`
  → `docs/data/atp_style_own_entry_draw_surface.json`.
- 25,462 partidos G/M/A, 36 celdas: Q en dura −3.25 pp chico
  (n=1,685) y −4.22 grande (n=954), interacción −0.97; Q en arcilla
  −2.96/−4.11; WC en dura al revés −4.73/−2.35 (+2.38); 13/36
  chicas, 1 ausente (LL hierba mediano); corte 2026-05-25.

## Pieza 394: caída internacional designado × ventana de inicio × origen (NFL)
- Verificación/pivote: 302 ventana de inicio total, 318 internacional
  de mañana sin designado y designado×estadio/fase/descanso (362–390)
  ya existían; el cruce internacional×designado×ventana de inicio
  (mañana <13 ET / resto ≥13 ET, start_time ET verificado en 302;
  13–15/16–18/≥19 agrupadas en resto y declarado)×origen no existía.
- Comando: `python3 nfl/src/nfl_punt_landing_international_designated_start_window_origin.py`
  → `docs/data/nfl_punt_landing_international_designated_start_window_origin.json`.
- Intl 197 despejes/24 partidos: mañana 180/21 (local designado
  −1.55 yd n=86, visitante −3.93 n=94, DiD −2.38; DiD caída −0.34),
  resto 17/3 (local −5.96 n=8, visitante −0.70 n=9, DiD +5.26, no
  titular de horario); 12/12 celdas chicas, 0 ausentes.

## Pieza 395: entropía entrada exacta × mitad × platoon, BIP (MLB)
- Verificación/pivote: entrada exacta × marcador × platoon ya era la
  379 (duplicado verificado), igual que 383 bases, 387 conteo y 391
  outs × platoon; se pivota al triple entrada exacta×mitad
  (alta/baja)×platoon, que no existía.
- Comando: `python3 mlb/src/mlb_pitch_entropy_inning_exact_half_platoon_bip.py`
  → `docs/data/mlb_pitch_entropy_inning_exact_half_platoon.json`.
- 123,869 BIP, 40 celdas: contrario−mismo 7–9 +0.099 bits alta,
  +0.090 baja; baja−alta 7–9 +0.036 mismo/+0.027 contrario,
  interacción −0.009; baja 9ª seleccionada (−0.216 contrario);
  4/40 chicas, 0 ausentes.

## Sitio wave 100 + polish round 97 + URLs limpias por deporte
- Nuevas páginas canónicas: `docs/futbol/entropia-intervalo-mediano-posesion.html`,
  `docs/tenis/huella-entrada-cuadro-superficie.html`,
  `docs/nfl/caida-internacional-designado-ventana-inicio-origen.html`,
  `docs/mlb/entropia-entrada-exacta-mitad-platoon.html` (+JS en su
  carpeta), mismo diseño editorial español, barras por radio, tablas
  ordenables, avisos de pivote/mecánica/composición/celda
  chica/BIP/ausencia. Verificación de duplicado: fútbol y NFL nuevos;
  tenis pivotado de 369 (nivel×mano propia) a cuadro×superficie y MLB
  pivotado de 379 (marcador×platoon) a mitad×platoon.
- URLs limpias: Fútbol 100 análisis, NFL 99, MLB 96, Tenis 98, F1 1
  (método), NBA 0 (bloqueado declarado); raíz = home con catálogo.
  401 páginas canónicas con navegación completa (los 4 enlaces nuevos
  insertados en las 397 previas) y canonical absoluto por página.
  **URLs viejas preservadas:** 399 stubs en cada URL plana (incl.
  `seccion-*.html` y las 4 nuevas) con meta refresh, rel=canonical,
  enlace visible y hash preservado.
- Landings de sección actualizadas con conteos y enlaces (Fútbol 100,
  NFL 99, MLB 96, Tenis 98, F1 1, NBA 0); veredicto y KPI reciente de
  cada landing apuntan a la pieza nueva. Hero de la raíz a 394/376/396
  con ticker de titulares reales de la wave y 4 tarjetas nuevas en el
  catálogo. Notebooks 392-395 (376 total). Borradores wave100 sin
  publicar, con URLs limpias. README: mapa de URLs, secciones 392-395.
  Calendario: wave 100.
- Polish 97: se mantiene el estándar de la 96 (hero con contadores y
  ticker, catálogo buscable/filtrable/ordenable con sparklines, visual
  lead con idea en una frase y cifras grandes, metodología plegable,
  tema claro/oscuro persistente, nav fija + progreso de lectura, reveals,
  tooltip, filtro de barras, pasar vistas, descargas CSV/PNG, botones
  «↑ Arriba», «Copiar enlace» e «Imprimir», enlaces «Catálogo»,
  «Sección …» y «Método», migas Inicio/Sección/Análisis con título
  completo y elipsis en pantallas angostas, tiempo de lectura, favicon,
  fuentes/licencias en el footer, skip-link con foco al contenido,
  summary con aria-expanded) y el summary de cada grupo de navegación
  lleva `aria-label` con sección y estado sincronizado al abrir/cerrar
  (`data-polish="97"` en `docs/common.js`); oculta en impresión.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas, las 4 landings tocadas y
  la raíz: cero) y contrastes escenificados en el copy nuevo; cifras,
  fechas, fuentes y disclaimers sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 100 (todos PASS)
- 4 scripts ejecutados OK; 4 tests nuevos + suite completa: 396
  archivos PASS, 0 FAIL; `node --check` en 395 JS, 0 FAIL;
  `python3 scripts/audit_site.py --strict`: 401 páginas canónicas +
  399 stubs, 0 errores, 0 avisos; servidor local HTTP 200 en `/`, las
  6 landings de deporte, las 4 páginas nuevas, stubs de muestra
  (incl. `seccion-futbol.html` y las 4 planas nuevas), sus 4 JSON,
  favicon, common.js y style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 100
```bash
python3 football/src/wc2022_pass_entropy_possession_interval_median.py
python3 tennis/src/atp_style_fingerprint_own_entry_draw_surface.py
python3 nfl/src/nfl_punt_landing_international_designated_start_window_origin.py
python3 mlb/src/mlb_pitch_entropy_inning_exact_half_platoon_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/common.js docs/*/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Pieza 396: entropía intervalo máximo de la posesión (fútbol)
- Verificación/pivote: 392 cubrió la mediana del intervalo entre pases,
  388 su media y 384 su varianza; el máximo intervalo entre pases
  consecutivos (timestamp, s), bandas <3 / [3,5) / [5,8) / ≥8, no existía.
- Comando: `python3 football/src/wc2022_pass_entropy_possession_interval_max.py`
  → `docs/data/wc2022_pass_entropy_possession_interval_max.json`.
- 68,515 pases, 10,457 posesiones: <3 4.987 bits/acierto 65.99%
  (mecánica, 1,725 de un pase valen 0; sin ellas 4.802/73.30%),
  [3,5) 5.257/78.92%/tiro 8.92%, [5,8) 5.251/85.61%/tiro 13.19%,
  ≥8 5.260/85.46%/tiro 20.00% (1,315 posesiones); entropía plana
  desde [3,5), tiro mecánico por longitud declarado.

## Pieza 397: huella entrada propia × cuadro × mano propia (tenis)
- Verificación/pivote: entrada propia × cuadro × superficie ya era la
  393 y entrada × nivel × mano propia la 369; el triple entrada propia
  × cohorte de cuadro (chico ≤32 / mediano 48–64 / grande 96–128) ×
  mano propia (zurdo/diestro) no existía.
- Comando: `python3 tennis/src/atp_style_fingerprint_own_entry_draw_own_hand.py`
  → `docs/data/atp_style_own_entry_draw_own_hand.json`.
- 25,392 partidos G/M/A, 24 celdas: Q diestro −3.46 pp chico
  (n=2,659) y −4.56 grande (n=1,318), interacción −1.10; Q zurdo
  −2.16/−1.32, interacción +0.84; WC zurdo grande −6.90 chica
  (n=78); 7/24 chicas, 0 ausentes; corte 2026-05-25.

## Pieza 398: caída internacional designado × año × origen (NFL)
- Verificación/pivote: internacional × año sin designado y designado ×
  ventana de inicio (394)/estadio/fase/descanso ya existían; el cruce
  internacional×designado×año (2021–2025)×origen contra Home del mismo
  designado y origen no existía.
- Comando: `python3 nfl/src/nfl_punt_landing_international_designated_year_origin.py`
  → `docs/data/nfl_punt_landing_international_designated_year_origin.json`.
- Intl 197 despejes/24 partidos: DiD visitante−local designado
  −9.61 yd en 2023 (24/25, 5 partidos por lado), +5.70 en 2024,
  −1.45 en 2025 (28/29, 7 por lado); 2021 suma 14 despejes/2
  partidos; 30/30 celdas chicas, 0 ausentes; sin titular de año.

## Pieza 399: entropía día de semana × platoon, BIP (MLB)
- Verificación/pivote: entrada exacta × bases × mitad y entrada exacta
  × conteo × mitad ya existían (duplicados verificados), igual que día
  × marcador/entrada/bases/outs/conteo; se pivota a día de semana
  (game_date) × platoon (mismo/contrario), que no existía.
- Comando: `python3 mlb/src/mlb_pitch_entropy_weekday_platoon_bip.py`
  → `docs/data/mlb_pitch_entropy_weekday_platoon.json`.
- 123,869 BIP, 14 celdas: contrario−mismo +0.090 bits entre semana,
  +0.068 fin de semana; fin−entre +0.014 mismo/−0.008 contrario,
  interacción −0.022; por día +0.058 (domingo) a +0.110 (miércoles);
  0/14 chicas, 0 ausentes.

## Sitio wave 101 + polish round 98 + URLs limpias por deporte
- Nuevas páginas canónicas: `docs/futbol/entropia-intervalo-maximo-posesion.html`,
  `docs/tenis/huella-entrada-cuadro-mano-propia.html`,
  `docs/nfl/caida-internacional-designado-ano-origen.html`,
  `docs/mlb/entropia-dia-platoon.html` (+JS en su carpeta), mismo diseño
  editorial español, barras por radio, tablas ordenables, avisos de
  pivote/mecánica/composición/celda chica/BIP/ausencia. Verificación de
  duplicado: fútbol, tenis y NFL nuevos; MLB pivotado de entrada
  exacta × bases/conteo × mitad (ya existían) a día × platoon.
- URLs limpias: Fútbol 101 análisis, NFL 100, MLB 97, Tenis 99, F1 1
  (método), NBA 0 (bloqueado declarado); raíz = home con catálogo.
  405 páginas canónicas con navegación completa (los 4 enlaces nuevos
  insertados en las 401 previas) y canonical absoluto por página.
  **URLs viejas preservadas:** 403 stubs en cada URL plana (incl.
  `seccion-*.html` y las 4 nuevas) con meta refresh, rel=canonical,
  enlace visible y hash preservado.
- Landings de sección actualizadas con conteos y enlaces (Fútbol 101,
  NFL 100, MLB 97, Tenis 99, F1 1, NBA 0); veredicto y KPI reciente de
  cada landing apuntan a la pieza nueva. Hero de la raíz a 398/380/400
  con ticker de titulares reales de la wave y 4 tarjetas nuevas en el
  catálogo. Notebooks 396-399 (380 total). Borradores wave101 sin
  publicar, con URLs limpias. README: mapa de URLs, secciones 396-399.
  Calendario: wave 101.
- Polish 98: se mantiene el estándar de la 97 (hero con contadores y
  ticker, catálogo buscable/filtrable/ordenable con sparklines, visual
  lead con idea en una frase y cifras grandes, metodología plegable,
  tema claro/oscuro persistente, nav fija + progreso de lectura, reveals,
  tooltip, filtro de barras, pasar vistas, descargas CSV/PNG, botones
  «↑ Arriba», «Copiar enlace» e «Imprimir», enlaces «Catálogo»,
  «Sección …» y «Método», migas Inicio/Sección/Análisis con título
  completo y elipsis en pantallas angostas, tiempo de lectura, favicon,
  fuentes/licencias en el footer, skip-link con foco al contenido,
  summary con aria-expanded y aria-label) y el summary de cada grupo de
  navegación apunta con `aria-controls` a su panel
  (`data-polish="98"` en `docs/common.js`); oculta en impresión.
  Corrección incluida: el cfg de barras de las 4 páginas wave 100
  quedaba como texto de nota y las barras no renderizaban; ahora es
  [filas, clave, formato] como en el resto del sitio (claves verificadas
  contra cada JSON).
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas: cero) y contrastes
  escenificados en el copy nuevo; cifras, fechas, fuentes y disclaimers
  sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 101 (todos PASS)
- 4 scripts ejecutados OK; 4 tests nuevos + suite completa: 400
  archivos PASS, 0 FAIL; `node --check` en 399 JS, 0 FAIL;
  `python3 scripts/audit_site.py --strict`: 405 páginas canónicas +
  403 stubs, 0 errores, 0 avisos; servidor local HTTP 200 en `/`, las
  6 landings de deporte, las 4 páginas nuevas, stubs de muestra
  (incl. `seccion-futbol.html` y las 4 planas nuevas), sus 4 JSON,
  favicon, common.js y style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 101
```bash
python3 football/src/wc2022_pass_entropy_possession_interval_max.py
python3 tennis/src/atp_style_fingerprint_own_entry_draw_own_hand.py
python3 nfl/src/nfl_punt_landing_international_designated_year_origin.py
python3 mlb/src/mlb_pitch_entropy_weekday_platoon_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/common.js docs/*/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Wave 102, piezas 400-403 (2026-12-13, local, sin push)
- 400 fútbol entropía intervalo mínimo posesión: bandas <1/[1,2)/
  [2,3)/≥3 s; ≥3 s 5.418 bits, acierto 65.93%, tiro 11.86%;
  [2,3) 5.424 bits; <1 s 5.166 bits con mecánica de 1 pase
  (sin ellas 5.123 bits, acierto 86.89%). Distinto de 396/392/388/384.
- 401 tenis huella entrada × cuadro × mano del rival: directo rival
  zurdo−diestro −0.11 pp hold en cuadro chico, −0.66 mediano,
  +0.45 grande; Q grande −4.80 pp con rival zurdo (n=200);
  7/24 celdas chicas, 0 ausentes, corte 2026-05-25.
- 402 NFL caída intl designado × línea total × origen: pivote
  verificado (designado×estadio 390, ×superficie 374, ×descanso 382
  y origen×designado total 306 ya existían; se eligió total_line
  ≤42/(42,46]/>46). DiD visitante−local designado −4.66 yd con
  total ≤42, −0.01 en (42,46], +1.30 con total >46; 18/18 celdas
  chicas, 0 ausentes, sin hang time, no es consejo de apuestas.
- 403 MLB entropía mes × platoon BIP: contrario−mismo +0.087 bits
  primera mitad, +0.078 segunda, interacción −0.009; positivo los
  7 meses (+0.022 marzo parcial a +0.112 septiembre); 0/14 chicas,
  0 ausentes, 123,869 BIP.
- Comando: los 4 scripts de la sección Reproducir wave 102 →
  4 JSON en `docs/data/`.

## Sitio wave 102 + polish round 99 + URLs limpias por deporte
- Nuevas páginas canónicas: `docs/futbol/entropia-intervalo-minimo-posesion.html`,
  `docs/tenis/huella-entrada-cuadro-mano-rival.html`,
  `docs/nfl/caida-internacional-designado-total-origen.html`,
  `docs/mlb/entropia-mes-platoon.html` (+JS en su carpeta), mismo
  diseño editorial español, barras por radio, tablas ordenables,
  avisos de pivote/mecánica/composición/celda chica/BIP/ausencia.
- URLs limpias: Fútbol 102 análisis, NFL 101, MLB 98, Tenis 100,
  F1 1 (método), NBA 0 (bloqueado declarado); raíz = home con
  catálogo. 409 páginas canónicas con navegación completa (los 4
  enlaces nuevos insertados en las 405 previas) y canonical absoluto
  por página. **URLs viejas preservadas:** 407 stubs en cada URL
  plana (incl. `seccion-*.html` y las 4 nuevas) con meta refresh,
  rel=canonical, enlace visible y hash preservado.
- Landings de sección actualizadas con conteos y enlaces (Fútbol
  102, NFL 101, MLB 98, Tenis 100, F1 1, NBA 0); veredicto y KPI
  reciente de cada landing apuntan a la pieza nueva. Hero de la raíz
  a 402/384/404 con ticker de titulares reales de la wave y 4
  tarjetas nuevas en el catálogo. Notebooks 400-403 (384 total).
  Borradores wave102 sin publicar, con URLs limpias. README: mapa de
  URLs, secciones 400-403. Calendario: wave 102.
- Polish 99: se mantiene el estándar de la 98 (hero con contadores y
  ticker, catálogo buscable/filtrable/ordenable con sparklines,
  visual lead con idea en una frase y cifras grandes, metodología
  plegable, tema claro/oscuro persistente, nav fija + progreso de
  lectura, reveals, tooltip, filtro de barras, pasar vistas,
  descargas CSV/PNG, botones «↑ Arriba», «Copiar enlace» e
  «Imprimir», enlaces «Catálogo», «Sección …» y «Método», migas
  Inicio/Sección/Análisis con título completo y elipsis en pantallas
  angostas, tiempo de lectura, favicon, fuentes/licencias en el
  footer, skip-link con foco al contenido, summary con
  aria-expanded, aria-label y aria-controls) y Escape cierra el
  grupo de navegación abierto devolviendo el foco a su summary
  (`data-polish="99"` en `docs/common.js`); oculta en impresión.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas: cero) y contrastes
  escenificados en el copy nuevo; cifras, fechas, fuentes y
  disclaimers sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 102 (todos PASS)
- 4 scripts ejecutados OK; 4 tests nuevos + suite completa: 404
  archivos PASS, 0 FAIL; `node --check` en 403 JS, 0 FAIL;
  `python3 scripts/audit_site.py --strict`: 409 páginas canónicas +
  407 stubs, 0 errores, 0 avisos; servidor local HTTP 200 en `/`,
  las 6 landings de deporte, las 4 páginas nuevas, stubs de muestra
  (incl. `seccion-futbol.html` y las 4 planas nuevas), sus 4 JSON,
  favicon, common.js y style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 102
```bash
python3 football/src/wc2022_pass_entropy_possession_interval_min.py
python3 tennis/src/atp_style_fingerprint_own_entry_draw_opp_hand.py
python3 nfl/src/nfl_punt_landing_international_designated_total_origin.py
python3 mlb/src/mlb_pitch_entropy_month_platoon_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/common.js docs/*/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Wave 103, piezas 404-407 (2026-12-13, local, sin push)
- 404 fútbol entropía rango del intervalo posesión (máx−mín):
  bandas <1/[1,3)/[3,6)/≥6 s; ≥6 s 5.240 bits, acierto 86.49%,
  tiro 18.93%; <1 s 5.163 bits con mecánica de 1 y 2 pases
  (rango 0, 3,060 posesiones; sin 1 pase 5.117 bits). Distinto de
  388/392/384/396/400. Periodo 5 excluido.
- 405 tenis huella entrada × cuadro × altura propia: directa
  191+ menos <186 +6.08 pp hold cuadro chico (n=6,289/9,915),
  +5.63 mediano, +6.22 grande; Q 191+ grande −4.65 pp (n=416);
  14/36 celdas chicas, 0 ausentes. Espejo archival Sackmann
  CC BY-NC-SA, corte 2026-05-25, tourney_date = inicio del torneo.
- 406 NFL caída intl designado × spread propio × origen: pivote
  verificado (intl×designado×total ya era la 402, designado×estadio
  la 390; spread propio con signo según designado, bandas no
  favorito ≤−3/parejo (−3,3)/favorito ≥3). DiD visitante−local
  designado final −0.18 yd no favorito, −6.33 parejo, +4.61
  favorito; 18/18 celdas chicas, 0 ausentes, sin hang time, no es
  consejo de apuestas.
- 407 MLB entropía mes × mitad de entrada BIP: pivote verificado
  (mes×fase de entrada ya era la 279 y mes×platoon la 403; se cruza
  mes con mitad alta/baja). Baja−alta −0.009 bits primera mitad de
  temporada, +0.024 segunda, interacción +0.033; julio +0.064,
  junio −0.021; 0/14 chicas, 0 ausentes, 123,869 BIP. Caché con
  plate_x/plate_z, sin columnas de día/noche.
- Comando: los 4 scripts de la sección Reproducir wave 103 →
  4 JSON en `docs/data/`.

## Sitio wave 103 + polish round 100 + URLs limpias por deporte
- Nuevas páginas canónicas: `docs/futbol/entropia-intervalo-rango-posesion.html`,
  `docs/tenis/huella-entrada-cuadro-altura-propia.html`,
  `docs/nfl/caida-internacional-designado-spread-origen.html`,
  `docs/mlb/entropia-mes-mitad.html` (+JS en su carpeta), mismo
  diseño editorial español, barras por radio, tablas ordenables,
  avisos de pivote/mecánica/composición/celda chica/BIP/ausencia.
- URLs limpias: Fútbol 103 análisis, NFL 102, MLB 99, Tenis 101,
  F1 1 (método), NBA 0 (bloqueado declarado); raíz = home con
  catálogo. 413 páginas canónicas con navegación completa (los 4
  enlaces nuevos insertados en las 409 previas) y canonical absoluto
  por página. **URLs viejas preservadas:** 411 stubs en cada URL
  plana (incl. `seccion-*.html` y las 4 nuevas) con meta refresh,
  rel=canonical, enlace visible y hash preservado.
- Landings de sección actualizadas con conteos y enlaces (Fútbol
  103, NFL 102, MLB 99, Tenis 101, F1 1, NBA 0); veredicto y KPI
  reciente de cada landing apuntan a la pieza nueva. Hero de la raíz
  a 406/388/408 con ticker de titulares reales de la wave y 4
  tarjetas nuevas en el catálogo. Notebooks 404-407 (388 total).
  Borradores wave103 sin publicar, con URLs limpias. README: mapa de
  URLs, secciones 404-407. Calendario: wave 103.
- Polish 100: se mantiene el estándar de la 99 (hero con contadores
  y ticker, catálogo buscable/filtrable/ordenable con sparklines,
  visual lead con idea en una frase y cifras grandes, metodología
  plegable, tema claro/oscuro persistente, nav fija + progreso de
  lectura, reveals, tooltip, filtro de barras, pasar vistas,
  descargas CSV/PNG, botones «↑ Arriba», «Copiar enlace» e
  «Imprimir», enlaces «Catálogo», «Sección …» y «Método», migas
  Inicio/Sección/Análisis con título completo y elipsis en pantallas
  angostas, tiempo de lectura, favicon, fuentes/licencias en el
  footer, skip-link con foco al contenido, summary con
  aria-expanded, aria-label y aria-controls, Escape cierra el grupo
  abierto) y clic fuera cierra el grupo de navegación abierto
  (`data-polish="100"` en `docs/common.js`); oculta en impresión.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas: cero) y contrastes
  escenificados en el copy nuevo; cifras, fechas, fuentes y
  disclaimers sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 103 (todos PASS)
- 4 scripts ejecutados OK; 4 tests nuevos + suite completa: 408
  archivos PASS, 0 FAIL; `node --check` en 407 JS, 0 FAIL;
  `python3 scripts/audit_site.py --strict`: 413 páginas canónicas +
  411 stubs, 0 errores, 0 avisos; servidor local HTTP 200 en `/`,
  las 6 landings de deporte, las 4 páginas nuevas, stubs de muestra
  (incl. `seccion-futbol.html` y las 4 planas nuevas), sus 4 JSON,
  favicon, common.js y style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 103
```bash
python3 football/src/wc2022_pass_entropy_possession_interval_range.py
python3 tennis/src/atp_style_fingerprint_own_entry_draw_own_height.py
python3 nfl/src/nfl_punt_landing_international_designated_spread_origin.py
python3 mlb/src/mlb_pitch_entropy_month_half_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/common.js docs/*/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Wave 104, piezas 408-411 (2026-12-13, local, sin push)
- 408 fútbol entropía IQR del intervalo posesión (Q3−Q1): bandas
  <0.5/[0.5,1.5)/[1.5,3)/≥3 s; ≥3 s 5.312 bits, acierto 81.16%,
  tiro 18.46%; <0.5 s 5.179 bits con mecánica de 1 y 2 pases
  (IQR 0, 3,060 posesiones; sin 1 pase 5.132 bits). Distinto de
  media/mediana/varianza/máximo/mínimo/rango del intervalo y del
  IQR de longitud. Periodo 5 excluido.
- 409 tenis huella entrada × cuadro × edad propia: directa 30+
  menos <25 −1.38 pp hold cuadro chico (n=5,710/6,141), −0.19
  mediano, −0.79 grande; Q 30+ grande −5.85 pp (n=252);
  interacción Q 30+ grande−chico −3.87 pp; 12/36 celdas chicas,
  0 ausentes. Espejo archival Sackmann CC BY-NC-SA, corte
  2026-05-25, tourney_date = inicio del torneo.
- 410 NFL caída intl designado × día × origen: pivote verificado
  (intl×designado×ventana ya era la 100, ×total la 402 y ×spread
  la 406; día derivado de game_date, domingo=mañana ET y no
  domingo=noche confundidos). DiD visitante−local designado
  final −2.38 yd domingo (86/94), +5.26 no domingo vie/lun
  (8/9, 3 partidos); 12/12 celdas chicas, 0 ausentes, sin hang
  time, no es consejo de apuestas.
- 411 MLB entropía mes × outs × mitad de entrada BIP: pivote
  verificado (mes×outs y outs×mitad ya existían y mes×mitad era
  la 407; se cruza el triple). Baja−alta segunda mitad +0.035
  bits con 0 outs, +0.003 con 1 out, +0.035 con 2 outs;
  interacción +0.034/+0.020/+0.050; julio +0.076/+0.049/+0.065;
  0/42 chicas, 0 ausentes, 123,869 BIP. Caché con
  plate_x/plate_z, sin columnas de día/noche.
- Comando: los 4 scripts de la sección Reproducir wave 104 →
  4 JSON en `docs/data/`.

## Sitio wave 104 + polish round 101 + URLs limpias por deporte
- Nuevas páginas canónicas: `docs/futbol/entropia-intervalo-iqr-posesion.html`,
  `docs/tenis/huella-entrada-cuadro-edad-propia.html`,
  `docs/nfl/caida-internacional-designado-dia-origen.html`,
  `docs/mlb/entropia-mes-outs-mitad.html` (+JS en su carpeta), mismo
  diseño editorial español, barras por radio, tablas ordenables,
  avisos de pivote/mecánica/composición/celda chica/BIP/ausencia.
- URLs limpias: Fútbol 104 análisis, NFL 103, MLB 100, Tenis 102,
  F1 1 (método), NBA 0 (bloqueado declarado); raíz = home con
  catálogo. 417 páginas canónicas con navegación completa (los 4
  enlaces nuevos insertados en las 413 previas) y canonical absoluto
  por página. **URLs viejas preservadas:** 415 stubs en cada URL
  plana (incl. `seccion-*.html` y las 4 nuevas) con meta refresh,
  rel=canonical, enlace visible y hash preservado.
- Landings de sección actualizadas con conteos y enlaces (Fútbol
  104, NFL 103, MLB 100, Tenis 102, F1 1, NBA 0); veredicto y KPI
  reciente de cada landing apuntan a la pieza nueva. Hero de la raíz
  a 410/392/412 con ticker de titulares reales de la wave y 4
  tarjetas nuevas en el catálogo. Notebooks 408-411 (392 total).
  Borradores wave104 sin publicar, con URLs limpias. README: mapa de
  URLs, secciones 408-411. Calendario: wave 104.
- Polish 101: se mantiene el estándar de la 100 (hero con contadores
  y ticker, catálogo buscable/filtrable/ordenable con sparklines,
  visual lead con idea en una frase y cifras grandes, metodología
  plegable, tema claro/oscuro persistente, nav fija + progreso de
  lectura, reveals, tooltip, filtro de barras, pasar vistas,
  descargas CSV/PNG, botones «↑ Arriba», «Copiar enlace» e
  «Imprimir», enlaces «Catálogo», «Sección …» y «Método», migas
  Inicio/Sección/Análisis con título completo y elipsis en pantallas
  angostas, tiempo de lectura, favicon, fuentes/licencias en el
  footer, skip-link con foco al contenido, summary con
  aria-expanded, aria-label y aria-controls, Escape y clic fuera
  cierran el grupo abierto) y abrir un grupo de navegación cierra
  los demás abiertos (`data-polish="101"` en `docs/common.js`);
  oculta en impresión.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas: cero) y contrastes
  escenificados en el copy nuevo; cifras, fechas, fuentes y
  disclaimers sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 104 (todos PASS)
- 4 scripts ejecutados OK; 4 tests nuevos + suite completa: 412
  archivos PASS, 0 FAIL; `node --check` en 411 JS, 0 FAIL;
  `python3 scripts/audit_site.py --strict`: 417 páginas canónicas +
  415 stubs, 0 errores, 0 avisos; servidor local HTTP 200 en `/`,
  las 6 landings de deporte, las 4 páginas nuevas, stubs de muestra
  (incl. `seccion-futbol.html` y las 4 planas nuevas), sus 4 JSON,
  favicon, common.js y style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 104
```bash
python3 football/src/wc2022_pass_entropy_possession_interval_iqr.py
python3 tennis/src/atp_style_fingerprint_own_entry_draw_own_age.py
python3 nfl/src/nfl_punt_landing_international_designated_weekday_origin.py
python3 mlb/src/mlb_pitch_entropy_month_outs_half_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/common.js docs/*/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

## Wave 105, piezas 412-415 (2026-12-13, local, sin push)
- 412 fútbol entropía DE del intervalo posesión (raíz de la
  varianza, segundos): bandas <0.75/[0.75,1.5)/[1.5,2.5)/≥2.5 s,
  cortes no equivalentes a los de la varianza (384) porque la DE es
  monótona con ella; ≥2.5 s 5.337 bits, acierto 80.35%, tiro
  18.71%; <0.75 s 5.189 bits con mecánica de 1 y 2 pases (DE 0,
  3,060 posesiones; sin 1 pase 5.141 bits). Distinto de
  varianza/IQR/rango/media/mediana/máximo/mínimo del intervalo y de
  la DE de longitud. Periodo 5 excluido.
- 413 tenis huella entrada × cuadro × edad del rival: directa
  rival 30+ menos rival <25 +0.98 pp hold cuadro chico
  (n=5,499/6,561), +0.81 mediano, +0.74 grande; Q contra rival 30+
  grande −5.43 pp (n=377); interacción Q rival 30+ grande−chico
  −1.93 pp; 12/36 celdas chicas, 0 ausentes. Espejo archival
  Sackmann CC BY-NC-SA, corte 2026-05-25, tourney_date = inicio
  del torneo.
- 414 NFL caída intl designado × descanso × total × origen:
  pivote verificado (intl×designado×descanso ya era la 382 y
  ×total la 402). Descanso normal (180 despejes) DiD
  visitante−local designado final −4.94 yd total ≤42 (41/39),
  −1.21 en (42,46], +0.92 con total >46; interacción de total
  +5.86 yd. Descanso largo solo 8 despejes de 8 días con total
  (42,46]; corto y bye+ ausentes en internacional; 188 analizados
  tras excluir sin partido anterior, 22 partidos; celdas chicas o
  ausentes declaradas, sin hang time, no es consejo de apuestas.
- 415 MLB entropía mes × bases × mitad de entrada BIP: pivote
  verificado (mes×bases y bases×mitad ya existían, mes×mitad era
  la 407 y mes×outs×mitad la 411; se cruza el triple). Baja−alta
  con RISP −0.033 bits primera mitad/+0.041 segunda, interacción
  +0.074; bases vacías +0.009/+0.024, solo 1ª −0.023/+0.002;
  julio +0.109 RISP/+0.066 vacías; 4/42 chicas (marzo parcial),
  0 ausentes, 123,869 BIP. Caché con plate_x/plate_z, sin
  columnas de día/noche.
- Comando: los 4 scripts de la sección Reproducir wave 105 →
  4 JSON en `docs/data/`.

## Sitio wave 105 + polish round 102 + URLs limpias por deporte
- Nuevas páginas canónicas: `docs/futbol/entropia-intervalo-desviacion-posesion.html`,
  `docs/tenis/huella-entrada-cuadro-edad-rival.html`,
  `docs/nfl/caida-internacional-designado-descanso-total-origen.html`,
  `docs/mlb/entropia-mes-bases-mitad.html` (+JS en su carpeta), mismo
  diseño editorial español, barras por radio, tablas ordenables,
  avisos de pivote/mecánica/composición/celda chica/BIP/ausencia.
- URLs limpias: Fútbol 105 análisis, NFL 104, MLB 101, Tenis 103,
  F1 1 (método), NBA 0 (bloqueado declarado); raíz = home con
  catálogo. 421 páginas canónicas con navegación completa (los 4
  enlaces nuevos insertados en las 417 previas) y canonical absoluto
  por página. **URLs viejas preservadas:** 419 stubs en cada URL
  plana (incl. `seccion-*.html` y las 4 nuevas) con meta refresh,
  rel=canonical, enlace visible y hash preservado.
- Landings de sección actualizadas con conteos y enlaces (Fútbol
  105, NFL 104, MLB 101, Tenis 103, F1 1, NBA 0); veredicto y KPI
  reciente de cada landing apuntan a la pieza nueva. Hero de la raíz
  a 414/396/416 con ticker de titulares reales de la wave y 4
  tarjetas nuevas en el catálogo. Notebooks 412-415 (396 total).
  Borradores wave105 sin publicar, con URLs limpias. README: mapa de
  URLs, secciones 412-415. Calendario: wave 105.
- Polish 102: se mantiene el estándar de la 101 (hero con contadores
  y ticker, catálogo buscable/filtrable/ordenable con sparklines,
  visual lead con idea en una frase y cifras grandes, metodología
  plegable, tema claro/oscuro persistente, nav fija + progreso de
  lectura, reveals, tooltip, filtro de barras, pasar vistas,
  descargas CSV/PNG, botones «↑ Arriba», «Copiar enlace» e
  «Imprimir», enlaces «Catálogo», «Sección …» y «Método», migas
  Inicio/Sección/Análisis con título completo y elipsis en pantallas
  angostas, tiempo de lectura, favicon, fuentes/licencias en el
  footer, skip-link con foco al contenido, summary con
  aria-expanded, aria-label y aria-controls, Escape, clic fuera y
  abrir un grupo cierra los demás) y salir el foco de un grupo de
  navegación abierto hacia fuera lo cierra
  (`data-polish="102"` en `docs/common.js`); oculta en impresión.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas: cero) y contrastes
  escenificados en el copy nuevo; cifras, fechas, fuentes y
  disclaimers sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 105 (todos PASS)
- 4 scripts ejecutados OK; 4 tests nuevos + suite completa: 416
  archivos PASS, 0 FAIL; `node --check` en 415 JS, 0 FAIL;
  `python3 scripts/audit_site.py --strict`: 421 páginas canónicas +
  419 stubs, 0 errores, 0 avisos; servidor local HTTP 200 en `/`,
  las 6 landings de deporte, las 4 páginas nuevas, stubs de muestra
  (incl. `seccion-futbol.html` y las 4 planas nuevas), sus 4 JSON,
  favicon, common.js y style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 105
```bash
python3 football/src/wc2022_pass_entropy_possession_interval_sd.py
python3 tennis/src/atp_style_fingerprint_own_entry_draw_opp_age.py
python3 nfl/src/nfl_punt_landing_international_designated_rest_total_origin.py
python3 mlb/src/mlb_pitch_entropy_month_bases_half_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/common.js docs/*/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

---

## Wave 106, piezas 416-419 (2026-12-13, local, sin push)
- 416 fútbol entropía CV del intervalo posesión (DE/media,
  adimensional): bandas <0.25/[0.25,0.5)/[0.5,0.75)/≥0.75; la
  entropía dibuja una U (5.280/5.260/5.177/5.256 bits) y el tiro
  sube en cada escalón (9.91/11.03/15.27/16.11%); <0.25 con mecánica
  de 1 y 2 pases (CV 0, 3,060 posesiones; sin 1 pase 5.259 bits).
  Distinto de DE (412)/varianza/IQR/rango/media/mediana/máximo/mínimo
  del intervalo y del CV de longitud. Periodo 5 excluido.
- 417 tenis huella entrada × cuadro × altura del rival: directa
  rival 191+ cm menos rival <186 +2.95 pp hold cuadro chico
  (n=6,177/10,146), +2.43 mediano, +1.98 grande, resto −3.55 pp en
  chico y grande; Q contra rival 191+ grande −4.15 pp (n=540);
  interacción Q rival 191+ grande−chico −1.77 pp; 12/36 celdas
  chicas, 0 ausentes. Espejo archival Sackmann CC BY-NC-SA, corte
  2026-05-25, tourney_date = inicio del torneo.
- 418 NFL caída intl designado × descanso × spread × origen:
  pivote verificado (intl×designado×descanso ya era la 382,
  ×spread la 406 y ×descanso×total la 414). Descanso normal (180
  despejes) DiD visitante−local designado final −6.54 yd spread
  parejo (−3,3) (33/41), −2.12 no favorito, +4.35 favorito;
  interacción de spread +6.47 yd. Descanso largo solo 8 despejes de
  8 días en dos celdas que no se cruzan; corto y bye+ ausentes en
  internacional; 188 analizados tras excluir sin partido anterior,
  22 partidos; celdas chicas o ausentes declaradas, sin hang time,
  no es consejo de apuestas.
- 419 MLB entropía mes × conteo × mitad de entrada BIP: pivote
  verificado (mes×conteo ya existía, mes×mitad era la 407,
  mes×outs×mitad la 411 y mes×bases×mitad la 415; se cruza el
  triple). Baja−alta en conteo de bateador −0.056 bits primera
  mitad/+0.076 segunda, interacción +0.132; temprano/neutro
  −0.008/+0.032, 2 strikes 0.000/+0.011; agosto +0.140 en conteo de
  bateador; 2/42 chicas (marzo parcial), 0 ausentes, 123,869 BIP.
  Caché con plate_x/plate_z, sin columnas de día/noche.
- Comando: los 4 scripts de la sección Reproducir wave 106 →
  4 JSON en `docs/data/`.

## Sitio wave 106 + polish round 103 + URLs limpias por deporte
- Nuevas páginas canónicas: `docs/futbol/entropia-intervalo-cv-posesion.html`,
  `docs/tenis/huella-entrada-cuadro-altura-rival.html`,
  `docs/nfl/caida-internacional-designado-descanso-spread-origen.html`,
  `docs/mlb/entropia-mes-conteo-mitad.html` (+JS en su carpeta), mismo
  diseño editorial español, barras por radio, tablas ordenables,
  avisos de pivote/mecánica/composición/celda chica/BIP/ausencia.
- URLs limpias: Fútbol 106 análisis, NFL 105, MLB 102, Tenis 104,
  F1 1 (método), NBA 0 (bloqueado declarado); raíz = home con
  catálogo. 425 páginas canónicas con navegación completa (los 4
  enlaces nuevos insertados en las 421 previas) y canonical absoluto
  por página. **URLs viejas preservadas:** 423 stubs en cada URL
  plana (incl. `seccion-*.html` y las 4 nuevas) con meta refresh,
  rel=canonical, enlace visible y hash preservado.
- Landings de sección actualizadas con conteos y enlaces (Fútbol
  106, NFL 105, MLB 102, Tenis 104, F1 1, NBA 0); veredicto y KPI
  reciente de cada landing apuntan a la pieza nueva. Hero de la raíz
  a 418/400/420 con ticker de titulares reales de la wave y 4
  tarjetas nuevas en el catálogo. Notebooks 416-419 (400 total).
  Borradores wave106 sin publicar, con URLs limpias. README: mapa de
  URLs, secciones 416-419. Calendario: wave 106.
- Polish 103: se mantiene el estándar de la 102 (hero con contadores
  y ticker, catálogo buscable/filtrable/ordenable con sparklines,
  visual lead con idea en una frase y cifras grandes, metodología
  plegable, tema claro/oscuro persistente, nav fija + progreso de
  lectura, reveals, tooltip, filtro de barras, pasar vistas,
  descargas CSV/PNG, botones «↑ Arriba», «Copiar enlace» e
  «Imprimir», enlaces «Catálogo», «Sección …» y «Método», migas
  Inicio/Sección/Análisis con título completo y elipsis en pantallas
  angostas, tiempo de lectura, favicon, fuentes/licencias en el
  footer, skip-link con foco al contenido, summary con
  aria-expanded, aria-label y aria-controls, Escape, clic fuera,
  abrir un grupo cierra los demás y salir el foco de un grupo abierto
  lo cierra) y abrir un grupo de navegación con teclado (Enter o
  Espacio) mueve el foco al primer enlace del panel
  (`data-polish="103"` en `docs/common.js`); oculta en impresión.
- Copy humanizado según `~/workspace/custom-skills/humanizer/SKILL.md`:
  dato concreto primero, voz de Eduardo a un amigo listo, fuera
  muletillas (búsqueda en las 4 páginas nuevas: cero) y contrastes
  escenificados en el copy nuevo; cifras, fechas, fuentes y
  disclaimers sin tocar.
- Sin captura visual (sin Chrome/Chromium en la VM); revisión visual
  pendiente del coordinador/Eduardo.

## Tests ejecutados wave 106 (todos PASS)
- 4 scripts ejecutados OK; 4 tests nuevos + suite completa: 420
  archivos PASS, 0 FAIL; `node --check` en 419 JS, 0 FAIL;
  `python3 scripts/audit_site.py --strict`: 425 páginas canónicas +
  423 stubs, 0 errores, 0 avisos; servidor local HTTP 200 en `/`,
  las 6 landings de deporte, las 4 páginas nuevas, stubs de muestra
  (incl. `seccion-futbol.html` y las 4 planas nuevas), sus 4 JSON,
  favicon, common.js y style.css.

## Bloqueos (sin cambios)
- F1: falta inyección de credenciales; cero números F1. NBA: red
  bloqueada (stats.nba.com). Odds: términos no aclarados, sin pieza.
  MLB BIP-only 2026, tenis corte 2026-05-25, StatsBomb periodo 5
  excluido, nflverse sin hang time.

## Reproducir wave 106
```bash
python3 football/src/wc2022_pass_entropy_possession_interval_cv.py
python3 tennis/src/atp_style_fingerprint_own_entry_draw_opp_height.py
python3 nfl/src/nfl_punt_landing_international_designated_rest_spread_origin.py
python3 mlb/src/mlb_pitch_entropy_month_count_half_bip.py
for t in tests/test_*.py; do python3 "$t"; done
for f in docs/common.js docs/*/*.js; do node --check "$f"; done
python3 scripts/audit_site.py --strict
python3 -m http.server --directory docs
```

## Cierre wave 3 + reestructura + polish (2026-12-13)
- Push completado en lotes por el límite del conector (último lote 29,
  head remoto 02f3d19b45 al verificar). URLs limpias vivas y verificadas
  HTTP 200: /futbol/ /nfl/ /mlb/ /tenis/ /f1/ /nba/ y raíz con catálogo
  buscable; stubs planos con meta refresh + canonical preservan URLs viejas.
- 848 HTML en docs: 425 canónicas (Fútbol 106, NFL 105, MLB 102,
  Tenis 104, F1 1 método, NBA 0 bloqueado) + 423 stubs.
- Verificación de cierre: `python3 scripts/audit_site.py --strict` →
  425 canónicas + 423 stubs, 0 errores, 0 avisos; node --check common.js OK;
  spot-check humanizer en raíz y landing Fútbol: cero muletillas.
- Bloqueos sin cambio: F1 sin inyección de credencial (cero números),
  NBA red bloqueada, sin captura visual en la VM.

---

# AUDIT, Elo propio NFL/NBA/UFC + registro público (2026-12-13)

- Builder: `scripts/elo_models.py` (stdlib) → `docs/data/elo.json`,
  `docs/data/elo_registry.json`, `docs/elo-data.js`. Páginas:
  `docs/nfl/elo.html`, `docs/nba/elo.html`, `docs/ufc/elo.html`,
  `docs/elo-registro.html` (canónica raíz nueva; `scripts/audit_site.py`
  actualizado y enlaces Elo insertados en el nav de las 425 canónicas
  previas, grafo completo como exige la convención).
- NFL (nflverse CC BY 4.0, schedules 2015–2026, corte 2026-12-10):
  inicial 1500, K=20, local +48 (0 neutral), regresión 1/3 por temporada,
  margen ln(|m|+1)*2.2/(2.2+0.001*diff_ganador). Nº1 Bills y 49ers 1697.
  Backtest walk-forward etiquetado: 2024 67.4% (285), 2025 64.6% (285),
  2026 63.1% (194); pooled 65.3%, Brier 0.216 (764). Baseline local
  siempre: 53.7%. Parámetros fijados a priori, sin optimizar.
- NBA (BoxScore Lab CC BY 4.0, 2022-23→2026-27, corte 2026-12-12):
  K=20, local +65, regresión 25%, margen ln(|m|+1)/ln(13) acotado
  [0.5,1.6]. Nº1 Spurs 1697. Backtest: 2025-26 67.8% (1,225), 2026-27
  62.7% (362); pooled 66.7%, Brier 0.213 (1,587). Sin calendario futuro
  en la fuente licenciada: cero predicciones NBA congeladas, declarado.
- UFC (Cage Nightly CC BY 4.0, DOI 10.5281/zenodo.24786143, corte
  2026-12-05): el dataset no trae historial pelea a pelea, así que NO hay
  backtest (probar la semilla contra el pasado sería lookahead). Semilla =
  rating publicado por Cage Nightly (atribuido), Nº1 Makhachev 1755;
  regla propia desde 2026-12-13: K=32, x1.25 finalización, sin local.
- Registro público abierto 2026-12-13 con 47 predicciones congeladas
  antes del evento: NFL semana 15 completa (16; semana 14 en curso
  excluida a propósito) + UFC ene–feb 2027 (31 con ambos peleadores en
  la semilla; 12 excluidas por peleador sin rating). El builder solo
  agrega por id, nunca reescribe probabilidad ni resultado.
- Auditoría: media Elo NFL 1500.2 / NBA 1500.0; probabilidades de
  predicción recalculadas desde ratings publicados coinciden;
  `audit_site.py --strict` → 428 canónicas + 423 stubs, 0 errores,
  0 avisos. Servidor local: las 4 páginas + datos HTTP 200.
