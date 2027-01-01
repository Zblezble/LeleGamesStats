# -*- coding: utf-8 -*-
"""Focused tests for the optional daily rotation of rotation-pool games.

Run: python -X utf8 -m unittest tests.test_rotation -v
Covers the deterministic round-robin pick, ingest gating on and off the
rotation day, DISABLED_GAMES precedence, the 🎲 notes on the daily board and
in /missing and /games, and the ephemeral /rotation schedule. The feature
stays off unless DAILY_ROTATION_ENABLED is set.
"""
import asyncio
import os
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DISCORD_BOT_TOKEN", "test-token")

import commands  # noqa: E402
import config  # noqa: E402
import db  # noqa: E402
import embeds  # noqa: E402
import games  # noqa: E402
from parsers import parse_all_games  # noqa: E402

CHECKLIST_DATE = "2025-06-10"  # fixed Tuesday, far from the real wall clock


class FakeResponse:
    def __init__(self):
        self.calls = []

    async def send_message(self, *args, **kwargs):
        if args:
            kwargs["content"] = args[0]
        self.calls.append(kwargs)


class FakeInteraction:
    def __init__(self):
        self.response = FakeResponse()


def rotated_on(date_text: str, pool: list[str]) -> str:
    """The game the deterministic round-robin assigns to date_text."""
    with patch.object(config, "DAILY_ROTATION_ENABLED", True), \
            patch.object(config, "ROTATION_GAMES", list(pool)):
        return games.daily_rotation_game(date_text)


class RotationPickTests(unittest.TestCase):
    def setUp(self):
        self.saved = (config.DAILY_ROTATION_ENABLED, config.ROTATION_GAMES,
                      config.DISABLED_GAMES)
        config.DAILY_ROTATION_ENABLED = True
        config.ROTATION_GAMES = ["Centumth", "Songspot", "Trivmount"]
        config.DISABLED_GAMES = set()

    def tearDown(self):
        (config.DAILY_ROTATION_ENABLED, config.ROTATION_GAMES,
         config.DISABLED_GAMES) = self.saved

    def test_feature_off_changes_nothing(self):
        config.DAILY_ROTATION_ENABLED = False
        self.assertIsNone(games.daily_rotation_game())
        self.assertTrue(games.is_game_enabled("Centumth"))

    def test_empty_pool_changes_nothing(self):
        config.ROTATION_GAMES = []
        self.assertIsNone(games.daily_rotation_game())
        self.assertTrue(games.is_game_enabled("Centumth"))

    def test_pick_is_deterministic_per_date(self):
        self.assertEqual(games.daily_rotation_game("2026-07-01"),
                         games.daily_rotation_game("2026-07-01"))

    def test_future_dated_addition_does_not_change_current_day(self):
        today, tomorrow = "2026-12-31", "2027-01-01"
        old_pool = ["Centumth", "Songspot", "Trivmount"]
        config.ROTATION_GAMES = list(old_pool)
        before = games.daily_rotation_game(today)
        watched = [*old_pool, "Hopwink"]
        enabled_before = {
            name: games.is_game_enabled(name, today) for name in watched
        }

        # Schedule Hopwink for tomorrow. Today's active pool, pick, and ingest
        # gating must be identical to the old configuration.
        config.ROTATION_GAMES = [*old_pool, f"Hopwink@{tomorrow}"]
        self.assertEqual(games.rotation_pool(today), old_pool)
        self.assertEqual(games.rotation_pool(), [*old_pool, "Hopwink"])
        self.assertEqual(games.rotation_pool(tomorrow), [*old_pool, "Hopwink"])
        self.assertEqual(games.daily_rotation_game(today), before)
        for name in watched:
            self.assertEqual(
                games.is_game_enabled(name, today), enabled_before[name], name
            )

        # The new game joins the normal no-repeat cycle on its start date.
        picks = [
            games.daily_rotation_game(f"2027-01-{day:02d}")
            for day in range(1, 6)
        ]
        self.assertIn("Hopwink", picks)

    def test_future_start_date_is_inclusive_and_invalid_dates_are_skipped(self):
        config.ROTATION_GAMES = ["Hopwink@2027-01-01"]
        self.assertEqual(games.rotation_pool("2026-12-31"), [])
        self.assertIsNone(games.daily_rotation_game("2026-12-31"))
        self.assertEqual(games.rotation_pool("2027-01-01"), ["Hopwink"])
        self.assertEqual(games.daily_rotation_game("2027-01-01"), "Hopwink")

        config.ROTATION_GAMES = ["Centumth", "Hopwink@not-a-date"]
        self.assertEqual(games.rotation_pool(), ["Centumth"])

    def test_round_robin_covers_each_game_once_per_cycle(self):
        pool = ["Centumth", "Songspot", "Trivmount"]
        picks = [rotated_on(f"2026-07-{day:02d}", pool) for day in (1, 2, 3)]
        self.assertEqual(sorted(picks), sorted(pool), picks)
        again = [rotated_on(f"2026-07-{day:02d}", pool) for day in (1, 2, 3)]
        self.assertEqual(picks, again)  # stable across restarts

    def test_no_consecutive_repeats_across_cycle_boundaries(self):
        pool = ["Centumth", "Songspot", "Trivmount", "Krillion"]
        picks = [rotated_on(f"2027-01-{day:02d}", pool) for day in range(1, 9)]
        for previous, current in zip(picks, picks[1:]):
            self.assertNotEqual(previous, current, (previous, current))

    def test_unknown_entries_are_skipped(self):
        config.ROTATION_GAMES = ["Centumth", "Bogus Game"]
        self.assertEqual(games.rotation_pool(), ["Centumth"])
        self.assertEqual(games.daily_rotation_game("2026-07-01"), "Centumth")

    def test_disabled_games_never_rotate(self):
        config.DISABLED_GAMES = {"centumth"}
        self.assertNotIn("Centumth", games.rotation_pool())
        self.assertFalse(games.is_game_enabled("Centumth"))


