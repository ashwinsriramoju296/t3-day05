import contextlib
import io
import json
import os
import unittest

from t3d5 import resortledger, cli

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOTEL = os.path.join(ROOT, "data", "hotel_slice.csv")


def base_booking(**over):
    b = {
        "booking_ref": "SYN-1",
        "market_segment": "Online TA",
        "deposit_type": "No Deposit",
        "customer_type": "Transient",
        "lead_time": 200,
        "total_of_special_requests": 0,
        "previous_cancellations": 0,
        "adr_bhd": 180.0,
        "stays_in_weekend_nights": 2,
        "stays_in_week_nights": 3,
    }
    b.update(over)
    return b


class ResortLedgerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = resortledger.ResortLedgerModel.from_csv(HOTEL)

    def test_trains_on_real_slice(self):
        self.assertEqual(self.model.n_rows, 30)
        self.assertGreater(self.model.cancelled_rows, 0)

    def test_high_risk_above_calm_and_actions(self):
        hot = self.model.predict(base_booking())
        calm = self.model.predict(
            base_booking(market_segment="Direct", lead_time=5, total_of_special_requests=2, adr_bhd=300.0)
        )
        self.assertGreater(hot["cancel_probability"], calm["cancel_probability"])
        self.assertEqual(hot["band"], "HIGH")
        self.assertEqual(hot["action"], "REVIEW_DEPOSIT_POLICY_AND_RECONFIRM")
        self.assertEqual(calm["band"], "LOW")
        self.assertEqual(calm["action"], "CONFIRM_AS_BOOKED")
        self.assertEqual(hot["currency"], "BHD")

    def test_value_at_risk_formula(self):
        out = self.model.predict(base_booking(adr_bhd=100.0, stays_in_weekend_nights=1, stays_in_week_nights=1))
        self.assertEqual(out["booking_value_bhd"], 200.0)
        self.assertAlmostEqual(out["value_at_risk_bhd"], round(out["cancel_probability"] * 200.0, 2))

    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            self.model.predict(base_booking(deposit_type="Crypto"))
        with self.assertRaises(ValueError):
            self.model.predict(base_booking(lead_time=-1))
        with self.assertRaises(ValueError):
            self.model.predict(base_booking(adr_bhd=-5))
        with self.assertRaises(ValueError):
            self.model.predict(base_booking(booking_ref=""))
        with self.assertRaises(ValueError):
            self.model.predict({"booking_ref": "X"})

    def test_cli_returns_json(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli.main(["resortledger", "--data", HOTEL, "--booking", json.dumps(base_booking())])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(buf.getvalue())["model"], "RESORTLEDGER")


if __name__ == "__main__":
    unittest.main()
