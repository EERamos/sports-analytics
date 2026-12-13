#!/usr/bin/env python3
"""Tests pieza 31: RE condicional y break-even robo MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_run_expectancy.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["balls_in_play"]==123929 and m["steal_events_in_cache"]==0
    assert m["non_bip_rows_in_cache"]==0 and "NO es RE24" in m["blocker"]
    mat={r["bases"]:r for r in D["re_matrix_conditional_bip"]}
    assert len(mat)==8
    total_n=sum(r[f"n_{o}out"] for r in mat.values() for o in range(3))
    assert total_n==123929
    for r in mat.values():  # RE baja con outs en las 8 filas
        assert r["re_0out"]>r["re_1out"]>r["re_2out"]>0
    assert mat["123"]["re_0out"]>mat["-23"]["re_0out"]>mat["---"]["re_0out"]
    assert 0.48<mat["---"]["re_0out"]<0.56  # condicional BIP, sobre RE24 clásica
    be={(s["from"],s["to"],s["outs"]):s for s in D["steal_breakeven"]}
    assert 69<be[("1--","-2-",0)]["breakeven_success_pct"]<72
    assert be[("1--","-2-",2)]["breakeven_success_pct"]<be[("1--","-2-",0)]["breakeven_success_pct"]
    assert be[("-2-","--3",2)]["breakeven_success_pct"]>90
    assert be[("--3","home",0)]["breakeven_success_pct"]>95
    for s in D["steal_breakeven"]:
        assert s["loss_if_caught"]>s["gain_if_safe"]>0
        calc=100*s["loss_if_caught"]/(s["gain_if_safe"]+s["loss_if_caught"])
        assert abs(calc-s["breakeven_success_pct"])<0.2
    print("OK test_mlb_run_expectancy")
if __name__=="__main__": main()
