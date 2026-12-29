# Sarvam integration map
| Product | Use | Endpoint | State |
|---|---|---|---|
| Latest TTS model | every trial | /text-to-speech | run for real |
| Saaras | every trial | /speech-to-text | run for real |
| Sarvam 105B | writes trap sentences | /v1/chat/completions | run for real |
| Prism | second opinion, `--prism` | /v2/systemone | matches docs, not run |
| Mayura | translator's oath | /translate | matches docs, not run |
| Voice Agents, Dictate, Document AI, others | ideas only | | not integrated |

List a product in the submission only after its call has succeeded and the code is public.

**Public audio generation:** not built. It needs a server route holding the key, a fixed sentence list or length cap, per-visitor and daily limits, no stored audio, and Sarvam's permission for early-access models. GitHub Pages cannot do this; Vercel could.