class RotationGatingTests(unittest.TestCase):
    def setUp(self):
        self.saved = (config.DAILY_ROTATION_ENABLED, config.ROTATION_GAMES,
                      config.DISABLED_GAMES, config.today_str)
        config.DAILY_ROTATION_ENABLED = True
        config.ROTATION_GAMES = ["Magnitudle", "Songspot"]
        config.DISABLED_GAMES = set()

    def tearDown(self):
        (config.DAILY_ROTATION_ENABLED, config.ROTATION_GAMES,
         config.DISABLED_GAMES, config.today_str) = self.saved

    def test_only_the_rotated_game_is_enabled_that_day(self):
        for day in ("2026-07-01", "2026-07-02"):
            config.today_str = lambda day=day: day
            pick = games.daily_rotation_game(day)
            others = [name for name in ("Magnitudle", "Songspot") if name != pick]
            self.assertTrue(games.is_game_enabled(pick), (day, pick))
            for other in others:
                self.assertFalse(games.is_game_enabled(other), (day, other))

    def test_mode_suffix_follows_its_base_game(self):
        magnitudle_day = next(day for day in (f"2026-07-{d:02d}" for d in range(1, 5))
                              if games.daily_rotation_game(day) == "Magnitudle")
        off_day = next(day for day in (f"2026-07-{d:02d}" for d in range(1, 5))
                       if games.daily_rotation_game(day) != "Magnitudle")
        config.today_str = lambda: magnitudle_day
        self.assertTrue(games.is_game_enabled("Magnitudle (Size It Up)"))
        config.today_str = lambda: off_day
        self.assertFalse(games.is_game_enabled("Magnitudle (Size It Up)"))

    def test_off_day_shares_are_ignored_like_disabled_games(self):
        share = "Size It Up\n#98\nScore: 230/500"
        magnitudle_day = next(day for day in (f"2026-07-{d:02d}" for d in range(1, 5))
                              if games.daily_rotation_game(day) == "Magnitudle")
        off_day = next(day for day in (f"2026-07-{d:02d}" for d in range(1, 5))
                       if games.daily_rotation_game(day) != "Magnitudle")
        config.today_str = lambda: magnitudle_day
        self.assertEqual([r["game"] for r in parse_all_games(share)], ["Magnitudle (Size It Up)"])
        config.today_str = lambda: off_day
        self.assertEqual(parse_all_games(share), [])

    def test_non_pool_games_always_parse(self):
        config.today_str = lambda: "2026-07-01"
        self.assertTrue(games.is_game_enabled("Wordle"))
        self.assertEqual([r["game"] for r in parse_all_games("Wordle 1958 3/6")], ["Wordle"])

    def test_explicit_board_date_wins_over_the_current_clock(self):
        # Regression: the ingest path must gate on the board date it already
        # assigned, not re-read the clock (a midnight rollover could otherwise
        # accept/reject a different rotation game than the one stored/checked).
        config.ROTATION_GAMES = [
            "Shrimply", "Shellennium", "Wormillion", "City2City",
        ]
        city_day = next(day for day in (f"2026-07-{d:02d}" for d in range(1, 9))
                        if games.daily_rotation_game(day) == "City2City")
        off_day = next(day for day in (f"2026-07-{d:02d}" for d in range(1, 9))
                       if games.daily_rotation_game(day) != "City2City")
        share = (
            "City2City 79\nGuam to Athens\n🟥🟨🟥🟨🟩\n"
            "24h 45m (fastest 20h 05m), 3 flights\n"
            "Can you beat my time?\n"
            "https://city2city.goldfishwatercooler.com/?s"
        )
        # Simulate the clock moving to the other rotation day after the
        # handler captured board_date.
        config.today_str = lambda: off_day
        self.assertTrue(games.is_game_enabled("City2City", board_date=city_day))
        self.assertFalse(games.is_game_enabled("City2City", board_date=off_day))
        self.assertEqual(
            [r["game"] for r in parse_all_games(share, board_date=city_day)],
            ["City2City"],
        )
        self.assertEqual(parse_all_games(share, board_date=off_day), [])


