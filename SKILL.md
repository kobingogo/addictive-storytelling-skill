---
name: addictive-storytelling
description: >-
  Universal 5-step addictive storytelling engine (Stop / Stay / Feel / Finish / Send) distilled from
  Tuan Le's 4-billion-view playbook and cognitive psychology studies, with a deterministic lint script
  and cross-platform format-steal library. Use whenever drafting, diagnosing, rewriting, or reverse-engineering
  short-form video scripts (TikTok/Douyin/Reels/Shorts), long-form articles (X Articles/WeChat/Substack),
  or AI/product launch stories where attention retention, emotional arc, and shareability matter.
---

# Addictive Storytelling Engine (Stop · Stay · Feel · Finish · Send)

Transform boring, ad-like, or flat drafts into high-retention, share-worthy stories across **short-form videos**, **long-form articles**, and **product/AI launches** by enforcing five sequential cognitive gates—backed by deterministic linting rather than vague writing advice.

> Adapted from Tuan Le's (`@tuanle`) 4B-view storytelling framework, extended with original empirical research details (Zajonc, Storr, Loewenstein, Green & Brock, Hasson, Gutman, Reagan et al., Berger & Milkman) and cross-platform Chinese/English localization guardrails.

---

## Mode Router (Pick One Before Writing)

Identify the user's intent and channel (`short-video` | `longform` | `launch`), then execute the matching mode:

1. **Mode A — Architect From Scratch (`create`)**: User gives a topic, product, or idea. Build the complete 5-gate blueprint first, draft the script/article, then run [lint_story.py](./scripts/lint_story.py) and fix every P0/P1 violation before delivery.
2. **Mode B — Ruthless Audit & Rewrite (`audit`)**: User provides an existing draft, subtitle `.srt`, or pitch. Run [lint_story.py](./scripts/lint_story.py) FIRST to capture objective metrics, score all 5 gates out of 100 using [psychology-rubric.md](./references/psychology-rubric.md), pinpoint the single most fatal flaw, and deliver a drop-in rewrite.
3. **Mode C — Viral Reverse-Engineering (`deconstruct`)**: User shares a viral video transcript or article. Extract its exact **familiar shell**, **pattern break**, **2-second orientation + gap**, **emotional arc**, and **social currency line**, formatted so the user can reuse the shell for their own topic.

---

## Mandatory Pre-Flight & Reference Loading (Progressive Disclosure)

Load only the reference file needed for the current step:

- Choosing or inventing a story shell → read [format-steal-library.md](./references/format-steal-library.md) (25 proven shells across Short Video, X/WeChat Longform, and AI/Product Launch).
- Scoring drafts, picking emotional arcs, checking Setup/Payoff, or running the emotion-quadrant safety check → read [psychology-rubric.md](./references/psychology-rubric.md).
- Running objective static checks on any draft (resolve `<skill_dir>` to the directory containing this `SKILL.md`, e.g., `~/.agents/skills/addictive-storytelling` or workspace `.agents/skills/addictive-storytelling`—never rely on CWD `./scripts/`):

```bash
python3 <skill_dir>/scripts/lint_story.py <draft_path> \
  --mode <short-video|longform|launch> \
  [--product "<BrandOrProductName>"] [--max-seconds <N>] --strict
```

> **Channel Selection Rule**: For a short-form product launch video (TikTok/Douyin/Reels), ALWAYS pass `--mode short-video --product "<Name>" --max-seconds 60` (so strict 2-second hook and duration guardrails apply). Reserve `--mode launch` for written launch posts, landing pages, or threads.

---

## The 5 Non-Negotiable Cognitive Gates

Every deliverable MUST pass all 5 gates in order. Do not skip directly to prose.

### Gate 1 · STOP — Hold the Thumb (< 1 second / Title + Line 1)
- **Rule**: Never invent a brand-new format from scratch unless explicitly demanded. Familiar shells leverage the *mere exposure effect* (lower cognitive friction); pattern breaks trigger *predictive processing* (attention spike).
- **Mandatory Output**:
  1. **Familiar Shell (Format Steal)**: Name the exact proven template borrowed (from [format-steal-library.md](./references/format-steal-library.md) or cross-niche adaptation).
  2. **Pattern Break**: State the exact unexpected twist that breaks the brain's prediction.
- **Channel Calibration**:
  - `short-video`: First frame + first spoken line (`<= 18` mixed Chinese chars / English words, ~2.5s; `> 18` triggers `WARN`, `> 28` triggers `ERROR`).
  - `longform`: H1 Title + opening 2 sentences (both are audited—never sneak ad-speak, clichés, or buzzwords into the H1 title).
  - `launch`: Never open with a logo animation or "Introducing X"; open inside a familiar pain/challenge shell.

### Gate 2 · STAY — Earn Retention (First 2 seconds / First 80 chars)
- **Rule**: Product-first hooks get filed as ads instantly. Open an **information gap** (curiosity peaks when the viewer knows *a little*, not nothing and not the answer) and withhold the payoff until the end.
- **Hard Gate — Zero Early Ad-Speak**: Product/brand name and feature pitches are **BANNED** from the first 2 seconds (`short-video`) or first 80 chars (`longform`/`launch`) unless the product itself is the punchline of a viral challenge.
- **Hard Gate — 4-Question Orientation Table** (must be answered instantly by frame 1 or paragraph 1):
  - **Where are we?** (concrete physical/digital setting)
  - **Who is this?** (credibility via *Authority Shortcut*)
  - **What's the vibe?** (experiment / roast / teardown / confession / challenge)
  - **What should I watch for?** (the exact payoff target)
