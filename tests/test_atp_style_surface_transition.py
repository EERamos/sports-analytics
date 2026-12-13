#!/usr/bin/env python3
"""Tests pieza 201: huella transición superficie (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_surface_transition.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==27038 and m["qualified_player_year_surfaces"]==3060
    w={x["group"]:x for x in D["within_surface"]}
    assert w["Hard · Ace %"]["r"]==0.887 and w["Hard · Ace %"]["pairs"]==1050
    assert w["Clay · Hold"]["r"]==0.469
    g={x["group"]:x for x in D["gap_persistence"]}
    assert g["Brecha Hard−Clay · Ace %"]["r"]==0.368 and g["Brecha Hard−Clay · Ace %"]["gap_mean_pp"]==2.57
    assert g["Brecha Hard−Clay · Doble falta %"]["r"]==0.053
    print("OK test_atp_style_surface_transition")
if __name__=="__main__": main()
