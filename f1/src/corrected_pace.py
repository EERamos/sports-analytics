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

Estado real (2026-12-13): FastF1 3.10.0 instalado en .venv; al cargar
Bahrain 2024 y 2023, el timing oficial exige autenticación con cuenta F1
("Failed to authenticate with Formula 1 account... Failed to load timing
data") y no hay vueltas. Sin credenciales (gratis, pero requieren cuenta
personal de Eduardo) no hay resultados: este módulo NO publica números
hasta cargar una sesión real.

Uso (cuando haya acceso):  .venv/bin/python f1/src/corrected_pace.py 2024 Bahrain
"""
from __future__ import annotations

import sys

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
    year = int(argv[1]) if len(argv) > 1 else 2024
    gp = argv[2] if len(argv) > 2 else "Bahrain"
    import fastf1
    fastf1.Cache.enable_cache(".fastf1_cache")
    session = fastf1.get_session(year, gp, "R")
    session.load(laps=True, telemetry=False, weather=False, messages=False)
    try:
        laps = session.laps
    except Exception as exc:  # timing sin autenticar, etc.
        print(f"SIN DATOS: no se pudieron cargar las vueltas de {gp} {year}: {exc}")
        print("Ver f1/README.md: se requiere cuenta F1 gratuita (F1_USERNAME/F1_PASSWORD).")
        return 2
    print(corrected_pace(laps).round(3).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
