# Feedback draft for Sarvam (paste into https://tally.so/r/EqK2bo)
From runs already in this repo. Small samples; each was checked by ear unless noted. Add the model id and voice from the ledger when you send it.

1. **24-hour times lose "night".** 22:15 (Hindi, two model versions), 21:15 (Bengali) and 20:45 (Gujarati) were spoken as 12-hour times with no word for night. Suggest: add the day part, or offer a text-normalisation option.
2. **Extra number in a date.** Marathi, 19/02: an extra "22" was spoken inside the date.
3. **Speech to text merged numbers.** Odia: a spoken "ra" was written as 9, joining the train number and PNR.
4. **Speech to text, seen once each.** "Alert" written as "Allowed"; "12651 to which" written as "126512 which".

Repeat with: `python court_harness.py --generate 6 --seed 3 --langs ml-IN mr-IN bn-IN gu-IN pa-IN od-IN`
(105B writes the sentences, so wording can differ between runs.)
