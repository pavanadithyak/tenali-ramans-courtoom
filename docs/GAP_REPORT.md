# Gap report, Dec 28

## Against the master prompt
| Requirement | Old zip | GitHub repo | New kit |
|---|---|---|---|
| Single, comparative, pipeline, adversarial, regression, human testing | 2 of 6 | single and pipeline, partial regression | all 6 in code; comparative (lineup) not run |
| Engine separate from courtroom | yes | yes | yes |
| Full trial record | partial | partial | mostly; full raw API responses and default voice are not stored |
| Append-only history | yes | no (CSV is rewritten) | yes |
| Eight or more trial concepts | 1 | 1 | 10 written, 5 coded |
| Characters as specified | on paper | Tenali, Chitragupta, Raya, Shravan bots; no name plates | labels on trials page; art is a Freebuff task |
| Tathacharya kept apart from real Prism output | partly | absent | yes, on trials page |
| Sarvam integrations | TTS, Saaras, Prism* | TTS, Saaras, 105B | TTS, Saaras, 105B, Prism*, Mayura* |
| Usable on a phone by a stranger | no UI | one stranger test | trials page fits 360px; not stranger-tested |
| Public audio generation | no | no | no (see integration map) |
| Eight strategy documents | none | none | all eight, short |

\* Never run against the real service yet. Request shapes match Sarvam's docs.

## The repo against the zip
The zip was never copied in. The repo's web app cannot show twin results, and its `.gitignore` ignores `*.wav`, so new clips pushed with Git would be missing from the live site. The new `.gitignore` fixes that.

## Against Bulbul vs Bharat (from its README, read Dec 28)
| | Bulbul vs Bharat | You |
|---|---|---|
| Question | Do listeners hear the feeling? | Do the facts survive? |
| Play | ten 3D games, agents, live calls | court replay and trials page |
| Sarvam use | about a dozen products | 3 run, 2 more coded |
| Evidence | open data, player votes | numbered cases, clips, ear checks |
| Hosting | Vercel with server calls | GitHub Pages, recorded |

You will not match its breadth by Dec 29. Compete on **evidence a Sarvam engineer can act on**: a repeatable failing case, the clip, the stage that broke it, and a re-run. Do not copy its modes or quote its numbers as yours.

## Check before you post
- **Model names.** The repo already shows model ids in ledgers and code. The rival keeps its id private. Read Discord #rules or ask whether naming it is allowed.
- **Points.** The current event page says no maximum, and the product feedback form is +10 once. Product points may differ from what you noted; check the points table.
- **Demo video, live link, README, languages** all earn points.
