<p align="center">
  <strong>English</strong> · <a href="./README.zh-CN.md">简体中文</a> · <a href="./README.zh-TW.md">繁體中文</a> · <a href="./README.ja.md">日本語</a>
</p>

# Addictive Storytelling Skill (`Stop · Stay · Feel · Finish · Send`)

> **A production-grade, cross-agent storytelling Skill & deterministic linter (`v0.1.0`) distilled from Tuan Le's (`@tuanle`) 4-billion-view psychology framework.**
>
> Built for **Short-Form Videos** (TikTok / Reels / Shorts / Douyin), **Long-Form Articles** (X Articles / Substack / WeChat), and **AI / Product Launches**—with bilingual (EN / ZH) support out of the box.

---

## Why Not Another "Copy-Paste Summary Prompt"?

Most "article-to-skill" conversions just rephrase an essay into vague bullet points ("make it engaging", "add curiosity"). This repository turns the 5 cognitive stages into **enforceable Hard Gates + a 25-template Format Steal library + a deterministic Python static linter**:

```text
  [1. STOP]        [2. STAY]        [3. FEEL]         [4. FINISH]         [5. SEND]
  < 1s Thumb-Stop  First 2s Hook    Drop Defenses     Pay Off Every Beat  Impress Their Friend
  ───────────────► ───────────────► ────────────────► ─────────────────► ────────────────────
  • 25 Format      • Zero Product   • Eyes-Closed     • Zero Dead Space   • 3s One-Sentence
    Steal Shells     in Hook          Imagery Test    • But / Therefore     Retell Gate
  • Pattern Break  • 4-Q Orient     • Means-End L3    • Chekhov's Gun     • Upper-Right High
                   • Proof-of-Work  • Zero AI Slop      Setup→Payoff        Arousal Check
                     Authority                        • 6 Arcs (Top 3)    • Wingman Signal
                                          │
                                          ▼
                       [scripts/lint_story.py Deterministic Linter]
                 4/100 (FAIL, 4 P0 Errors) ──► 100/100 (PASS, 0 Errors)
```

### Key Features
- **3 Channels × 3 Working Modes**: Covers `short-video`, `longform`, and `launch`, with **Mode A (`create` from scratch)**, **Mode B (`audit` & rewrite)**, and **Mode C (`deconstruct` viral hits into reusable shells)**.
- **Deterministic Static Linter [`scripts/lint_story.py`](./scripts/lint_story.py) (`v0.1.0` + regression suite)**: Pure Python 3.9+ stdlib (zero third-party dependencies). Natively parses **Markdown, plain text, annotated storyboards (strips `[0:00-0:03]` / `[Visual]` tags), and `.srt` subtitle files**. Catches 7 fatal structural bugs—early product pitches in H1 titles or first-2s hooks, cliché authority labels, EN/ZH AI-slop buzzwords, symmetric `And-Then` vs `But/Therefore` counts, wall-of-text paragraphs, `--max-seconds` pacing overrun, and cheap anxiety triggers. Backed by [`scripts/test_lint_story.py`](./scripts/test_lint_story.py).
- **25 Cross-Platform Format Steal Templates [`references/format-steal-library.md`](./references/format-steal-library.md)**: 9 Short-Video shells + 8 Long-Form shells + 8 AI/Product Launch shells, each mapping *Familiar Setup → Pattern Break → Real Adaptation*.
- **Progressive Disclosure Architecture**: Slim 117-line [`SKILL.md`](./SKILL.md) keeps idle context cost near zero; rubrics and shell libraries load on demand. Compatible with **Antigravity, Claude Code, Codex, Cursor, OpenClaw**, and any Agent supporting `SKILL.md`.

---

## Quick Install (Cross-Agent)

Clone into your agent's skills directory for automatic discovery:

```bash
# Option 1: Universal Skills directory (Antigravity / multi-agent shared)
git clone https://github.com/kobingogo/addictive-storytelling-skill.git \
  ~/.agents/skills/addictive-storytelling

# Option 2: Claude Code
git clone https://github.com/kobingogo/addictive-storytelling-skill.git \
  ~/.claude/skills/addictive-storytelling

# Option 3: Antigravity global config
git clone https://github.com/kobingogo/addictive-storytelling-skill.git \
  ~/.gemini/config/skills/addictive-storytelling

# Option 4: Project-level (Codex / team repo)
mkdir -p .agents/skills
git clone https://github.com/kobingogo/addictive-storytelling-skill.git \
  .agents/skills/addictive-storytelling
```

