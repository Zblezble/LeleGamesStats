# -*- coding: utf-8 -*-
"""Focused regressions for the /activity participation view.

Run: python -X utf8 tests/test_activity.py   (exits 1 on failure)
Uses a throwaway SQLite file, a fixed "today", and an injected registry, so
the suite never touches scores.db and does not depend on the wall clock.
"""
import os
import sqlite3
import sys
import tempfile
import unittest

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
os.environ.setdefault("DISCORD_BOT_TOKEN", "test-token")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config  # noqa: E402
import db  # noqa: E402
import embeds  # noqa: E402

TODAY = "2026-06-10"  # fixed date, so the 30-day window is deterministic


def fresh_db():
    """Point config at a throwaway database with a fixed today; return prior values."""
    fd, path = tempfile.mkstemp(prefix="activity_test_", suffix=".db")
    os.close(fd)
    old_path, old_today = config.DB_PATH, config.today_str
    config.DB_PATH = path
    config.today_str = lambda: TODAY
    db.init_db()
    return old_path, old_today, path


def cleanup(old_path, old_today, path):
    config.DB_PATH, config.today_str = old_path, old_today
    try:
        os.remove(path)
    except OSError:
        pass


def add(board_date, uid, game, puzzle_id="#1"):
    with sqlite3.connect(config.DB_PATH) as conn:
        conn.execute(
            "INSERT INTO scores (board_date, user_id, user_name, game, puzzle_id,"
            " solved, rank_score, display_score, extra_url, ingest_id)"
            " VALUES (?, ?, 'Player', ?, ?, 1, 1.0, 'ok', NULL, NULL)",
            (board_date, uid, game, puzzle_id),
        )


def install_registry(names, disabled=None):
    """Replace the embeds registry snapshot and DISABLED_GAMES; return prior values."""
    old_meta = embeds.ACTIVE_GAME_META
    old_disabled = config.DISABLED_GAMES
    old_icon = embeds.get_game_icon
    embeds.ACTIVE_GAME_META = {name: {"icon": "🧩", "desc": "", "url": ""} for name in names}
    embeds.get_game_icon = lambda name: embeds.ACTIVE_GAME_META.get(name, {}).get("icon", "🧩")
    if disabled is not None:
        config.DISABLED_GAMES = disabled
    return old_meta, old_disabled, old_icon


def restore(old_meta, old_disabled, old_icon):
    embeds.ACTIVE_GAME_META = old_meta
    config.DISABLED_GAMES = old_disabled
    embeds.get_game_icon = old_icon


def participation_lines(embed):
    """Join every Participation field's value back into one line list."""
    lines = []
    for field in embed.fields:
        if field.name == "Participation" or field.name.startswith("Participation ("):
            lines.extend(field.value.split("\n"))
    return lines


def game_order(lines):
    """Extract the game names from rendered participation lines."""
    return [line.split("**")[1] for line in lines]


