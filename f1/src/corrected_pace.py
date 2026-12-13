#!/usr/bin/env python3
"""
F1: ritmo de carrera corregido (corrected race pace) con FastF1.

Método (documentado, pendiente de datos — ver f1/README.md):
  1. Vueltas "limpias": IsAccurate, sin pit in/out, bandera verde
     (TrackStatus == "1"), sin la primera vuelta.
  2. Corrección de combustible: el coche pierde ~0.03 s/vuelta por cada
     vuelta de combustible quemado (aprox. editorial, configurable);
     se resta el efecto para comparar vueltas tempranas y tardías.
  3. Corrección de neumático: regresión lineal tiempo ~ edad del neumático
     por compuesto, estimada con las vueltas limpias del propio GP; el
     residuo por piloto (mediana) es el ritmo corregido relativo.
  4. Tráfico: sin telemetría de distancias en esta versión; se marca como
     límite, no se inventa una corrección.

Estado real (2026-12-13, wave 2): la cuenta F1 gratuita de Eduardo ya
existe y está verificada, con la contraseña en Secure Vault. Pero en la
sesión del agente no hay credenciales inyectadas (F1_USERNAME/F1_PASSWORD
ausentes) ni token almacenado de FastF1, y no hay un flujo aprobado para
extraer la contraseña del vault a este proceso. Por tanto sigue sin haber
números F1 publicados: este módulo NO inventa resultados.

Paso exacto que falta (coordinador/Eduardo, sin commitear secretos):
inyectar F1_USERNAME/F1_PASSWORD de forma transitoria desde Secure Vault
en el entorno del proceso (FastF1 los lee de ahí; el token resultante lo
guarda FastF1 en su directorio de datos de usuario, fuera del repo), o
ejecutar interactivamente:
    .venv/bin/python -m fastf1 auth f1tv --authenticate
y después:
    .venv/bin/python f1/src/corrected_pace.py <año> <GP> --export
que escribe docs/data/f1_corrected_pace.json solo si la sesión carga.

Uso:  .venv/bin/python f1/src/corrected_pace.py 2026 <GP> [--export]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

FUEL_S_PER_LAP = 0.03  # aprox. editorial; sensibilidad en README


def clean_laps(laps):
    """Filtra vueltas representativas de ritmo (pandas DataFrame de FastF1)."""
    df = laps.copy()
    df = df[df["IsAccurate"] == True]  # noqa: E712
    df = df[df["PitInTime"].isna() & df["PitOutTime"].isna()]
    df = df[df["TrackStatus"] == "1"]
    df = df[df["LapNumber"] > 1]
    df["seconds"] = df["LapTime"].dt.total_seconds()
    return df.dropna(subset=["seconds"])


def corrected_pace(laps, fuel_s_per_lap: float = FUEL_S_PER_LAP):
    """Efecto piloto tras corregir combustible y neumático.

    Modelo: segundos = efecto_piloto + intercepto_compuesto
    + pendiente_compuesto * edad_neumático + coef * vueltas_restantes.
    Se resta el término de combustible y el resto se estima alternando
    mediana por piloto y regresión por compuesto (20 iteraciones).
    """
    import numpy as np

    df = clean_laps(laps).copy()
    total_laps = df["LapNumber"].max()
    df["fuel_corr"] = df["seconds"] - fuel_s_per_lap * (total_laps - df["LapNumber"])
    drivers = sorted(df["Driver"].unique())
    compounds = sorted(df["Compound"].dropna().unique())
    driver_eff = {d: float(df.loc[df["Driver"] == d, "fuel_corr"].median())
                  for d in drivers}
    comp = {c: (0.0, 0.0) for c in compounds}  # (intercepto, pendiente)
    for _ in range(20):
        for c in compounds:
            sub = df[df["Compound"] == c]
            resid = sub["fuel_corr"] - sub["Driver"].map(driver_eff)
            if len(sub) >= 10 and sub["TyreLife"].nunique() > 2:
                slope, intercept = np.polyfit(sub["TyreLife"], resid, 1)
                comp[c] = (float(intercept), float(slope))
            elif len(sub):
                comp[c] = (float(resid.median()), 0.0)
        for d in drivers:
            sub = df[df["Driver"] == d]
            adj = sub.apply(
                lambda r: comp.get(r["Compound"], (0.0, 0.0))[0]
                + comp.get(r["Compound"], (0.0, 0.0))[1] * (r["TyreLife"] or 0),
                axis=1)
            driver_eff[d] = float((sub["fuel_corr"] - adj).median())
    counts = df.groupby("Driver").size()
    rows = [{"Driver": d, "median": driver_eff[d], "count": int(counts[d])}
            for d in drivers]
    import pandas as pd
    out = pd.DataFrame(rows).set_index("Driver").sort_values("median")
    out["gap_to_fastest_s"] = out["median"] - out["median"].iloc[0]
    return out


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("--")]
    export = "--export" in argv
    year = int(args[0]) if len(args) > 0 else 2024
    gp = args[1] if len(args) > 1 else "Bahrain"
    import fastf1
    fastf1.Cache.enable_cache(".fastf1_cache")
    session = fastf1.get_session(year, gp, "R")
    session.load(laps=True, telemetry=False, weather=False, messages=False)
    try:
        laps = session.laps
    except Exception as exc:  # timing sin autenticar, etc.
        print(f"SIN DATOS: no se pudieron cargar las vueltas de {gp} {year}: {exc}")
        print("Ver f1/README.md: inyectar F1_USERNAME/F1_PASSWORD desde Secure Vault")
        print("de forma transitoria, o autenticar con: python -m fastf1 auth f1tv --authenticate")
        return 2
    table = corrected_pace(laps)
    print(table.round(3).to_string())
    if export:
        # Sensibilidad a la corrección de combustible (0.02/0.03/0.04 s/vuelta).
        sensitivity = {}
        for fuel in (0.02, 0.03, 0.04):
            t = corrected_pace(laps, fuel_s_per_lap=fuel)
            sensitivity[str(fuel)] = {
                str(driver): round(float(row["gap_to_fastest_s"]), 3)
                for driver, row in t.iterrows()}
        payload = {
            "meta": {
                "year": year, "gp": gp,
                "event": str(session.event.get("EventName", gp)),
                "session_date": str(session.date),
                "source": "FastF1 (timing oficial de F1, librería no oficial)",
                "method": "Vueltas limpias; combustible -0.03 s/vuelta restante; "
                          "regresión por compuesto/edad; mediana del residuo por piloto. "
                          "Sin corrección de tráfico.",
                "fuel_sensitivity_gaps_s": sensitivity,
            },
            "drivers": [
                {"driver": str(driver),
                 "clean_laps": int(row["count"]),
                 "corrected_median_s": round(float(row["median"]), 3),
                 "gap_to_fastest_s": round(float(row["gap_to_fastest_s"]), 3)}
                for driver, row in table.iterrows()],
        }
        out = Path(__file__).resolve().parents[2] / "docs" / "data" / "f1_corrected_pace.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"Escrito {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
