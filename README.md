# Six local AI models on 16 GB of VRAM, plus Opus 4.6

A small test from December 2026: 20 tasks we wrote ourselves, two tries each, 40 answers a model, 2.5 points for every right one. Speed gets no points. Thinking and answer together had to fit in 20,000 tokens.

| Place | Model | File | Score | Puzzles | Code | Rules | Honesty |
|---|---|---|---|---|---|---|---|
| 1 | Muse Glimmer 1.5 30B | Ora 3.1bpw, 10.74 GB | 92.5 | 10 | 8 | 10 | 9 |
| 2 | Qwen4 35B | Ora 2.6bpw, 23.39 GB, 11.52 GB of it in normal memory | 75 | 8 | 7 | 5 | 10 |
| 3 (shared) | Ternary Bonsai 2.5 27B | Q2_0, 7.67 GB | 65 | 7 | 3 | 8 | 8 |
| 3 (shared) | MiniCPM5 15B | Q6_K, 13.33 GB | 62.5 | 8 | 3 | 7 | 7 |
| 5 (level) | Ornith 1.5 35B | Q2_K_L, 13.58 GB | 32.5 | 3 | 1 | 3 | 6 |
| 5 (level) | Nanbeige 4.3 33B | i1-IQ2_M, 11.67 GB | 32.5 | 6 | 1 | 5 | 1 |
| not ranked | Claude Opus 4.6 | online | 80 | 7 | 5 | 10 | 10 |

## What to know before quoting it

- **It's small.** 40 answers a model can't settle who is smarter. Models 5 points or less apart share a place.
- **Bonsai and MiniCPM5** also got 10 extra tasks (names start with X): 36 and 33 of 60 right in total, still 5 points apart.
- **Ornith and Nanbeige:** Nanbeige's extra tasks were stopped after 2 answers, so that tie wasn't settled.
- **All 8 of Opus 4.6's misses came from the limit.** Every answer it finished was right. Its conditions weren't identical: see `opus-4.6/CONDITIONS.md`.
- **These are compressed copies.** The full models can score differently.
- **Marking change after the rules were locked:** Nanbeige's thinking arrived inside its answers. `regrade.py` removes it and marks again with the same checks. Eight marks changed, and its score went from 27.5 to 32.5.
- **One rule can be read two ways** (task I5, "£240" written twice). We kept the strict reading. The other one gives Qwen4 80.

## Files

- `test/tasks.json`: every task with its answer. `test/run.py`: runs and marks them. `test/regrade.py`: the final score table.
- `answers/`: every answer of the six models, with the thinking. `opus-4.6/answers/`: Opus 4.6.
- Folder paths in the scripts were replaced with `PATH/TO/...`, and leftovers from setting up were removed, so `run.py` no longer matches its fingerprint in `LOCK.json`. To run it yourself, set the paths, delete `LOCK.json` and run `run.py lock` again.
- Times in the answers were cut to the date.
- Code written by the models should only be run in a closed sandbox.
