"""Tenali Raman's Court: one engine, many trials, for voice models.

  python tenali_harness.py --dry-run          what would be called (free)
  python tenali_harness.py --mock             offline rehearsal, fake models
  python tenali_harness.py                    real run (needs SARVAM_API_KEY)
  python tenali_harness.py --types twin noise only these trials
  python tenali_harness.py --regress          try the failed cases again
Judge by ear in a notebook cell:  import tenali_harness as t; t.judge("runs/trials")

A SUSPECT or TRAPPED ruling is a lead, never a verdict. Only an ear convicts.
"""
import argparse, array, json, os, random, re, time, wave
from pathlib import Path

import requests

from court_harness import CaseFile, has_token, normalize_for_diff, synthesize_bulbul, transcribe_saaras

API = "https://api.sarvam.ai"
STT_MODEL = "saaras:v4"


def words(text):
    """Comparable form: one number style, no end punctuation, no leading zeros."""
    t = re.sub(r"[.,!?।]+(?=\s|$)", "", normalize_for_diff(text))
    return " ".join(re.sub(r"\b0+(?=\d)", "", t).split())


def missing_from(expect, text):
    heard = words(text)
    return [t for t in expect if not has_token(words(t), heard)]


def post(key, path, body):
    r = requests.post(API + path, headers={"api-subscription-key": key}, json=body, timeout=60)
    if not r.ok:
        raise requests.HTTPError(f"{r.status_code} {r.text[:300]}", response=r)
    return r.json()


class Sarvam:
    """The real witnesses."""
    mock = False

    def __init__(self, key):
        self.key = key

    def speak(self, text, lang, wav, model=None, speaker=None):
        overrides = {"SARVAM_TTS_MODEL": model, "SARVAM_TTS_SPEAKER": speaker}
        saved = {k: os.environ.get(k) for k in overrides}
        os.environ.update({k: v for k, v in overrides.items() if v})
        try:
            _, used = synthesize_bulbul(self.key, CaseFile(wav.stem, "court", "trial", lang, text, []), wav)
        finally:
            for k, v in saved.items():
                os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        return used

    def hear(self, wav):
        return transcribe_saaras(self.key, wav)[0]

    def translate(self, text, source, target):
        return post(self.key, "/translate", {"input": text, "source_language_code": source,
                    "target_language_code": target, "model": "mayura:v1"})["translated_text"]

    def opine(self, state, questions):
        answers = post(self.key, "/v2/systemone",
                       {"model": "sarvam-prism", "state": state, "questions": questions})["answers"]
        return {k: answers[k]["noul"] for k in questions}


class Mock:
    """Offline stand-ins. Their records are marked mock and are never exported."""
    mock = True

    def __init__(self):
        self.said = {}

    def speak(self, text, lang, wav, model=None, speaker=None):
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(8000)
            w.writeframes(b"\x00\x10" * 800)
        self.said[wav.name] = text
        return "mock-tts"

    def hear(self, wav):
        return self.said.get(wav.name, self.said.get(re.sub(r"_snr-?\d+", "", wav.name), ""))

    def translate(self, text, source, target):
        return text

    def opine(self, state, questions):
        return {k: 0.5 for k in questions}


def add_noise(src, dst, snr_db, seed=7):
    """Bazaar noise: white noise at a fixed signal-to-noise ratio, same every run."""
    with wave.open(str(src), "rb") as w:
        params = w.getparams()
        if params.sampwidth != 2:
            raise ValueError("noise trial needs 16-bit WAV")
        samples = array.array("h", w.readframes(params.nframes))
    rms = (sum(s * s for s in samples) / max(len(samples), 1)) ** 0.5
    sigma, rng = rms / (10 ** (snr_db / 20)), random.Random(seed)
    noisy = array.array("h", (max(-32768, min(32767, int(s + rng.gauss(0, sigma)))) for s in samples))
    with wave.open(str(dst), "wb") as w:
        w.setparams(params)
        w.writeframes(noisy.tobytes())


def step(label, sent, heard, clip, model=None):
    return {"label": label, "sent": sent, "heard": heard, "clip": clip, "tts_model": model}


def say_and_hear(court, out, name, text, lang, label, **voice):
    wav = out / f"{name}.wav"
    model = court.speak(text, lang, wav, **voice)
    return step(label, text, court.hear(wav), wav.name, model)


# ---- The trials. Each returns (steps, missing, lost_at). ----

