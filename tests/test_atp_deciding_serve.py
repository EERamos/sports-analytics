#!/usr/bin/env python3
"""Tests pieza 109: saque/set decisivo proxy ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_deciding_serve.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==27054 and m["deciding_matches"]==9020
    assert "NO se puede calcular" in m["limit_label"]
    g={x["group"]:x for x in D["groups"]}
    assert g["Con set decisivo (partido entero)"]["hold_pct"]>g["Sin set decisivo"]["hold_pct"]
    assert g["Ganador, sin decisivo"]["hold_pct"]>0.90
    assert m["gap_persistence_r"]>0.4
    assert D["players_bottom"][-1]["player"]=="Novak Djokovic"
    print("OK test_atp_deciding_serve")
if __name__=="__main__": main()
