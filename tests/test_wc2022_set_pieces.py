#!/usr/bin/env python3
"""Tests pieza 17: balón parado WC2022 (JSON generado, sin red)."""
import json
from pathlib import Path

D = json.loads((Path(__file__).resolve().parents[1] / "docs/data/wc2022_set_pieces.json")
               .read_text(encoding="utf-8"))

def main():
    c = D["corners"]["total"]
    assert D["meta"]["matches"] == 64 and c["n"] == 569, c
    assert abs(c["xg_per"] - 0.0347) < 0.001 and c["goals"] == 14
    # Sensibilidad monótona en ventana
    s = D["corners"]["sensitivity"]
    assert s["w10"]["xg"] <= s["w15"]["xg"] <= s["w20"]["xg"]
    # Cortes suman el total
    for key in ("by_technique", "by_zone_x", "by_zone_y"):
        assert sum(r["n"] for r in D["corners"][key]) == 569, key
    tech = {r["group"]: r for r in D["corners"]["by_technique"]}
    assert tech["Outswinging"]["xg_per"] > tech["Inswinging"]["xg_per"]
    short = {r["group"]: r for r in D["corners"]["by_short"]}
    assert short["Corto/raso"]["xg_per"] < short["Al área"]["xg_per"] / 1.8
    fk = D["freekicks_indirect"]["total"]
    assert fk["n"] == 616 and fk["xg_per"] < c["xg_per"]
    assert D["direct_freekick_shots"] == {"n": 46, "xg": 1.99, "goals": 2, "xg_per_shot": 0.043}
    assert len(D["teams"]) == 32
    assert sum(t["corners"] for t in D["teams"]) == 569
    fra = next(t for t in D["teams"] if t["team"] == "France")
    assert fra["corners"] == 38 and abs(fra["corner_xg_for"] - 1.84) < 0.01
    assert D["header_share"]["set_piece_pattern"] > D["header_share"]["other"]
    print("OK test_wc2022_set_pieces")

if __name__ == "__main__":
    main()
