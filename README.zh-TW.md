<p align="center">
  <a href="./README.md">English</a> · <a href="./README.zh-CN.md">简体中文</a> · <strong>繁體中文</strong> · <a href="./README.ja.md">日本語</a>
</p>

# Addictive Storytelling Skill（上癮敘事引擎：`停 · 留 · 感 · 完 · 轉`）

> **將 40 億觀看操盤手 Tuan Le（`@tuanle`）的《上癮敘事心理學》拆解成一套跨工具可執行的 Agent Skill + 零依賴確定性敘事檢查腳本（`v0.1.0`）。**
>
> 完整涵蓋 **短影音腳本**（TikTok / Reels / Shorts）、**深度長文**（X Articles / Substack / 專欄）與 **AI / 產品冷啟動宣傳**，支援中英文雙語開箱即用。

---

## 為什麼它不是又一個「複製貼上型 Prompt」？

多數把文章改寫成 Skill 的做法，只是把理論換成空泛口號（「要有鉤子」「要製造好奇心」）。本專案將 5 個大腦認知階段落實為**不可跳過的硬門檻（Hard Gates）+ 25 套跨賽道結構借殼庫 + 確定性靜態檢查腳本**：

```text
  [1. STOP]        [2. STAY]        [3. FEEL]         [4. FINISH]         [5. SEND]
  < 1 秒按住拇指    前 2 秒鎖住注意   中段卸下防備       結尾全數兌現         看完忍不住分享
  ───────────────► ───────────────► ────────────────► ─────────────────► ────────────────
  • 25 套爆款借殼   • 嚴禁產品前置    • 閉眼畫面測試     • 零廢幀節奏        • 3 秒一句話轉述
  • 打破大腦預判    • 4 問瞬間定位    • 手段-目的鏈 L3   • But / Therefore  • 右上高能正情緒
                   • 現場細節背書    • 零抽象黑話       • 契訶夫之槍台帳    • 分享者僚機自檢
                                                      • 6 弧線優先橙 3 條
                                          │
                                          ▼
                          [scripts/lint_story.py 確定性體檢]
                 4/100 (FAIL, 4 P0 Errors) ──► 100/100 (PASS, 0 Errors)
```

### 核心亮點
- **三情境 × 三模式全能覆蓋**：適用 `short-video`（短影音腳本）、`longform`（X 長文 / 專欄）、`launch`（AI 工具 / SaaS 產品發表），內建 **從 0 搭骨架（Create） / 毒舌診斷重寫（Audit） / 爆款反推借殼（Deconstruct）** 三大流程。
- **確定性體檢引擎 [`scripts/lint_story.py`](./scripts/lint_story.py)（`v0.1.0` + 回歸測試）**：純 Python 3.9+ 標準函式庫（零外部相依），原生支援 **Markdown、純文字、分鏡稿（自動剝離 `[畫面]` 與時間碼）及 `.srt` 字幕檔**，精準掃描 7 類結構硬傷（H1 標題與前 2 秒硬廣、浮誇頭銜、中英 AI 空話、對稱精確的 `And-Then` vs `But/Therefore` 統計、超長段落與 `--max-seconds` 時長守衛、廉價焦慮恐嚇、開頭懸念缺失），附帶 [`scripts/test_lint_story.py`](./scripts/test_lint_story.py) 自動化回歸測試。
- **25 套跨平台「結構借殼」實戰庫 [`references/format-steal-library.md`](./references/format-steal-library.md)**：短影音 9 套 + 長文 8 套 + 產品冷啟動 8 套，逐套標明「熟悉外殼 + 破預期轉折 + 實戰改寫範例」。
- **漸進式載入（Progressive Disclosure）**：主檔 [`SKILL.md`](./SKILL.md) 精簡俐落不浪費 Context，評分卡與借殼庫按需載入，相容 **Antigravity / Claude Code / Codex / Cursor / OpenClaw**。

---

## 一鍵安裝（Cross-Agent）

將本專案 Clone 至對應 Agent 的 Skills 目錄即可自動偵測：

```bash
# 方式 1：通用 Skills 目錄（Antigravity / 多工具共用）
git clone https://github.com/kobingogo/addictive-storytelling-skill.git \
  ~/.agents/skills/addictive-storytelling

# 方式 2：Claude Code
git clone https://github.com/kobingogo/addictive-storytelling-skill.git \
  ~/.claude/skills/addictive-storytelling

# 方式 3：Antigravity 全域設定目錄
git clone https://github.com/kobingogo/addictive-storytelling-skill.git \
  ~/.gemini/config/skills/addictive-storytelling

# 方式 4：專案層級共用（Codex / 團隊 Repo）
mkdir -p .agents/skills
git clone https://github.com/kobingogo/addictive-storytelling-skill.git \
  .agents/skills/addictive-storytelling
```

---

## 獨立執行確定性敘事檢查器（CLI）

```bash
# 檢查短影音腳本（攔截前 2 秒出現產品名，並控管口播 <= 60 秒）
python3 scripts/lint_story.py your_script.md --mode short-video --product "ClipFlow" --max-seconds 60 --strict

# 直接檢查匯出的 .srt 字幕檔
python3 scripts/lint_story.py captions.srt --mode short-video --product "ClipFlow"

# 檢查 X 長文 / 專欄草稿（同步審查 H1 標題與開篇正文）
python3 scripts/lint_story.py article.md --mode longform

# 輸出 JSON 供自動化流程整合，或執行內建回歸測試
python3 scripts/lint_story.py pitch.md --mode launch --product "MyApp" --json
python3 scripts/test_lint_story.py
```

### 真實實測對照（摘自 [`examples/before_after_demo.md`](./examples/before_after_demo.md)）

| 指標 | Before（AI 味硬廣腳本） | After（通過 5 關改造後） |
| :--- | :--- | :--- |
| **`lint_story.py` 分數** | **4 / 100（FAIL · 4 個 P0 錯誤）** | **100 / 100（PASS · 0 錯誤 0 警告）** |
| **黃金前 2 秒** | 開頭直接報產品名 +「介紹一款革命性神器」 | 沒收 10 年剪輯師滑鼠，60 秒純口述剪片打賭（產品藏到第 50 秒） |
| **信任捷徑** | 浮誇泛濫頭銜「前大廠總監」 | 具體現場證據：10 年 Premiere 老手 + 30 軌商業專案 |
| **因果張力（But/Therefore vs And-Then）** | `0 vs 4`（平鋪直敘流水帳） | **`5 vs 0`**（衝突 → 後果層層咬死） |
| **抽象黑話命中** | `8 處`（底層邏輯 / 深度賦能 / 全鏈路…） | **`0 處`**（全程閉眼可見的畫面與動作） |
| **分享情緒象限** | 左上區廉價焦慮（「99% 的人都被淘汰」） | 右上區高能正向（**驚喜 + 職場黑色幽默**） |

---

## 致謝與理論來源

- 核心五步框架啟發自 **Tuan Le（[@tuanle](https://x.com/tuanle)）** 原文 [*A Masterclass On The Psychology Behind Addictive Storytelling*](https://x.com/tuanle/status/2127094045239566601)。
- 心理學與傳播學實證研究：Robert Zajonc (1968)、Will Storr、George Loewenstein (1994)、Melanie Green & Timothy Brock (2000)、Stephens, Silbert & Hasson (*PNAS* 2010)、Gutman (1982)、Andrew Reagan et al. (2016)、Jonah Berger & Katherine Milkman (2012)。

## License

[MIT](./LICENSE)
