<!-- Upstream sources: Jakeschincariol/linkedin-agent-skill (skills/li-human/SKILL.md, humanize.py, detect.py, slop.json, README.md), workinsiders/claude-skills (recruiter-voice-guide), plus scan2-reuse-set.md finding 8 -->

# Humanizer gate

Every prose deliverable (`post`, `outreach`, `triage`, and candidate/client messages in `role`, `interview`, `close`) passes through two local, zero-dependency Python scripts in `scripts/`. Nothing is uploaded. Do not eyeball this step — run both scripts.

## Commands

Run from the skill directory (or pass paths to `scripts/`):

Interpreter: `python` as written. If `python` opens the Microsoft Store or exits `9009` (Windows Store stub), use `python3`. Both scripts are stdlib-only (3.9+) and take plain paths, so either works.

```bash
python scripts/humanize.py draft.txt -o clean.txt --report
python scripts/detect.py draft.txt clean.txt
```

Single-file scoring or JSON output:

```bash
python scripts/detect.py clean.txt
python scripts/detect.py clean.txt --json
```

Both scripts load `scripts/slop.json` automatically (113 stock words and phrases with plain-English replacements, 17 invisible character classes, 11 typographic substitutions, and 11 structural tells). Users can edit `scripts/slop.json` locally if a word they genuinely use gets stripped.

## Important: `detect.py` exit code contract

`scripts/detect.py` is kept verbatim from upstream and **exits with status code `1` whenever the verdict is `REVIEW` or `FLAGGED`, and `0` only on `PASS`**.

- A non-zero exit status from `detect.py` when a valid detection panel was printed is a **normal quality verdict**, not a script crash or tool error.
- Always read stdout, inspect the weakest signal named by the panel, rewrite the flagged structures by hand, and re-run `detect.py`.
- Only treat a non-zero exit as an error if no panel was printed (for example, missing file or invalid JSON lexicon).

## What `humanize.py` fixes automatically (three passes)

1. **Invisible characters:** Deletes zero-width spaces/joiners (`U+200B`, `U+200C`, `U+200D`), word joiners (`U+2060`), BOMs (`U+FEFF`), soft hyphens (`U+00AD`), bidi marks, Unicode tag characters (`U+E0000-U+E007F`), and any remaining Unicode `Cf` format character; normalizes non-breaking/narrow/thin/em/en spaces to regular spaces.
2. **Typography:** Converts em dash (`—`) to comma + space (cleaning up adjacent punctuation splices), en dash (`–`) to hyphen or comma, curly quotes to straight quotes, horizontal ellipsis (`…`) to `...`, bullets/middle dots to `-`, arrows to `->`.
3. **Slop lexicon:** Replaces 113 stock AI words and phrases (`delve`, `leverage`, `robust`, `seamless`, `crucial`, `tapestry`, `testament to`, `moreover`, `in today's fast-paced world`, `let that sink in`, etc.) with plain English while preserving capitalization and protecting URLs/emails.

## What is flagged for manual rewrite (never auto-rewritten)

Changing sentence shape requires judgment, so `humanize.py --report` flags these for you to rewrite by hand:

- `"It's not just X, it's Y"` / `"Not only X but also Y"` / `"It isn't about X. It's about Y."` -> Say the one thing you mean; delete the reversal setup.
- **Rule-of-three triads** (`A, B, and C.`) -> Use two items or four, or split the rhythm.
- **One-word rhetorical reveal lines** (`The result?`, `The catch?`, `The kicker?`) -> Answer inline.
- **Announcement filler** (`Here's what I learned`, `In summary`, `In conclusion`) -> State the point directly.
- **Cliché emoji** (rocket, fire, bulb, sparkle, dart) -> One emoji max, never those five (or zero if `profiles/voice.md` says no emoji).
- **Hashtag walls (5+)** -> Maximum three relevant hashtags at the bottom of posts; zero in DMs/emails.
- **Reflex engagement bait** (`Thoughts?`, `Agree?`, `Who else?`, `Am I wrong?`) -> Ask one concrete question only this post could ask.
- **Uniform sentence length** (coefficient of variation < 0.35) or **uniform bullet length** -> Break one sentence short and let another run longer.
- **Recruiter AI tells** (also check by hand): `"I hope this finds you well"`, `"I came across your profile"`, `"I wanted to reach out"`, `"exciting opportunity"`, `"rockstar"`, `"ninja"`, flattery untied to a real fact, closing lines with two asks.

