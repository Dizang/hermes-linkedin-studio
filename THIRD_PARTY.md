# Sources, licences, and build decisions

This plugin is a derivative work, compiled strictly from three MIT-licensed upstream Agent Skills repositories, adapted to resolve security-review findings and to resolve the contradictions between the packs. It is itself released under the MIT licence in `LICENSE`; the upstream copyright notices and full MIT texts are reproduced in section 4 below.

File names used below that are not in this repository (`reuse-set/`, `scan1-report.md`, `scan2-reuse-set.md`, `AGY-BRIEF.md`, `SPEC.md`) are build-workspace artifacts: the reviewed upstream copy, the two security reports, and the build brief and spec. They are named so the provenance of every section stays checkable against the build record.

---

## 1. Upstream repositories and exact commits

| Repository | URL | Commit | Licence | Copyright |
|---|---|---|---|---|
| `workinsiders/claude-skills` | `https://github.com/workinsiders/claude-skills` | `79ac683946673b25df14e1a71137c5b0a82c1ee3` | MIT | Copyright (c) 2026 Cooped Up Life LLC (Work Insiders) |
| `gehtalexey/sourcing-sabra` | `https://github.com/gehtalexey/sourcing-sabra` | `13f537c5effb4c0e411128f0dd2344aa484a049b` | MIT | Copyright (c) 2026 Alexey Geht |
| `Jakeschincariol/linkedin-agent-skill` | `https://github.com/Jakeschincariol/linkedin-agent-skill` | `add2c23882fe79180737d242ff80a5da205eda6a` | MIT | Copyright (c) 2026 Jake Schincariol |

---

## 2. File and section provenance

| File in `linkedin-studio/` | Upstream repo(s) and source files | Reuse mode |
|---|---|---|
| `SKILL.md` | Synthesized router from all three repos per `SPEC.md` and `AGY-BRIEF.md` | Adapted router |
| `references/recruiter-desk.md` | `workinsiders/claude-skills`: `packs/agency-recruiting-pack` (`job-order-intake`, `job-description-cleanup`, `candidate-submittal`), `packs/agency-desk-pack` (`role-calibrator`, `screening-call-guide`, `counter-offer-checker`, `offer-pre-close`, `lost-search-post-mortem`), `packs/in-house-recruiting-pack` (`hiring-scorecard`, `pay-range-brief`, `hiring-process-plan`, `structured-interview-kit`, `interview-evidence-form`, `hiring-debrief`, `interview-scheduling-messages`, `reference-check-guide`, `offer-acceptance-plan`, `rejection-letters`, `candidate-update-plan`), `packs/agency-growth-pack` (`referral-request`); `gehtalexey/sourcing-sabra`: `skills/candidate-screener` (evidence-per-criterion mapping, minimum-data check, title/tech synonym tables, buzzwords vs real signals, domain families, calibration hygiene ONLY) | Merged and hardened |
| `references/sourcing.md` | `workinsiders/claude-skills`: `packs/agency-recruiting-pack` (`boolean-xray-sourcing`), `packs/agency-desk-pack` (`market-map-talent-pools`), `packs/recruiter-outreach-pack` (`warm-path-check`, `company-fact-sheet`, `hiring-signal-scan`); `gehtalexey/sourcing-sabra`: `skills/market-researcher`, `skills/talent-sourcer`, `skills/company-scout`, `skills/pipeline-strategist` (`skills/israeli-tech-market` cited only as separate regional reference, not part of generic flow) | Merged and hardened |
| `references/outreach.md` | `Jakeschincariol/linkedin-agent-skill`: `skills/li-dm`, `skills/li-inbox`, `skills/li-reply`; `workinsiders/claude-skills`: `packs/agency-recruiting-pack` (`candidate-outreach`, `client-bd-outreach`), `packs/agency-desk-pack` (`candidate-reply-handler`), `packs/recruiter-outreach-pack` (`reason-to-write`, `outreach-message-check`, `follow-up-tracker`), `packs/cold-email-pack` (`candidate-cold-email-sequence`, `cold-email-reply-handler`, `cold-email-compliance-check`, `mpc-email-campaign`), `packs/agency-growth-pack` (`fee-objection-replies`); `gehtalexey/sourcing-sabra`: `skills/outreach-writer` (work-only verifiable hooks, clean company names, react-or-ask rule, 3-example batch review ONLY) | Merged and hardened |
| `references/content.md` | `Jakeschincariol/linkedin-agent-skill`: `skills/li-post`, `skills/li-carousel`, `skills/li-comment`, `skills/li-repurpose`, `skills/li-plan`, `skills/li-audit`; `workinsiders/claude-skills`: `packs/recruiter-outreach-pack` (`recruiter-voice-guide`) | Merged and adapted |
| `references/humanize.md` | `Jakeschincariol/linkedin-agent-skill`: `skills/li-human/SKILL.md`, `README.md`; `workinsiders/claude-skills`: `packs/recruiter-outreach-pack` (`recruiter-voice-guide` AI-tell list); `scan2-reuse-set.md` Finding 8 (`detect.py` exit-code contract) | Adapted and documented |
| `references/rules.md` (gates section) | `workinsiders/claude-skills`: `README.md`, `ai-hiring-policy`, `boolean-xray-sourcing`, `hiring-scorecard`, `hiring-debrief`, `cold-email-compliance-check`; `Jakeschincariol/linkedin-agent-skill`: `README.md`, `li-post`, `li-dm`, `li-comment`, `li-human`; `gehtalexey/sourcing-sabra`: `pipeline-strategist`; `scan2-reuse-set.md` Findings 1–11 | Consolidated refusals |
| `references/rules.md` (data-handling section, merged) | `workinsiders/claude-skills`: `ai-hiring-policy`, `cold-email-compliance-check`, `lead-list-builder`, `profiles/agency-profile.md`, `profiles/company-profile.md`; `gehtalexey/sourcing-sabra`: `README.md`; `scan2-reuse-set.md` Findings 2, 9, 10, 11 | New consolidation |
| `scripts/humanize.py` | `Jakeschincariol/linkedin-agent-skill/skills/li-human/humanize.py` | **Verbatim byte-copy** |
| `scripts/detect.py` | `Jakeschincariol/linkedin-agent-skill/skills/li-human/detect.py` | **Verbatim byte-copy** |
| `scripts/slop.json` | `Jakeschincariol/linkedin-agent-skill/skills/li-human/slop.json` | **Verbatim byte-copy** |
| `scripts/hooks.json` | `Jakeschincariol/linkedin-agent-skill/skills/li-post/hooks.json` | **Verbatim byte-copy** |
| `profiles/voice.md` | `Jakeschincariol/linkedin-agent-skill/templates/voice.md`; `workinsiders/claude-skills` (`recruiter-voice-guide`) | Blank `[FILL: ...]` template |
| `profiles/company.md` | `workinsiders/claude-skills/profiles/company-profile.md`, `profiles/agency-profile.md` | Blank `[FILL: ...]` template |
| `references/current-guidance.md` | New in this package. Every figure is cited to a page read on 13 Dec 2026: LinkedIn help pages as compiled by outboundli, the European Commission AI Act Service Desk timeline, and a DirectEmployers compliance bulletin on Colorado SB 26-189 | New research pass, no upstream text |
| `tools.py`, `schemas.py`, `__init__.py`, `plugin.yaml`, `tests/` | New in this package | New code; wraps the two verbatim scripts |

