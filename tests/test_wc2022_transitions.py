#!/usr/bin/env python3
"""Tests pieza 40: transición WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_transitions.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==64 and m["regains"]==4032 and m["possessions"]==11080
    tr,st=m["transition_le10"],m["settled"]
    assert tr["shots"]==109 and tr["goals"]==15 and abs(tr["xg_per_shot"]-0.1142)<0.001
    assert st["shots"]==298 and abs(st["xg_per_shot"]-0.0945)<0.001
    assert tr["xg_per_shot"]>st["xg_per_shot"]
    w={x["window_s"]:x["transition"] for x in D["windows"]}
    assert w[5]["shots"]==22 and w[15]["xg_per_shot"]>0.11 and w[20]["shots"]==258
    z=D["zones"]; assert sum(x["regains"] for x in z)==4032
    assert z[2]["shot_le10_rate"]>0.17 and z[0]["shot_le10_rate"]<0.01
    assert z[2]["xg_per_regain_le10"]>20*z[0]["xg_per_regain_le10"]
    assert D["teams"][0]["team"]=="England"
    assert [t for t in D["teams"] if t["team"]=="Canada"][0]["tr_shots"]==0
    print("OK test_wc2022_transitions")
if __name__=="__main__": main()
