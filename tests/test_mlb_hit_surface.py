#!/usr/bin/env python3
"""Tests pieza 79: superficie de hit MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_hit_surface.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123430 and m["train_n"]+m["test_n"]==123430
    assert "Condicional" in m["limit_label"]
    mod={x["group"]:x for x in D["models"]}
    assert mod["Completo EV×LA"]["auc"]>mod["Solo ángulo"]["auc"]>mod["Solo EV"]["auc"]>0.5
    assert mod["Completo EV×LA"]["brier"]<mod["Tasa global"]["brier"]
    gaps=[abs(x["predicted"]-x["observed"]) for x in D["calibration"]]
    assert max(gaps)<0.08 and len(D["calibration"])==10
    s={r["ev"]:r for r in D["surface"]}
    assert s[90]["la_15"]>s[90]["la_40"] and s[100]["la_15"]>s[90]["la_15"]
    assert D["cells"][0]["hit_pct"]>0.9
    assert D["batters"][0]["resid"]>0>D["batters"][-1]["resid"]
    print("OK test_mlb_hit_surface")
if __name__=="__main__": main()
