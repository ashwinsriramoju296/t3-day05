import contextlib
import csv
import io
import json
import os
import unittest

from t3d5 import enginedesk, cli

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMAPSS = os.path.join(ROOT, "data", "cmapss_slice.csv")


def row_to_record(row):
    rec = {"unit": int(row["unit"]), "cycle": int(row["cycle"])}
    for s in enginedesk.SENSORS:
        rec[s] = float(row[s])
    return rec


class EngineDeskTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = enginedesk.EngineDeskModel.from_csv(CMAPSS)
        with open(CMAPSS, newline="", encoding="utf-8") as handle:
            cls.rows = list(csv.DictReader(handle))

    def test_trains_on_real_slice(self):
        self.assertEqual(self.model.n_rows, 30)
        self.assertEqual(len(self.model.medians), 7)

    def test_early_and_late_life_bands(self):
        early_rec = {"unit": 1, "cycle": 1, **{s: round(self.model.medians[s], 3) for s in enginedesk.SENSORS}}
        early = self.model.predict(early_rec)
        late = self.model.predict(dict(early_rec, s2=665.0, s3=1650.0, s4=1520.0, s7=600.0, s11=57.0, s12=580.0, s14=8350.0))
        self.assertEqual(early["band"], "HEALTHY")
        self.assertEqual(early["action"], "RELEASE_TO_SERVICE")
        self.assertEqual(late["band"], "CRITICAL")
        self.assertEqual(late["action"], "GROUND_AND_INSPECT")
        self.assertEqual(early["currency"], "KWD")

    def test_rank_fleet_orders_worst_first(self):
        early = {"unit": 1, "cycle": 1, **{s: round(self.model.medians[s], 3) for s in enginedesk.SENSORS}}
        late = dict(early, s2=665.0, s3=1650.0, s4=1520.0, s7=600.0, s11=57.0, s12=580.0, s14=8350.0)
        ranked = self.model.rank_fleet([early, late])
        self.assertEqual(len(ranked), 2)
        self.assertEqual(ranked[0]["cycle"], late["cycle"])
        self.assertEqual(ranked[0]["priority_rank"], 1)
        self.assertEqual(ranked[1]["priority_rank"], 2)

    def test_invalid_input_is_rejected(self):
        good = row_to_record(self.rows[0])
        with self.assertRaises(ValueError):
            self.model.predict(dict(good, unit=0))
        with self.assertRaises(ValueError):
            self.model.predict(dict(good, s14=10.0))
        with self.assertRaises(ValueError):
            self.model.predict(dict(good, s2="warm"))
        missing = dict(good)
        missing.pop("s11")
        with self.assertRaises(ValueError):
            self.model.predict(missing)
        with self.assertRaises(ValueError):
            self.model.rank_fleet([])

    def test_cli_returns_json_and_rank(self):
        rec = row_to_record(self.rows[0])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli.main(["enginedesk", "--data", CMAPSS, "--record", json.dumps(rec)])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(buf.getvalue())["model"], "ENGINEDESK")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli.main(["enginedesk", "--data", CMAPSS, "--record", json.dumps([rec]), "--rank"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(buf.getvalue())[0]["priority_rank"], 1)


if __name__ == "__main__":
    unittest.main()
