# -*- coding: utf-8 -*-
"""Focused tests for the curated difficult-game perfect-score GIF.

Run: python -X utf8 -m unittest tests.test_max_score -v
The shares below use the real parser formats, including scores immediately
below and above native boundaries, excluded easy games, and tiebreaks.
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

WONDERHOP_MAX = (
    "Wonderhop #88 · 2800/2800\n"
    "☁️ 🟨🟨🟨⭐🟨⭐🟧 700\n"
    "🌊 🟨🟧🟩🟧🟩🟩⭐ 700\n"
    "⏳ 🟨🟧🟨🟨⭐🟨🟩 700\n"
    "🔮 🟨🟨⬜⬜🟨🟨🟨 700\n"
    "Rarest answer: 0.02% 🤯\n"
    "🔥 3 · 📖 Notebook 1/23\n"
    "Can you beat it? https://wonderhop.io/d/en/88C700A700P700F700/c-copie"
)


def parsed(text):
    results = parse_all_games(text)
    if len(results) != 1:
        raise AssertionError(f"expected one parsed result, got {results!r}")
    return results[0]


class PerfectScoreTests(unittest.TestCase):
    def assertMax(self, text, expected=True):
        result = parsed(text)
        self.assertIs(
            games.is_max_score(result), expected,
            f"{result['game']} {result['puzzle_id']} "
            f"{result['display_score']!r} (rank={result['rank_score']!r})",
        )
        return result

    def test_only_approved_games_with_fixed_native_caps_qualify(self):
        cases = [
            ("Size It Up\n#98\nScore: 500/500", True),
            ("Size It Up\n#98\nScore: 499/500", False),
            ("Size It Up\n#98\nScore: 501/500", False),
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
        ]
        for text, expected in cases:
            with self.subTest(expected=expected, text=text.splitlines()[0]):
                self.assertMax(text, expected)

    def test_farflung_requires_its_fixed_500_km_maximum(self):
        cases = [
            ("Farflung Expedition #50 · 500/500 km · Common · Uncommon · Rare · Elusive · Farflung",
             True),
            ("Farflung Expedition #50 · 499/500 km · Common · Uncommon · Rare · Elusive · Farflung",
             False),
            ("Farflung Expedition #50 · 501/500 km · Common · Uncommon · Rare · Elusive · Farflung",
             False),
            ("Farflung #54 · 400/400 km · Common · Common · Common · Common · Rare",
             False),
        ]
        for text, expected in cases:
            with self.subTest(expected=expected, text=text.splitlines()[0]):
                self.assertMax(text, expected)

    def test_wonderhop_requires_its_fixed_2800_total(self):
        perfect = self.assertMax(WONDERHOP_MAX, True)
        self.assertMax(WONDERHOP_MAX.replace("2800/2800", "2799/2800"), False)
        self.assertMax(WONDERHOP_MAX.replace("0.02%", "99%"), True)
        self.assertMax(WONDERHOP_MAX.replace("0.02%", "0%"), True)
        # The native total, not the rarity tiebreak embedded in rank_score,
        # controls the GIF decision.
        self.assertTrue(games.is_max_score({**perfect, "rank_score": -2800.0042}))
        for display in ("2799/2800 · rarest 0%", "2801/2800 · rarest 0%",
                        "2800/2700 · rarest 0%"):
            with self.subTest(display=display):
                self.assertFalse(games.is_max_score({
                    **perfect, "display_score": display,
                }))

    def test_easy_or_unapproved_perfect_scores_do_not_qualify(self):
        cases = [
            ATOMIXQUEST_MAX,
            "Centumth Nov 3, 2026 - Topic Capital Cities\n"
            "Round 1 recap\nTotal: 490/490",
            "History in Order №214 · 6/6",
            "History in Order №300 · 8/8",
            "Krillion #137 🦐\n700\n\n🐟🐟🦑🐟🦑🐟🦑",
            "Majority #64\n☆⭐☆☆⭐\n3/3 majorities · 12% crowd sync",
            "Plain #53 ✈️ 7,000 m\nTop 10% today",
            "Plain #53 ✈️ 10,000 m\nTop 1% today",
            "Songless #431\n"
            "🟩⬜⬜⬜⬜⬜ [Rock]\n"
            "🟩⬜⬜⬜⬜⬜ [Pop]",
            "songspot · Daily Challenge · Nov 9, 2026\n"
            "3/3 · 2,000 / 2,000 pts",
            "I just completed Thursday Thirty Week 33!🧠 30/30 (100%)",
            "Trivmount #40 ⛰️ 12/12",
            "Trivmount #41 ⛰️ 5/5",
        ]
        for text in cases:
            with self.subTest(game=text.splitlines()[0]):
                self.assertMax(text, False)

    def test_farflung_tiebreak_cannot_replace_the_primary_score(self):
        result = self.assertMax(
            "Farflung Expedition #50 · 500/500 km · Common · Uncommon · Rare · Elusive · Farflung",
            True,
        )
        self.assertNotEqual(result["rank_score"], 0)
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