"""Run from the repo root: python web/build_data.py runs/day3 [more runs...]
Each run folder needs its ledger and its WAVs. Rows without audio are skipped."""
import csv, json, shutil, sys
from pathlib import Path
sys.path.insert(0, ".")
from court_harness import CASE_FILES

web, out = Path("web"), []
(web / "audio").mkdir(exist_ok=True)
for run in map(Path, sys.argv[1:]):
    sent = {c.case_id: c.text for c in CASE_FILES}
    log = run / "trap_templates.jsonl"
    for line in log.read_text(encoding="utf-8").splitlines() if log.exists() else []:
        t = json.loads(line)
        if t["passed"]:
            text = t["template"]
            for k, v in t["values"].items():
                text = text.replace("{%s}" % k, v)
            sent[t["case_id"]] = text
    for r in csv.DictReader((run / "chitragupta_ledger.csv").open(encoding="utf-8")):
        wav = run / f"{r['case_id']}.wav"
        if r["status"] == "API_ERROR" or not wav.exists():
            continue
        name = f"{run.name}-{wav.name}"
        shutil.copy(wav, web / "audio" / name)
        out.append({"id": f"{run.name} {r['case_id']}", "lang": r["language_code"], "audio": "audio/" + name,
                    "sent": sent.get(r["case_id"], ""), "heard": r["transcript"], "status": r["status"],
                    "missing": r["missing_tokens"], "verdict": r["human_verdict"]})
(web / "data.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(out), "cases written to web/data.json")
