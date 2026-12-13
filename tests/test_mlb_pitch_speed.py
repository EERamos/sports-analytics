#!/usr/bin/env python3
"""Tests pieza 75: velocidad del lanzamiento y EV MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_speed.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123382 and m["first_pitch_bip"]==20477
    assert "tunneling" in m["limit_label"] and "Condicional a contacto" in m["limit_label"]
    b={x["group"]:x for x in D["by_band"]}
    assert sum(x["n"] for x in D["by_band"])==123382
    assert b["93–95"]["ev_mean"]>b["99+"]["ev_mean"]>b["<80"]["ev_mean"]
    assert b["90–93"]["xwoba"]>b["99+"]["xwoba"]
    assert b["99+"]["hr_pct"]<b["90–93"]["hr_pct"]/1.5
    recta={x["band"]:x for x in D["by_family_band"] if x["family"]=="Recta"}
    assert recta["93–95"]["ev_mean"]>recta["99+"]["ev_mean"]
    f={x["group"]:x for x in D["first_pitch_by_band"]}
    assert f["80–85"]["xwoba"]>f["99+"]["xwoba"]
    assert D["batters"][0]["player"]=="Otto Lopez" and D["batters"][0]["slope"]>0.8
    assert D["batters"][-1]["slope"]<0
    assert 0.3<m["slope_split_half"]["r"]<0.6
    print("OK test_mlb_pitch_speed")
if __name__=="__main__": main()