## Reading the five-check detection panel

`scripts/detect.py` scores five signals from 0 to 100 (higher = more human):

| Check | What it measures | Machine tell | How to improve by hand |
|---|---|---|---|
| `BURSTINESS` | Sentence-length variation (target CV >= 0.55) | Every sentence 12–18 words | Mix 4–6 word punchy lines with 20–30 word natural sentences |
| `SPECIFICITY` | Concrete numbers and proper nouns per 100 words (target 4+) | Abstract claims with no figures | Use real user-supplied numbers, tool names, or concrete outcomes (never invent — use `[confirm: ...]` if missing) |
| `SLOP DENSITY` | Lexicon hits per 100 words (target 0.0) | Stock AI verbs/connectives | Run `humanize.py` and replace remaining stiff phrasing |
| `FINGERPRINT` | Invisible chars, em dashes, curly quotes, ellipses, hard spaces per 1k chars (target 0) | Keyboard-impossible typography | Run `humanize.py` and check copied punctuation |
| `VOICE` | Contractions (target ~3/100w), personal pronouns (target ~8/100w), structural tells, uniform bullets | Stiff uncontracted prose, staged reveals | Use natural contractions matching `profiles/voice.md`, speak in first/second person, rewrite every structural tell |

**Formula and verdicts:**
- `HUMAN SCORE = 0.6 * mean(five checks) + 0.4 * min(five checks)` (the weakest check pulls the score down because a detector only needs one signal).
- `PASS`: overall >= `70.0` **and** every single check >= `55.0`.
- `REVIEW`: overall >= `50.0` (or overall >= `70.0` with a check below `55.0`).
- `FLAGGED`: overall < `50.0`.

### Short copy (invite notes, one-line follow-ups)

Measured thresholds in `detect.py`: `BURSTINESS` returns `50.0 too short to judge` below **4 sentences**; `SPECIFICITY` returns `50.0` below **25 words**. `VOICE`, `SLOP DENSITY` and `FINGERPRINT` are always scored.

`PASS` requires the mean-weighted score `>= 70` **and** every check `>= 55`. So any artifact under four sentences — every 200-character invite note, and most one-line follow-ups — **cannot reach PASS**, and calling it a failure is wrong. Report it as:

`HUMAN SCORE 53.9 REVIEW - short-copy cap: PASS unreachable under 4 sentences (invite note, 232 chars)`

Judge short copy on: `SLOP DENSITY` 100, `FINGERPRINT` 100, `VOICE` >= 55, the character/word limit, and the structural rules (zero asks in the invite, exactly one ask in message 1, one follow-up then stop).

`SPECIFICITY` counts numbers and capitalised proper nouns, so one true fact lifts it cheaply: a follow-up measured `37.5 FLAGGED` with no figure or proper noun, and `53.9 REVIEW` after adding the real `Q4` and `4`. Add a true detail — never padding, never extra sentences, which would breach the two-to-four-sentence rule.

## Order of operations

1. Save draft to a temporary scratch text file (outside the `linkedin-studio/` folder) and run `humanize.py draft.txt -o clean.txt --report`.
2. Read every item in section 4 (`STRUCTURAL TELLS`) and rewrite those lines by hand while keeping the meaning and the user's voice.
3. Run `detect.py draft.txt clean.txt` to confirm the before/after delta.
4. If the verdict is not `PASS` (on texts of 25+ words / 4+ sentences), fix the weakest check named at the bottom of the panel and re-run. Two rounds is normal; if five rounds still fail, discard the formulaic draft and rewrite from the user's real notes.
5. Present the final copy-paste block together with its humanizer summary (artefacts stripped, human score, and verdict). Never show a score without the text.

## Honest claims only

These five checks are **local heuristics** modelled on signals public detectors measure. They run entirely on the user's machine and upload nothing. They are **not** GPTZero, Originality, Copyleaks, Winston, or Turnitin, do not call external APIs, and cannot promise third-party verdicts. Never tell a user their text is "undetectable".
