<p align="center">
  <a href="./README.md">English</a> · <a href="./README.zh-CN.md">简体中文</a> · <a href="./README.zh-TW.md">繁體中文</a> · <strong>日本語</strong>
</p>

# Addictive Storytelling Skill（`Stop · Stay · Feel · Finish · Send`）

> **累計 40 億回再生を手掛けたストーリーテラー Tuan Le（`@tuanle`）の心理学フレームワークを、実践的なクロスエージェント Skill ＋ ゼロ依存の静的リンター（`v0.1.0`）へと落とし込んだオープンソースツールです。**
>
> **ショート動画台本**（TikTok / Reels / Shorts）、**長文記事**（X Articles / Substack / note）、**AI・プロダクトのローンチ訴求**に対応。

---

## 単なる「まとめプロンプト」との違い

記事をそのまま箇条書きにしただけのプロンプトでは、AI は相変わらず冒頭から宣伝臭い文章や抽象的なバズワードを量産します。本リポジトリは 5 つの認知ステップを**強制ゲート（Hard Gates）＋ 25 種のフォーマット借用ライブラリ ＋ 決定論的 Python リンター**として実装しました。

```text
  [1. STOP]        [2. STAY]        [3. FEEL]         [4. FINISH]         [5. SEND]
  1秒未満で止める   冒頭2秒で惹き込む  警戒心を解く       伏線を完全回収       友人に送りたくなる
  ───────────────► ───────────────► ────────────────► ─────────────────► ──────────────────
  • 25種の定番型    • 冒頭の商品訴求   • 視覚描写テスト   • 無駄なカット排除   • 3秒で言える要約
  • 予測の裏切り    • 4つの状況定位    • 手段-目的連鎖L3  • But / Therefore  • 高覚醒・ポジティブ
                   • 具体実績の権威   • AI常套句を排除   • チェーホフの銃     • 共有者の面子設計
                                                       • 6つの感情曲線
                                          │
                                          ▼
                        [scripts/lint_story.py 静的チェック]
                 4/100 (FAIL, 4 P0 Errors) ──► 100/100 (PASS, 0 Errors)
```

### 主な特徴
- **3 チャネル × 3 モード対応**：`short-video` / `longform` / `launch` に対応し、**ゼロから設計（Create）・辛口診断＆リライト（Audit）・バズ構造の逆算抽出（Deconstruct）** の 3 モードを搭載。
- **ゼロ依存 Python リンター [`scripts/lint_story.py`](./scripts/lint_story.py)（`v0.1.0`）**：Python 3.9+ 標準ライブラリのみで動作。**Markdown・プレーンテキスト・絵コンテ（`[0:00-0:03]` や画面ト書きを自動除外）・`.srt` 字幕ファイル**に対応し、H1 タイトル／冒頭 2 秒での早すぎる商品名露出、陳腐な肩書き、AI 特有の抽象表現、`"And Then"` 型の羅列、`--max-seconds` 超過、不安煽り表現の 7 項目を機械的に検出します（回帰テスト [`scripts/test_lint_story.py`](./scripts/test_lint_story.py) 同梱）。
- **25 種のクロスプラットフォーム「型借用（Format Steal）」ライブラリ [`references/format-steal-library.md`](./references/format-steal-library.md)**：ショート動画 9 種・長文 8 種・プロダクトローンチ 8 種を収録。
- **プログレッシブ・ディスクロージャー設計**：本体 [`SKILL.md`](./SKILL.md) を軽量に保ち、参照ドキュメントは必要時のみ読み込みます。**Antigravity / Claude Code / Codex / Cursor / OpenClaw** 等でそのまま利用可能です。

---

## クイックインストール

お使いの AI エージェントの Skills ディレクトリにクローンするだけで自動認識されます：

```bash
# 汎用 Skills ディレクトリ（Antigravity / 複数エージェント共有）
git clone https://github.com/kobingogo/addictive-storytelling-skill.git \
  ~/.agents/skills/addictive-storytelling

# Claude Code
git clone https://github.com/kobingogo/addictive-storytelling-skill.git \
  ~/.claude/skills/addictive-storytelling

# Antigravity グローバル設定
git clone https://github.com/kobingogo/addictive-storytelling-skill.git \
  ~/.gemini/config/skills/addictive-storytelling

# プロジェクト単位（Codex / チーム共有）
mkdir -p .agents/skills
git clone https://github.com/kobingogo/addictive-storytelling-skill.git \
  .agents/skills/addictive-storytelling
```

---

## リンター単体での実行（CLI）

エージェントを使わず、手元の台本や `.srt` 字幕を 1 秒で機械診断することもできます：

```bash
# ショート動画台本のチェック（冒頭2秒の商品露出と60秒上限を検証）
python3 scripts/lint_story.py your_script.md --mode short-video --product "ClipFlow" --max-seconds 60 --strict

# 書き出した .srt 字幕ファイルをそのまま診断
python3 scripts/lint_story.py captions.srt --mode short-video --product "ClipFlow"

# X Articles などの長文ドラフト診断（H1 タイトルも含めて検査）
python3 scripts/lint_story.py article.md --mode longform

# JSON 出力 / 同梱の回帰ユニットテスト実行
python3 scripts/lint_story.py pitch.md --mode launch --product "MyApp" --json
python3 scripts/test_lint_story.py
```

### Before / After 実測ベンチマーク（詳細：[`examples/before_after_demo.md`](./examples/before_after_demo.md)）

| 評価項目 | Before（典型的な AI 宣伝台本） | After（5 ゲート適用後） |
| :--- | :--- | :--- |
| **`lint_story.py` スコア** | **4 / 100（FAIL · P0 エラー 4 件）** | **100 / 100（PASS · エラー 0 / 警告 0）** |
| **冒頭 2 秒** | 商品名＋「革新的な AI ツールをご紹介」 | 歴 10 年の編集者からマウスを没収し、声だけで 60 秒編集チャレンジ（商品名は 50 秒まで伏せる） |
| **権威のショートカット** | ありふれた肩書き（「元大手ディレクター」） | 具体的な現場事実：歴 10 年の Premiere 編集者＋30 トラックの案件 |
| **因果テンション（But/Therefore vs And-Then）** | `0 vs 4`（単調な機能羅列） | **`5 vs 0`**（対立 → 結果の連鎖） |
| **抽象バズワード** | `8 件` | **`0 件`**（目を閉じても情景が浮かぶ描写） |
| **共有の感情象限** | 左上：安価な不安煽り（「99% が取り残される」） | 右上：高覚醒ポジティブ（**驚き ＋ 共感ユーモア**） |

---

## クレジット・参考文献

- 5 ステップの原型：**Tuan Le（[@tuanle](https://x.com/tuanle)）** [*A Masterclass On The Psychology Behind Addictive Storytelling*](https://x.com/tuanle/status/2127094045239566601)
- 基盤研究：Robert Zajonc (1968)、Will Storr、George Loewenstein (1994)、Melanie Green & Timothy Brock (2000)、Stephens, Silbert & Hasson (*PNAS* 2010)、Gutman (1982)、Andrew Reagan et al. (2016)、Jonah Berger & Katherine Milkman (2012)

## License

[MIT](./LICENSE)
