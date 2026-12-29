# Voice evaluation architecture
```
docket.json -> tenali_harness.py (trial function) -> Sarvam or Mock
            -> runs/trials/chitragupta.jsonl + runN/*.wav
            -> judge (ear) -> export_trials.py -> web/trials.json -> trials.html
```
- **Case:** id, type, language, crux, input text, expected tokens, settings per type.
- **Record:** case, steps (sent text, transcript, clip, TTS model), STT model, missing tokens, stage, ruling, Prism scores, human ruling, what the ear heard, run number, time.
- **Rulings:** KEPT, SUSPECT, TRAPPED. Machine rulings are leads. Human ruling is stored beside them, never over them.
- **Modes:** single (noise), comparative (lineup), pipeline (oath, relay), adversarial (twin), regression (`--regress`), human (`judge`).
- **Safety:** call budget, stop after three errors, mock results never exported, Prism failure does not lose a run.
- **Known gaps:** number words in Indian languages are not converted to digits, so some SUSPECTs are false alarms. Full raw API responses are not stored.
