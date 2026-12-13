# F1 — Temporada 2026 (Jolpica) + ritmo corregido (FastF1)

**Estado: publicado.** `docs/f1/index.html` trae la temporada 2026 completa
con Jolpica-F1 (CC BY-NC-SA 4.0, sin credenciales): Antonelli campeón
442 pts/10 victorias, evolución por ronda, duelos de clasificación,
pit stops por equipo. Builder: `f1/build_f1.py`. OpenF1 verificado como
ruta de telemetría histórica (desde 2023, CC BY-NC-SA).
El ritmo corregido con FastF1 sigue sin números: Eduardo autorizó usar su
cuenta F1 el 2026-12-13, pero no hay mecanismo aprobado para inyectar la
credencial de Secure Vault a un proceso sin exponerla.

## Qué pasó (2026-12-13)
- Wave 1: FastF1 3.10.0 en `.venv/` (gitignored). Bahrain 2024 y 2023:
  el timing oficial exige autenticación con cuenta F1
  (`Failed to authenticate with Formula 1 account... Failed to load timing
  data`; `session.laps` → `DataNotLoadedError`).
- Wave 2: Eduardo creó la cuenta F1 gratuita y verificó el email; la
  contraseña está en Secure Vault. En la sesión del agente **no** había
  credenciales inyectadas (`F1_USERNAME`/`F1_PASSWORD` ausentes del
  entorno) ni token almacenado de FastF1, y no existe un flujo aprobado
  para extraer la contraseña del vault a este proceso. No se extrajo
  ningún token ni contraseña a archivos, chat o repo.

## Paso exacto que falta
Una de estas dos, ejecutada por el coordinador/Eduardo sin commitear
secretos:

1. Inyectar `F1_USERNAME` y `F1_PASSWORD` de forma transitoria desde
   Secure Vault en el entorno del proceso (FastF1 los lee de ahí; el
   token resultante lo guarda FastF1 en su directorio de datos de
   usuario, fuera del repo), o
2. Autenticar interactivamente:
   `.venv/bin/python -m fastf1 auth f1tv --authenticate`

Y después, con el GP completado más reciente que cargue:
```bash
.venv/bin/python f1/src/corrected_pace.py <año> <GP> --export
# escribe docs/data/f1_corrected_pace.json solo si la sesión carga
```

## Método (`src/corrected_pace.py`)
1. Vueltas limpias: `IsAccurate`, sin pit in/out, bandera verde
   (`TrackStatus == "1"`), sin vuelta 1.
2. Combustible: se RESTAN 0.03 s por vuelta de combustible restante
   (aproximación editorial; el export incluye sensibilidad a 0.02 y 0.04).
   Wave 4 corrigió el signo: la versión anterior sumaba el efecto y lo
   duplicaba. Nunca se publicaron números, así que no hay cifra que retirar.
3. Neumático: efecto piloto y degradación por compuesto se estiman
   alternando (mediana por piloto; regresión por compuesto), para no
   confundir el intercepto del compuesto con ritmo. Requiere solape de
   compuestos entre pilotos para identificar ambos efectos. Verificado
   con datos sintéticos en `tests/test_f1_corrected_pace.py` (ilustrativos,
   no son datos de F1). Página del método + simulador ilustrativo:
   `docs/f1-ritmo.html`.
4. Tráfico: **no** corregido en esta versión (límite declarado).

## Límites honestos
- FastF1 es una librería no oficial sobre datos de timing de F1.
- La corrección de combustible es una constante aproximada, no telemetría.
- Sin corrección de tráfico/aire sucio, el ritmo de quien corre en pelotón
  se subestima.
