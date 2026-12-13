# AUDIT — sports-analytics

Fecha de corte: 2026-12-13. Todo local; sin push (lo hace el coordinador).
Sin gasto: solo datos abiertos/gratuitos. Sin publicación social.

## Pieza 1: final Mundial 2022 (xG)
- Fuente: StatsBomb open data — https://github.com/statsbomb/open-data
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
- `python3 tests/test_wc2022_final.py` — tiros > 0, xG ∈ [0,1],
  ubicaciones en cancha 120×80, goles 3–3 y tanda 4–2 desde los datos,
  resumen y tiradores recalculados de forma independiente.
- `python3 tests/test_wc2022_tournament.py` — cobertura 13 partidos/7 por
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

# AUDIT — Wave 2 (2026-12-13)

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
  (152 pases + 40 conducciones) — ojo: progresar desde el área propia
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
  Search — la misma fuente que consulta pybaseball; se pidió directo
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
- `python3 tests/test_wc2022_pass_network.py` — red recalculada pase a
  pase (nodos, aristas, posiciones medias), totales conocidos 560/434.
- `python3 tests/test_nfl_qb_epa.py` — cobertura semanas 1–14/194
  partidos, EPA/db consistente, titulares Purdy/Burrow/Jones, 32 equipos,
  cuarto down suma.
- `python3 tests/test_mlb_exit_velocity.py` — tramos suman 123,430,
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
