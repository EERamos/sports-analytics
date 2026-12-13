#!/usr/bin/env python3
"""Tests pieza 23: bullpen/leverage MLB (JSON generado, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_bullpen_leverage.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip_total"]==123929
    agg={(r["role"],r["leverage"]):r for r in D["role_x_leverage"]}
    assert agg[("bullpen","todas")]["bip"]+agg[("abridor","todas")]["bip"]==123929
    assert agg[("bullpen","alta")]["xwoba_allowed"]<agg[("abridor","todas")]["xwoba_allowed"]
    assert agg[("bullpen","alta")]["hr_pct"]<agg[("abridor","todas")]["hr_pct"]
    rel=D["relievers_min150_bip"]; assert len(rel)==118
    assert rel[0]["pitcher"]=="Tyler Rogers" and all(r["bip"]>=150 for r in rel)
    assert D["teams_bullpen_by_high_lev_xwoba"][0]["team"] in ("SD","TOR")
    inn={r["inning"]:r for r in D["bullpen_share_by_inning"]}
    assert inn[1]["bullpen_share"]<0.01<inn[7]["bullpen_share"] and inn[9]["bullpen_share"]>0.99
    assert "SOLO bolas en juego" in D["meta"]["cache_limit"]
    print("OK test_mlb_bullpen_leverage")
if __name__=="__main__": main()
