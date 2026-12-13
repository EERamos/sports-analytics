import json, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw=(ROOT/"docs/actualizacion-data.js").read_text()
        cls.d=json.loads(raw.removeprefix("window.ACTUALIZACION=").rstrip().rstrip(";"))
        cls.page=(ROOT/"docs/actualizacion.html").read_text()
    def test_nfl_partial_declared(self):
        n=self.d["nfl"]; self.assertGreater(n["games_in"],0)
        self.assertEqual(len(n["games"]),n["games_in"])
        self.assertIn("incompleta",self.page)
        for t in n["week_teams"]:
            self.assertAlmostEqual(t["diff"],t["off_epa"]-t["def_epa"],places=2)
    def test_nba(self):
        teams=self.d["nba"]["teams_by_net"]; self.assertEqual(len(teams),30)
        nets=[t["net"] for t in teams]; self.assertEqual(nets,sorted(nets,reverse=True))
    def test_f1(self):
        f=self.d["f1"]
        self.assertAlmostEqual(f["margin_pts"],f["champion"]["points"]-f["runner_up"]["points"])
        self.assertIn("CC BY-NC-SA",f["source"]); self.assertIn("CC BY 4.0",self.d["nba"]["source"])
if __name__=="__main__": unittest.main()
