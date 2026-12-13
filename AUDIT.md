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
