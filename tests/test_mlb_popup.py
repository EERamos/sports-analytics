#!/usr/bin/env python3
"""Tests pieza 71: popup MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_popup.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123929 and m["popups"]==9129
    assert "Condicional a contacto" in m["limit_label"]
    assert abs(D["popup_detail"]["xwoba"]-0.031)<0.005
    assert D["persistence_batter"]["popup_rate"]["r"]>0.55
    assert D["persistence_pitcher"]["popup_rate"]["r"]>D["persistence_pitcher"]["xwoba"]["r"]
    assert D["batters"][0]["player"]=="Cedric Mullins" and D["batters"][0]["popup_rate"]>0.16
    assert D["batters"][-1]["player"]=="James Wood" and D["batters"][-1]["popup_rate"]<0.02
    assert D["pitchers"][0]["player"]=="Jacob Lopez"
    p={x["group"]:x for x in D["by_pitch_type"]}
    assert p["Sweeper"]["popup_rate"]>2*p["Sinker"]["popup_rate"]
    assert D["correlations"]["batter_popup_vs_xwoba"]<0<D["correlations"]["batter_popup_vs_hr"]
    print("OK test_mlb_popup")
if __name__=="__main__": main()
