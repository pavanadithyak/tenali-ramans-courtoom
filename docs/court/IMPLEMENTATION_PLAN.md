# Implementation plan
| State | Items |
|---|---|
| Existing, verified | TTS to Saaras pipeline, 105B trap writing, ledger CSV, court web app, Pages deploy |
| Improved here | append-only JSONL, stage attribution, reruns keep evidence, call budget, `.gitignore` |
| New, tested with mocks only | twin, relay, noise, oath, lineup; export; trials page |
| Unverified | Prism, Mayura, lineup second model, trials page with real data, phone install |
| Not started | public generation, database, live agent trials |

Order: real run of twin, then noise, relay, oath; ear checks; export; UI tasks in `tasks.json`; README; demo; stranger test; submit. Vercel and Neon are not needed for any of this.