class ActivityTests(unittest.TestCase):
    def setUp(self):
        self.old_path, self.old_today, self.path = fresh_db()
        # Registry: two played games plus one that stays silent all window.
        (self.old_meta, self.old_disabled,
         self.old_icon) = install_registry(["Globle", "Wordle", "Roughly"])

    def tearDown(self):
        restore(self.old_meta, self.old_disabled, self.old_icon)
        cleanup(self.old_path, self.old_today, self.path)

    def test_counts_players_days_and_results(self):
        add("2026-06-09", 1, "Globle", "#1")
        add("2026-06-09", 2, "Globle", "#1")
        add("2026-06-08", 1, "Globle", "#2")
        add("2026-06-08", 3, "Wordle", "#3")

        embed = embeds.build_activity_embed(days=30)
        lines = participation_lines(embed)

        self.assertIn("🧩 **Globle** · 2 players · 2 days · 3 results", lines)
        self.assertIn("🧩 **Wordle** · 1 player · 1 day · 1 result", lines)
        self.assertEqual(game_order(lines), ["Globle", "Wordle", "Roughly"])

    def test_variants_merge_into_base_game(self):
        add("2026-06-09", 1, "Chessle (Medium)")
        add("2026-06-08", 2, "Chessle (Hard)")

        embed = embeds.build_activity_embed(days=30)
        lines = participation_lines(embed)

        self.assertIn("🧩 **Chessle** · 2 players · 2 days · 2 results", lines)
        self.assertNotIn("Chessle (Medium)", "\n".join(lines))

    def test_ranking_orders_by_players_then_days_then_results_then_name(self):
        # Alpha: most players. Beta and Gamma tie on 2 players; Beta has more
        # days. Delta and Echo tie on every count; the name breaks the tie.
        add("2026-06-09", 1, "Alpha")
        add("2026-06-09", 2, "Alpha")
        add("2026-06-08", 3, "Alpha")
        add("2026-06-09", 1, "Beta")
        add("2026-06-08", 1, "Beta")
        add("2026-06-07", 2, "Beta")
        add("2026-06-09", 1, "Gamma")
        add("2026-06-08", 2, "Gamma")
        add("2026-06-09", 1, "Delta")
        add("2026-06-09", 2, "Echo")

        old_meta, old_disabled, old_icon = install_registry(
            ["Alpha", "Beta", "Gamma", "Delta", "Echo", "Silent"])
        try:
            embed = embeds.build_activity_embed(days=30)
            self.assertEqual(
                game_order(participation_lines(embed)),
                ["Alpha", "Beta", "Gamma", "Delta", "Echo", "Silent"])
        finally:
            restore(old_meta, old_disabled, old_icon)

    def test_zero_play_registry_games_rank_last(self):
        add("2026-06-09", 1, "Globle")

        embed = embeds.build_activity_embed(days=30)
        lines = participation_lines(embed)

        self.assertEqual(game_order(lines), ["Globle", "Roughly", "Wordle"])
        self.assertIn("🧩 **Roughly** · 0 players · 0 days · 0 results", lines)

    def test_disabled_games_are_excluded_even_with_recent_rows(self):
        add("2026-06-09", 1, "Wordle")
        add("2026-06-09", 2, "Globle")

        # Production's ACTIVE_GAME_META snapshot already omits disabled games.
        old_meta, old_disabled, old_icon = install_registry(
            ["Globle"], disabled={"wordle"})
        try:
            embed = embeds.build_activity_embed(days=30)
            lines = participation_lines(embed)
            self.assertNotIn("Wordle", game_order(lines))
            self.assertIn("🧩 **Globle** · 1 player · 1 day · 1 result", lines)
        finally:
            restore(old_meta, old_disabled, old_icon)

    def test_window_excludes_results_older_than_thirty_days(self):
        add("2026-05-11", 1, "Globle")  # 30 days before TODAY, one day too old
        add("2026-05-12", 2, "Wordle")  # first day of the inclusive window

        embed = embeds.build_activity_embed(days=30)
        lines = participation_lines(embed)

        self.assertIn("🧩 **Wordle** · 1 player · 1 day · 1 result", lines)
        self.assertIn("🧩 **Globle** · 0 players · 0 days · 0 results", lines)

    def test_no_eligible_results_returns_none(self):
        self.assertIsNone(embeds.build_activity_embed(days=30))

    def test_all_disabled_results_return_none(self):
        add("2026-06-09", 1, "Wordle")
        old_meta, old_disabled, old_icon = install_registry(
            ["Globle", "Wordle"], disabled={"wordle"})
        try:
            self.assertIsNone(embeds.build_activity_embed(days=30))
        finally:
            restore(old_meta, old_disabled, old_icon)

    def test_embed_carries_window_dates_and_participation_field(self):
        add("2026-06-09", 1, "Globle")

        embed = embeds.build_activity_embed(days=30)
        self.assertEqual(embed.title, "📊 Game activity · last 30 days")
        self.assertEqual(embed.description, "2026-05-12 to 2026-06-10 (inclusive)")
        self.assertTrue(
            any(field.name == "Participation" for field in embed.fields))


if __name__ == "__main__":
    unittest.main()
