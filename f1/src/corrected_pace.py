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
    """Mediana de residuos por piloto tras corregir combustible y neumático."""
    import numpy as np

    df = clean_laps(laps)
    total_laps = df["LapNumber"].max()
    df["fuel_corr"] = df["seconds"] + fuel_s_per_lap * (total_laps - df["LapNumber"])
    df["resid"] = np.nan
    for compound, idx in df.groupby("Compound").groups.items():
        sub = df.loc[idx]
        if len(sub) >= 10 and sub["TyreLife"].nunique() > 2:
            slope, intercept = np.polyfit(sub["TyreLife"], sub["fuel_corr"], 1)
            df.loc[idx, "resid"] = sub["fuel_corr"] - slope * sub["TyreLife"]
        else:
            df.loc[idx, "resid"] = sub["fuel_corr"]
    out = (df.groupby("Driver")["resid"].agg(["median", "count"])
           .sort_values("median"))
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
                "method": "Vueltas limpias; combustible +0.03 s/vuelta restante; "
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
