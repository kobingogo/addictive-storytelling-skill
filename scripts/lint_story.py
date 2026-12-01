#!/usr/bin/env python3
"""Deterministic static linter for the Addictive Storytelling 5-Gate Skill (v0.1.0).

Zero third-party dependencies (Python 3.9+ stdlib only).
Checks concrete structural anti-patterns across short-form video scripts
(including storyboard annotations and .srt subtitles), long-form articles
(X Articles / WeChat / Substack), and product launches.

Usage:
  python3 scripts/lint_story.py draft.md --mode short-video --product "MyApp" --max-seconds 60 --strict
  python3 scripts/lint_story.py subtitles.srt --mode short-video --product "MyApp"
  python3 scripts/lint_story.py article.md --mode longform --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple


@dataclass
class Finding:
    gate: str          # STOP | STAY | FEEL | FINISH | SEND
    severity: str      # ERROR (P0) | WARN (P1)
    code: str
    line: int
    message: str
    evidence: str
    fix: str


# Gate 2: Early ad-speak patterns (first 2s / first 65 units / H1 title)
EARLY_AD_PATTERNS_ZH = [
    r"今天给大家(?:介绍|推荐|分享)一?[款个]?",
    r"今天(?:给|为)大家(?:带来|种草)",
    r"我们(?:最新|正式|隆重)(?:推出|发布|上线)了",
    r"(?:是)?一款(?:革命性|颠覆性|全新|强大|一站式)",
    r"欢迎使用",
    r"点击(?:下方|链接)(?:购买|下载|体验)",
]
EARLY_AD_PATTERNS_EN = [
    r"\bintroducing\s+(?:our|the)\s+new\b",
    r"\bwe(?:'re|\s+are)\s+(?:excited|proud|thrilled)\s+to\s+announce\b",
    r"\bmeet\s+[A-Z][\w-]+\b",
    r"\bcheck\s+out\s+our\s+(?:new\s+)?product\b",
]

# Gate 2: Overused authority clichés that trigger audience immunity
CLICHE_TITLES = [
    "前大厂总监",
    "大厂资深总监",
    "年薪百万",
    "行业大咖",
    "知名导师",
    "资深专家",
    "权威专家",
    "金牌讲师",
    "百万博主亲授",
    "清华学霸带你",
    "北大硕士教你",
    "top tier guru",
    "thought leader",
    "serial entrepreneur",
]

# Gate 3: Abstract buzzwords & AI-slop phrases that fail the "eyes-closed imagery test"
ABSTRACT_JARGON = [
    # Chinese corporate / AI-slop clichés
    "底层逻辑",
    "深度赋能",
    "全面赋能",
    "赋能",
    "抓手",
    "颗粒度",
    "全链路",
    "一站式解决方案",
    "生态闭环",
    "形成闭环",
    "范式转移",
    "降维打击",
    "价值重构",
    "重塑行业",
    "颠覆性创新",
    "革命性突破",
    "革命性的",
    "值得注意的是",
    "不可否认的是",
    "总而言之",
    "综上所述",
    "换句话说",
    "是一把双刃剑",
    "在当今时代",
    "随着科技的不断发展",
    "极大地提升了",
    "显著提高了",
    # English AI-slop clichés
    "delve into",
    "game-changer",
    "game changer",
    "paradigm shift",
    "revolutionize",
    "seamlessly",
    "unlock the power",
    "in today's fast-paced world",
    "it is worth noting",
    "in conclusion",
    "double-edged sword",
    "synergy",
    "cutting-edge solution",
]

# Gate 4: Single-pass non-overlapping regexes for symmetric counting
AND_THEN_RE = re.compile(
    r"(?:紧接着|与此同时|不仅如此|除此之外|接下来|然后|接着|随后|另外|此外|其次)"
    r"|\b(?:and then|after that|furthermore|moreover|in addition)\b",
    re.IGNORECASE,
)

# Avoid double-counting "但是" as both "但是" and "但", match spoken "但我",
# and guard common non-turn nouns like "测试结果" / "冷却".
BUT_THEREFORE_RE = re.compile(
    r"(?:但是|然而|可是|偏偏|所以|因此|于是|反而|没想到|直到"
    r"|(?<!测试)(?<!检查)(?<!最终)(?<!实验)(?<!搜索)结果"
    r"|(?<!冷)却"
    r"|但(?![是任但]))"
    r"|\b(?:but|yet|however|therefore|so|instead|until)\b",
    re.IGNORECASE,
)

# Gate 5: Upper-Left cheap anxiety / fearmongering triggers
CHEAP_ANXIETY_PHRASES = [
    "再不学就晚了",
    "再不看就晚了",
    "99%的人都被淘汰",
    "正在悄悄淘汰你",
    "彻底废了",
    "即将失业",
    "不转不是",
    "震惊全网",
    "吓傻了",
    "所有人都在焦虑",
    "you're falling behind",
    "you will be replaced",
    "will destroy your career",
]

# SRT & storyboard annotation strippers
SRT_INDEX_RE = re.compile(r"^\d{1,5}$")
SRT_TIMECODE_RE = re.compile(
    r"^\d{1,2}:\d{2}:\d{2}[,.]\d{3}\s*-->\s*\d{1,2}:\d{2}:\d{2}[,.]\d{3}.*$"
)
BRACKET_STAGE_RE = re.compile(
    r"(?:\[|\【)\s*(?:\d{1,2}:\d{2}(?:\s*[-–—~]\s*\d{1,2}:\d{2})?"
    r"|(?:画面|镜头|景别|字幕|音效|音乐|转场|B-?Roll|SFX|BGM|Visual|Shot|Cut|Scene)\b[^\]】]*)\s*(?:\]|】)",
    re.IGNORECASE,
)
PURE_STAGE_LINE_RE = re.compile(
    r"^(?:[-*+]\s*)?(?:\*{1,2})?(?:画面|镜头|景别|音效|音乐|转场|B-?Roll|Visual|Shot|Scene)(?:\*{1,2})?\s*[:：]",
    re.IGNORECASE,
)
SPEAKER_PREFIX_RE = re.compile(
    r"^(?:[-*+]\s*)?(?:\*{1,2})?(?:口播|旁白|文案|台词|配音|主播|VO|Voiceover|Host|Narrator|Spoken)(?:\*{1,2})?\s*[:：]\s*",
    re.IGNORECASE,
)
INLINE_TIMECODE_PREFIX_RE = re.compile(
    r"^(?:[-*+]\s*)?(?:\[|\【)?\d{1,2}:\d{2}(?:\s*[-–—~]\s*\d{1,2}:\d{2})?(?:\]|】)?\s*"
)


def tokenize_units(text: str) -> List[str]:
    """Split mixed Chinese/English text into spoken units (1 CJK char or 1 EN word/number)."""
    return re.findall(r"[\u4e00-\u9fff]|[A-Za-z0-9]+(?:'[A-Za-z]+)?", text)


def count_words_mixed(text: str) -> int:
    return len(tokenize_units(text))


def slice_first_units(text: str, max_units: int) -> str:
    """Return exact substring covering up to max_units spoken units."""
    if max_units <= 0:
        return ""
    count = 0
    end_idx = len(text)
    for m in re.finditer(r"[\u4e00-\u9fff]|[A-Za-z0-9]+(?:'[A-Za-z]+)?", text):
        count += 1
        end_idx = m.end()
        if count >= max_units:
            break
    return text[:end_idx]


def strip_markdown_decor(line: str, is_short_video: bool = False) -> str:
    s = re.sub(r"^#{1,6}\s+", "", line.strip())
    s = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", s)
    s = re.sub(r"\[([^\]]+)\]\((?:https?://|\./|/)[^)]+\)", r"\1", s)
    if is_short_video:
        if PURE_STAGE_LINE_RE.match(s):
            return ""
        s = BRACKET_STAGE_RE.sub(" ", s)
        s = INLINE_TIMECODE_PREFIX_RE.sub("", s)
        s = SPEAKER_PREFIX_RE.sub("", s)
    s = re.sub(r"[*_`~>]", "", s)
    s = re.sub(r"\s{2,}", " ", s)
    return s.strip()


def looks_like_srt(raw_text: str) -> bool:
    return bool(re.search(r"\d{1,2}:\d{2}:\d{2}[,.]\d{3}\s*-->\s*\d{1,2}:\d{2}:\d{2}[,.]\d{3}", raw_text))


def extract_content_lines(raw_text: str, mode: str) -> List[Tuple[int, str, bool]]:
    """Return list of (1-based line_no, cleaned_text, is_heading)."""
    lines = raw_text.splitlines()
    result: List[Tuple[int, str, bool]] = []
    in_fence = False
    in_frontmatter = False
    is_srt = looks_like_srt(raw_text)
    is_short_video = mode == "short-video"

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if idx == 1 and stripped == "---":
            in_frontmatter = True
            continue
        if in_frontmatter:
            if stripped == "---":
                in_frontmatter = False
            continue
        if stripped.startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence or not stripped:
            continue
        if is_srt and (SRT_TIMECODE_RE.match(stripped) or SRT_INDEX_RE.match(stripped)):
            continue
        if re.match(r"^[-*_]{3,}$", stripped):
            continue
        if re.match(r"^!\[.*\]\(.*\)$", stripped):
            continue
        is_heading = bool(re.match(r"^#{1,6}\s+", stripped))
        cleaned = strip_markdown_decor(stripped, is_short_video=is_short_video)
        if cleaned:
            result.append((idx, cleaned, is_heading))
    return result


def analyze(
    raw_text: str,
    mode: str = "short-video",
    product: Optional[str] = None,
    max_seconds: Optional[float] = None,
    min_seconds: Optional[float] = None,
) -> Dict[str, object]:
    findings: List[Finding] = []
    content_lines = extract_content_lines(raw_text, mode=mode)
    if not content_lines:
        return {
            "ok": False,
            "score": 0,
            "mode": mode,
            "metrics": {},
            "findings": [
                asdict(
                    Finding(
                        gate="STOP",
                        severity="ERROR",
                        code="EMPTY_DRAFT",
                        line=1,
                        message="输入文本为空（或仅含分镜/时间码标记，无有效正文），无法执行叙事校验。",
                        evidence="",
                        fix="请提供包含实际口播/正文的脚本或 Markdown 草稿。",
                    )
                )
            ],
        }

    # Separate optional leading H1 title (still audited for title/hook gates!)
    title_line: Optional[Tuple[int, str]] = None
    body_lines = content_lines[:]
    if mode in ("longform", "launch") and body_lines and body_lines[0][2]:
        title_line = (body_lines[0][0], body_lines[0][1])
        body_lines = body_lines[1:]
    if not body_lines:
        body_lines = content_lines

    all_audit_lines: List[Tuple[int, str, bool]] = (
        ([(title_line[0], title_line[1], True)] if title_line else []) + body_lines
    )
    full_body = "\n".join(txt for _, txt, _ in body_lines)
    total_units = count_words_mixed(full_body)
    estimated_spoken_seconds = round(total_units / 4.5, 1)
    estimated_read_minutes = round(total_units / 400.0, 1)

    # Build exact unit-sliced opening window (short-video: 18 units ~= 2-3s; longform/launch: 65 units)
    opening_unit_limit = 18 if mode == "short-video" else 65
    non_heading_body = [(ln, txt) for ln, txt, is_h in body_lines if not is_h] or [
        (ln, txt) for ln, txt, _ in body_lines
    ]
    opening_line = title_line[0] if title_line else non_heading_body[0][0]
    body_opening_full = " ".join(txt for _, txt in non_heading_body)
    body_opening_slice = slice_first_units(body_opening_full, opening_unit_limit)
    hook_scope_text = f"{title_line[1]} {body_opening_slice}".strip() if title_line else body_opening_slice

    # ------------------------------------------------------------------
    # CHECK 1 (STAY): Product / ad-speak leading in H1 title or opening window
    # ------------------------------------------------------------------
    if product and product.strip():
        prod = product.strip()
        if re.search(re.escape(prod), hook_scope_text, re.IGNORECASE):
            hit_line = (
                title_line[0]
                if (title_line and re.search(re.escape(prod), title_line[1], re.IGNORECASE))
                else non_heading_body[0][0]
            )
            findings.append(
                Finding(
                    gate="STAY",
                    severity="ERROR",
                    code="PRODUCT_IN_HOOK",
                    line=hit_line,
                    message=f"标题或开头钩子（前 {opening_unit_limit} 词/字）过早出现产品名「{prod}」，大脑会瞬间归档为广告并划走。",
                    evidence=hook_scope_text[:110],
                    fix="将产品名后移到第 3 步（共情进入故事后），开头改用熟悉场景 + 信息缺口或反常识冲突开场。",
                )
            )

    for pat in EARLY_AD_PATTERNS_ZH + EARLY_AD_PATTERNS_EN:
        m = re.search(pat, hook_scope_text, re.IGNORECASE)
        if m:
            hit_line = (
                title_line[0]
                if (title_line and re.search(pat, title_line[1], re.IGNORECASE))
                else non_heading_body[0][0]
            )
            findings.append(
                Finding(
                    gate="STAY",
                    severity="ERROR",
                    code="EARLY_AD_SPEAK",
                    line=hit_line,
                    message=f"标题或开头检测到典型推销广告话术「{m.group(0)}」。",
                    evidence=hook_scope_text[:110],
                    fix="删掉推销开场白，前 2 秒直接抛出悬念问题、反常识数字或现场冲突画面。",
                )
            )
            break

    # ------------------------------------------------------------------
    # CHECK 2 (STOP / STAY): Opening tension / info-gap signal + hook pacing
    # ------------------------------------------------------------------
    opening_20pct = (title_line[1] + "\n" if title_line else "") + full_body[: max(80, int(len(full_body) * 0.2))]
    # Mask generic bio credentials like "12年经验" so they don't spoof concrete stakes
    masked_opening = re.sub(r"\d+\s*年(?:工作|行业|实战|开发|管理)?经验", "", opening_20pct)
    has_question_or_contrast = bool(
        re.search(
            r"[？?]|但是|然而|结果|只有|只给|竟然|居然|反而|没收|赌|能不能|敢不敢|卡\s*\d+|翻了|"
            r"vs\.?|versus|\d+\s*(?:万|亿|M|K|%|\$|块|元|天|小时|分钟|秒|倍|次|G|GB|MB|TB)",
            masked_opening,
            re.IGNORECASE,
        )
    )
    if not has_question_or_contrast:
        findings.append(
            Finding(
                gate="STOP",
                severity="WARN",
                code="WEAK_OPENING_GAP",
                line=opening_line,
                message="开篇前 20% 未检测到悬念提问、强数字反差或转折冲突信号，容易平淡划走。",
                evidence=opening_20pct[:100].replace("\n", " "),
                fix="在前 2 句埋下一个悬念问题（信息缺口）或一组强烈反差事实（如 200 播放 vs 200 万播放）。",
            )
        )

    # Short-video first spoken beat pacing check (aligned with SKILL.md: <=18 units ideal, >28 P0)
    if mode == "short-video" and non_heading_body:
        first_beat_ln, first_beat_txt = non_heading_body[0]
        first_beat_units = count_words_mixed(first_beat_txt)
        if first_beat_units > 18:
            sev = "ERROR" if first_beat_units > 28 else "WARN"
            findings.append(
                Finding(
                    gate="STAY",
                    severity=sev,
                    code="LONG_VIDEO_HOOK",
                    line=first_beat_ln,
                    message=f"短视频首句偏长（{first_beat_units} 字/词，约需 {first_beat_units / 4.5:.1f} 秒），超过黄金 2 秒抓人窗口（建议 <= 18 字/词）。",
                    evidence=first_beat_txt[:80],
                    fix="把首句砍到 12–18 字以内（<= 2.5 秒读完），一刀切出核心悬念和画面定位。",
                )
            )

    # Optional spoken duration guardrails (--max-seconds / --min-seconds)
    if max_seconds is not None and estimated_spoken_seconds > max_seconds:
        findings.append(
            Finding(
                gate="FINISH",
                severity="WARN",
                code="EXCEEDS_MAX_SECONDS",
                line=non_heading_body[-1][0],
                message=f"预估口播时长 {estimated_spoken_seconds}s 超过设定上限 {max_seconds}s（当前 {total_units} 字/词）。",
                evidence=f"estimated={estimated_spoken_seconds}s > max={max_seconds}s",
                fix="按“零废帧”铁律砍掉不提供新信息的铺垫句，把节奏压缩回目标时长内。",
            )
        )
    if min_seconds is not None and estimated_spoken_seconds < min_seconds:
        findings.append(
            Finding(
                gate="FINISH",
                severity="WARN",
                code="BELOW_MIN_SECONDS",
                line=non_heading_body[-1][0],
                message=f"预估口播时长 {estimated_spoken_seconds}s 低于设定下限 {min_seconds}s。",
                evidence=f"estimated={estimated_spoken_seconds}s < min={min_seconds}s",
                fix="补足中段转折细节或情绪弧线谷底，让反转更有张力。",
            )
        )

    # ------------------------------------------------------------------
    # CHECK 3 (STAY): Overused authority clichés (title + early 250 chars)
    # ------------------------------------------------------------------
    early_250 = (title_line[1] + "\n" if title_line else "") + full_body[:250]
    for cliche in CLICHE_TITLES:
        if cliche.lower() in early_250.lower():
            ln = next((l for l, t, _ in all_audit_lines if cliche.lower() in t.lower()), opening_line)
            findings.append(
                Finding(
                    gate="STAY",
                    severity="WARN",
                    code="CLICHE_AUTHORITY",
                    line=ln,
                    message=f"检测到易引发防御的泛滥头衔「{cliche}」。",
                    evidence=cliche,
                    fix="用一条具体、可核验的现场细节或真实战绩替代头衔（例如真实后台截图、具体操盘数据或翻车经历）。",
                )
            )

    # ------------------------------------------------------------------
    # CHECK 4 (FEEL): Abstract buzzwords / eyes-closed imagery failures (incl. H1)
    # ------------------------------------------------------------------
    sorted_jargon = sorted(ABSTRACT_JARGON, key=len, reverse=True)
    jargon_hits: List[Tuple[int, str, str]] = []
    for ln, txt, _ in all_audit_lines:
        lower_txt = txt.lower()
        occupied: List[Tuple[int, int]] = []
        for word in sorted_jargon:
            wlow = word.lower()
            start = 0
            while True:
                idx = lower_txt.find(wlow, start)
                if idx == -1:
                    break
                end = idx + len(wlow)
                if not any(not (end <= s or idx >= e) for s, e in occupied):
                    occupied.append((idx, end))
                    jargon_hits.append((ln, word, txt[:70]))
                start = end
    if jargon_hits:
        unique_words = list(dict.fromkeys(w for _, w, _ in jargon_hits))
        sev = "ERROR" if len(jargon_hits) >= 4 else "WARN"
        findings.append(
            Finding(
                gate="FEEL",
                severity=sev,
                code="ABSTRACT_JARGON_SLOP",
                line=jargon_hits[0][0],
                message=f"命中 {len(jargon_hits)} 处抽象黑话/AI 味套话（{', '.join(unique_words)}），闭眼听不出画面会直接切断神经耦合。",
                evidence=f"L{jargon_hits[0][0]}: {jargon_hits[0][2]}",
                fix="把每个抽象词替换成具体的人、物、动作和感官细节（闭眼朗读测试：听不出画面就重写）。",
            )
        )

    # ------------------------------------------------------------------
    # CHECK 5 (FINISH): Symmetric "And Then" vs "But / Therefore" causal tension
    # ------------------------------------------------------------------
    and_then_hits: List[Tuple[int, str]] = []
    but_therefore_hits: List[Tuple[int, str]] = []
    for ln, txt, is_h in body_lines:
        if is_h:
            continue
        for m in AND_THEN_RE.finditer(txt):
            and_then_hits.append((ln, m.group(0)))
        for m in BUT_THEREFORE_RE.finditer(txt):
            but_therefore_hits.append((ln, m.group(0)))

    # Also catch flat Chinese ordinal lists ("首先...然后/其次/最后") when there are 0 turns
    if re.search(r"首先", full_body) and re.search(r"其次|最后|然后|接着", full_body) and len(but_therefore_hits) == 0:
        first_ln = next((l for l, t, _ in body_lines if "首先" in t), body_lines[0][0])
        and_then_hits.insert(0, (first_ln, "首先"))

    and_then_count = len(and_then_hits)
    but_therefore_count = len(but_therefore_hits)

    if and_then_count >= 2 and (but_therefore_count == 0 or and_then_count >= but_therefore_count):
        sample_lines = ", ".join(f"L{ln}({w})" for ln, w in and_then_hits[:8])
        findings.append(
            Finding(
                gate="FINISH",
                severity="ERROR" if and_then_count >= 3 else "WARN",
                code="AND_THEN_DRIFT",
                line=and_then_hits[0][0],
                message=f"流水账连接词过多（And-Then={and_then_count} vs But/Therefore={but_therefore_count}）：{sample_lines}。",
                evidence=sample_lines,
                fix="按《南方公园》法则重写转折：每一拍必须用“但是（加冲突）”或“所以（推后果）”咬死，删掉“然后/接着/此外”。",
            )
        )
    elif total_units >= 120 and but_therefore_count == 0:
        findings.append(
            Finding(
                gate="FINISH",
                severity="WARN",
                code="ZERO_CAUSAL_TURNS",
                line=body_lines[0][0],
                message="全文未检测到明显的“但是 / 所以”因果反转推进，容易读成平铺直叙的说明书。",
                evidence=f"total_units={total_units}, turns=0",
                fix="在故事中段至少制造 1–2 次预期落空（但是…）与连锁后果（所以…），拉出情绪弧线起伏。",
            )
        )

    # ------------------------------------------------------------------
    # CHECK 6 (FINISH): Dead-space / wall-of-text pacing check
    # ------------------------------------------------------------------
    para_limit = 90 if mode == "short-video" else 170
    long_paras = [
        (ln, count_words_mixed(txt), txt[:65])
        for ln, txt, is_h in body_lines
        if not is_h and count_words_mixed(txt) > para_limit
    ]
    if long_paras:
        findings.append(
            Finding(
                gate="FINISH",
                severity="WARN",
                code="WALL_OF_TEXT",
                line=long_paras[0][0],
                message=f"检测到 {len(long_paras)} 处超长段落（最长 {long_paras[0][1]} 字/词，超过 {mode} 建议上限 {para_limit}），移动端极易滑走。",
                evidence=f"L{long_paras[0][0]}: {long_paras[0][2]}...",
                fix="砍掉不提供新信息的废话，拆成 1–2 句短段落保持鼓点节奏。",
            )
        )

    # ------------------------------------------------------------------
    # CHECK 7 (SEND): Upper-Left cheap anxiety warning (incl. H1 title)
    # ------------------------------------------------------------------
    anxiety_hits = []
    for ln, txt, _ in all_audit_lines:
        for phrase in CHEAP_ANXIETY_PHRASES:
            if phrase.lower() in txt.lower():
                anxiety_hits.append((ln, phrase))
    if anxiety_hits:
        unique_anx = list(dict.fromkeys(p for _, p in anxiety_hits))
        findings.append(
            Finding(
                gate="SEND",
                severity="WARN",
                code="CHEAP_ANXIETY_QUADRANT",
                line=anxiety_hits[0][0],
                message=f"检测到廉价焦虑/恐慌诱导词（{', '.join(unique_anx)}），属于四象限左上区。",
                evidence=f"L{anxiety_hits[0][0]}: {anxiety_hits[0][1]}",
                fix="若为商业品牌或长期个人 IP，请改用右上象限高能正向情绪（惊喜、幽默、顿悟/敬畏）驱动转发。",
            )
        )

    penalty = sum(18 if f.severity == "ERROR" else 8 for f in findings)
    score = max(0, 100 - penalty)
    p0_count = sum(1 for f in findings if f.severity == "ERROR")
    p1_count = sum(1 for f in findings if f.severity == "WARN")

    return {
        "ok": p0_count == 0,
        "score": score,
        "mode": mode,
        "product": product,
        "metrics": {
            "total_units": total_units,
            "estimated_spoken_seconds": estimated_spoken_seconds,
            "estimated_read_minutes": estimated_read_minutes,
            "and_then_count": and_then_count,
            "but_therefore_count": but_therefore_count,
            "jargon_hits": len(jargon_hits),
            "long_paragraphs": len(long_paras),
            "p0_errors": p0_count,
            "p1_warnings": p1_count,
        },
        "findings": [asdict(f) for f in findings],
    }


def format_human(report: Dict[str, object]) -> str:
    m = report["metrics"]  # type: ignore[index]
    status = "PASS (0 P0 Errors)" if report["ok"] else f"FAIL ({m['p0_errors']} P0 Errors)"
    pace_str = (
        f"~{m['estimated_read_minutes']} min read"
        if report["mode"] == "longform"
        else f"~{m['estimated_spoken_seconds']}s spoken"
    )
    lines = [
        "=== Addictive Storytelling Deterministic Lint (v0.1.0) ===",
        f"Status : {status} | Baseline Score: {report['score']}/100 | Mode: {report['mode']}",
        (
            f"Metrics: {m['total_units']} units ({pace_str}) | "
            f"But/Therefore={m['but_therefore_count']} vs And-Then={m['and_then_count']} | "
            f"Jargon={m['jargon_hits']} | LongParas={m['long_paragraphs']}"
        ),
        "",
    ]
    findings = report["findings"]  # type: ignore[index]
    if not findings:
        lines.append("All 7 static structural checks passed with 0 errors and 0 warnings.")
        return "\n".join(lines)

    for idx, f in enumerate(findings, start=1):
        lines.append(f"[{idx}] {f['severity']} | Gate={f['gate']} | {f['code']} (Line {f['line']})")
        lines.append(f"    Issue   : {f['message']}")
        if f["evidence"]:
            lines.append(f"    Evidence: {f['evidence']}")
        lines.append(f"    Fix     : {f['fix']}")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Deterministic 5-Gate Addictive Storytelling Linter (v0.1.0)")
    parser.add_argument("input", help="Path to draft file (.md/.txt/.srt), or '-' to read from stdin")
    parser.add_argument(
        "--mode",
        choices=["short-video", "longform", "launch"],
        default="short-video",
        help="Target content format (default: short-video)",
    )
    parser.add_argument("--product", type=str, default=None, help="Brand or product name to guard against early hook ad-speak")
    parser.add_argument("--max-seconds", type=float, default=None, help="Optional maximum estimated spoken duration in seconds")
    parser.add_argument("--min-seconds", type=float, default=None, help="Optional minimum estimated spoken duration in seconds")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any ERROR (P0) finding exists")
    args = parser.parse_args()

    if args.input == "-":
        raw = sys.stdin.read()
    else:
        p = Path(args.input).expanduser().resolve()
        if not p.is_file():
            sys.stderr.write(f"Error: file not found: {p}\n")
            sys.exit(2)
        raw = p.read_text(encoding="utf-8")

    report = analyze(
        raw,
        mode=args.mode,
        product=args.product,
        max_seconds=args.max_seconds,
        min_seconds=args.min_seconds,
    )
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(format_human(report))

    if args.strict and not report["ok"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
