"""Offline tests with fake models. Run: python -m unittest -v test_tenali"""
import json, tempfile, unittest, wave
from pathlib import Path

import requests
import tenali_harness as t

TWIN = {"id": "X", "type": "twin", "lang": "en-IN", "crux": "morning or night", "a": "at 09:15", "b": "at 21:15"}
LINE = {"id": "Y", "lang": "en-IN", "crux": "the OTP", "text": "OTP 582914", "expect": ["582914"]}


class Deaf(t.Mock):
    """Writes scripted transcripts, in order."""
    def __init__(self, *heard):
        super().__init__()
        self.heard = list(heard)

    def hear(self, wav):
        return self.heard.pop(0)


def run(court, case, **kw):
    with tempfile.TemporaryDirectory() as d:
        t.hold_court(court, [case], Path(d), **kw)
        return t.read_ledger(Path(d) / "chitragupta.jsonl").get(case["id"])


class Trials(unittest.TestCase):
    def test_twin_trapped_when_both_sound_the_same(self):
        self.assertEqual(run(Deaf("At 9:15.", "at 9:15"), TWIN)["ruling"], "TRAPPED")
        self.assertEqual(run(Deaf("9:15", "21:15"), TWIN)["ruling"], "KEPT")

    def test_relay_names_the_round(self):
        r = run(Deaf("OTP 582914", "OTP 58294"), {**LINE, "type": "relay"})
        self.assertEqual((r["ruling"], r["lost_at"]), ("SUSPECT", "round 2"))

    def test_noise_names_the_level(self):
        r = run(Deaf("582914", "582914", "hello"), {**LINE, "type": "noise"})
        self.assertEqual(r["lost_at"], "SNR 10 dB")

    def test_oath_blames_the_translator(self):
        court = t.Mock()
        court.translate = lambda *a: "OTP missing"
        r = run(court, {**LINE, "type": "oath", "target": "hi-IN"})
        self.assertTrue(r["lost_at"].startswith("translator"))

    def test_lineup_names_the_witness(self):
        case = {**LINE, "type": "lineup", "witnesses": [{"name": "A"}, {"name": "B"}]}
        self.assertEqual(run(Deaf("582914", "58291"), case)["lost_at"], "witness B")

    def test_prism_failure_keeps_the_result(self):
        court = t.Mock()
        def broken(*a):
            raise requests.HTTPError("500")
        court.opine = broken
        r = run(court, {**LINE, "type": "noise"}, prism=True)
        self.assertIn("Prism failed", r["note"])

    def test_budget_and_no_reruns(self):
        self.assertIsNone(run(t.Mock(), TWIN, max_calls=3))
        with tempfile.TemporaryDirectory() as d:
            t.hold_court(Deaf("1", "2"), [TWIN], Path(d))
            t.hold_court(Deaf(), [TWIN], Path(d))
            self.assertEqual(len((Path(d) / "chitragupta.jsonl").read_text().splitlines()), 1)

    def test_regress_keeps_old_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            t.hold_court(Deaf("1", "1"), [TWIN], Path(d))
            t.hold_court(Deaf("1", "2"), [TWIN], Path(d), regress=True)
            lines = (Path(d) / "chitragupta.jsonl").read_text().splitlines()
            self.assertEqual([json.loads(x)["ruling"] for x in lines], ["TRAPPED", "KEPT"])
            self.assertTrue((Path(d) / "run1" / "X_a.wav").exists())


if __name__ == "__main__":
    unittest.main()
