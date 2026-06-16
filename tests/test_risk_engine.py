import unittest

from backend.app.risk_engine import analyze_risk


class RiskEngineTests(unittest.TestCase):
    def test_flags_urinary_pattern_as_orange(self):
        pet = {"name": "糯米", "normal_litter_count": 3}
        history = [
            {"litter_count": 3, "urine_size": "normal", "food": "normal", "energy": "normal"},
            {"litter_count": 4, "urine_size": "normal", "food": "normal", "energy": "normal"},
        ]
        today = {
            "litter_count": 6,
            "urine_size": "small",
            "water": "more",
            "food": "normal",
            "energy": "low",
            "vomit": "none",
        }

        result = analyze_risk(pet, history, today)

        self.assertEqual(result["risk_level"], "orange")
        self.assertEqual(result["risk_type"], "泌尿异常关注")
        self.assertTrue(any("猫砂盆次数增加" in item for item in result["signals"]))

    def test_flags_no_urine_pattern_as_red(self):
        pet = {"name": "糯米", "normal_litter_count": 3}
        today = {
            "litter_count": 7,
            "urine_size": "none",
            "water": "normal",
            "food": "less",
            "energy": "hiding",
            "vomit": "none",
        }

        result = analyze_risk(pet, [], today)

        self.assertEqual(result["risk_level"], "red")
        self.assertIn("尽快", " ".join(result["actions"]))

    def test_normal_record_stays_green(self):
        pet = {"name": "糯米", "normal_litter_count": 3}
        history = [{"litter_count": 3, "urine_size": "normal"}]
        today = {
            "litter_count": 3,
            "urine_size": "normal",
            "water": "normal",
            "food": "normal",
            "energy": "normal",
            "vomit": "none",
        }

        result = analyze_risk(pet, history, today)

        self.assertEqual(result["risk_level"], "green")
        self.assertEqual(result["risk_type"], "正常波动")


if __name__ == "__main__":
    unittest.main()