class RotationSurfacesTests(unittest.TestCase):
    def setUp(self):
        self.saved = (config.DAILY_ROTATION_ENABLED, config.ROTATION_GAMES,
                      config.DISABLED_GAMES, config.DB_PATH, config.today_str)
        config.DAILY_ROTATION_ENABLED = True
        config.ROTATION_GAMES = ["Maptap", "Wordle"]
        config.DISABLED_GAMES = set()

    def tearDown(self):
        (config.DAILY_ROTATION_ENABLED, config.ROTATION_GAMES,
         config.DISABLED_GAMES, config.DB_PATH, config.today_str) = self.saved

    def test_catalog_line_notes(self):
        meta = {"icon": "🎲", "desc": "daily puzzle", "url": "https://example.com"}
        pool = {"Maptap", "Wordle"}
        self.assertEqual(
            commands._catalog_line("Maptap", meta, "Maptap", pool),
            "🎲 **Maptap** · daily puzzle · [play](https://example.com) · 🎲 today's rotation",
        )
        self.assertEqual(
            commands._catalog_line("Wordle", meta, "Maptap", pool),
            "🎲 **Wordle** · daily puzzle · [play](https://example.com) · 🎲 daily rotation",
        )
        self.assertEqual(
            commands._catalog_line("Eraly", meta, "Maptap", pool),
            "🎲 **Eraly** · daily puzzle · [play](https://example.com)",
        )

    def test_checklist_lists_only_the_rotated_pool_game(self):
        fd, path = tempfile.mkstemp(prefix="rotation_test_", suffix=".db")
        os.close(fd)
        config.DB_PATH = path
        db.init_db()
        config.today_str = lambda: CHECKLIST_DATE
        saved_meta, saved_available = embeds.ACTIVE_GAME_META, embeds.game_available_on
        embeds.ACTIVE_GAME_META = {
            "Maptap": {"icon": "📍", "desc": "", "url": "https://maptap.gg/"},
            "Wordle": {"icon": "🟩", "desc": "", "url": "https://www.nytimes.com/games/wordle"},
            "Eraly": {"icon": "⏳", "desc": "", "url": "https://eraly.io"},
        }
        embeds.game_available_on = lambda _name, _weekday: True
        try:
            pick = games.daily_rotation_game(CHECKLIST_DATE)
            self.assertIsNotNone(pick)
            embed = embeds.build_missing_embed(user_id=1)
            text = "\n".join(field.value or "" for field in embed.fields)
            pool_other = next(name for name in ("Maptap", "Wordle") if name != pick)
            self.assertIn(f"**{pick}**", text)
            self.assertIn(" · 🎲 daily rotation", text)
            self.assertNotIn(f"**{pool_other}**", text)
            self.assertIn("**Eraly**", text)  # non-pool games keep their slot
        finally:
            embeds.ACTIVE_GAME_META, embeds.game_available_on = saved_meta, saved_available
            config.DB_PATH, config.today_str = self.saved[3], self.saved[4]
            try:
                os.remove(path)
            except OSError:
                pass

    def test_daily_board_marks_only_the_rotated_game(self):
        fd, path = tempfile.mkstemp(prefix="rotation_test_", suffix=".db")
        os.close(fd)
        config.DB_PATH = path
        db.init_db()
        try:
            pick = games.daily_rotation_game(CHECKLIST_DATE)
            self.assertIsNotNone(pick)
            with sqlite3.connect(path) as conn:
                conn.executemany(
                    "INSERT INTO scores"
                    " (board_date, user_id, user_name, game, puzzle_id, solved,"
                    "  rank_score, display_score) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    [
                        (CHECKLIST_DATE, 1, "Alice", pick, "#1", 1, -1.0, "1/1"),
                        (CHECKLIST_DATE, 2, "Bob", "Eraly", "#2", 1, -1.0, "700/700"),
                    ],
                )
                conn.commit()

            embed = embeds.build_daily_embed(CHECKLIST_DATE)
            names = [field.name or "" for field in embed.fields]
            rotated_name = next(name for name in names if pick in name)
            self.assertEqual(
                rotated_name,
                f"{games.get_game_icon(pick)} {pick} #1 · 🎲 daily rotation",
            )
            eraly_name = next(name for name in names if "Eraly" in name)
            self.assertNotIn("🎲", eraly_name)
        finally:
            config.DB_PATH = self.saved[3]
            try:
                os.remove(path)
            except OSError:
                pass

    def test_daily_board_rotation_marker_follows_mode_suffix(self):
        config.ROTATION_GAMES = ["Magnitudle"]
        fd, path = tempfile.mkstemp(prefix="rotation_test_", suffix=".db")
        os.close(fd)
        config.DB_PATH = path
        db.init_db()
        try:
            with sqlite3.connect(path) as conn:
                conn.execute(
                    "INSERT INTO scores"
                    " (board_date, user_id, user_name, game, puzzle_id, solved,"
                    "  rank_score, display_score) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (CHECKLIST_DATE, 1, "Alice", "Magnitudle (Size It Up)",
                     "#98", 1, -500.0, "500/500"),
                )
                conn.commit()

            embed = embeds.build_daily_embed(CHECKLIST_DATE)
            field = next(field for field in embed.fields
                         if "Magnitudle" in (field.name or ""))
            self.assertEqual(
                field.name,
                "📐 Magnitudle (Size It Up) #98 · 🎲 daily rotation",
            )
        finally:
            config.DB_PATH = self.saved[3]
            try:
                os.remove(path)
            except OSError:
                pass

    def test_checklist_without_the_feature_is_unchanged(self):
        fd, path = tempfile.mkstemp(prefix="rotation_test_", suffix=".db")
        os.close(fd)
        config.DB_PATH = path
        db.init_db()
        config.today_str = lambda: CHECKLIST_DATE
        config.DAILY_ROTATION_ENABLED = False
        saved_meta, saved_available = embeds.ACTIVE_GAME_META, embeds.game_available_on
        embeds.ACTIVE_GAME_META = {
            "Maptap": {"icon": "📍", "desc": "", "url": "https://maptap.gg/"},
            "Wordle": {"icon": "🟩", "desc": "", "url": "https://www.nytimes.com/games/wordle"},
        }
        embeds.game_available_on = lambda _name, _weekday: True
        try:
            embed = embeds.build_missing_embed(user_id=1)
            text = "\n".join(field.value or "" for field in embed.fields)
            self.assertIn("**Maptap**", text)
            self.assertIn("**Wordle**", text)
            self.assertNotIn("🎲", text)
        finally:
            embeds.ACTIVE_GAME_META, embeds.game_available_on = saved_meta, saved_available
            config.DB_PATH, config.today_str = self.saved[3], self.saved[4]
            try:
                os.remove(path)
            except OSError:
                pass


