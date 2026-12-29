"""Offline tests: no API key and no network calls. Run: python -m unittest -v"""
import random
import unittest

from court_harness import KINDS, check_template, has_token, normalize_for_diff, slot_values


class SlotValues(unittest.TestCase):
    def test_every_kind_passes_its_own_check(self):
        for kind in KINDS:
            for seed in range(200):
                values, expected = slot_values(kind, random.Random(seed))
                heard = normalize_for_diff(" , ".join(values.values()))
                for token in expected:
                    self.assertTrue(has_token(token, heard), (kind, seed, token, heard))

    def test_same_seed_same_values(self):
        self.assertEqual(slot_values("upi", random.Random(3)), slot_values("upi", random.Random(3)))

    def test_unknown_kind(self):
        with self.assertRaises(ValueError):
            slot_values("lottery", random.Random(1))


class CheckTemplate(unittest.TestCase):
    slots = {"otp": "", "time": ""}

    def test_good(self):
        self.assertEqual(check_template("OTP {otp} expires at {time}.", self.slots), "")

    def test_rejections(self):
        for bad in ["OTP {otp}", "{otp} {otp} {time}", "{otp} {time} {extra}",
                    "{otp} {time} {", "{otp} {time} in 5 minutes", "{otp} {time}" + "a" * 300]:
            self.assertTrue(check_template(bad, self.slots), bad)


class Normalize(unittest.TestCase):
    def test_amounts_dates_times(self):
        self.assertEqual(normalize_for_diff("₹1,05,000"), "105000")
        self.assertEqual(normalize_for_diff("one lakh five thousand"), "105000")
        self.assertEqual(normalize_for_diff("30/12 22:15"), "30 12 22 15")

    def test_native_digits_and_coach(self):
        self.assertEqual(normalize_for_diff("२२"), "22")
        self.assertEqual(normalize_for_diff("৪২"), "42")
        self.assertEqual(normalize_for_diff("बी 4"), "b4")

    def test_decimals(self):
        self.assertEqual(normalize_for_diff("two point five mg"), "2.5 mg")
        self.assertFalse(has_token("5", "2.5 mg"))
        self.assertFalse(has_token("2.5", "12.5 mg"))
        self.assertTrue(has_token("4", "platform 4."))


if __name__ == "__main__":
    unittest.main()
