#!/usr/bin/env python3
"""Tests pieza 29: zurdos y altura ATP (JSON generado, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_lefty_height.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==31870 and m["date_max"]=="20260525"
    hp=D["hand_pairs"]
    assert hp["L_vs_R"]["directed_matches"]==7502 and hp["L_vs_R"]["residual_per100"]<-0.4
    assert abs(hp["L_vs_R"]["residual_per100"]+hp["R_vs_L"]["residual_per100"])<0.01
    assert abs(hp["R_vs_R"]["residual_per100"])<0.05  # control
    assert D["lefty_vs_righty_by_era"]["2021-2026"]["residual_per100"]>-0.2
    assert D["lefty_vs_righty_by_era"]["2015-2020"]["residual_per100"]<-0.8
    for surf in ("Clay","Hard","Grass"):
        assert D["lefty_vs_righty_by_surface"][surf]["residual_per100"]<0
    bands={r["band"]:r for r in D["height_diff_bands"]}
    assert bands["15+ cm a favor"]["residual_per100"]>3
    assert abs(bands["15+ cm a favor"]["residual_per100"]+bands["15+ en contra"]["residual_per100"])<0.01
    assert bands["10-14 a favor"]["residual_per100"]>bands["5-9 a favor"]["residual_per100"]>0
    ha={r["band_cm"]:r for r in D["height_absolute"]}
    assert ha["193+"]["ace_pct"]>2*ha["<183"]["ace_pct"]
    assert ha["193+"]["serve_points_won_pct"]>ha["<183"]["serve_points_won_pct"]
    assert ha["193+"]["return_points_won_pct"]<ha["<183"]["return_points_won_pct"]
    model={r["feature"]:r for r in D["joint_model"]}
    assert abs(model["zurdo_vs_diestro"]["pp_at_center"])<0.3
    assert model["altura_+10cm"]["pp_at_center"]>2
    assert model["altura_x_arcilla"]["pp_at_center"]<-2.5
    assert model["altura_x_hierba"]["pp_at_center"]>2.5
    print("OK test_atp_lefty_height")
if __name__=="__main__": main()
