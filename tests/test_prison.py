# -*- coding: utf-8 -*-
"""Prison mode regression: keeps placements, zeroes daily points, idempotence and off switch."""
import asyncio
import os
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DISCORD_BOT_TOKEN", "test-token")

import config
import db
import embeds
import games
import handlers
import main


class MessageStub:
    def __init__(self, mid):
        self.id = mid
    async def pin(self): pass
    async def unpin(self): pass
    async def edit(self, **kwargs): pass


class Channel:
    def __init__(self):
        self.id, self.sent = 42, []
        self.files = []
    async def send(self, content=None, embed=None, file=None):
        self.sent.append(embed or content)
        if file:
            self.files.append(file.filename)
        return MessageStub(len(self.sent))
    async def fetch_message(self, mid):
        return MessageStub(mid)


class Author:
    def __init__(self, uid, name):
        self.id, self.display_name, self.bot = uid, name, False


class Message:
    def __init__(self, uid, name, text, channel):
        self.author = Author(uid, name)
        self.content, self.channel = text, channel
        self.guild = object()
    async def delete(self): pass


def ingest(channel, uid, name, text):
    event = main.bot.extra_events["on_message"][0]
    with patch.object(handlers, "_meme_gif", return_value=b"GIF89a"):
        asyncio.run(event(Message(uid, name, text, channel)))


def fresh_db():
    with tempfile.NamedTemporaryFile(prefix="prison_test_", suffix=".db", delete=False) as f:
        config.DB_PATH = f.name
    db.init_db()


def test_prison_confiscates_only_prisoners_points():
    fresh_db()
    config.PRISON_ENABLED = True
    ch = Channel()
    ingest(ch, 1, "Lucky", "Animal #1190\nI figured it out in 1 guesses!")
    assert db.jailed_users(config.today_str()) == {1: "Lucky"}
    ingest(ch, 2, "RivalA", "Wordle 1958 4/6")
    ingest(ch, 3, "RivalB", "Wordle 1958 3/6")

    points, _ = embeds.compute_daily_points(config.today_str())
    assert points[1] == 0.0, "prison loses that date's points"
    assert points[2] == 2 and points[3] == 3, "non-prisoners keep their podium points unchanged"
    assert embeds.placement_of(config.today_str(), "Metazooa", "#1190", 1) == "1/1", "score records are not erased"
    assert any("prison" in m or "jail" in m for m in ch.sent if isinstance(m, str))


def test_prison_dedupes_daily_sentence():
    fresh_db()
    config.PRISON_ENABLED = True
    ch = Channel()
    text = "Animal #1190\nI figured it out in 1 guess!"
    ingest(ch, 1, "Lucky", text)
    ingest(ch, 1, "Lucky", text)
    assert ch.sent.count(handlers._prison_comment(config.today_str(), "Lucky", "Metazooa")) == 1
    assert ch.files == ["jail.gif"]
    assert db.is_jailed(config.today_str(), 1)


def test_prison_no_actual_first_try():
    fresh_db()
    config.PRISON_ENABLED = True
    ch = Channel()
    ingest(ch, 1, "Safe", "Animal #1190\nI figured it out in 2 guesses!")
    assert db.jailed_users(config.today_str()) == {}
    assert ch.files == []


def test_prison_disabled_is_noop():
    fresh_db()
    config.PRISON_ENABLED = False
    ch = Channel()
    ingest(ch, 1, "Lucky", "Animal #1190\nI figured it out in 1 guesses!")
    assert db.jailed_users(config.today_str()) == {}
    assert not any("jail" in m for m in ch.sent if isinstance(m, str))
    assert ch.files == []


def test_perfect_scores_share_one_gif_and_keep_numeric_reactions():
    fresh_db()
    ch = Channel()
    eraly = "Eraly #700 · I travelled to 1709 AD\n▰▰▰▰▰▰▰▰▰▰ "
    ingest(ch, 1, "Alice", eraly + "699/700")
    assert ch.files == []
    ingest(ch, 1, "Alice", "History in Order №214 · 6/6\nPlain #53 ✈️ 7,000 m\nTop 10% today")
    assert ch.files == []
    ingest(ch, 1, "Alice", "www.maptap.gg November 15\nFinal score: 1000\n"
           + eraly + "700/700\nKrillion #137 🦐\n420")
    assert ch.files == ["perfect-score.gif", "meme-420.gif"]
    assert "Alice · Perfect score! Maptap, Eraly" in ch.sent


def test_prison_first_try_rules():
    "First-try eligible games trigger; out-of-scope games cannot trigger."
    for game in ("Globle", "Regionle", "Metazooa", "Metaflora", "Redactle"):
        assert games.is_first_try({"game": game, "solved": 1, "rank_score": 1.0}), game
    for game in ("Wordle", "Trivmount"):
        assert not games.is_first_try({"game": game, "solved": 1, "rank_score": 1.0}), game
    # Redactle's extra timer digits do not change solvability of a first attempt.
    assert not games.is_first_try({"game": "Flagle", "solved": 1, "rank_score": 1.0})  # removed from prison
    assert games.is_first_try({"game": "Redactle", "solved": 1, "rank_score": 1.000138})


if __name__ == "__main__":
    test_prison_confiscates_only_prisoners_points()
    test_prison_dedupes_daily_sentence()
    test_prison_no_actual_first_try()
    test_prison_disabled_is_noop()
    test_prison_first_try_rules()
    test_perfect_scores_share_one_gif_and_keep_numeric_reactions()
    print("All prison tests passed.")
