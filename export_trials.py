"""Copy real (never mock) results into the web app. Run from the repo root:
   python export_trials.py runs/trials
Model ids are left out of the public file on purpose."""
import json, shutil, sys
from pathlib import Path
from tenali_harness import read_ledger

web, out = Path("web"), []
(web / "audio").mkdir(parents=True, exist_ok=True)
for run in map(Path, sys.argv[1:] or ["runs/trials"]):
    for r in read_ledger(run / "chitragupta.jsonl").values():
        if r["mock"]:
            continue
        steps = []
        for s in r["steps"]:
            src = run / f"run{r['run']}" / s["clip"]
            if not src.exists():
                break
            name = f"trial-{r['run']}-{s['clip']}"
            shutil.copy(src, web / "audio" / name)
            steps.append({"label": s["label"], "sent": s["sent"], "heard": s["heard"],
                          "original": s.get("original"), "audio": "audio/" + name})
        if len(steps) == len(r["steps"]):
            out.append({k: r[k] for k in ("id", "type", "lang", "crux", "ruling", "lost_at", "human")} | {
                "prism": min(r["prism"].values()) if r["prism"] else None, "steps": steps})
(web / "trials.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(out), "trials written to web/trials.json")
