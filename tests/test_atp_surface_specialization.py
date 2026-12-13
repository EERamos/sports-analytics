#!/usr/bin/env python3
"""Tests pieza 45: especialización por superficie ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_surface_specialization.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==31793 and m["cutoff"]=="2026-05-25"
    surf={s["surface"]:s for s in D["by_surface"]}
    assert set(surf)=={"Hard","Clay","Grass"}
    assert surf["Clay"]["top"][0]["player"]=="Luciano Darderi"
    assert surf["Clay"]["top"][0]["resid_shrunk"]>11
    assert surf["Clay"]["bottom"][0]["player"]=="Daniil Medvedev"
    assert surf["Grass"]["top"][0]["player"]=="Adrian Mannarino"
    assert surf["Grass"]["min_matches"]==40 and surf["Hard"]["min_matches"]==80
    assert abs(surf["Hard"]["split_half"]["r"]-0.424)<0.02
    assert surf["Hard"]["split_half"]["r"]>surf["Clay"]["split_half"]["r"]>0
    assert surf["Grass"]["split_half"]["players"]==10
    assert D["clay_minus_hard"][0]["player"]=="Laslo Djere"
    assert D["clay_minus_hard"][0]["clay_minus_hard_shrunk"]>15
    assert D["clay_minus_hard"][-1]["player"]=="Ugo Humbert"
    print("OK test_atp_surface_specialization")
if __name__=="__main__": main()
