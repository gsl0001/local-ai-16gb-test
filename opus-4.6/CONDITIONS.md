# Claude Opus 4.6, comparison line (NOT RANKED, runs online)

Run on 2026-12-28 with Claude Code 2.1.285 in print mode, through a Claude subscription, not the API.

**Same as the six:** the 20 locked main tasks, two tries, word for word the same prompt, a fresh conversation each time, 20,000 tokens including thinking (first response only), the same checker, no tools.
**Thinking level:** `max`, the highest Opus 4.6 supports.

**Different, can't be avoided on the plan:**
- One system line: "You are a Claude agent, built on Anthropic's Claude Agent SDK."
- Four short notes before the question, about 300 tokens: the environment (empty folder, Windows), the model's own name and knowledge cutoff, the account, today's date.
- Its private thinking isn't returned, only the token count.
- No seed. The sampling values can't be set or seen; no custom sampling is sent.
- Full-size model on Anthropic's servers, not a small file on a 16 GB card.

**At the limit:** Claude Code would tell the model to carry on. The runner stops it there and counts the answer as cut off.
