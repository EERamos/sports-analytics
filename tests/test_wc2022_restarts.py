#!/usr/bin/env python3
"""Tests pieza 48: reinicios WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_restarts.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==64
    assert m["counts"]=={"Throw-in":2617,"Free Kick":1768,"Goal Kick":1002,"Kick Off":307,"Corner":569}
    by={r["kind"]:r for r in D["by_type"]}
    assert abs(by["Throw-in"]["xg_for_per"]-0.0029)<0.0005 and by["Throw-in"]["goals_for"]==5
    assert by["Corner"]["xg_for_per"]>10*by["Throw-in"]["xg_for_per"]
    z={r["group"]:r for r in D["throwin_by_zone"]}
    assert z["Tercio defensivo (x<40)"]["net_xg_per"]<0<z["Tercio ofensivo (x≥80)"]["net_xg_per"]
    assert sum(r["n"] for r in D["throwin_by_zone"])==2617
    fk={r["group"]:r for r in D["freekick_by_zone"]}
    assert fk["Ofensivo (x≥60)"]["xg_for_per"]>0.01 and fk["Ofensivo (x≥60)"]["goals_for"]==9
    gk={r["group"]:r for r in D["goalkick_by_length"]}
    assert gk["Corto <20 (construir)"]["complete_pct"]>0.99
    assert gk["Largo 50+"]["complete_pct"]<0.4 and gk["Largo 50+"]["net_xg_per"]>0
    assert sum(r["n"] for r in D["goalkick_by_length"])==1002
    assert D["teams"][0]["team"]=="Switzerland" and D["teams"][-1]["team"]=="Costa Rica"
    print("OK test_wc2022_restarts")
if __name__=="__main__": main()
