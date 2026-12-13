#!/usr/bin/env python3
"""Tests pieza 153: segundo saque por marcador ATP proxy (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_second_serve_score_state.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["player_rows"]==54030 and m["columns"]==49
    s={x["group"]:x for x in D["by_state"]}
    assert sum(x["n"] for x in D["by_state"])==54030
    assert s["Con tiebreak, sin decisivo"]["second_won_pct"]>s["Rutina (corridos, sin TB)"]["second_won_pct"]
    w={x["group"]:x for x in D["state_x_won"]}
    assert w["Ganador · Rutina (corridos, sin TB)"]["second_won_pct"]>w["Ganador · Set decisivo"]["second_won_pct"]
    assert w["Perdedor · Set decisivo"]["second_won_pct"]>w["Perdedor · Rutina (corridos, sin TB)"]["second_won_pct"]
    assert D["players"] and D["players"][0]["diff_shrunk_pp"]>0>D["players"][-1]["diff_shrunk_pp"]
    print("OK test_atp_second_serve_score_state")
if __name__=="__main__": main()
