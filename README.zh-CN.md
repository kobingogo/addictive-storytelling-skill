<p align="center">
  <a href="./README.md">English</a> · <strong>简体中文</strong> · <a href="./README.zh-TW.md">繁體中文</a> · <a href="./README.ja.md">日本語</a>
</p>

# Addictive Storytelling Skill（上瘾叙事引擎：`停 · 留 · 感 · 完 · 转`）

> **把 40 亿播放操盘手 Tuan Le（`@tuanle`）的《上瘾叙事心理学》拆解成一套跨端可运行的 Agent Skill + 零依赖确定性叙事校验器（`v0.1.0`）。**
>
> 全面适配 **短视频脚本**（抖音 / TikTok / Reels / Shorts）、**深度长文**（X Articles / 微信公众号 / Substack）与 **AI / 产品冷启动宣发**，中英双语开箱即用。

---

## 为什么不是又一个“复制粘贴 Prompt”？

大多数“把爆文转成 Skill”的产物只是把文章换成 Markdown 清单让 AI 喊口号。本仓库把 5 个认知阶段做成了**硬门禁（Hard Gates）+ 25 套跨赛道壳库 + 确定性静态代码检查**：

```text
  [1. STOP]        [2. STAY]        [3. FEEL]         [4. FINISH]         [5. SEND]
  < 1 秒按住拇指    前 2 秒锁注意力   中段卸下防备       结尾全数兑现         看完忍不住转发
  ───────────────► ───────────────► ────────────────► ─────────────────► ────────────────
  • 25 套爆款借壳   • 严禁产品前置    • 闭眼画面测试     • 零废帧节拍        • 3 秒一句话复述
  • 打破大脑预判    • 4 问快速定位    • 手段-目的链 L3   • But / Therefore  • 右上高能正情绪
                   • 现场细节背书    • 零抽象黑话       • 契诃夫之枪台账    • 转发者僚机自检
                                                      • 6 弧线优先橙 3 条
                                          │
                                          ▼
                          [scripts/lint_story.py 确定性体检]
                 4/100 (FAIL, 4 P0 Errors) ──► 100/100 (PASS, 0 Errors)
```

### 核心特性
- **全能三场景三模式**：全面覆盖 `short-video`（短视频脚本）、`longform`（X 长文 / 公众号 / Substack）、`launch`（AI 工具 / SaaS 产品冷启动），内置 **从 0 搭骨架（Create） / 毒舌诊断改写（Audit） / 爆款反推借壳（Deconstruct）** 三大工作模式。
- **确定性体检引擎 [`scripts/lint_story.py`](./scripts/lint_story.py)（`v0.1.0` + 回归测试套件）**：纯 Python 3.9+ 标准库（零第三方依赖），原生支持 **Markdown / 纯文本 / 分镜稿（自动剥离 `[画面]` 与时间戳）/ `.srt` 字幕**，自动扫描 7 类致命结构病灶（H1 标题与前 2 秒产品硬广、烂大街头衔、中英 AI 黑话与无画面词、对称精确的 `And-Then` vs `But/Therefore` 统计、超长段落与 `--max-seconds` 时长守卫、廉价焦虑诱导、开头悬念缺失），精准定位行号并附带 [`scripts/test_lint_story.py`](./scripts/test_lint_story.py) 自动化回归单测。
- **25 套跨赛道「结构借壳」实战库 [`references/format-steal-library.md`](./references/format-steal-library.md)**：短视频 9 壳 + 长文 8 壳 + 产品冷启动 8 壳，均附“熟壳原型 + 破预期机关 + 中文改写范例”。
- **渐进式披露（Progressive Disclosure）**：主文件 [`SKILL.md`](./SKILL.md) 极度精炼不吃上下文，打分表与壳库按需加载，适配 **Antigravity / Claude Code / Codex / Cursor / OpenClaw** 等所有支持 `SKILL.md` 的 Agent。

---

## 一键安装（Cross-Agent Quick Install）

将本仓库克隆或复制到对应 Agent 的 Skills 目录即可自动发现：

```bash
# 方式 1：通用 Skills 目录（Antigravity / 多工具共享）
git clone https://github.com/kobingogo/addictive-storytelling-skill.git \
  ~/.agents/skills/addictive-storytelling

# 方式 2：Claude Code
git clone https://github.com/kobingogo/addictive-storytelling-skill.git \
  ~/.claude/skills/addictive-storytelling

# 方式 3：Antigravity 全局配置目录
git clone https://github.com/kobingogo/addictive-storytelling-skill.git \
  ~/.gemini/config/skills/addictive-storytelling

# 方式 4：Codex / 项目级复用（放到当前项目根目录 .agents/skills/）
mkdir -p .agents/skills
git clone https://github.com/kobingogo/addictive-storytelling-skill.git \
  .agents/skills/addictive-storytelling
```

