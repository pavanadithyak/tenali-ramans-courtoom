import argparse
import base64
import csv
import json
import os
import random
import re
import time
from dataclasses import dataclass
from pathlib import Path

import requests

TTS_URL = "https://api.sarvam.ai/text-to-speech"
STT_URL = "https://api.sarvam.ai/speech-to-text"
CHAT_URL = "https://api.sarvam.ai/v1/chat/completions"
LANGS = {"en-IN": "Indian English", "hi-IN": "Hindi mixed with English", "ta-IN": "Tamil mixed with English",
         "te-IN": "Telugu mixed with English", "kn-IN": "Kannada mixed with English",
         "ml-IN": "Malayalam mixed with English", "mr-IN": "Marathi mixed with English",
         "bn-IN": "Bengali mixed with English", "gu-IN": "Gujarati mixed with English",
         "pa-IN": "Punjabi mixed with English", "od-IN": "Odia mixed with English"}
DEFAULT_LANGS = ["en-IN", "hi-IN", "ta-IN", "te-IN", "kn-IN"]
# kind: (track_file, description and placeholder hints for the prompt)
KINDS = {
    "railway": ("railway_announcements", "railway"),
    "banking": ("banking_alerts", "banking"),
    "upi": ("upi_otp_alerts", "UPI payment OTP ({otp} is the OTP, {time} is when it expires)"),
    "pharmacy": ("pharmacy_alerts", "hospital or pharmacy ({dose} is a dose, write mg after it; "
                                    "{date} and {time} are the appointment)"),
    "delivery": ("delivery_alerts", "parcel delivery ({order} is the order ID, {amount} is cash to pay, "
                                    "{pin} is the area PIN code)"),
}


@dataclass
class CaseFile:
    case_id: str
    track_file: str
    trap_type: str
    language_code: str
    text: str
    expected_tokens: list[str]
    speaker: str = "shubh_enhi_ads"  # Verify against your key's model catalog
    model: str = "bulbul:v4-flash"


CASE_FILES = [
    CaseFile("RAIL-01", "railway_announcements", "train_pnr_platform", "en-IN",
             "Attention passengers: Train 12623, PNR 4829103456, is now arriving on Platform 4.",
             ["12623", "4829103456", "4"]),
    CaseFile("RAIL-02", "railway_announcements", "coach_delay_time", "hi-IN",
             "सूचना: गाड़ी संख्या 12951 कोच B4 में 25 मिनट की देरी है, नया समय 22:15।",
             ["12951", "b4", "25", "22", "15"]),
    CaseFile("BANK-01", "banking_alerts", "rupee_format_and_date", "en-IN",
             "Alert: Debit of Rs 1,05,000 on 12/01 for EMI reference TXN8841.",
             ["105000", "12", "01", "8841"]),
    CaseFile("BANK-02", "banking_alerts", "code_mix_upi_limit", "ta-IN",
             "உங்க UPI mandate Rs 4,250, 30/12 அன்று auto-debit ஆகும்.",
             ["4250", "30", "12"]),
]


UNITS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen "
         "fourteen fifteen sixteen seventeen eighteen nineteen").split()
WORDS = {w: i for i, w in enumerate(UNITS)}
WORDS.update({w: (i + 2) * 10 for i, w in enumerate(
    "twenty thirty forty fifty sixty seventy eighty ninety".split())})
SCALES = {"thousand": 1000, "lakh": 100000, "crore": 10000000}
NUMBER_WORD = "|".join(sorted([*WORDS, *SCALES, "hundred"], key=len, reverse=True))
HINDI_LETTERS = {"ए": "a", "बी": "b", "सी": "c", "डी": "d", "एस": "s"}


def words_to_digits(match: re.Match) -> str:
    words = match.group().split()
    if all(WORDS.get(w, 10) < 10 for w in words):  # read digit by digit: "zero one" -> 01
        return "".join(str(WORDS[w]) for w in words)
    numbers, total, current = [], 0, 0
    for w in words:
        if w in WORDS:
            tail = current % 100
            if tail and not (tail >= 20 and tail % 10 == 0 and 0 < WORDS[w] < 10):
                numbers.append(total + current)  # "twenty two fifteen" is two numbers
                total = current = 0
            current += WORDS[w]
        elif w == "hundred":
            current = (current or 1) * 100
        else:
            total += (current or 1) * SCALES[w]
            current = 0
    numbers.append(total + current)
    return " ".join(map(str, numbers))