def twin(court, case, out):
    """Two lines, one crucial difference. Same words back means it was lost."""
    steps = [say_and_hear(court, out, f"{case['id']}_{s}", case[s], case["lang"], s) for s in "ab"]
    same = words(steps[0]["heard"]) == words(steps[1]["heard"])
    return steps, ["the difference"] if same else [], "speaker or listener" if same else ""


def relay(court, case, out):
    """Tenali's whisper: each round speaks what the last round wrote down."""
    steps, text = [], case["text"]
    for n in range(1, case.get("hops", 3) + 1):
        steps.append(say_and_hear(court, out, f"{case['id']}_hop{n}", text, case["lang"], f"round {n}"))
        text = steps[-1]["heard"]
        missing = missing_from(case["expect"], text)
        if missing or not text:
            return steps, missing or case["expect"], f"round {n}"
    return steps, [], ""


def noise(court, case, out):
    """The noisy bazaar: one clean clip, louder and louder noise, until a fact is lost."""
    clean = say_and_hear(court, out, case["id"], case["text"], case["lang"], "quiet court")
    steps, missing = [clean], missing_from(case["expect"], clean["heard"])
    if missing:
        return steps, missing, "quiet court"
    for snr in case.get("snr", [20, 10, 5, 0]):
        wav = out / f"{case['id']}_snr{snr}.wav"
        add_noise(out / clean["clip"], wav, snr)
        steps.append(step(f"noise, SNR {snr} dB", case["text"], court.hear(wav), wav.name, clean["tts_model"]))
        missing = missing_from(case["expect"], steps[-1]["heard"])
        if missing:
            return steps, missing, f"SNR {snr} dB"
    return steps, [], ""


def oath(court, case, out):
    """The translator's oath: translate, speak, transcribe, and find which stage broke it."""
    said = court.translate(case["text"], case["lang"], case["target"])
    s = say_and_hear(court, out, case["id"], said, case["target"], "translated")
    s["original"] = case["text"]
    lost = missing_from(case["expect"], said)
    if lost:
        return [s], lost, "translator (check by reading)"
    lost = missing_from(case["expect"], s["heard"])
    return [s], lost, "speaker or listener" if lost else ""


def lineup(court, case, out):
    """Witness lineup: the same line from several voices or model versions."""
    steps, lost, who = [], set(), []
    for w in case["witnesses"]:
        s = say_and_hear(court, out, f"{case['id']}_{w['name']}", case["text"], case["lang"],
                         f"witness {w['name']}", model=w.get("model"), speaker=w.get("speaker"))
        steps.append(s)
        gone = missing_from(case["expect"], s["heard"])
        if gone:
            lost.update(gone), who.append(w["name"])
    return steps, sorted(lost), "witness " + ", ".join(who) if who else ""


TRIALS = {"twin": twin, "relay": relay, "noise": noise, "oath": oath, "lineup": lineup}


def cost(case):
    """Worst-case API calls for one case."""
    return {"twin": 4, "relay": 2 * case.get("hops", 3), "noise": 2 + len(case.get("snr", [20, 10, 5, 0])),
            "oath": 3, "lineup": 2 * len(case.get("witnesses", []))}[case["type"]]


def flatterer(court, case, steps):
    """Tathacharya: Prism's opinion. It never changes the ruling unless it doubts a KEPT case."""
    questions = {f"q{i}": {"type": "noul", "instructions":
                 f"The line sent was: {s['sent']!r}. Does the transcript {s['heard']!r} keep the same "
                 f"meaning, especially {case['crux']}?"} for i, s in enumerate(steps)}
    return court.opine({f"q{i}": s["heard"] for i, s in enumerate(steps)}, questions)


