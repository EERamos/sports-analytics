#!/usr/bin/env python3
"""Tests pieza 27: framing proxy MLB (JSON generado, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_catcher_framing_proxy.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["cache_rows"]==124611 and m["taken_pitches_in_cache"]==0
    assert m["bip_analyzed"]==123869 and m["catchers_min1000"]==55
    assert "NO mide framing" in m["blocker"]
    loc=D["by_location"]
    assert sum(loc[k]["bip"] for k in loc)==123869
    assert loc["corazon"]["xwoba_allowed"]>loc["borde"]["xwoba_allowed"]>loc["fuera"]["xwoba_allowed"]
    lg=D["league"]
    assert abs(lg["edge_share"]+lg["outside_share"]+lg["heart_share"]
               +loc["resto_dentro"]["bip"]/lg["bip"]-1)<0.002
    assert all(c["bip"]>=1000 for c in D["catchers_min1000"])
    assert D["catchers_min1000"][0]["edge_share"]>=D["catchers_min1000"][-1]["edge_share"]
    # el proxy no persiste: esa es la conclusión, no un bug
    assert abs(D["split_half_persistence"]["edge_share_corr"])<0.2
    assert abs(D["correlations_catchers"]["edge_share_vs_xwoba"])<0.2
    print("OK test_mlb_catcher_framing_proxy")
if __name__=="__main__": main()