> Or simply paste [`SKILL.md`](./SKILL.md) into any AI client's Custom Instructions / Project Knowledge.

---

## Standalone Deterministic Linter (CLI)

Run instant structural checks on any script, article, or `.srt` file—even outside an Agent:

```bash
# Audit a short-form launch video (blocks product mention in first 2s & enforces <= 60s spoken pacing)
python3 scripts/lint_story.py your_script.md --mode short-video --product "ClipFlow" --max-seconds 60 --strict

# Audit an exported .srt subtitle track directly
python3 scripts/lint_story.py captions.srt --mode short-video --product "ClipFlow"

# Audit an X Article / Substack / WeChat draft (covers both H1 title and opening body)
python3 scripts/lint_story.py article.md --mode longform

# JSON output for CI / pipelines, or run the built-in regression test suite
python3 scripts/lint_story.py pitch.md --mode launch --product "MyApp" --json
python3 scripts/test_lint_story.py
```

### Real Before / After Benchmark (from [`examples/before_after_demo.md`](./examples/before_after_demo.md))

| Metric | Before (Typical AI Ad Script) | After (5-Gate Rewrite) |
| :--- | :--- | :--- |
| **`lint_story.py` Score** | **4 / 100 (`FAIL` · 4 P0 Errors)** | **100 / 100 (`PASS` · 0 Errors, 0 Warnings)** |
| **First 2 Seconds** | Leads with brand name + *"Introducing our revolutionary AI tool…"* | Confiscates a 10-year editor's mouse; 60s voice-only edit bet (brand hidden until 50s) |
| **Authority Shortcut** | Overused cliché title (*"Ex-BigTech Director"*) | Concrete field detail: 10-year Premiere veteran facing a 30-track commercial timeline |
| **Causal Tension (`But/Therefore` vs `And-Then`)** | `0 vs 4` (flat event list) | **`5 vs 0`** (conflict → consequence chain) |
| **Abstract AI Buzzwords** | `8 hits` (synergy / end-to-end / empower…) | **`0 hits`** (100% eyes-closed visual actions) |
| **Share Emotion Quadrant** | Upper-Left cheap anxiety (*"99% will be left behind"*) | Upper-Right high-energy positive (**Surprise + Relatable Humor**) |

See the full walkthrough and raw CLI logs in [`examples/before_after_demo.md`](./examples/before_after_demo.md).

---

## Repository Layout

```text
addictive-storytelling-skill/
├── SKILL.md                           # Core cross-agent Skill specification (3 modes × 5 hard gates)
├── README.md                          # English documentation (default)
├── README.zh-CN.md                    # 简体中文文档
├── README.zh-TW.md                    # 繁體中文文檔
├── README.ja.md                       # 日本語ドキュメント
├── LICENSE                            # MIT License
├── X_REPLY_SHARE.md                   # Ready-to-post X reply kit + standalone single-card prompt
├── references/
│   ├── format-steal-library.md        # 25 cross-platform Format Steal shells
│   └── psychology-rubric.md           # 100-pt scorecard, 6 emotional arcs, quadrant & Chekhov's Gun ledger
├── scripts/
│   ├── lint_story.py                  # Zero-dependency deterministic Python linter (v0.1.0, .srt & storyboard aware)
│   └── test_lint_story.py             # Automated regression unit test suite
└── examples/
    └── before_after_demo.md           # Verified 4/100 → 100/100 end-to-end transformation
```

---

## Credits & Empirical Foundations

- Core 5-step playbook inspired by **Tuan Le ([@tuanle](https://x.com/tuanle))**: [*A Masterclass On The Psychology Behind Addictive Storytelling*](https://x.com/tuanle/status/2127094045239566601).
- Underlying research: Robert Zajonc (1968) *Mere Exposure Effect*, Will Storr *The Science of Storytelling*, George Loewenstein (1994) *Information Gap Theory*, Melanie Green & Timothy Brock (2000) *Narrative Transportation*, Stephens, Silbert & Hasson (*PNAS* 2010) *Neural Coupling*, Gutman (1982) *Means-End Chain Theory*, Andrew Reagan et al. (2016) *6 Emotional Arcs*, Jonah Berger & Katherine Milkman (2012) *High-Arousal Social Sharing*.

## License

[MIT](./LICENSE)
