#!/usr/bin/env python3
"""Tests pieza 57: residuos H2H vs Elo ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_h2h_residuals.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["cutoff"]=="20260525" and m["pairs_ge8"]==126
    assert m["sd_resid_observed"]<m["sd_resid_noise_only"]  # sin varianza extra
    assert m["excess_sd"]==0.0
    assert abs(m["split_half_ge10"]["r"])<0.15 and m["split_half_ge10"]["pairs"]==51
    top=D["pairs"][0]; assert top["player"]=="Alexander Zverev" and top["rival"]=="Marin Cilic"
    assert top["wins"]==8 and top["losses"]==0
    fritz=[p for p in D["pairs"] if p["player"]=="Taylor Fritz"][0]
    assert fritz["meetings"]==14 and fritz["resid_per100"]>30
    assert all(p["meetings"]>=8 for p in D["pairs"])
    assert sum(r["n"] for r in D["by_meetings"])==126
    print("OK test_atp_h2h_residuals")
if __name__=="__main__": main()