> 也可以直接把 [`SKILL.md`](./SKILL.md) 丢进任意支持自定义指令 / Project Knowledge 的 AI 客户端使用。

---

## 独立运行确定性叙事体检器（CLI）

哪怕不启动 Agent，也可以直接拿脚本给任何短视频脚本、长文草稿或 `.srt` 字幕做 1 秒体检：

```bash
# 检查短视频脚本（拦截前 2 秒出现产品名 ClipFlow，并限制口播 <= 60 秒）
python3 scripts/lint_story.py your_script.md --mode short-video --product "ClipFlow" --max-seconds 60 --strict

# 直接体检现成短视频 .srt 字幕文件
python3 scripts/lint_story.py captions.srt --mode short-video --product "ClipFlow"

# 检查 X 长文 / 公众号文章（自动覆盖 H1 标题与正文前段）
python3 scripts/lint_story.py article.md --mode longform

# 输出 JSON 给自动化工作流 / CI 使用，或运行内置回归测试
python3 scripts/lint_story.py pitch.md --mode launch --product "MyApp" --json
python3 scripts/test_lint_story.py
```

### 真实实测对比（摘自 [`examples/before_after_demo.md`](./examples/before_after_demo.md)）

| 指标 | Before（AI 味硬广脚本） | After（过完 5 关改造后） |
| :--- | :--- | :--- |
| **`lint_story.py` 基础分** | **4 / 100（FAIL · 4 个 P0 阻断）** | **100 / 100（PASS · 0 错误 0 警告）** |
| **开头前 2 秒** | 直接念产品名 + “今天给大家介绍一款革命性神器” | 没收 10 年剪辑师鼠标，60 秒口述剪片赌宵夜（产品藏到第 50 秒） |
| **信任捷径** | 泛滥头衔“前大厂总监” | 具体现场细节：10 年 Premiere 老手 + 30 轨商业片 |
| **因果张力（But/Therefore vs And-Then）** | `0 vs 4`（然后 / 接着 / 随后 / 此外） | **`5 vs 0`**（但是 → 于是 → 结果 → 反而） |
| **抽象黑话命中** | `8 处`（底层逻辑 / 深度赋能 / 全链路…） | **`0 处`**（全程闭眼可见动作画面） |
| **转发情绪象限** | 左上区廉价焦虑（“99% 的人都被淘汰”） | 右上区高能正向（**惊喜 + 黑色幽默**） |

完整改造过程与两份真实脚本见：[examples/before_after_demo.md](./examples/before_after_demo.md)。

---

## 仓库结构

```text
addictive-storytelling-skill/
├── SKILL.md                           # 核心 Agent Skill 指令（YAML frontmatter + 3 模式 + 5 关硬门禁）
├── README.md                          # 英文主文档（GitHub 默认首页）
├── README.zh-CN.md                    # 简体中文文档
├── README.zh-TW.md                    # 繁體中文文檔
├── README.ja.md                       # 日本語ドキュメント
├── LICENSE                            # MIT 开源协议
├── X_REPLY_SHARE.md                   # X 评论区即贴即用分享文案 + 独立精简单卡版
├── references/
│   ├── format-steal-library.md        # 25 套跨平台爆款「结构借壳」库（短视频 / 长文 / 产品冷启动）
│   └── psychology-rubric.md           # 100 分制评分卡、6 情绪弧线、四象限安检、契诃夫之枪台账
├── scripts/
│   ├── lint_story.py                  # 零依赖 Python 确定性叙事静态校验脚本（v0.1.0，原生支持 .srt 与分镜）
│   └── test_lint_story.py             # 自动化回归单元测试套件
└── examples/
    └── before_after_demo.md           # 实测 4/100 → 100/100 完整改造案例
```

---

## 致谢与理论溯源

- 核心五步框架灵感来自 **Tuan Le（[@tuanle](https://x.com/tuanle)）** 的原 X 长文 [*A Masterclass On The Psychology Behind Addictive Storytelling*](https://x.com/tuanle/status/2127094045239566601)。
- 底层实证依据：Robert Zajonc (1968) *Mere Exposure Effect*、Will Storr *The Science of Storytelling*、George Loewenstein (1994) *Information Gap Theory*、Melanie Green & Timothy Brock (2000) *Narrative Transportation*、Stephens, Silbert & Hasson (*PNAS* 2010) *Neural Coupling*、Gutman (1982) *Means-End Chain Theory*、Andrew Reagan et al. (2016) *6 Emotional Arcs*、Jonah Berger & Katherine Milkman (2012) *High-Arousal Social Sharing*。

## License

[MIT](./LICENSE)
