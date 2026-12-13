#!/usr/bin/env python3
"""Tests pieza 393: huella entrada propia x cuadro x superficie (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_draw_surface.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==25462 and m["cells_total"]==36 and m["small_cells"]==13
    assert len(m["absent_cells"])==1 and m["absent_cells"][0]["own_entry"]=="LL"
    assert m["absent_cells"][0]["surface"]=="Grass" and len(D["cells"])==35
    c={(x["own_entry"],x["surface"]):x for x in D["contrasts"]}
    assert c[("Q","Hard")]["hold_gap_le32_pp"]==-3.25 and c[("Q","Hard")]["hold_gap_96_128_pp"]==-4.22
    assert c[("Q","Hard")]["interaccion_grande_menos_chico_pp"]==-0.97
    assert c[("Q","Clay")]["interaccion_grande_menos_chico_pp"]==-1.15
    assert c[("WC","Hard")]["hold_gap_le32_pp"]==-4.73 and c[("WC","Hard")]["interaccion_grande_menos_chico_pp"]==2.38
    assert c[("LL","Grass")]["hold_gap_48_64_pp"] is None
    assert D["correlations"][0]["r"]==0.905
    print("OK test_atp_style_own_entry_draw_surface")
if __name__=="__main__": main()