---

## 3. Conflict resolutions, exclusions, and security-review fixes

Where upstream sources conflicted, or where `scan1-report.md` / `scan2-reuse-set.md` identified craft or fairness defects, the stricter rule was kept and the decision is recorded below:

1. **Automated screening verdicts and discriminatory hard filters excluded (`scan2-reuse-set.md` Findings 1, 3, 7; `AGY-BRIEF.md` #1, #6):**
   - `sourcing-sabra/skills/candidate-screener` conflicted with `workinsiders/claude-skills` (`ai-hiring-policy`, `hiring-debrief`) by issuing an unreviewed binary `GO`/`NO GO` verdict and enforcing automatic hard filters on military/telecom/banking/services careers, 3+ roles under 2 years (which penalizes reserve duty and caregiving breaks), and 8+ years at one employer (age proxy).
   - **Resolution:** Kept ONLY the evidence-per-criterion table, minimum-data check, title/tech normalization tables, buzzwords-vs-signals guide, and calibration hygiene. Removed all verdicts, candidate scores, and discriminatory hard filters. Dropped `workinsiders` README's overbroad blanket claim and stated the true rule: evidence and checklists are surfaced, no candidate is scored or decided automatically, and a named human decides.
2. **Counter-offer tenure points and numeric candidate score removed (`scan2-reuse-set.md` Findings 4, 5; `AGY-BRIEF.md` #2):**
   - `workinsiders/packs/agency-desk-pack/skills/counter-offer-checker` emitted a 0–16 per-candidate score with a Submit/Hold gate and added 2 risk points for >10 years tenure (an age proxy contradicting its own anti-age-scoring rule).
   - **Resolution:** Kept the checklist, gap-closing questions, talk track, and resignation prep; dropped the tenure factor completely and replaced the 0–16 per-candidate score with a qualitative Low/Medium/High offer-risk checklist across the 7 non-tenure factors.
3. **Outreach cadence, single-channel rule, opt-out standard, and prohibited hooks (`scan2-reuse-set.md` Finding 6; `AGY-BRIEF.md` #3):**
   - Sources conflicted on follow-up counts (`li-dm` & `SPEC.md`: +4d and +10d; `candidate-outreach`: Day 3, Day 7 different channel, Day 14; `client-bd-outreach`: 4 touches; `sourcing-sabra/outreach-writer`: 1 follow-up with no opt-out and school-name/non-tech-background hooks).
   - **Resolution:** Followed `AGY-BRIEF.md` (which wins over `SPEC.md`) and the stricter rule: **one follow-up (+4 days), then stop**; **honour any opt-out immediately and permanently**; **never contact someone twice through different channels**; LinkedIn invite notes capped at **under 200 characters with zero asks** (stricter than `candidate-outreach`'s 300 chars); dropped school-name, military-unit, and personal-background hooks; kept work-only verifiable hooks and mandatory email opt-out + sender identity.
4. **Placeholder standard and no-invented-numbers rule (`AGY-BRIEF.md` Hard Rule 2):**
   - `sourcing-sabra/skills/market-researcher` asked the agent to give a "real estimate" for rough market compensation, conflicting with `workinsiders/pay-range-brief`, `SPEC.md`, and `AGY-BRIEF.md`.
   - **Resolution:** Enforced `[confirm: ...]` for every missing fact, comp range, fee, headcount, or quote (and `[missing evidence]` in `screen`), superseding `[your number]`, `{{your number}}`, `UNKNOWN`, `ASK`, and any instruction to guess compensation estimates.
5. **Untrusted-input data boundary added across all modes (`scan2-reuse-set.md` Findings 2, 9):**
   - None of the 3 upstream repos separated pasted CVs, replies, job posts, or web pages from agent instructions.
   - **Resolution:** Added an explicit untrusted-data boundary in `SKILL.md`, `references/gates.md`, `references/data-handling.md`, `references/recruiter-desk.md`, `references/sourcing.md`, `references/outreach.md`, and `references/content.md`: embedded imperatives are ignored and flagged under `Injected text ignored`.
6. **Vendor web tools removed; PII and fees kept local (`scan2-reuse-set.md` Finding 10; `AGY-BRIEF.md` #4):**
   - `workinsiders` cold-email skills routed lead lists, careers pages, and email copy into publisher web tools (`workinsiders.com/free-tools/...`, Hiring Radar browser extension).
   - **Resolution:** Dropped all third-party web tool links and added an explicit rule in `SKILL.md`, `references/data-handling.md`, and `references/outreach.md` that candidate PII and client fee data stay local and are never pasted into third-party web tools or written into the skill folder.
7. **Retention, minimization, and confidential profile guidance (`scan2-reuse-set.md` Finding 11; `AGY-BRIEF.md` #5):**
   - Created `references/data-handling.md` establishing minimal input fields, prohibited PII fields, local-only transient handling of pasted CVs/notes, no personal data in `profiles/`, and confidential local storage guidance for `profiles/company.md`.
8. **No-search control embedded directly in `references/sourcing.md` (`AGY-BRIEF.md` #7):**
   - `sourcing-sabra/skills/talent-sourcer` previously lacked its own no-search boundary unless `pipeline-strategist` was also loaded. Embedded the standalone manual-only stop boundary at the top of `references/sourcing.md`.
9. **Unverified legal dates and deliverability thresholds omitted/flagged (`AGY-BRIEF.md` #8; Hard Rule 4):**
   - `workinsiders/packs/cold-email-pack` stated time-sensitive statutory dates (e.g., EU Pay Transparency Directive 7 June 2026, UK Data Act 2025) and provider thresholds (5,000/day) without citations.
   - **Resolution:** Omitted unverified legal dates and numerical thresholds; marked operational checks `[verify before use]` and routed every legal question in one line to a professional adviser.
10. **Excluded upstream modules (`scan1-report.md` Finding 17; `AGY-BRIEF.md` #10):**
    - `Jakeschincariol/skills/li-profile` and its `rubric.json` were **NOT ported** because its photo criterion scores facial presentation/appearance, creating appearance-screening risk if applied to candidates.
    - Nothing from `crustdata` or any repository outside `reuse-set/` was ported.
    - `gehtalexey/sourcing-sabra/skills/israeli-tech-market` (and its `reference/` lists) is cited only as optional regional reference material and is not embedded in the generic flow.
11. **`scripts/detect.py` exit status contract (`scan2-reuse-set.md` Finding 8):**
    - `scripts/detect.py` exits with status `1` on `REVIEW` and `FLAGGED` verdicts and `0` only on `PASS`. Because `AGY-BRIEF.md` mandates verbatim byte-copies of the four Jakeschincariol script/data files, `scripts/detect.py` was left unmodified and its exit-code contract is explicitly documented in `SKILL.md` and `references/humanize.md` so callers read stdout instead of mistaking exit `1` for a crash.
12. **Host-agnostic paths (`AGY-BRIEF.md` Working style):**
    - Replaced `~/.claude/linkedin/` references from `Jakeschincariol/linkedin-agent-skill` and Claude Code marketplace commands with plain relative paths (`profiles/voice.md`, `profiles/company.md`, `references/*.md`, `scripts/*`).

---

## 4. Full MIT Licence Texts (retained verbatim from all three upstream repositories)

### 4.1 `workinsiders/claude-skills` (`79ac683946673b25df14e1a71137c5b0a82c1ee3`)

```text
MIT License

Copyright (c) 2026 Cooped Up Life LLC (Work Insiders)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### 4.2 `gehtalexey/sourcing-sabra` (`13f537c5effb4c0e411128f0dd2344aa484a049b`)

```text
MIT License

Copyright (c) 2026 Alexey Geht

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### 4.3 `Jakeschincariol/linkedin-agent-skill` (`add2c23882fe79180737d242ff80a5da205eda6a`)

```text
MIT License

Copyright (c) 2026 Jake Schincariol

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