- **Anti-Cringe Localization Rule**: In Chinese feeds, generic titles ("前大厂总监 / 年薪百万 / 资深专家 / 清华学霸") trigger ad fatigue. Replace generic credentials with **one hyper-specific, verifiable field detail or proof-of-work artifact** (e.g., exact metric, live workspace frame, real failure cost).

### Gate 3 · FEEL — Enter the Story (The Middle)
- **Rule**: Facts trigger counter-arguing; stories induce *narrative transportation* and *neural coupling* (which breaks completely if the audience has to decode jargon—per Hasson's foreign-language control).
- **Hard Gate — Eyes-Closed Imagery Test**: Every key sentence must conjure a concrete visual when read aloud with eyes closed. Hunt and replace abstract buzzwords (`赋能 / 抓手 / 底层逻辑 / 闭环 / 重塑 / revolutionize / seamlessly / leverage`) with physical nouns and observable actions.
- **Hard Gate — Means-End Chain Ladder (3 Layers)**: Never stay on Layer 1. Explicitly climb to Layer 3 before writing:
  - **Layer 1 (What it is)**: e.g., green powder supplement / AI writing CLI
  - **Layer 2 (What it does)**: e.g., steady energy / cuts drafting time by 80%
  - **Layer 3 (What it means for their life)**: e.g., sleep, discipline, feeling back in control of your day / going home on time without shipping slop

### Gate 4 · FINISH — Pay Off Every Promise (The Ending)
- **Rule**: Every visible detail is a *Chekhov's Gun*—if a frame or sentence delivers zero new information, cut it (`no dead space`).
- **Hard Gate — But / Therefore Beat Chain**: Connect consecutive beats strictly with **BUT** (conflict/reversal) or **THEREFORE** (consequence). Zero consecutive **"AND THEN"** (`然后 / 接着 / 与此同时`) event lists.
- **Hard Gate — Setup → Payoff Ledger**: List every early hook, prop, question, or claim and verify its exact closing payoff beat. Cut any unpaid setup.
- **Hard Gate — Emotional Arc Selection**: Pick one of Reagan et al.'s 6 arcs—strongly preferring the **3 highest-retention volatile arcs**:
  - **Man in a Hole** (fall → rise) — best for case studies, teardowns, personal lessons
  - **Icarus** (rise → fall) — best for cautionary tales, myth-busting, failure postmortems
  - **Oedipus** (fall → rise → fall) — best for deep industry critiques or twist endings

### Gate 5 · SEND — Impress the Viewer's Friend (After Finishing)
- **Rule**: People don't share what they like; they share what makes them look smart, funny, or ahead of the curve (*social currency*). Treat yourself as the sharer's **wingman**.
- **Hard Gate — 3-Second One-Sentence Retell**: Write the exact <= 25-char Chinese (or <= 18-word English) sentence a viewer can text a friend to explain the piece. If it takes two sentences to explain, simplify the core premise.
- **Hard Gate — High-Arousal Quadrant Check**:
  - Default target for brands, founders, and long-term creators: **Upper-Right Quadrant (High-Energy Positive: Surprise / Awe / Humor)**.
  - Low-energy emotions (sadness, flat educational summary) kill shares.
  - Flag Upper-Left Quadrant (**Anger / Cheap Anxiety**): warn explicitly that fearmongering harvests short-term clicks at the cost of long-term trust and conversion.
- **Mandatory Wingman Check**: Answer in one line: *"By sharing this, the sharer signals to their friend that they are ______."*

---

## Deterministic Verification Loop (Required Before Final Output)

Before returning any drafted or rewritten piece to the user:

1. Save **only the pure script / article / `.srt` text** to a temp file (exclude the 5-Gate Blueprint Table; `lint_story.py` v0.1.0 automatically strips `.srt` timecodes and `[画面]`/`[0:00-0:03]` storyboard tags) and run:
   ```bash
   python3 <skill_dir>/scripts/lint_story.py <draft_file> \
     --mode <short-video|longform|launch> [--product "<name>"] [--max-seconds <N>] --strict
   ```
2. Resolve **all `ERROR` (P0) findings** and evaluate every `WARN` (P1) finding (fix or explicitly justify why an exception is intentional).
3. Re-run `lint_story.py` and include the concise verification summary (score + 0 P0 errors) alongside the final deliverable.

---

## Output Format Contract

- **Mode A (`create`)**: Deliver (1) Compact 5-Gate Blueprint Table (Shell + Break, 4-Q Orientation, Means-End L1→L3, Arc + Setup/Payoff Ledger, 1-Sentence Retell + Wingman Signal), (2) Ready-to-publish script/draft in clean human voice (zero AI-slop clichés), (3) `lint_story.py` pass badge.
- **Mode B (`audit`)**: Deliver (1) `lint_story.py` objective findings + 100-point 5-Gate Scorecard + **#1 Fatal Flaw**, (2) Gate-by-gate concrete fixes, (3) Drop-in rewritten version that passes `lint_story.py`.
- **Mode C (`deconstruct`)**: Deliver (1) Reverse-engineered 5-Gate X-Ray card, (2) Generalized reusable Format Steal template ready to copy into [format-steal-library.md](./references/format-steal-library.md).
