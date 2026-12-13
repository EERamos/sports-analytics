#!/usr/bin/env python3
"""Tests pieza 149: edad saque/resto por superficie ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_age_surface_serve_return.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["player_rows"]==54074
    p={x["surface"]:x for x in D["peaks"]}
    assert abs(p["Dura"]["return_peak_age"]-24.0)<0.2
    assert p["Arcilla"]["return_peak_age"]<p["Dura"]["return_peak_age"]
    assert p["Dura"]["serve_peak_age"] is None  # sin vértice: supervivencia
    w={x["surface"]:x for x in D["within_player"]}
    assert w["Dura"]["return_delta_pp"]<w["Dura"]["serve_delta_pp"]<0
    assert len(D["by_band_surface"])==15
    print("OK test_atp_age_surface_serve_return")
if __name__=="__main__": main()
