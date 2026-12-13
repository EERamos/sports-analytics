#!/usr/bin/env python3
"""Tests pieza 165: resto contra sacador zurdo ATP agregado (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_return_lefty_server.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["returner_rows"]==53776 and len(D["cross_surface"])==6
    assert "no existen" in m["unavailable"]
    b={x["group"]:x for x in D["by_server_hand"]}
    assert b["Contra sacador zurdo"]["return_won_pct"]>b["Contra sacador diestro"]["return_won_pct"]
    assert b["Contra sacador zurdo"]["return_vs_1st_pct"]>b["Contra sacador diestro"]["return_vs_1st_pct"]
    assert b["Contra sacador zurdo"]["return_vs_2nd_pct"]<b["Contra sacador diestro"]["return_vs_2nd_pct"]
    print("OK test_atp_return_lefty_server")
if __name__=="__main__": main()
