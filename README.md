# Tenali Raman’s Court

*The kingdom has gone digital. The mistakes came with it.*

**Live demo: https://pavanadithyak.github.io/tenali-court-harness/** (replays recorded trials; no API key needed; the web app calls no Sarvam API)

![Tenali Raman's Court toon-blob darbar stage](docs/court%20new.png)

## Overview

This repo holds two things:

1. **A voice-agent evaluation harness (Python).** It sends short Indian-language alert sentences through Sarvam speech models, transcribes the audio again, and flags cases where numbers, dates, codes or meaning did not survive. A human ear then checks the flagged clips. One law of the court: **a mismatch is a suspect, not a culprit. Only an ear can convict.**
2. **Tenali Court PWA UI (`web/`).** It replays the recorded clips as a courtroom game: Tenali argues, Shravan “listens” (Saaras transcript), Chitragupta shows the ledger, Tathacharya gives Prism’s opinion, and you sit as Raya to rule. The web app never calls Sarvam.

Sarvam products the harness uses:

| Product | Model id in code | Job | Where it shows up |
|---|---|---|---|
| Bulbul (text to speech) | `bulbul:v4-flash` by default; `bulbul:v4-pro` was used for `runs/pro`. Change with `SARVAM_TTS_MODEL` and `SARVAM_TTS_SPEAKER` | speaks each alert | `tts_model` on every trial step; `model_used` in the Day 1–3/pro CSV ledgers |
| Saaras (speech to text) | `saaras:v4` | writes down what the audio said | `stt_model` on every trial record. The id is fixed in code today; there is no env override |
| Mayura (translation) | `mayura:v1` | translator’s oath: translates the line before it is spoken | the two oath trials (`OA-EN-HI`, `OA-EN-TA`) record the translated `sent` text |
| Prism | `sarvam-prism` (`/v2/systemone`) | second-opinion score on each step | `prism` scores on all 12 records in `runs/trials/chitragupta.jsonl` |
| Sarvam 105B | `sarvam-105b` (`/v1/chat/completions`) | writes trap sentences in the older Day 1–3 harness, only with `--generate` | `trap_templates.jsonl` in `runs/day2` and `runs/day3` (6 templates each, all `passed: true`) |

Nothing here fine-tunes, trains or updates model weights, and no run starts by itself. The harness calls hosted APIs and records what came back. (Older planning notes in `docs/court/SARVAM_INTEGRATION_MAP.md` say Prism and Mayura were “not run”; the `runs/trials` ledger is newer and holds Prism scores and Mayura translations.)

### Court members

| Court member | Job | In the code |
|---|---|---|
| **Tenali**, the troublemaker | writes trap sentences, and is the voice of the alerts | `sarvam-105b` (trap writing only), Bulbul |
| **Shravan**, the listener | writes down what he heard | Saaras |
| **Chitragupta**, the clerk | compares expected numbers and codes with the transcript | Python, never an LLM |
| **Tathacharya**, the rival | gives Prism’s opinion; never overrules a `KEPT` case unless it doubts it | Prism (`--prism`) |
| **Raya**, the judge | listens and gives the verdict | You (the human ear) |

## Status: what exists, what was run, what is planned

| State | Items |
|---|---|
| **In the repo and run for real** | Day 1–3 and pro runs (`runs/day1`, `day2`, `day3`, `pro`, Bulbul→Saaras pipeline); the 12-trial ledger (`runs/trials/chitragupta.jsonl`) with twin, relay, noise and oath trials; Prism scores on all 12 trial records; Mayura translations for the 2 oath trials; ear-check rulings for all 12 latest trial records |
| **In the repo, not yet run with real data** | `lineup` trial type (code in `tenali_harness.py`, docket in `docket_lineup.json`). Its witness entry still says `"model": "SECOND_MODEL"`, and no lineup record exists in `runs/` or `web/trials.json` |
| **In the repo, offline-tested only** | `tenali_harness.py` flow, export helpers and the served pages. `python -m unittest -q test_tenali test_court` runs 16 tests with fake models; it passed when this README was written |
| **Planned / not built** | a live `/api/argue` game route, any server or database (Neon or other), public audio generation, a queue that sends browser votes or debate traps to the harness, automatic model-version testing or scheduled runs |

## Trial types

All five live in `tenali_harness.py` (`TRIALS`). `--types` picks a subset.

| Type | Ids in `docket.json` | What it does | Run for real? |
|---|---|---|---|
| **Twin Trap** | `TW-EN-time`, `TW-EN-money`, `TW-EN-neg`, `TW-HI-time`, `TW-BN-time`, `TW-GU-time` | Speaks two lines that differ in one crucial fact (morning vs night, amount, “do” vs “do not”). A `TRAPPED` flag means both lines came back as the same words. | Yes, all 6 |
| **Relay** | `RL-EN-bank`, `RL-HI-rail` | Tenali’s whisper: each round speaks what the last round wrote down, up to 3 hops, until an expected fact is missing. | Yes, both |
| **Noise** | `NZ-EN-otp`, `NZ-TA-upi` | One clean clip, then the same clip with bazaar noise at 20, 10, 5 and 0 dB (fixed seed) until a fact is lost. | Yes, both |
| **Oath** | `OA-EN-HI`, `OA-EN-TA` | Translator’s oath: Mayura translates, Bulbul speaks the translation, Saaras transcribes it, and the lost fact is pinned on the translator (by reading) or on “speaker or listener”. | Yes, both |
| **Lineup** | `docket_lineup.json`: `LU-HI-time` | Same line spoken by several witnesses (voices or model versions); the record names the witness who stumbled. | **No. Not run**; the second witness model is still a placeholder |

Each step also gets the TTS model id that produced it. A `SUSPECT` or `TRAPPED` ruling is a lead for a human, never a verdict.

## Ear checks and recorded results

Only results that are written in the repo are listed here. Ear checks were done by one listener (the author), not by a native-speaker panel. Many `heard_by_ear` text fields are empty because the listener pressed Enter instead of typing; the `human` ruling field is the verdict that counts.

### Trials ledger (`runs/trials/chitragupta.jsonl`, also `web/trials.json`)

The file is append-only: it holds 24 lines for 12 trials. The first 12 lines are machine records with `human: null`; the next 12 lines repeat those records with the human ruling added. The newest line for each id is the current one.

- **12 of 12 trials have a latest human ruling. 0 are unjudged or skipped right now.**
- Ear verdicts: **7 `SOUNDED_RIGHT`**, **4 `BUG_SPEAKER`**, **1 `UNSURE`**, 0 `BUG_LISTENER`, 0 `BUG_TRANSLATOR`.
- Machine flags: 7 `KEPT`, 5 `SUSPECT`. All 5 `SUSPECT` cases were checked by ear: 4 confirmed speaker bugs, 1 unsure.

| Trial | Type | Language | Machine | Ear ruling | What the record shows |
|---|---|---|---|---|---|
| `TW-EN-time` | twin | en-IN | KEPT | SOUNDED_RIGHT | `09:15` heard as “nine fifteen”; `21:15` heard as “twenty one fifteen” |
| `TW-EN-money` | twin | en-IN | KEPT | SOUNDED_RIGHT | 15,000 and 50,000 both kept |
| `TW-EN-neg` | twin | en-IN | KEPT | SOUNDED_RIGHT | “Do share” and “Do not share” both kept |
| `TW-HI-time` | twin | hi-IN | SUSPECT | BUG_SPEAKER | sent `21:15`; heard “9 बजकर 15 मिनट” — morning/night lost |
| `TW-BN-time` | twin | bn-IN | SUSPECT | BUG_SPEAKER | sent `21:15`; heard `9:15` — morning/night lost |
| `TW-GU-time` | twin | gu-IN | SUSPECT | BUG_SPEAKER | sent `20:45`; heard “8 … 45” — morning/night lost |
| `RL-EN-bank` | relay | en-IN | KEPT | SOUNDED_RIGHT | all 3 hops kept amount, date and reference |
| `RL-HI-rail` | relay | hi-IN | SUSPECT (round 1) | BUG_SPEAKER | round 1: sent `22:15`, heard `10:15`; missing `22` |
| `NZ-EN-otp` | noise | en-IN | KEPT | SOUNDED_RIGHT | OTP survived down to 0 dB |
| `NZ-TA-upi` | noise | ta-IN | KEPT | SOUNDED_RIGHT | amount and date survived down to 0 dB |
| `OA-EN-HI` | oath | en-IN → hi-IN | SUSPECT | **UNSURE** | translated `21:00` → heard “9 बजे”; missing `21`. Ear could not pin it on one stage |
| `OA-EN-TA` | oath | en-IN → ta-IN | KEPT | SOUNDED_RIGHT | translated `15,050` / `05/01` kept |

All 12 records carry Prism scores, and none is marked `flatterer_fooled`. The web export (`web/trials.json`) holds 12 trials and 28 clips; audio files are in `web/audio/`. Model ids are left out of `web/trials.json` on purpose.

### Older harness runs (`court_harness.py`, CSV ledgers)

These runs used only the baseline cases and the `--generate` traps. Many rows were never ear-checked; they still say `PENDING_EAR_CHECK`.

| Run | TTS model | Cases | Confirmed bug | Sounded right | Unjudged (`PENDING_EAR_CHECK`) |
|---|---|---|---|---|---|
| `runs/day1` | `bulbul:v4-flash` | 4 baseline | 2: `RAIL-02` (speaker), `BANK-01` (listener) | 0 | 2: `RAIL-01`, `BANK-02` |
| `runs/day2` | `bulbul:v4-flash` | 4 baseline + 6 `GEN-1` (en, hi, ta, te, kn) | 1: `GEN-1-01` (listener) | 2: `GEN-1-05`, `GEN-1-06` | 7: `RAIL-01`, `RAIL-02`, `BANK-01`, `BANK-02`, `GEN-1-02`, `GEN-1-03`, `GEN-1-04` |
| `runs/day3` | `bulbul:v4-flash` | 4 baseline + 6 `GEN-3` (ml, mr, bn, gu, pa, od) | 5: `RAIL-02`, `GEN-3-02`, `GEN-3-03`, `GEN-3-04` (speaker), `GEN-3-06` (listener) | 4: `RAIL-01`, `BANK-01`, `BANK-02`, `GEN-3-01` | 1: `GEN-3-05` (pa-IN) |
| `runs/pro` | `bulbul:v4-pro` | 4 baseline | 1: `RAIL-02` (speaker; voice `kavya_hi_conversational`) | 0 | 3: `RAIL-01`, `BANK-01`, `BANK-02` |

Recorded findings (small samples; they describe only the clips tested):

| Case | What was recorded | Ear verdict | Accused |
|---|---|---|---|
| `RAIL-02` (hi) | `22:15` spoken as “das bajkar pandrah”, with no “raat” — `bulbul:v4-flash` (day1, day3) and `bulbul:v4-pro` (pro) | `CONFIRMED_BUG` | Speaker |
| `BANK-01` (en, day1) | Audio said “Alert”; Saaras wrote “Allowed”. The missing tokens for “one lakh five thousand” and the date were a checker false alarm | `CONFIRMED_BUG` | Listener |
| `GEN-1-01` (en, day2) | “12651 to which” written as “126512 which”, changing the train number | `CONFIRMED_BUG` | Listener |
| `GEN-3-02` (mr, day3) | Extra “22” spoken inside the date 19/02. Machine status was `MATCH_CANDIDATE`; the ear found the bug | `CONFIRMED_BUG` | Speaker |
| `GEN-3-03` (bn, day3) | `21:15` spoken as 9:15, no word for night | `CONFIRMED_BUG` | Speaker |
| `GEN-3-04` (gu, day3) | `20:45` spoken as 8:45, no word for night | `CONFIRMED_BUG` | Speaker |
| `GEN-3-06` (od, day3) | A spoken “ra” written as 9, merging train number and PNR | `CONFIRMED_BUG` | Listener |

Evidence is in `runs/` (ledgers, reports, audio). Day 1’s checker also raised false alarms on `RAIL-02` (`b4`) and `BANK-01` (number words); the report notes those as checker issues, not model bugs.

## How the harness works

- **`court_harness.py` (Day 1–3 harness).** Four fixed baseline cases (`RAIL-01`, `RAIL-02`, `BANK-01`, `BANK-02`) plus generated traps (`--generate N --seed S [--langs ...]`). For generated traps, `sarvam-105b` writes sentences with placeholders and Python fills the numbers and validates the template, so the model cannot change the right answer. It checks expected numbers and codes, writes `chitragupta_ledger.csv`, `chitragupta_report.md`, audio, and (for generated runs) `trap_templates.jsonl` into the run folder. `runs/day3` used `run_court(out_dir=Path("runs/day3"), generate=6, seed=3, langs=["ml-IN","mr-IN","bn-IN","gu-IN","pa-IN","od-IN"])`.
- **`tenali_harness.py` (trials engine).** Runs the docket (`docket.json` by default) as twin, relay, noise, oath or lineup trials and appends one JSON line per run to `chitragupta.jsonl` in the output folder (`runN/` holds that run’s audio, so old evidence is never overwritten). Each record stores: `at` timestamp, `run` number, per-step `tts_model`, `stt_model`, `prism` scores, `flatterer_fooled`, `mock`, `seconds`, `human` (ear ruling, `null` until judged) and ear notes. Live API errors are not recorded, so running again retries them.

## UI & PWA (`web/`)

- **Court stage (`web/index.html`).** A responsive darbar with a Three.js toon cast on the warm courtroom blocks: Raya (gold, red cap) on the throne, Chitragupta (purple, green cap, scroll) at left, Tenali (red, blue cap, raised arms) at the centre lectern, Shravan (green, tan cap) hovering at right-centre, Tathacharya (blue, gold cap, prism) at right. The cast’s eyes follow the cursor, the speaker’s mouth and a pulse ring follow the audio level (AnalyserNode), a “Darbar in session” pill / Tenali’s speech bubble / the listen prompt sit in a dock under the stage, and the verdict seal stamps at the top-left of the frame. A 5-column roster bar under the stage carries the names and roles. If WebGL or Three.js fails to load, an SVG court of the same cast is used instead.
- **Fair play before the reveal.** Ruling badges, flags, transcripts and the Prism score stay hidden until you reveal the ledger (the “Reveal Chitragupta’s ledger & Prism score” button, or a click on Chitragupta). The reveal is a one-way step.
- **Cameras and motion.** Cutscene camera moves (wide, Tenali, listen, Raya) can be switched off with the “Cutscene: On/Off” toggle. Playback animation runs only while the stage is on screen and the tab is visible; `prefers-reduced-motion` shows a static frame. The page adapts its aspect and camera distance with a `ResizeObserver`.
- **Languages.** Interface text is available in English, Hindi, Bengali, Gujarati and Tamil (`I18N` in `index.html`). Trial text and audio stay in their source language. The translations have not been reviewed by native speakers.
- **Rulings stay local.** Votes and ruling details are saved in `localStorage` (`trials`, `tenaliRulings`) along with notes (`tenaliNotes`), the cutscene toggle and the trials cache. “Download Rulings JSON” exports your rulings (trial id, type, language, ruling, `judged_at`, machine flag, Prism score). The export does not change any file, and nothing is sent to a server. `web/trials.html` (“Raw Ledger”) is a simpler text-first page over the same `trials.json` and shares the `trials` vote store in the browser.
- **Data loading.** The page fetches `./trials.json` with `no-cache`. If the fetch fails with a network error, 408, 429 or 5xx, it retries once (650 ms later). If it still fails and a cached copy exists in `localStorage` (`tenaliTrialsCache`), it shows the cached copy with the notice “trials.json did not respond. Showing the saved copy on this device.” With no cache it shows an error instead. `trials.html` has no retry or cache fallback.
- **Offline shell (caveats).** `manifest.json` makes the app installable (standalone, 192 and 512 px icons). `sw.js` precaches only the shell (`index.html`, `trials.html`, manifest, icons) and serves HTML/JSON network-first with a cache fallback. **Audio is never cached**, so clips do not play offline. **Three.js loads from a CDN** and is not cached by the service worker, so the 3D stage needs the network (offline shows the SVG court if the page itself loads). Phone install, offline use and cross-browser behaviour have not been tested on a real device.

## How to run

### Web app (local)

```bash
python -m http.server 8000 --directory web
# open http://localhost:8000/index.html and http://localhost:8000/trials.html
```

Live copy (GitHub Pages, deployed from `web/` on push to `main` by `.github/workflows/pages.yml`): **https://pavanadithyak.github.io/tenali-court-harness/** and `/trials.html`.

If you have new real trial audio, rebuild the data first (from the repo root):

```bash
python export_trials.py runs/trials      # writes web/trials.json + copies clips to web/audio/trial-*
```

`web/build_data.py` builds the older `web/data.json` from a Day 1–3 run folder; the current pages do not load `data.json`.

### Python harness

You need Python 3.9+ and a Sarvam API key. Put the key in the environment only: `export SARVAM_API_KEY=your_key` (in Colab, add it under Secrets). `requirements.txt` needs only `requests`.

```bash
pip install -r requirements.txt

# Day 1-3 harness (baselines, optional 105B-generated traps)
python court_harness.py
python court_harness.py --generate 6 --seed 1

# Trials engine (docket.json, 12 cases)
python tenali_harness.py --dry-run          # cost estimate only, no API calls
python tenali_harness.py --mock             # offline rehearsal, fake models (never exported)
python tenali_harness.py --prism            # real run, Prism second opinion
python tenali_harness.py --types twin relay noise oath --regress --prism
python tenali_harness.py --docket docket_lineup.json   # after replacing SECOND_MODEL
python tenali_harness.py --out runs/trials  # default output folder

# Tests (offline, fake models)
python -m unittest -q test_tenali test_court
```

Ear-checking: run `judge()` in a notebook cell so the audio players appear, listen first, then pick a ruling:

```python
import tenali_harness as t
t.judge("runs/trials")
```

`judge()` walks the newest record of each trial whose `human` field is empty (press Enter to skip; skipped rows stay unjudged). Results go into the same append-only JSONL.

Model overrides today: only Bulbul can be switched without editing code (`SARVAM_TTS_MODEL`, `SARVAM_TTS_SPEAKER`). Saaras (`saaras:v4`), Mayura (`mayura:v1`), Prism (`sarvam-prism`) and 105B (`sarvam-105b`) are fixed strings in `court_harness.py` / `tenali_harness.py`.

## Continuous harness strengthening (testing newer models)

**What is recorded now, per run.** Every trial record has an `at` timestamp, a `run` number and a `mock` flag. Every step stores the `tts_model` id that produced its clip, and the record stores `stt_model` (`saaras:v4`). Prism exposes `--prism` scores per step, and `flatterer_fooled` notes when Prism backed a trapped twin. Raw API responses, request ids and the TTS speaker (except in free-text notes) are not stored. Old evidence is never overwritten: the JSONL is append-only and each re-run writes to a new `runN/` folder.

**Review queue.** There is no database or ticketing queue. The queue is the ledger itself:
- **Unjudged records:** any trial whose newest record has `human: null` appears in `t.judge()` and is skipped until a person listens.
- **Confirmed trouble:** `human: BUG_SPEAKER`, `BUG_LISTENER` or `BUG_TRANSLATOR`, and machine `SUSPECT`/`TRAPPED` rulings, stay in the ledger as the starting list for review.
- **Regression replay:** `python tenali_harness.py --regress` re-runs only cases whose newest record in that output folder is not `KEPT` (so `SUSPECT`/`TRAPPED` cases, whether or not a human has judged them yet). It skips `KEPT` cases and cases not yet in the ledger. A normal run (without `--regress`) skips cases that are already in the ledger. To test a new model on the whole docket, use a fresh `--out` folder; to replay the failed subset against a newer model, use `--regress` in a folder that holds those failures.
- **Not queued:** votes, notes and “Ask Tenali” debate taps made in the web app stay in the browser’s `localStorage`. Nothing collects them into the harness. Split votes and web-side debate traps are not part of the regression suite.

**Scheduling: not deployed.** The only GitHub Actions workflow (`.github/workflows/pages.yml`) deploys `web/` to Pages. Nothing runs the harness on a timer or on a new model release. Testing a newer release is a manual job today: change the model id (env vars for Bulbul; code edit for Saaras, Mayura, Prism or 105B), run `--dry-run` to check the call budget, run with `--prism` into a chosen `--out`, then `judge()` the new rows and compare the new ledger with the old ones. Automated model-watch runs and a cross-run diff report are planned, not built.

To test a newer Bulbul Pro, Saaras, Mayura, Prism or `sarvam-105b` release, the growing suite is: the 12-case `docket.json` (twin, relay, noise, oath) plus `docket_lineup.json` once its second witness model is filled in, replayed as above; for the older harness, the 4 baseline cases in `CASE_FILES` plus generated traps.

## Daily court game and Sarvam 105B status

- **`/api/argue` (sarvam-105b): not built and not deployed.** No server code, route, function or database exists in this repo. `web/` is static files on GitHub Pages: `index.html` and `trials.html` read only `./trials.json` (and audio files) and never call Sarvam. Any “argue with Tenali” button in the UI is scripted from recorded data; it does not generate new text.
- **Neon (or any database) persistence: not built and not deployed.** There is no database code, driver, schema or connection string. Votes and notes live only in the visitor’s browser (`localStorage`) and in the downloaded JSON.
- **Where 105B runs today:** only offline, inside `court_harness.py --generate`, to write trap sentences for Day 1–3 runs. The trial dockets in `runs/trials` were not generated by 105B.
- **Planning status:** `docs/court/IMPLEMENTATION_PLAN.md` lists “database” and “live agent trials” as not started, and `docs/court/SARVAM_INTEGRATION_MAP.md` says public generation is not built. A live daily game would need a server route and Sarvam’s permission for any early-access model. That work is pending.
- **Security notes for any future server route:** keep `SARVAM_API_KEY` only in server environment variables (or Colab Secrets for notebooks). Never put it in `web/`, in HTML/JS, in logs, or in git. `.env` is already in `.gitignore`, and `.env.example` holds only a placeholder. `web/trials.json` deliberately omits model ids; `export_trials.py` skips `mock` rows and rows without audio. Any public route would also need input limits, per-visitor and daily caps, and no stored audio.

## Known limitations and what is not tested

- **Checker gap.** The automatic check covers expected numbers and codes only. English number words are converted; Indian-language number words are not, so some `SUSPECT` flags are false alarms (Day 1 `BANK-01` is an example). A word like “Allowed” passes the checker; only an ear catches it. Generated templates can spell a number as a word, so read `trap_templates.jsonl`.
- **Ear checks.** Rulings come from one listener, not native speakers. `heard_by_ear` is blank on most rows. `OA-EN-HI` is `UNSURE`. Many Day 1–3/pro rows are still `PENDING_EAR_CHECK` (see the table above), and those runs used only one sample per case.
- **Unrun pieces.** The `lineup` trial has never run (placeholder `SECOND_MODEL`). Prism’s `flatterer_fooled` path has not appeared in any recorded run (all 12 are `false`). The older `court_harness.py` and the newer `tenali_harness.py` keep separate ledgers; there is no merge report.
- **Web app not checked on real devices.** Phone install (add to home screen), offline launch, iOS/Android audio playback, Safari and Firefox were not tested. Layout checks were done in a desktop Chromium preview at 320×740, 360×740, 900×1000 and 1280×720 CSS pixels only; other sizes, landscape phones and the 759/760 px breakpoint edge were not checked, and live audio mouth/pulse animation and the hover bob were not watched running in a visible tab. UI translations have not had native review.
- **503 / cache edge cases not tested.** Untested: a first visit where `trials.json` returns 503 with no cache (the error path), a non-transient 404, `localStorage` blocked or full (the writes fail silently), a stale cache from an older schema, and the interaction between the service worker’s JSON cache and the page’s own cache. `trials.html` shows “No trials recorded yet” on any load failure and has no retry.
- **Offline shell limits.** Audio is never cached; Three.js comes from a CDN; only the shell is precached.