class RotationCommandTests(unittest.TestCase):
    def setUp(self):
        self.saved = (config.DAILY_ROTATION_ENABLED, config.ROTATION_GAMES,
                      config.DISABLED_GAMES, config.today_str)
        config.DAILY_ROTATION_ENABLED = True
        config.ROTATION_GAMES = ["Maptap", "Wordle"]
        config.DISABLED_GAMES = set()
        config.today_str = lambda: CHECKLIST_DATE

    def tearDown(self):
        (config.DAILY_ROTATION_ENABLED, config.ROTATION_GAMES,
         config.DISABLED_GAMES, config.today_str) = self.saved

    def test_rotation_command_is_ephemeral_and_lists_schedule(self):
        interaction = FakeInteraction()
        asyncio.run(commands.rotation(interaction))
        self.assertEqual(len(interaction.response.calls), 1)
        call = interaction.response.calls[0]
        self.assertTrue(call["ephemeral"])
        embed = call["embed"]
        self.assertIn("Daily rotation", embed.title)
        lines = embed.description.splitlines()
        self.assertEqual(
            len(lines),
            max(commands.ROTATION_PREVIEW_DAYS, len(config.ROTATION_GAMES)),
        )
        today_game = games.daily_rotation_game(CHECKLIST_DATE)
        self.assertIn("Today", lines[0])
        self.assertIn(today_game, lines[0])
        self.assertIn(games.get_game_icon(today_game), lines[0])
        self.assertIn("Tomorrow", lines[1])
        self.assertIn(games.daily_rotation_game("2025-06-11"), lines[1])
        self.assertIn("2 games in the pool", embed.footer.text)

    def test_rotation_command_does_not_label_a_future_start_as_today(self):
        config.ROTATION_GAMES = ["Maptap@2025-06-12"]
        interaction = FakeInteraction()
        asyncio.run(commands.rotation(interaction))
        embed = interaction.response.calls[0]["embed"]
        first = embed.description.splitlines()[0]
        self.assertIn("Maptap", first)
        self.assertNotIn("Today", first)
        self.assertNotIn("Tomorrow", first)

    def test_rotation_command_handles_disabled_or_empty_pool(self):
        config.DAILY_ROTATION_ENABLED = False
        interaction = FakeInteraction()
        asyncio.run(commands.rotation(interaction))
        call = interaction.response.calls[0]
        self.assertTrue(call["ephemeral"])
        self.assertIn("disabled", call["content"].lower())

        config.DAILY_ROTATION_ENABLED = True
        config.ROTATION_GAMES = []
        interaction = FakeInteraction()
        asyncio.run(commands.rotation(interaction))
        call = interaction.response.calls[0]
        self.assertTrue(call["ephemeral"])
        self.assertIn("no valid games", call["content"])


if __name__ == "__main__":
    unittest.main()
