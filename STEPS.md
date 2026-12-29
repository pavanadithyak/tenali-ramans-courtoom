# Steps: from download to submission (Dec 28–29)

Where things run:
- **Your Windows PC (PowerShell):** Git and Freebuff.
- **Google Colab (browser):** everything that calls Sarvam.
- **GitHub:** the bridge between them.

## 1. A clean local copy
Install [Git](https://git-scm.com/download/win) and [Node.js LTS](https://nodejs.org), then open a **new** PowerShell:

```powershell
mkdir $HOME\tenali -Force
cd $HOME\tenali
git clone https://github.com/pavanadithyak/tenali-court-harness.git
cd tenali-court-harness
git rev-parse --show-toplevel
```
The last line prints your one real folder: `C:/Users/<you>/tenali/tenali-court-harness`.
Ignore your older folders. Don't delete them until the submission is in.

## 2. Add the kit
With `tenali_court_kit.zip` in Downloads, still inside that folder:

```powershell
Expand-Archive "$HOME\Downloads\tenali_court_kit.zip" -DestinationPath . -Force
git status
git add -A
git commit -m "Trial engine: twin, relay, noise, oath, lineup"
git push
```
The first push opens a GitHub sign-in window. If `git commit` asks who you are:
`git config --global user.name "Your Name"` and `git config --global user.email "you@example.com"`.

## 3. Run it in Colab
Open https://colab.research.google.com, choose **New notebook**, click the key icon (Secrets), add `SARVAM_API_KEY` and allow notebook access. One block per cell.

```python
!git clone https://github.com/pavanadithyak/tenali-court-harness.git
%cd tenali-court-harness
!pip -q install -r requirements.txt
import os
from google.colab import userdata
os.environ["SARVAM_API_KEY"] = userdata.get("SARVAM_API_KEY")
```
```python
!python -m unittest -q test_tenali test_court
!python tenali_harness.py --dry-run --prism
!python tenali_harness.py --mock
```
All tests should pass. The mock run costs nothing.

Real run, smallest first. Check your credit balance before and after this one:
```python
!python tenali_harness.py --types twin --prism
```
Then the others, as credits allow:
```python
!python tenali_harness.py --types noise relay oath --prism
```
`ERROR` lines are not recorded, so running the same command again retries them.

Judge by ear (a normal cell, no `!`, so the audio players appear):
```python
import tenali_harness as t
t.judge("runs/trials")
```

Export and download **before the runtime disconnects**:
```python
!python export_trials.py runs/trials
!zip -qr results.zip runs/trials web/trials.json web/audio/trial-*
from google.colab import files
files.download("results.zip")
```

### Optional: witness lineup (two model versions)
In Colab only, open `docket_lineup.json` in the file panel, replace `SECOND_MODEL` with the other model id you used on Day 2, then:
```python
!python tenali_harness.py --docket docket_lineup.json
```

## 4. Bring the results home
```powershell
cd $HOME\tenali\tenali-court-harness
Expand-Archive "$HOME\Downloads\results.zip" -DestinationPath . -Force
python -m http.server 8000 --directory web
```
No Python on the PC? Skip the last line and check the live page after pushing.
Otherwise open http://localhost:8000/trials.html, then press Ctrl+C.

```powershell
git add -A
git commit -m "Trial results, ear-checked"
git push
```
Live page: https://pavanadithyak.github.io/tenali-court-harness/trials.html

## 5. Build the UI with Freebuff
```powershell
npm.cmd install -g freebuff
cd $HOME\tenali\tenali-court-harness
freebuff
```
Sign in when asked. Then paste the contents of `BUILD_PROMPT.md`. After each task:
1. Look at the page yourself (step 4's server).
2. Happy: `git add -A; git commit -m "task name"; git push`
3. Not happy: `git restore .` undoes edits to existing files; `git status` shows any new files to delete. Then ask again, more precisely.
4. Type: `Do the next task.`

This loop is your Ralph harness for **building**: one task, state in `tasks.json`, a clear check. You drive it by hand because Freebuff is interactive.

## 6. Order of work
| When | Do | Stop if |
|---|---|---|
| Dec 28 | Steps 1–4 with twin and noise, then one post | A real call fails: fix that first |
| Dec 28 night | Sarvam feedback form (`SARVAM_FEEDBACK.md`), Freebuff tasks 1–2 | |
| Dec 29 morning | relay and oath, ear checks, Freebuff tasks 3–4 | Credits run low |
| Dec 29 afternoon | README, 2-minute demo video, phone test by one stranger | |
| Dec 29 evening | Leaderboard update form, final submission (details come on Discord) | Don't wait for midnight |

Reviews pause from 12 AM to 8 AM IST, so send updates and posts before midnight on the 28th if you want them counted early.
