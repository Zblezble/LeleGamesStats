# -*- coding: utf-8 -*-
"""Focused tests for native higher-is-better maximum-score detection.

Run: python -X utf8 -m unittest tests.test_max_score -v
The shares below use the real parser formats, including scores immediately
below and above native boundaries and leaderboard tiebreaks.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DISCORD_BOT_TOKEN", "test-token")

import games  # noqa: E402
from parsers import parse_all_games  # noqa: E402


ATOMIXQUEST_MAX = (
    "AtomixQuest 08/12 ⚗️\n"
    "Daily chemistry game — 4 rounds\n\n"
    "🔼 ★★★★★\n"
    "🎯 ★★★★★\n"
    "🔽 ★★★★★\n"
    "❓ ★★★★★\n\n"
    "🏆 Perfect — 20/20 ★\n\n"
    "Play now →\n"
    "https://atomixquest.com/?ref=share"
)
ATOMIXQUEST_NEAR = ATOMIXQUEST_MAX.replace("🔼 ★★★★★", "🔼 ★★★★☆").replace(
    "🏆 Perfect — 20/20 ★", "⭐ Excellent — 19/20 ★"
)


def parsed(text):
    results = parse_all_games(text)
    if len(results) != 1:
        raise AssertionError(f"expected one parsed result, got {results!r}")
    return results[0]


class NativeMaxScoreTests(unittest.TestCase):
    def assertMax(self, text, expected=True):
        result = parsed(text)
        self.assertIs(
            games.is_max_score(result), expected,
            f"{result['game']} {result['puzzle_id']} "
            f"{result['display_score']!r} (rank={result['rank_score']!r})",
        )
        return result

    def test_fixed_native_caps_use_real_shares_near_boundaries(self):
        cases = [
            ("Centumth Nov 3, 2026 - Topic Capital Cities\n"
             "Round 1 recap\nTotal: 490/490", True),
            ("Centumth Nov 3, 2026 - Topic Capital Cities\n"
             "Round 1 recap\nTotal: 489/490", False),
            ("Size It Up\n#98\nScore: 500/500", True),
            ("Size It Up\n#98\nScore: 499/500", False),
            ("www.maptap.gg November 15\n\n"
             "86🎓 88🎉 100🎯 83🌟 80👏\nFinal score: 1,000", True),
            ("www.maptap.gg November 15\n\n"
             "86🎓 88🎉 100🎯 83🌟 80👏\nFinal score: 999", False),
            ("www.maptap.gg November 15\n\n"
             "86🎓 88🎉 100🎯 83🌟 80👏\nFinal score: 1,001", False),
            ("Eraly #46 · I travelled to 1709 AD\n"
             "▰▰▰▰▰▰▰▰▰▰ 700/700\n🟦🟩🟧🟩🟩🟧🟧", True),
            ("Eraly #46 · I travelled to 1709 AD\n"
             "▰▰▰▰▰▰▰▰▰▱ 699/700\n🟦🟩🟧🟩🟩🟧🟧", False),
            ("Eraly #46 · I travelled to 1709 AD\n"
             "▰▰▰▰▰▰▰▰▰▰ 701/700\n🟦🟩🟧🟩🟩🟧🟧", False),
            ("Krillion #137 🦐\n700\n\n🐟🐟🦑🐟🦑🐟🦑", True),
            ("Krillion #137 🦐\n699\n\n🐟🐟🦑🐟🦑🐟🦑", False),
            ("Krillion #137 🦐\n701\n\n🐟🐟🦑🐟🦑🐟🦑", False),
            ("Plain #53 ✈️ 10,000 m\nTop 1% today", True),
            ("Plain #53 ✈️ 9,999 m\nTop 1% today", False),
            (ATOMIXQUEST_MAX, True),
            (ATOMIXQUEST_NEAR, False),
        ]
        for text, expected in cases:
            with self.subTest(expected=expected, text=text.splitlines()[0]):
                self.assertMax(text, expected)

    def test_official_result_denominators_are_the_maximum(self):
        cases = [
            ("Farflung #54 · 400/400 km · Common · Common · Common · Common · Rare",
             True),
            ("Farflung #54 · 399/400 km · Common · Common · Common · Common · Rare",
             False),
            ("Trivmount #40 ⛰️ 12/12", True),
            ("Trivmount #40 ⛰️ 11/12", False),
            ("Trivmount #41 ⛰️ 5/5", True),
            ("History in Order №214 · 6/6", True),
            ("History in Order №214 · 5/6", False),
            ("History in Order №300 · 8/8", True),
            ("I just completed Thursday Thirty Week 33!🧠 30/30 (100%)", True),
            ("I just completed Thursday Thirty Week 33!🧠 29/30 (97%)", False),
            ("songspot · Daily Challenge · Nov 9, 2026\n"
             "3/3 · 1,000 / 2,000 pts", True),
            ("songspot · Daily Challenge · Nov 9, 2026\n"
             "2/3 · 2,000 / 2,000 pts", False),
            ("Songless #431\n"
             "🟩⬜⬜⬜⬜⬜ [Rock]\n"
             "🟩⬜⬜⬜⬜⬜ [Pop]", True),
            ("Songless #431\n"
             "🟩⬜⬜⬜⬜⬜ [Rock]\n"
             "⬜⬜⬜⬜⬜⬜ [Pop]", False),
            ("Majority #64\n☆⭐☆☆⭐\n3/3 majorities · 12% crowd sync", True),
            ("Majority #64\n☆⭐☆☆⭐\n2/3 majorities · 100% crowd sync", False),
        ]
        for text, expected in cases:
            with self.subTest(expected=expected, text=text.splitlines()[0]):
                self.assertMax(text, expected)

    def test_tiebreaks_never_replace_the_primary_score(self):
        # Every one of these is a maximum primary score despite a non-zero
        # leaderboard tiebreak (rarity, crowd %, points, tries, crowd sync).
        max_with_tiebreaks = [
            "Farflung Expedition #50 · 500/500 km · Common · Uncommon · Rare · Elusive · Farflung",
            "Plain #53 ✈️ 10,000 m\nTop 1% today · 🔥 12-day streak",
            "songspot · Daily Challenge · Nov 9, 2026\n"
            "5/5 · 1 / 6,000 pts",
            "Songless #432\n"
            "⬜⬜⬜⬜⬜🟩 [Rock]\n"
            "⬜⬜⬜⬜⬜🟩 [Pop]\n"
            "⬜⬜⬜⬜⬜🟩 [Jazz]\n"
            "⬜⬜⬜⬜⬜🟩 [Soul]\n"
            "⬜⬜⬜⬜⬜🟩 [Folk]",
            "Majority #65\n☆☆⭐⭐☆\n5/5 majorities · 0% crowd sync",
        ]
        for text in max_with_tiebreaks:
            with self.subTest(game=text.splitlines()[0]):
                result = self.assertMax(text, True)
                self.assertNotEqual(result["rank_score"], 0)

        # A maximum crowd/tiebreak value cannot rescue a non-maximum primary.
        self.assertMax(
            "Majority #65\n☆☆⭐⭐☆\n4/5 majorities · 100% crowd sync", False
        )
        self.assertMax(
            "songspot · Daily Challenge · Nov 9, 2026\n"
            "4/5 · 6,000 / 6,000 pts", False
        )
        self.assertMax(
            "Farflung #50 · 499/500 km · Common · Uncommon · Rare · Elusive · Farflung",
            False,
        )

    def test_guesses_crowd_percent_and_chart_axes_are_not_native_caps(self):
        cases = [
            "Wordle 1958 1/6",                         # fewer guesses wins
            "#Worldle #1746 (02.11.2026) 1/6 (100%)",  # attempts + proximity
            "#travle #1419 +0",                        # zero-is-best, not max
            "I cracked Redactle #1672 in 100 guesses!",  # chart default, lower wins
            "roughly · Where from? #306\nWhich country?\n"
            "Me: better than 100% of players\n■■",      # estimated crowd percentile
            "Fermi · No. 135\n0× score",                # lower error wins
            "Chessle №216 · Medium · ✓ 1/6 · 1m 14s",   # attempts, not points
        ]
        for text in cases:
            with self.subTest(game=text.splitlines()[0]):
                self.assertMax(text, False)

    def test_incomplete_malformed_and_over_cap_results_are_rejected(self):
        max_eraly = parsed(
            "Eraly #46 · I travelled to 1709 AD\n"
            "▰▰▰▰▰▰▰▰▰▰ 700/700"
        )
        invalid = [
            None,
            {},
            {"game": "Eraly"},
            {**max_eraly, "solved": 0},
            {**max_eraly, "solved": True},
            {**max_eraly, "game": "Unknown"},
            {**max_eraly, "display_score": "DNF"},
            {**max_eraly, "display_score": "700/701"},
            {**max_eraly, "display_score": "701/700"},
            {"game": "Krillion", "solved": 1, "display_score": "701 pts"},
            {"game": "Maptap", "solved": 1, "display_score": "1,001 pts"},
            {"game": "Plain", "solved": 1, "display_score": "10,001 m"},
            {"game": "Thursday Thirty", "solved": 1,
             "display_score": "20/20 (100%)"},
        ]
        for result in invalid:
            with self.subTest(result=result):
                self.assertFalse(games.is_max_score(result))

    def test_scores_come_from_display_not_puzzle_id_or_rank_tiebreak(self):
        max_eraly = parsed(
            "Eraly #46 · I travelled to 1709 AD\n"
            "▰▰▰▰▰▰▰▰▰▰ 700/700"
        )
        self.assertTrue(games.is_max_score({**max_eraly, "puzzle_id": "#1"}))
        self.assertFalse(games.is_max_score({
            **max_eraly,
            "puzzle_id": "#700",
            "display_score": "699/700",
        }))
        # Rank values may contain arbitrarily small tiebreaks; the native
        # display, not the magnitude of rank_score, determines the maximum.
        self.assertTrue(games.is_max_score({**max_eraly, "rank_score": -700.0042}))


if __name__ == "__main__":
    unittest.main()