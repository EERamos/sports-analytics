# F1 — Ritmo corregido (corrected race pace)

**Estado: método implementado, sin resultados publicados.** No hay números
de F1 en este repo todavía, y no los habrá hasta cargar una sesión real.

## Qué se intentó (2026-12-13)
- FastF1 3.10.0 instalado en `.venv/` (gitignored).
- Carga de Bahrain 2024 (carrera) y Bahrain 2023: el timing oficial de F1
  ahora exige autenticación con cuenta F1. Salida real:
  `Failed to authenticate with Formula 1 account... Failed to load timing
  data`, y `session.laps` lanza `DataNotLoadedError`.
- La cuenta F1 es gratuita, pero es una cuenta personal: la debe crear
  Eduardo y pasar `F1_USERNAME` / `F1_PASSWORD` por el flujo seguro.
  Nada de esto cuesta dinero; simplemente no se hizo sin su cuenta.

## Método (`src/corrected_pace.py`)
1. Vueltas limpias: `IsAccurate`, sin pit in/out, bandera verde
   (`TrackStatus == "1"`), sin vuelta 1.
2. Combustible: +0.03 s por vuelta restante (aproximación editorial,
   configurable; hay que reportar sensibilidad a 0.02–0.04).
3. Neumático: regresión tiempo ~ edad por compuesto dentro del propio GP;
   la mediana del residuo por piloto es el ritmo corregido relativo.
4. Tráfico: **no** corregido en esta versión (límite declarado).

## Límites honestos
- FastF1 es una librería no oficial sobre datos de timing de F1.
- La corrección de combustible es una constante aproximada, no telemetría.
- Sin corrección de tráfico/aire sucio, el ritmo de quien corre en pelotón
  se subestima.
- Cuando haya acceso: `.venv/bin/python f1/src/corrected_pace.py 2024 Bahrain`
  y recién entonces publicar, con la tabla y sus intervalos.
