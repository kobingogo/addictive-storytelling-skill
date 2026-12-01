#!/usr/bin/env python3
"""Deterministic static linter for the Addictive Storytelling 5-Gate Skill.

Zero third-party dependencies (Python 3.9+ stdlib only).
Checks concrete structural anti-patterns across short-form video scripts,
long-form articles (X Articles / WeChat / Substack), and product launches.

Usage:
  python3 scripts/lint_story.py draft.md --mode short-video --product "MyApp"
  python3 scripts/lint_story.py draft.md --mode longform --json
  cat draft.txt | python3 scripts/lint_story.py - --mode launch --product "GridMint"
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


# Gate 2: Early ad-speak patterns (first 2s / first 80 chars)
EARLY_AD_PATTERNS_ZH = [
    r"今天给大家(?:介绍|推荐|分享)一[款个]",
    r"我们(?:最新|正式|隆重)(?:推出|发布|上线)了",
    r"是一款(?:革命性|颠覆性|全新|强大|一站式)",
    r"欢迎使用",
    r"点击(?:下方|链接)(?:购买|下载|体验)",
]
EARLY_AD_PATTERNS_EN = [
    r"\bintroducing\s+(?:our|the)\s+new\b",
    r"\bwe(?:'re|\s+are)\s+(?:excited|proud|thrilled)\s+to\s+announce\b",
    r"\bmeet\s+[A-Z][\w-]+\b",
    r"\bcheck\s+out\s+our\s+(?:new\s+)?product\b",
]

# Gate 2: Overused Chinese authority clichés that trigger audience immunity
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

# Gate 4: Weak "And Then" connectors vs strong "But / Therefore" causal connectors
AND_THEN_PATTERNS = [
    r"然后",
    r"接着",
    r"接下来",
    r"随后",
    r"与此同时",
    r"紧接着",
    r"另外",
    r"此外",
    r"不仅如此",
    r"除此之外",
    r"\band then\b",
    r"\bafter that\b",
    r"\bfurthermore\b",
    r"\bmoreover\b",
    r"\bin addition\b",
]

BUT_THEREFORE_PATTERNS = [
    r"但是",
    r"但[是，, ]",
    r"然而",
    r"可是",
    r"偏偏",
    r"结果",
    r"所以",
    r"因此",
    r"于是",
    r"反而",
    r"没想到",
    r"直到",
    r"却",
    r"\bbut\b",
    r"\byet\b",
    r"\bhowever\b",
    r"\btherefore\b",
    r"\bso\b",
    r"\binstead\b",
    r"\buntil\b",
]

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


def count_cjk(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", text))


def count_words_mixed(text: str) -> int:
    """Count Chinese characters + English words as unified spoken units."""
    cjk = count_cjk(text)
    en = len(re.findall(r"[A-Za-z0-9']+", text))
    return cjk + en


def strip_markdown_decor(line: str) -> str:
    s = re.sub(r"^#{1,6}\s+", "", line.strip())
    s = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"[*_`~>]", "", s)
    return s.strip()


def extract_content_lines(raw_text: str) -> List[Tuple[int, str, bool]]:
    """Return list of (1-based line_no, cleaned_text, is_heading)."""
    lines = raw_text.splitlines()
    result: List[Tuple[int, str, bool]] = []
    in_fence = False
    in_frontmatter = False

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
        if re.match(r"^[-*_]{3,}$", stripped):
            continue
        if re.match(r"^!\[.*\]\(.*\)$", stripped):
            continue
        is_heading = bool(re.match(r"^#{1,6}\s+", stripped))
        cleaned = strip_markdown_decor(stripped)
        if cleaned:
            result.append((idx, cleaned, is_heading))
    return result


def analyze(
    raw_text: str,
    mode: str = "short-video",
    product: Optional[str] = None,
) -> Dict[str, object]:
    findings: List[Finding] = []
    content_lines = extract_content_lines(raw_text)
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
                        message="输入文本为空，无法执行叙事校验。",
                        evidence="",
                        fix="请提供有效的脚本文本或 Markdown 草稿。",
                    )
                )
            ],
        }

    # Separate body lines (skip leading H1 title for body hook checks in longform)
    body_lines = content_lines[:]
    title_line: Optional[Tuple[int, str]] = None
    if mode == "longform" and body_lines and body_lines[0][2]:
        title_line = (body_lines[0][0], body_lines[0][1])
        body_lines = body_lines[1:]
    if not body_lines:
        body_lines = content_lines

    full_body = "\n".join(txt for _, txt, _ in body_lines)
    total_units = count_words_mixed(full_body)

    # Build opening slice (first 2s for short-video ~= 18 units; first 65 units for longform/launch)
    opening_unit_limit = 18 if mode == "short-video" else 65
    opening_chunks: List[Tuple[int, str]] = []
    acc = 0
    for ln, txt, is_h in body_lines:
        if is_h and mode == "longform" and acc == 0:
            continue
        opening_chunks.append((ln, txt))
        acc += count_words_mixed(txt)
        if acc >= opening_unit_limit:
            break
    opening_text = " ".join(t for _, t in opening_chunks)
    opening_line = opening_chunks[0][0] if opening_chunks else 1

    # ------------------------------------------------------------------
    # CHECK 1 (STAY): Product / ad-speak leading in the hook
    # ------------------------------------------------------------------
    if product and product.strip():
        prod = product.strip()
        if re.search(re.escape(prod), opening_text, re.IGNORECASE):
            findings.append(
                Finding(
                    gate="STAY",
                    severity="ERROR",
                    code="PRODUCT_IN_HOOK",
                    line=opening_line,
                    message=f"开头钩子（前 {opening_unit_limit} 词/字）过早出现产品名「{prod}」，大脑会瞬间归档为广告并划走。",
                    evidence=opening_text[:100],
                    fix="将产品名后移到第 3 步（共情进入故事后），开头改用熟悉场景 + 信息缺口或反常识冲突开场。",
                )
            )

    for pat in EARLY_AD_PATTERNS_ZH + EARLY_AD_PATTERNS_EN:
        m = re.search(pat, opening_text, re.IGNORECASE)
        if m:
            findings.append(
                Finding(
                    gate="STAY",
                    severity="ERROR",
                    code="EARLY_AD_SPEAK",
                    line=opening_line,
                    message=f"开头检测到典型推销广告话术「{m.group(0)}」。",
                    evidence=opening_text[:100],
                    fix="删掉推销开场白，前 2 秒直接抛出悬念问题、反常识数字或现场冲突画面。",
                )
            )
            break

    # ------------------------------------------------------------------
    # CHECK 2 (STOP / STAY): Opening tension / info-gap signal
    # ------------------------------------------------------------------
    first_15pct = full_body[: max(80, int(len(full_body) * 0.2))]
    has_question_or_contrast = bool(
        re.search(
            r"[？?]|但是|然而|结果|只有|只给|竟然|居然|反而|没收|赌|能不能|敢不敢|"
            r"vs\.?|versus|\d+\s*(?:万|亿|M|K|%|\$|块|元|年|天|小时|分钟|秒|倍|次)",
            first_15pct,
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
                evidence=first_15pct[:100].replace("\n", " "),
                fix="在前 2 句埋下一个悬念问题（信息缺口）或一组强烈反差事实（如 200 播放 vs 200 万播放）。",
            )
        )

    # Short-video first spoken beat pacing check
    if mode == "short-video" and body_lines:
        first_beat_ln, first_beat_txt, _ = body_lines[0]
        first_beat_units = count_words_mixed(first_beat_txt)
        if first_beat_units > 28:
            findings.append(
                Finding(
                    gate="STAY",
                    severity="WARN",
                    code="LONG_VIDEO_HOOK",
                    line=first_beat_ln,
                    message=f"短视频首句偏长（{first_beat_units} 字/词，约需 {first_beat_units / 4.5:.1f} 秒），超过黄金 2 秒抓人窗口。",
                    evidence=first_beat_txt[:80],
                    fix="把首句砍到 12–18 字以内（<= 2.5 秒读完），一刀切出核心悬念和画面定位。",
                )
            )

    # ------------------------------------------------------------------
    # CHECK 3 (STAY): Overused Chinese authority clichés
    # ------------------------------------------------------------------
    early_250 = full_body[:250]
    for cliche in CLICHE_TITLES:
        if cliche.lower() in early_250.lower():
            ln = next((l for l, t, _ in body_lines if cliche.lower() in t.lower()), opening_line)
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
    # CHECK 4 (FEEL): Abstract buzzwords / eyes-closed imagery failures
    # ------------------------------------------------------------------
    sorted_jargon = sorted(ABSTRACT_JARGON, key=len, reverse=True)
    jargon_hits: List[Tuple[int, str, str]] = []
    for ln, txt, _ in body_lines:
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
                message=f"命中 {len(jargon_hits)} 处抽象黑话/AI 味套话（{', '.join(unique_words[:6])}），闭眼听不出画面会直接切断神经耦合。",
                evidence=f"L{jargon_hits[0][0]}: {jargon_hits[0][2]}",
                fix="把每个抽象词替换成具体的人、物、动作和感官细节（闭眼朗读测试：听不出画面就重写）。",
            )
        )

    # ------------------------------------------------------------------
    # CHECK 5 (FINISH): "And Then" vs "But / Therefore" narrative tension
    # ------------------------------------------------------------------
    and_then_lines: List[Tuple[int, str]] = []
    but_therefore_count = 0
    for ln, txt, is_h in body_lines:
        if is_h:
            continue
        for pat in AND_THEN_PATTERNS:
            matches = re.findall(pat, txt, re.IGNORECASE)
            if matches:
                and_then_lines.append((ln, matches[0]))
        for pat in BUT_THEREFORE_PATTERNS:
            but_therefore_count += len(re.findall(pat, txt, re.IGNORECASE))

    and_then_count = len(and_then_lines)
    if and_then_count >= 2 and (but_therefore_count == 0 or and_then_count >= but_therefore_count):
        sample_lines = ", ".join(f"L{ln}({w})" for ln, w in and_then_lines[:5])
        findings.append(
            Finding(
                gate="FINISH",
                severity="ERROR" if and_then_count >= 3 else "WARN",
                code="AND_THEN_DRIFT",
                line=and_then_lines[0][0],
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
    # CHECK 7 (SEND): Upper-Left cheap anxiety warning
    # ------------------------------------------------------------------
    anxiety_hits = []
    for ln, txt, _ in body_lines:
        for phrase in CHEAP_ANXIETY_PHRASES:
            if phrase.lower() in txt.lower():
                anxiety_hits.append((ln, phrase))
    if anxiety_hits:
        findings.append(
            Finding(
                gate="SEND",
                severity="WARN",
                code="CHEAP_ANXIETY_QUADRANT",
                line=anxiety_hits[0][0],
                message=f"检测到廉价焦虑/恐慌诱导词（{', '.join(p for _, p in anxiety_hits[:4])}），属于四象限左上区。",
                evidence=f"L{anxiety_hits[0][0]}: {anxiety_hits[0][1]}",
                fix="若为商业品牌或长期个人 IP，请改用右上象限高能正向情绪（惊喜、幽默、顿悟/敬畏）驱动转发。",
            )
        )

    # Compute deterministic baseline score (100 minus weighted penalties)
    penalty = 0
    for f in findings:
        penalty += 18 if f.severity == "ERROR" else 8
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
            "estimated_spoken_seconds": round(total_units / 4.5, 1),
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
    lines = [
        "=== Addictive Storytelling Deterministic Lint ===",
        f"Status : {status} | Baseline Score: {report['score']}/100 | Mode: {report['mode']}",
        (
            f"Metrics: {m['total_units']} units (~{m['estimated_spoken_seconds']}s spoken) | "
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
    parser = argparse.ArgumentParser(description="Deterministic 5-Gate Addictive Storytelling Linter")
    parser.add_argument("input", help="Path to draft file, or '-' to read from stdin")
    parser.add_argument(
        "--mode",
        choices=["short-video", "longform", "launch"],
        default="short-video",
        help="Target content format (default: short-video)",
    )
    parser.add_argument("--product", type=str, default=None, help="Brand or product name to guard against early hook ad-speak")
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

    report = analyze(raw, mode=args.mode, product=args.product)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(format_human(report))

    if args.strict and not report["ok"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