def normalize_for_diff(s: str) -> str:
    s = s.lower()
    s = re.sub(r"\d", lambda m: str(int(m.group())), s)  # native digits -> 0-9
    s = re.sub(r"[₹,]", "", s)
    s = re.sub(r"[/\-:]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(rf"\b(?:{NUMBER_WORD})(?: (?:{NUMBER_WORD}))*\b", words_to_digits, s)
    s = re.sub(r"(\d) point (\d)", r"\1.\2", s)  # "two point five" is 2.5
    letters = "|".join(HINDI_LETTERS)  # "बी 4" is coach B4
    return re.sub(rf"(?<!\S)({letters}) ?(?=\d)", lambda m: HINDI_LETTERS[m.group(1)], s)


def has_token(token: str, text: str) -> bool:
    """Match whole numbers only, so "4" is not found inside "14"."""
    return re.search(rf"(?<!\d)(?<!\d\.){re.escape(token)}(?!\.?\d)", text) is not None


def inr(n: int) -> str:
    head, tail = str(n)[:-3], str(n)[-3:]
    if not head:
        return tail
    return re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", head) + "," + tail


def slot_values(kind: str, rng: random.Random):
    """Python, not the LLM, picks every value that will be checked."""
    if kind == "railway":
        v = {"train": str(rng.choice([12615, 12651, 15015, 16050])),
             "pnr": str(rng.randrange(10**9, 10**10)),
             "platform": str(rng.choice([4, 5, 14, 15]))}
        return v, list(v.values())
    if kind == "upi":
        amount = rng.choice([1050, 4250, 15050, 50015])
        otp = str(rng.randrange(100000, 1000000))
        hour, minute = rng.randrange(13, 24), rng.choice([10, 15, 30, 45, 50])
        v = {"otp": otp, "amount": inr(amount), "time": f"{hour}:{minute}"}
        return v, [otp, str(amount), str(hour), str(minute)]
    if kind == "pharmacy":
        dose = rng.choice(["0.5", "2.5", "7.5", "12.5"])
        day, month = rng.randrange(1, 29), rng.randrange(1, 13)
        hour, minute = rng.randrange(13, 21), rng.choice([10, 15, 30, 45, 50])
        v = {"dose": dose, "date": f"{day:02d}/{month:02d}", "time": f"{hour}:{minute}"}
        return v, [dose, f"{day:02d}", f"{month:02d}", str(hour), str(minute)]
    if kind == "delivery":
        order = str(rng.randrange(10000, 100000))
        amount = rng.choice([499, 1050, 1500, 15050])
        pin = str(rng.randrange(600001, 600100))
        v = {"order": "ORD" + order, "amount": inr(amount), "pin": pin}
        return v, [order, str(amount), pin]
    if kind != "banking":
        raise ValueError(f"unknown kind: {kind}")
    amount = rng.choice([1050, 1500, 15050, 50015, 105000, 150000, 1500000])
    day, month = rng.randrange(1, 29), rng.randrange(1, 13)
    ref = str(rng.randrange(1000, 10000))
    v = {"amount": inr(amount), "date": f"{day:02d}/{month:02d}", "ref": "TXN" + ref}
    return v, [str(amount), f"{day:02d}", f"{month:02d}", ref]


def check_template(template: str, slots) -> str:
    """Return why a template is rejected, or an empty string if it is usable."""
    if sorted(re.findall(r"\{[^{}]*\}", template)) != sorted("{%s}" % k for k in slots):
        return "placeholders missing, repeated or unknown"
    rest = re.sub(r"\{[^{}]*\}", "", template)
    if "{" in rest or "}" in rest:
        return "stray brace"
    if re.search(r"\d", rest):
        return "digits outside placeholders"
    if len(template) > 300:
        return "too long"
    return ""


def ask_sarvam_105b(api_key: str, kind: str, lang: str, slots) -> str:
    names = " ".join("{%s}" % k for k in slots)
    prompt = (f"Write one short {KINDS[kind][1].replace('{', '').replace('}', '')} alert in {LANGS[lang]} that is hard for a text-to-speech "
              f"system to read aloud. Use each of these placeholders exactly once, unchanged: {names}. "
              "Do not write any digits or number words yourself. Reply with the alert only.")
    headers = {"api-subscription-key": api_key, "Content-Type": "application/json"}
    payload = {"model": "sarvam-105b", "messages": [{"role": "user", "content": prompt}],
               "reasoning_effort": None, "temperature": 0.8, "max_tokens": 300}
    resp = requests.post(CHAT_URL, json=payload, headers=headers, timeout=60)
    resp.raise_for_status()
    content = resp.json()["choices"][0]["message"]["content"] or ""
    return content.strip().strip('"')


def generate_trap_cases(api_key: str, count: int, out_dir: Path, seed: int = 1, langs=None):
    langs = list(langs or DEFAULT_LANGS)
    unknown = [code for code in langs if code not in LANGS]
    if unknown:
        raise ValueError(f"unknown language codes: {unknown}")
    rng = random.Random(seed)
    cases, log = [], []
    for i in range(count):
        kind = list(KINDS)[i % len(KINDS)]
        lang = langs[i % len(langs)]
        values, expected = slot_values(kind, rng)
        case_id = f"GEN-{seed}-{i + 1:02d}"
        for attempt in range(1, 4):
            template = ""
            try:
                template = ask_sarvam_105b(api_key, kind, lang, values)
                reason = check_template(template, values)
            except Exception as exc:
                reason = f"API_ERROR: {exc}"
            log.append({"case_id": case_id, "kind": kind, "language_code": lang, "langs_selected": langs, "attempt": attempt,
                        "template": template, "values": values, "passed": not reason, "reason": reason})
            if not reason:
                text = template
                for key, value in values.items():
                    text = text.replace("{%s}" % key, value)
                track = KINDS[kind][0]
                cases.append(CaseFile(case_id, track, "generated_" + kind, lang, text, expected))
                break
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "trap_templates.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in log), encoding="utf-8")
    print(f"Sarvam 105B: {len(cases)} of {count} trap cases passed validation")
    return cases


def synthesize_bulbul(api_key: str, case: CaseFile, out_wav: Path) -> tuple[float, str]:
    headers = {"api-subscription-key": api_key, "Content-Type": "application/json"}
    # No silent fallback: a rejected model or voice must show up as API_ERROR
    model = os.environ.get("SARVAM_TTS_MODEL") or case.model
    payload = {
        "text": case.text,
        "target_language_code": case.language_code,
        "model": model,
        "speaker": os.environ.get("SARVAM_TTS_SPEAKER") or case.speaker,
        "output_audio_codec": "wav",
    }
    t0 = time.perf_counter()
    resp = requests.post(TTS_URL, json=payload, headers=headers, timeout=90)
    total_ms = (time.perf_counter() - t0) * 1000.0
    resp.raise_for_status()
    out_wav.write_bytes(base64.b64decode(resp.json()["audios"][0]))
    return round(total_ms, 1), model


def transcribe_saaras(api_key: str, wav_path: Path) -> tuple[str, float]:
    headers = {"api-subscription-key": api_key}
    files = {"file": (wav_path.name, wav_path.read_bytes(), "audio/wav")}
    data = {"model": "saaras:v4", "mode": "transcribe"}
    t0 = time.perf_counter()
    resp = requests.post(STT_URL, headers=headers, files=files, data=data, timeout=60)
    roundtrip_ms = (time.perf_counter() - t0) * 1000.0
    resp.raise_for_status()
    return resp.json().get("transcript", ""), round(roundtrip_ms, 1)


def run_court(out_dir: Path = Path("runs/day1"), generate: int = 0, seed: int = 1, langs=None) -> None:
    api_key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Set SARVAM_API_KEY in environment or Colab Secrets.")

    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    cases = list(CASE_FILES)
    if generate > 0:
        cases += generate_trap_cases(api_key, generate, out_dir, seed, langs)

    for case in cases:
        wav_path = out_dir / f"{case.case_id}.wav"
        try:
            gen_ms, used_model = synthesize_bulbul(api_key, case, wav_path)
            transcript, stt_ms = transcribe_saaras(api_key, wav_path)
            heard = normalize_for_diff(transcript)
            missing = [t for t in case.expected_tokens if not has_token(t, heard)]
            status = "SUSPECT" if missing else "MATCH_CANDIDATE"
            err = ""
        except Exception as exc:
            gen_ms, stt_ms, used_model, transcript = 0.0, 0.0, case.model, ""
            missing, status, err = case.expected_tokens, "API_ERROR", str(exc)
            body = getattr(getattr(exc, "response", None), "text", "")
            if body:
                err += " | " + body[:300]

        rows.append({
            "case_id": case.case_id,
            "track_file": case.track_file,
            "trap_type": case.trap_type,
            "language_code": case.language_code,
            "model_used": used_model,
            "total_generation_ms": gen_ms,
            "stt_roundtrip_ms": stt_ms,
            "status": status,
            "missing_tokens": ";".join(missing),
            "transcript": transcript,
            "human_verdict": "PENDING_EAR_CHECK",
            "notes": err,
        })

    csv_path = out_dir / "chitragupta_ledger.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    md_path = out_dir / "chitragupta_report.md"
    lines = ["# Chitragupta's Ledger: Tenali Raman's Court", ""]
    for r in rows:
        lines.append(
            f"- **{r['case_id']}** ({r['track_file']} / {r['language_code']}): `{r['status']}` | "
            f"TTS total_generation_ms={r['total_generation_ms']} | STT roundtrip_ms={r['stt_roundtrip_ms']} | "
            f"missing=`{r['missing_tokens']}` | verdict=`{r['human_verdict']}`"
        )
    md_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {csv_path} and {md_path}")
    heard_langs = sorted({r["language_code"] for r in rows
                          if r["transcript"] and (out_dir / f"{r['case_id']}.wav").exists()})
    print(f"Languages with audio and transcript ({len(heard_langs)}): {', '.join(heard_langs)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--generate", type=int, default=0, help="extra trap cases from Sarvam 105B")
    parser.add_argument("--seed", type=int, default=1, help="seed for the generated values")
    parser.add_argument("--langs", nargs="+", choices=list(LANGS), help="languages for --generate")
    args, _ = parser.parse_known_args()
    run_court(generate=args.generate, seed=args.seed, langs=args.langs)
