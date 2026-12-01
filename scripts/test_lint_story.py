#!/usr/bin/env python3
"""Regression test suite for scripts/lint_story.py (v1.1).

Guards against every edge case discovered during cold-start subagent evaluation.
Run with: python3 scripts/test_lint_story.py
"""

from __future__ import annotations

import unittest
from lint_story import analyze


class TestLintStoryV11(unittest.TestCase):
    def test_h1_title_is_audited_in_longform(self) -> None:
        draft = (
            "# 今天给大家介绍 CodePilot！前大厂总监深度赋能全链路，99%的人都被淘汰\n\n"
            "周五晚上十一点半，工位上冷掉的外卖盒还没动，但是我找到了办法，所以七点就下班了。\n"
        )
        rep = analyze(draft, mode="longform", product="CodePilot")
        codes = {f["code"] for f in rep["findings"]}
        self.assertFalse(rep["ok"])
        self.assertIn("PRODUCT_IN_HOOK", codes)
        self.assertIn("EARLY_AD_SPEAK", codes)
        self.assertIn("CLICHE_AUTHORITY", codes)
        self.assertIn("ABSTRACT_JARGON_SLOP", codes)
        self.assertIn("CHEAP_ANXIETY_QUADRANT", codes)

    def test_storyboard_annotations_cannot_bypass_hook_gates(self) -> None:
        draft = (
            "[0:00-0:03] [画面：深夜 23:41 剪辑台，Mac 红色弹窗，进度条卡死在 99%，微信弹窗催交片]\n"
            "旁白：今天给大家介绍一款革命性的工具 DiskSweeper！\n"
        )
        rep = analyze(draft, mode="short-video", product="DiskSweeper")
        codes = {f["code"] for f in rep["findings"]}
        self.assertFalse(rep["ok"])
        self.assertIn("PRODUCT_IN_HOOK", codes)
        self.assertIn("EARLY_AD_SPEAK", codes)
        # Stage direction stripped, so spoken hook units come strictly from line 2
        self.assertLess(rep["metrics"]["total_units"], 30)

    def test_srt_timecodes_and_indices_stripped(self) -> None:
        srt = (
            "1\n"
            "00:00:00,000 --> 00:00:02,000\n"
            "导出卡 99%，硬盘只剩 612MB。\n\n"
            "2\n"
            "00:00:02,000 --> 00:00:05,000\n"
            "但是我一条素材不删，所以 90 秒抠出了 400G。\n"
        )
        rep = analyze(srt, mode="short-video", product="DiskSweeper")
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["score"], 100)
        self.assertEqual(rep["metrics"]["but_therefore_count"], 2)
        self.assertLess(rep["metrics"]["estimated_spoken_seconds"], 10.0)

    def test_symmetric_connector_counting_no_double_count(self) -> None:
        draft = (
            "导出卡 99%，硬盘只剩 612MB。\n"
            "但我一条素材不删，但是系统数据不让删，所以我写了脚本。\n"
            "测试结果非常稳定，机器也慢慢冷却下来。\n"
        )
        rep = analyze(draft, mode="short-video")
        # Exact turns: 但(我)=1, 但是=1, 所以=1 => total 3 (NOT 4, and '测试结果'/'冷却' ignored)
        self.assertEqual(rep["metrics"]["but_therefore_count"], 3)

        list_draft = "今天去了公园。\n然后吃饭，然后散步，然后回家。\n"
        rep2 = analyze(list_draft, mode="short-video")
        # 3 occurrences of '然后' on the same line must count as 3, not 1
        self.assertEqual(rep2["metrics"]["and_then_count"], 3)
        codes = {f["code"] for f in rep2["findings"]}
        self.assertIn("AND_THEN_DRIFT", codes)

    def test_bio_years_experience_does_not_spoof_opening_gap(self) -> None:
        draft = "作为一名拥有 12 年经验的前大厂总监，我想聊聊团队管理的方法和思考，欢迎大家一起交流探讨。"
        rep = analyze(draft, mode="longform")
        codes = {f["code"] for f in rep["findings"]}
        self.assertIn("WEAK_OPENING_GAP", codes)
        self.assertIn("CLICHE_AUTHORITY", codes)

    def test_precise_opening_window_no_false_positive_late_product(self) -> None:
        # Product appears well past the 65-unit opening window in a single long paragraph
        filler = "周五晚上十一点半工位冷外卖还没动我们试过手工排查各种问题折腾了整整两个小时始终找不出线上超时根因直到最后大家快放弃的时候才换了新思路"
        draft = f"{filler}，于是我们切进了 CodePilot 来做强制单测安检，结果周五七点准时下班。"
        rep = analyze(draft, mode="longform", product="CodePilot")
        codes = {f["code"] for f in rep["findings"]}
        self.assertNotIn("PRODUCT_IN_HOOK", codes)

    def test_max_seconds_guardrail_and_hook_length_thresholds(self) -> None:
        long_hook = "今天深夜十一点四十一度我坐在电脑面前看着进度条卡在九十九彻底崩溃但是后来居然解决了"
        rep_hook = analyze(long_hook, mode="short-video")
        hook_findings = [f for f in rep_hook["findings"] if f["code"] == "LONG_VIDEO_HOOK"]
        self.assertEqual(len(hook_findings), 1)
        self.assertEqual(hook_findings[0]["severity"], "ERROR")  # > 28 units => ERROR

        long_script = ("导出卡 99%，硬盘剩 612MB。\n\n" + "但是我没放弃，所以继续排查。\n\n" * 30)
        rep_dur = analyze(long_script, mode="short-video", max_seconds=60)
        codes = {f["code"] for f in rep_dur["findings"]}
        self.assertIn("EXCEEDS_MAX_SECONDS", codes)

    def test_clean_disksweeper_script_scores_100(self) -> None:
        script = (
            "导出卡 99%，硬盘只剩 612MB。\n\n"
            "离零点交片剩 19 分钟，但我一条素材不删，看我怎么现场抠出 400G。\n\n"
            "点开存储，但是 230G 灰色“系统数据”压根不让删；偏偏剩下 147 个 4K 工程，删一条明天就重拍。\n\n"
            "所以我把老工程拖去墙角蓝灯 NAS，结果 180G 传到一半断连报错，表已跳到 23:51。\n\n"
            "直到我切进终端，敲下上周写的命令行工具 DiskSweeper。\n\n"
            "它没动成片，反而掀出 178G 隐藏渲染缓存，所以 90 秒全扫空，顺手把旧 4K 工程无损搬进角落 NAS。\n\n"
            "结果 23:55 空间飙回 418G，进度条叮一声冲到 100%，准时交片，合盖睡觉。\n\n"
            "苹果加 1T 收你三千，其实空位就在角落硬盘盒里——发给你那个硬盘天天飘红的朋友。\n"
        )
        rep = analyze(script, mode="short-video", product="DiskSweeper", max_seconds=60)
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["score"], 100)
        self.assertEqual(rep["metrics"]["and_then_count"], 0)
        self.assertEqual(rep["metrics"]["jargon_hits"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
