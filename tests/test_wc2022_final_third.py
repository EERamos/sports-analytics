#!/usr/bin/env python3
"""Tests pieza 72: entradas al último tercio WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_final_third.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==64 and m["entries"]==5153
    assert m["possessions_total"]==10770 and m["born_in_third"]==2049
    assert "periodo 5" in m["limit_label"]
    c={x["group"]:x for x in D["by_channel"]}
    assert sum(x["n"] for x in D["by_channel"])==5153
    assert c["Central"]["xg_per_entry"]>1.7*c["Izquierdo"]["xg_per_entry"]
    assert c["Central"]["shot_pct"]>c["Derecho"]["shot_pct"]
    md={x["group"]:x for x in D["by_mode"]}
    assert md["Conducción"]["xg_per_entry"]>2*md["Pase"]["xg_per_entry"]
    comp={x["group"]:x for x in D["comparison"]}
    assert comp["Sin entrada (nunca cruza)"]["xg_per_entry"]<0.001
    assert comp["Nace en el tercio (x≥80)"]["shot_pct"]>comp["Con entrada (cruza x=80)"]["shot_pct"]
    assert D["teams"][0]["team"]=="Germany" and D["teams"][-1]["team"]=="Australia"
    assert abs(m["corr_entries_xg_entry"])<0.2
    print("OK test_wc2022_final_third")
if __name__=="__main__": main()