def try_case(court, case, out, prism=False, run=1):
    t0 = time.time()
    steps, missing, lost_at = TRIALS[case["type"]](court, case, out)
    ruling = ("TRAPPED" if case["type"] == "twin" else "SUSPECT") if missing else "KEPT"
    opinion, note = None, ""
    if prism:
        try:
            opinion = flatterer(court, case, steps)
            if ruling == "KEPT" and min(opinion.values()) < 0.5:
                ruling = "SUSPECT"
        except (requests.RequestException, KeyError, ValueError) as e:
            note = f"Prism failed: {e}"[:200]
    return {"id": case["id"], "run": run, "type": case["type"], "lang": case["lang"], "crux": case["crux"],
            "case": case, "steps": steps, "missing": missing, "lost_at": lost_at, "ruling": ruling,
            "prism": opinion,
            "flatterer_fooled": bool(opinion and ruling == "TRAPPED" and min(opinion.values()) >= 0.5),
            "stt_model": STT_MODEL, "mock": court.mock, "note": note, "human": None,
            "seconds": round(time.time() - t0, 1), "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}


def read_ledger(path):
    """Append-only. The newest line for a case is the current one; older lines stay."""
    if not path.exists():
        return {}
    return {r["id"]: r for r in map(json.loads, path.read_text(encoding="utf-8").splitlines())}


def write(path, record):
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def hold_court(court, docket, out, max_calls=60, prism=False, regress=False):
    out.mkdir(parents=True, exist_ok=True)
    ledger = out / "chitragupta.jsonl"
    done, spent, errors = read_ledger(ledger), 0, 0
    for case in docket:
        old = done.get(case["id"])
        if (old is None) if regress else (old is not None):
            continue
        if regress and old["ruling"] == "KEPT":
            continue
        need = cost(case) + bool(prism)
        if spent + need > max_calls:
            print("Call budget reached at", case["id"], "- run again to continue.")
            break
        run = old["run"] + 1 if old else 1
        folder = out / f"run{run}"  # a re-run never overwrites old evidence
        folder.mkdir(exist_ok=True)
        spent += need
        try:
            record = try_case(court, case, folder, prism, run)
        except (requests.RequestException, KeyError, ValueError, wave.Error) as e:
            errors += 1
            print(case["id"], "ERROR (not recorded, will retry):", str(e)[:250])
            if errors >= 3:
                print("Three errors in a row. Court adjourned.")
                break
            continue
        errors = 0
        write(ledger, record)
        print(f"{record['id']:14} {record['ruling']:8} {record['lost_at']}")


def judge(out="runs/trials"):
    """Raya listens before reading. Run inside a notebook cell to get audio players."""
    try:
        from IPython.display import Audio, display
    except ImportError:
        Audio = display = None
    out = Path(out)
    ledger = out / "chitragupta.jsonl"
    choices = {"r": "SOUNDED_RIGHT", "s": "BUG_SPEAKER", "l": "BUG_LISTENER", "t": "BUG_TRANSLATOR", "u": "UNSURE"}
    for rec in read_ledger(ledger).values():
        if rec["human"]:
            continue
        print(f"\n=== {rec['id']} ({rec['type']}, {rec['lang']}). Listen first.")
        heard_by_ear = []
        for s in rec["steps"]:
            clip = out / f"run{rec['run']}" / s["clip"]
            display(Audio(str(clip))) if Audio else print("  play", clip)
            heard_by_ear.append(input(f"  [{s['label']}] what did you hear? "))
        for s in rec["steps"]:
            print(f"  {s['label']}\n    sent : {s['sent']}\n    wrote: {s['heard']}")
        print("  Machine says:", rec["ruling"], rec["lost_at"])
        a = input("Ruling: [r]ight [s]peaker [l]istener [t]ranslator [u]nsure, Enter skips: ").strip().lower()
        if a in choices:
            write(ledger, {**rec, "human": choices[a], "heard_by_ear": heard_by_ear})


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--docket", default="docket.json")
    p.add_argument("--out", default="runs/trials")
    p.add_argument("--types", nargs="+", choices=list(TRIALS))
    p.add_argument("--max-calls", type=int, default=60)
    p.add_argument("--prism", action="store_true")
    p.add_argument("--regress", action="store_true")
    p.add_argument("--mock", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    docket = json.loads(Path(a.docket).read_text(encoding="utf-8"))
    docket = [c for c in docket if not a.types or c["type"] in a.types]
    if a.dry_run:
        for c in docket:
            print(f"{c['id']:14} {c['type']:7} up to {cost(c) + a.prism} calls")
        print("Total up to", sum(cost(c) + a.prism for c in docket), "calls")
    elif a.mock:
        hold_court(Mock(), docket, Path("runs/mock"), 999, a.prism, a.regress)
    else:
        key = os.environ.get("SARVAM_API_KEY", "").strip()
        if not key:
            raise SystemExit("Set SARVAM_API_KEY first")
        hold_court(Sarvam(key), docket, Path(a.out), a.max_calls, a.prism, a.regress)
