#!/usr/bin/env python3
"""Método F1 con datos SINTÉTICOS (ilustrativos, no son datos de F1).

Verifica que la corrección recupera la brecha verdadera entre dos
pilotos sintéticos con distinto compuesto/degradación, y que el signo
del combustible es el correcto (restar el efecto del tanque).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "f1" / "src"))

def synthetic_laps():
    import pandas as pd
    rows = []
    total = 50
    # A: ritmo 90.0, compuesto SOFT (intercepto -0.6, deg 0.08)
    # B: ritmo 90.4, compuesto HARD (intercepto +0.3, deg 0.03)
    # Ambos usan ambos compuestos (stints cruzados): sin solape de
    # compuesto, efecto piloto e intercepto no son identificables.
    for lap in range(2, total + 1):
        age = (lap - 2) % 25 + 1
        soft_first = lap <= 26
        for driver, pace in (("AAA", 90.0), ("BBB", 90.4)):
            use_soft = soft_first if driver == "AAA" else not soft_first
            inter, deg, comp = (-0.6, 0.08, "SOFT") if use_soft else (0.3, 0.03, "HARD")
            secs = pace + inter + deg * age + 0.03 * (total - lap)
            rows.append({
                "Driver": driver, "LapNumber": lap, "Compound": comp,
                "TyreLife": age, "IsAccurate": True, "TrackStatus": "1",
                "PitInTime": None, "PitOutTime": None,
                "LapTime": pd.Timedelta(seconds=secs)})
    return pd.DataFrame(rows)

def test_recovers_true_gap():
    from corrected_pace import corrected_pace
    out = corrected_pace(synthetic_laps(), fuel_s_per_lap=0.03)
    assert out.index[0] == "AAA"
    gap = float(out.loc["BBB", "gap_to_fastest_s"])
    assert abs(gap - 0.4) < 0.05, gap

def test_fuel_sign_matters():
    from corrected_pace import corrected_pace
    laps = synthetic_laps()
    # con coeficiente 0 la brecha se sesga (ambos igual aquí, pero el
    # nivel absoluto debe subir: sin restar combustible, más lento)
    out0 = corrected_pace(laps, fuel_s_per_lap=0.0)
    out1 = corrected_pace(laps, fuel_s_per_lap=0.03)
    assert float(out0["median"].iloc[0]) > float(out1["median"].iloc[0]) + 0.5

if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items() if k.startswith("test_")}.items()):
        fn(); print(f"PASS {name}")
    print("Todos los tests pasaron.")
