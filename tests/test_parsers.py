# -*- coding: utf-8 -*-
"""Fixture-based regression tests for the game result parsers.
Run: python -X utf8 tests/test_parsers.py   (exits 1 on failure)

Each fixture is a REAL-world paste format we've seen in the channel, paired
with the expected parse outcome. Add a fixture here when a format changes or
a new game lands — the sim boards render from the same parser.
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
os.environ.setdefault("DISCORD_BOT_TOKEN", "test-token")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from parsers import parse_all_games  # noqa: E402

# Maptap shares reused by both the compact cases and the explicit rank_score checks.
MAPTAP_SHARE = (
    "www.maptap.gg November 15\n\n"
    "86🎓 88🎉 100🎯 83🌟 80👏\n"
    "Final score: 863"
)
METAZOOA_ONE_GUESS_SHARE = (
    ":elephant: Animal #1234 :cat2:\n"
    "I figured it out in 1 guess!\n"
    ":green_square:\n"
    ":fire: 1 | Avg. Guesses: 9.3"
)
# User-supplied real Metaflora share; the grid is presentation-only.
METAFLORA_SHARE = (
    "🌿 Plant #1186 🌿\n"
    "I figured it out in 19 guesses!\n"
    "🟫🟧🟧🟫🟧🟧🟧🟧🟨🟩🟩🟩🟩🟩🟩🟨🟨🟧🟩\n"
    "🔥 1 | Avg. Guesses: 19\n"
    "    \n"
    "https://flora.metazooa.com\n"
    "#metaflora"
)
# User-supplied challenge share; the depth uses a non-breaking thousands space.
PONOR_CHALLENGE_SHARE = (
    "Vyzývám tě! Ponor #63 🦐\n"
    "Čekám v hloubce 2\u00a0900 m. Dostaneš se hlouběji?\n\n"
    "🐟🐙🦈🫧🫧🫧🐙\n"
    "https://ponor.cz/v/1r-3541115-000000000000000000000-"
    "TmkKTXVuegpIw6lyb2RvdG9zClZhdGlrw6FuClBWQwpFbnRlciBTYW5kbWFuCkdpbiBydW1teQ"
    "?od=1hqz7i11l7&r=7100c3992f3599f8f2c1"
)
MAPTAP_ZERO_SHARE = (
    "www.maptap.gg December 3\r\n\r\n"
    "100🎓 92🎉 100🎯 88🌟 95👏\r\n"
    "Final score: 0"
)

# The native final line is authoritative; the three question multipliers and
# direction arrows are detail. The displayed 4.85× is the rounded geometric mean.
FERMI_SHARE = (
    "Fermi · No. 135\n"
    "01 ↑ 9.09×\n"
    "02 ↓ 10.9×\n"
    "03 ↓ 1.15×\n"
    "─────────\n"
    "4.85× score · top 67%\n"
    "<https://fermi.gg/s/daily>"
)

# Five clue columns per guess; the header carries the official attempt result.
POOPGUESSR_SHARE = (
    "💩 PoopGuessr #191 2/6\n"
    "🟩🟥🟨🟩🟥\n"
    "🟩🟩🟩🟩🟩\n"
    "https://poopguessr.com/"
)

# Four five-star rounds; the final line must equal their sum.
ATOMIXQUEST_SHARE = (
    "AtomixQuest 08/12 ⚗️\n"
    "Daily chemistry game — 4 rounds\n\n"
    "🔼 ★★★★☆\n"
    "🎯 ★★★★★\n"
    "🔽 ★★★★★\n"
    "❓ ★★★★★\n\n"
    "⭐ Excellent — 19/20 ★\n\n"
    "Play now →\n\n"
    "https://atomixquest.com/?ref=share"
)
ATOMIXQUEST_PARTIAL = (
    "AtomixQuest 09/12 ⚗️\n"
    "Daily chemistry game — 4 rounds\n\n"
    "🔼 ★★★★★\n"
    "🎯 ☆☆☆☆☆\n"
    "🔽 ★★★★☆\n"
    "❓ ☆☆☆☆☆\n\n"
    "⚗️ Apprentice Chemist — 9/20 ★\n\n"
    "Play now →\n\n"
    "https://atomixquest.com/?ref=share"
)

# The supplied eight-question share. Correct answers are primary; the native
# timer only separates equal-correct climbs.
KABLOOM_SHARE = (
    "Kabloom #65 · Countries 🌋 8/8 · Golden Summit\n"
    "⭐🧗🧗🧗🧗🧗🧗🧗👑\n"
    "⏱️ Top in 0:38 · faster than 90%\n"
    "Not one answer wasted. 59% reached the top.\n"
    "https://kabloom.io/b/65-8"
)
KABLOOM_PARTIAL = (
    "Kabloom #66 · Animals 🌋 6/8\n"
    "⭐🧗🧗🧗🧗🧗🧗🌋🌋\n"
    "⏱️ Top in 1:02\n"
    "https://kabloom.io/b/66-6"
)
KABLOOM_ZERO = (
    "Kabloom #67 · Movies 🌋 0/8\n"
    "🌋🌋🌋🌋🌋🌋🌋🌋\n"
    "⏱️ Top in 2:03 · faster than 4%\n"
    "https://kabloom.io/b/67-0"
)

# The exact user-supplied daily share. The header is authoritative; the grid is
# presentation-only and may even disagree with the found count.
HOPWINK_SHARE = (
    "Hopwink #11 · 12/15 in 3:47\n"
    "🟩🟩🟨🟩🟩\n"
    "🟩🟩🟩🟩🟩\n"
    "🟩🟩⬜⬜⬜\n"
    "Can you beat it? https://hopwink.io/"
)
HOPWINK_PERFECT = HOPWINK_SHARE.replace("12/15", "15/15")
HOPWINK_ZERO = HOPWINK_SHARE.replace("12/15", "0/15").replace("3:47", "4:20")
HOPWINK_FRENCH = HOPWINK_SHARE.replace(" in ", " en ")
HOPWINK_ONE_LINE = HOPWINK_SHARE.replace("\n", " ")

# The exact user-supplied daily share. The header total is authoritative; the
# four category rows are presentation-only. Rarest-answer percentage only
# separates equal totals.
WONDERHOP_SHARE = (
    "Wonderhop #88 · 1680/2800\n"
    "☁️ 🟨🟨🟨⭐🟨⭐🟧 470\n"
    "🌊 🟨🟧🟩🟧🟩🟩⭐ 460\n"
    "⏳ 🟨🟧🟨🟨⭐🟨🟩 450\n"
    "🔮 🟨🟨⬜⬜🟨🟨🟨 300\n"
    "Rarest answer: 0.02% 🤯\n"
    "🔥 3 · 📖 Notebook 1/23\n"
    "Can you beat it? https://wonderhop.io/d/en/88C470A460P450F300/c-copie"
)
WONDERHOP_PERFECT = WONDERHOP_SHARE.replace("1680/2800", "2800/2800")
WONDERHOP_ZERO = WONDERHOP_SHARE.replace("1680/2800", "0/2800")

# Cutle's native score is the smaller side of the rounded ratio. The supplied
# examples are a perfect 50:50 and a 61:39 miss.
CUTLE_PERFECT = (
    "Cutle #401: 🎉 50:50 🎉 (2026-12-29) - https://pfiffel.com/cutle"
)
CUTLE_MISS = (
    "Cutle #401: 🟥 61:39 🟥 (2026-12-29) - https://pfiffel.com/cutle"
)
CUTLE_BEST_ARCHIVE = (
    "Cutle #401 Best: 🎉 50:50 🎉 (2026-12-29) - "
    "https://pfiffel.com/cutle/?d=2026-12-29"
)

# The user-supplied share that motivated the grid-first / best-round tiebreak.
# Grid mean = (0.725 x 3 + 0.15 + 0.925) / 5 = 0.65, native best round = 95%.
ROUGHLY_FULL_SHARE = (
    "roughly · Where? #321\n"
    "Where is the pygmy hippo located?\n"
    "Me: better than 95% of players\n"
    "▣▣▣□■\n\n"
    "Can you beat me?\n"
    "https://roughly.is/d/er6zn2erwp"
)
# Same grid (same 65% midpoint mean), deliberately weaker best round.
ROUGHLY_SAME_GRID_LOW_BEST = ROUGHLY_FULL_SHARE.replace("95%", "60%")
ROUGHLY_LEGACY_SHARE = (
    "roughly · Where from? #306\nCan you guess the country?\n"
    "Me: better than 97% of players\nhttps://roughly.is/d/abC123"
)
ROUGHLY_ALL_ROUND_GRID = (
    "roughly · How big? #77\nHow wide is a giant Pacific octopus, arm tip to arm tip?\n"
    "Me: better than 99% of players\n▧■▣■■\n\nCan you beat me?\n"
    "https://roughly.is/d/cqsdamg898"
)
ROUGHLY_MULTI_SHARE = (
    "roughly · Where from? #306\nWhich country?\n"
    "Me: better than 97% of players\n"
    "roughly · Where from? #307\nWhich country?\n"
    "Me: better than 24% of players\n■■\n"
    "https://roughly.is/d/second123"
)

# (case name, paste text, expected results as (game, puzzle_id, solved, display_score))
CASES = [
    # --- Metazooa ---
    ("metazooa solved",
     "Animal #1190\nI figured it out in 9 guesses!",
     [("Metazooa", "#1190", 1, "9 guesses")]),
    ("metazooa singular guess with emoji shortcodes",
     METAZOOA_ONE_GUESS_SHARE,
     [("Metazooa", "#1234", 1, "1 guess")]),
    ("metazooa gave up",
     "Animal #1190\nI gave up after 30 guesses.",
     [("Metazooa", "#1190", 0, "DNF")]),
    ("metazooa stumped at 20-guess limit",
     "🦫 Animal #1202 🦝\nI was stumped by today's game!\n"
     "🟧🟧🟥🟧🟧🟧🟨🟥🟨🟨🟨🟨🟨🟨🟨🟨🟨🟨🟥🟥\n"
     "🔥 0 | Avg. Guesses: 5.8\n\nhttps://metazooa.com/\n#metazooa",
     [("Metazooa", "#1202", 0, "DNF")]),

    # --- Metaflora ---
    ("metaflora solved",
     METAFLORA_SHARE,
     [("Metaflora", "#1186", 1, "19 guesses")]),
    ("metaflora singular guess",
     METAFLORA_SHARE.replace("19 guesses", "1 guess"),
     [("Metaflora", "#1186", 1, "1 guess")]),
    ("metaflora gave up",
     "🌿 Plant #1186 🌿\nI gave up after 12 guesses.",
     [("Metaflora", "#1186", 0, "DNF")]),
    ("metaflora stumped",
     METAFLORA_SHARE.replace(
         "I figured it out in 19 guesses!", "I was stumped by today's game!"
     ),
     [("Metaflora", "#1186", 0, "DNF")]),

    # --- Centumth ---
    ("centumth",
     "Centumth Nov 3, 2026 - Topic Capital Cities\nRound 1 recap\nTotal: 217/490",
     [("Centumth", "Nov 3, 2026 (Topic Capital Cities)", 1, "217/490")]),

    # --- Redactle ---
    ("redactle same-line stats",
     "I cracked Redactle #1672 in 18 guesses!🎲 18 | 🔥 2 | Avg 67.50 | Hints: none | ⏱️ 1m10s\n\nhttps://redactle.net/",
     [("Redactle", "#1672", 1, "18g (1m10s)")]),
    ("redactle next-line stats",
     "I cracked Redactle #1670 in 43 guesses!\nHints👆1, 💬0 ⏱️ 6m16s",
     [("Redactle", "#1670", 1, "43g, 1h (6m16s)")]),
    ("redactle gave up",
     "I gave up on Redactle #1670 after 55 guesses.\n⏱️ 12m03s",
     [("Redactle", "#1670", 0, "DNF (55g)")]),
    ("redactle shared-player solved",
     "We cracked Redactle #1696 in 166 guesses with 1 other player!"
     "🎲 166 | 🔥 0 | Avg 69.88 | Hints👆1, 💬0 | ⏱️ 29m35s\n\n"
     "https://redactle.net/en/g/wQn4cPJ",
     [("Redactle", "#1696", 1, "166g, 1h (29m35s)")]),
    ("redactle shared-player gave up",
     "We gave up on Redactle #1697 after 72 guesses with 2 other players."
     "🎲 72 | 🔥 0 | Avg 88.12 | Hints👆0, 💬0 | ⏱️ 41m02s",
     [("Redactle", "#1697", 0, "DNF (72g)")]),

    # --- Flagle ---
    ("flagle solved",
     "#Flagle #1715 (02.11.2026) 2/6\n🟥🟩\n🟩🟩\n",
     [("Flagle", "#1715", 1, "2/6")]),
    ("flagle failed",
     "#Flagle #1715 (02.11.2026) X/6\n🟥🟥\n🟥🟥\n",
     [("Flagle", "#1715", 0, "X/6")]),

    # --- Worldle ---
    ("worldle",
     "#Worldle #1746 (02.11.2026) 4/6 (100%)",
     [("Worldle", "#1746", 1, "4/6 (100%)")]),

    # --- Travle ---
    ("travle +2 with hint",
     "#travle #1419 +2 (1 rada)",
     [("Travle", "#1419", 1, "+2 (1 rada)")]),
    ("travle +0",
     "#travle #1419 +0",
     [("Travle", "#1419", 1, "+0")]),
    ("travle X",
     "#travle #1419 X",
     [("Travle", "#1419", 0, "X")]),
    ("travle czech DNF — no digit stealing",
     "#travle #1421 (3 pryč)\n🟥🟧🟧🟥🟧🟧🟧🟧🟩\nhttps://travle.earth",
     [("Travle", "#1421", 0, "DNF (3 pryč)")]),
    ("travle english away DNF",
     "#travle #1421 (3 away)",
     [("Travle", "#1421", 0, "DNF (3 away)")]),
    ("travle note without number",
     "#travle #1421 (pryč)",
     [("Travle", "#1421", 0, "DNF (pryč)")]),

    # --- Globle ---
    ("globle single row",
     "🌎 Nov 3, 2026 🌍🔥 1 | Avg. Guesses: 9\n🟧🟧🟥🟧🟨🟥🟧🟥\n🟩 = 9\n\nhttps://globle-game.com/\n#globle",
     [("Globle", "Nov 3, 2026", 1, "9 guesses")]),
    ("globle multi row (many guesses)",
     "🌎 Nov 4, 2026 🌍🔥 2 | Avg. Guesses: 7.33\n🟥🟥🟥🟥🟥🟥🟥🟥\n🟥🟥🟥🟧🟥🟥🟥🟥\n🟧🟨🟧🟥🟥🟥🟥🟥\n🟩 = 15",
     [("Globle", "Nov 4, 2026", 1, "15 guesses")]),

    # --- Roughly ---
    ("roughly with duel link",
     "roughly · Where from? #306\nCan you guess the country?\nMe: better than 97% of players\nhttps://roughly.is/d/abC123",
     [("Roughly (Where from)", "#306", 1, "Top 3% (97%)")]),

    # --- Songless ---
    ("songless two categories",
     "Songless #431\n🟩⬜⬜⬜⬜⬜ [Rock]\n⬜🟩⬜⬜⬜⬜ [Pop]",
     [("Songless", "#431", 1, "2/2 (Roc:1 Pop:2)")]),

    # --- Wordle ---
    ("wordle",
     "Wordle 1958 3/6",
     [("Wordle", "#1958", 1, "3/6")]),
    ("wordle failed",
     "Wordle 1958 X/6",
     [("Wordle", "#1958", 0, "X/6")]),

    # --- Magnitudle ---
    ("magnitudle",
     "Magnitudle — Size It Up\n2026-11-03\n\nScore: 199/500\n\n🟥🟥🟥🟥⬜ 75\n⬜⬜⬜⬜⬜ 0\n\nhttps://magnitudle.com/size-it-up",
     [("Magnitudle (Size It Up)", "2026-11-03", 1, "199/500")]),
    ("magnitudle current Size It Up serial header",
     "Size It Up\r#98\r\rScore: 230/500\r\n"
     "🟥⬜⬜⬜⬜ 28\n🟥🟥⬜⬜⬜ 47\n🟥🟥🟥🟥🟥 100\n"
     "⬜⬜⬜⬜⬜ 5\n🟥🟥🟥⬜⬜ 50\n\nhttps://magnitudle.com/size-it-up",
     [("Magnitudle (Size It Up)", "#98", 1, "230/500")]),

    # --- Majority ---
    ("majority",
     "Majority #64\n☆⭐☆☆⭐\n2/5 majorities · 52% crowd sync\nhttps://www.majoritygame.com/",
     [("Majority", "#64", 1, "2/5 (52%)")]),
    ("majority mangled percent",
     "Majority #65\n☆☆⭐⭐☆\n2/5 majorities · 64kkk% crowd sync\nhttps://www.majoritygame.com/",
     [("Majority", "#65", 1, "2/5 (64%)")]),
    ("majority with bonus round line",
     "Majority #92\n☆⭐☆☆⭐\nBonus round: ✖️\n2/5 majorities · 70% crowd sync\nhttps://www.majoritygame.com",
     [("Majority", "#92", 1, "2/5 (70%)")]),

    # --- Trivmount ---
    ("trivmount partial",
     "Trivmount #40 11/12\n🟧🟧🟧🟧🟧🟧🟧🟧🟧🟧🟧🟥\nhttps://trivmount.com/",
     [("Trivmount", "#40", 0, "11/12")]),
    ("trivmount perfect with emoji",
     "Trivmount #40 ⛰️ 12/12\n🟧🟧🟧🟧🟧🟧🟧🟧🟧🟧🟧🟧\nhttps://trivmount.com/",
     [("Trivmount", "#40", 1, "12/12")]),
    ("trivmount SUMMIT with grid",
     "Trivmount #40 ⛰️ SUMMIT\n🟧🟧🟧🟧🟧🟧🟧🟧🟧🟧🟧🟧\nhttps://trivmount.com/",
     [("Trivmount", "#40", 1, "12/12")]),
    ("trivmount SUMMIT without grid",
     "Trivmount #41 ⛰️ SUMMIT\nhttps://trivmount.com/",
     [("Trivmount", "#41", 1, "12/12")]),

    # --- Kabloom ---
    ("kabloom perfect with native timer",
      KABLOOM_SHARE,
      [("Kabloom", "#65", 1, "8/8 · 0:38")]),
    ("kabloom partial competes without a summit title",
      KABLOOM_PARTIAL,
      [("Kabloom", "#66", 0, "6/8 · 1:02")]),
    ("kabloom zero is a completed graded result",
      KABLOOM_ZERO,
      [("Kabloom", "#67", 0, "0/8 · 2:03")]),

    # --- Hopwink ---
    ("hopwink exact user share",
      HOPWINK_SHARE,
      [("Hopwink", "#11", 0, "12/15 · 3:47")]),
    ("hopwink perfect header is solved even with a partial grid",
      HOPWINK_PERFECT,
      [("Hopwink", "#11", 1, "15/15 · 3:47")]),
    ("hopwink zero is a completed graded result",
      HOPWINK_ZERO,
      [("Hopwink", "#11", 0, "0/15 · 4:20")]),
    ("hopwink native French timer label",
      HOPWINK_FRENCH,
      [("Hopwink", "#11", 0, "12/15 · 3:47")]),
    ("hopwink h:mm:ss timer normalizes to elapsed time",
      HOPWINK_SHARE.replace("3:47", "1:02:03"),
      [("Hopwink", "#11", 0, "12/15 · 1:02:03")]),
    ("hopwink native one-line share",
      HOPWINK_ONE_LINE,
      [("Hopwink", "#11", 0, "12/15 · 3:47")]),

    # --- Wonderhop ---
    ("wonderhop exact user share",
      WONDERHOP_SHARE,
      [("Wonderhop", "#88", 0, "1680/2800 · rarest 0.02%")]),
    ("wonderhop perfect header is the only solved result",
      WONDERHOP_PERFECT,
      [("Wonderhop", "#88", 1, "2800/2800 · rarest 0.02%")]),
    ("wonderhop zero is a completed graded result",
      WONDERHOP_ZERO,
      [("Wonderhop", "#88", 0, "0/2800 · rarest 0.02%")]),

    # --- Cutle ---
    ("cutle perfect target",
      CUTLE_PERFECT,
      [("Cutle", "#401", 1, "50:50")]),
    ("cutle miss remains a completed graded result",
      CUTLE_MISS,
      [("Cutle", "#401", 0, "61:39")]),
    ("cutle lower winning boundary",
      CUTLE_PERFECT.replace("🎉 50:50 🎉", "✅ 48:52 ✅"),
      [("Cutle", "#401", 1, "48:52")]),
    ("cutle upper winning boundary is symmetric",
      CUTLE_PERFECT.replace("🎉 50:50 🎉", "✅ 52:48 ✅"),
      [("Cutle", "#401", 1, "52:48")]),
    ("cutle just outside the winning band",
      CUTLE_PERFECT.replace("🎉 50:50 🎉", "⬜ 47:53 ⬜"),
      [("Cutle", "#401", 0, "47:53")]),
    ("cutle best archive share",
      CUTLE_BEST_ARCHIVE,
      [("Cutle", "#401", 1, "50:50")]),

    # --- Thursday Thirty ---
    ("thursday thirty",
     "I just completed Thursday Thirty Week 33!🧠 22/30 (73%)\n\n🟩🟩🟩🟥🟩🟩🟩🟩🟩🟩\n🟩🟩🟩🟩🟩🟩🟩🟥🟩🟩\n🟥🟥🟥🟩🟥🟥🟩🟥🟩🟩\n\nTake the quiz: https://t30.teuteuf.fr/",
     [("Thursday Thirty", "Week 33", 1, "22/30 (73%)")]),

    ("thursday thirty newline before brain",
     "I just completed Thursday Thirty Week 43!\n🧠 18/30 (60%)\n\n🟩🟩🟩🟥🟩🟩🟥🟩🟥🟥\n🟩🟥🟩🟩🟩🟩🟩🟩🟥🟥\n🟩🟩🟩🟥🟩🟥🟥🟩🟥🟥\n\nTake the quiz: https://t30.teuteuf.fr",
     [("Thursday Thirty", "Week 43", 1, "18/30 (60%)")]),
    ("thursday thirty without brain",
     "Thursday Thirty Week 43! 18/30",
     [("Thursday Thirty", "Week 43", 1, "18/30 (60%)")]),

    # --- Songspot ---
    ("songspot",
     "songspot · Daily Challenge · Nov 9, 2026\n4/5 · 3,450 / 6,000 pts\n✓ ✓ × ✓ ✓\nI knew 4 of 5. How many do you know?\nhttps://songspot.co/daily\n#songspot",
     [("Songspot", "Nov 9, 2026", 1, "4/5 · 3,450 pts")]),

    # --- Regionle ---
    ("regionle solved",
     "Regionle #143 4/7\n⬛⬛⬛⬛⬛⬛⬛\n🟨⬛🟨🟨⬛🟩⬛\n⬛⬛⬛⬛⬛🟩⬛\n🟩🟩🟩🟩🟩🟩🟩\nhttps://regionle.io/",
     [("Regionle", "#143", 1, "4/7")]),
    ("regionle failed",
     "Regionle #143 X/7\n⬛⬛⬛⬛⬛⬛⬛\nhttps://regionle.io/",
     [("Regionle", "#143", 0, "X/7")]),
    ("regionle named special exhausts seven guesses",
     "Regionle US States #148 X/7\n"
     "⬛🟨🟨⬛⬛⬛🟩\n⬛🟨⬛⬛⬛⬛🟩\n⬛⬛🟨⬛🟩⬛🟩\n"
     "🟨🟨🟨⬛⬛⬛⬛\n🟨🟨⬛⬛🟨⬛🟩\n⬛⬛⬛⬛🟩⬛🟩\n"
     "⬛🟨🟨🟨🟨⬛🟩",
     [("Regionle (US States)", "#148", 0, "X/7")]),

    ("roughly all-round symbol grid, not just best",
     "roughly · How big? #77\nHow wide is a giant Pacific octopus, arm tip to arm tip?\nMe: better than 99% of players\n▧■▣■■\n\nCan you beat me?\nhttps://roughly.is/d/cqsdamg898",
     [("Roughly (How big)", "#77", 1, "~79% · best 99%")]),

    # --- Mathle ---
    ("mathle",
     "Mathle №214 4/6\n\n🟩🟨⬜⬜⬜🟨⬜\n🟨🟨⬜⬜🟨🟨🟩⬜\n🟩🟩🟩🟨🟩⬜🟩⬜\n🟩🟩🟩🟩🟩🟩🟩🟩\n\nhttps://wordle.global/p/J_-BeRmOFP8",
     [("Mathle", "#214", 1, "4/6")]),
    ("mathle failed",
     "Mathle №214 X/6\nhttps://wordle.global/en/mathle",
     [("Mathle", "#214", 0, "X/6")]),

    # --- History in Order ---
    ("history in order",
     "History in Order №214 · 6/6\n🟩🟩🟩🟩🟩🟩\n\nhttps://wordle.global/p/1jMZbRM0Db0",
     [("History in Order", "#214", 1, "6/6")]),
    ("history in order incomplete",
     "History in Order №214 · 4/6",
     [("History in Order", "#214", 0, "4/6")]),

    # --- Tradle ---
    ("tradle solved",
     "#Tradle #1710 3/6\n🟩🟩🟩🟩⬜\n🟩🟩🟩🟩🟨\n🟩🟩🟩🟩🟩\nhttps://tradle.net/",
     [("Tradle", "#1710", 1, "3/6")]),
    ("tradle failed",
     "#Tradle #1710 X/6\n⬜🟨🟩🟨🟪🟪\nhttps://tradle.net/",
     [("Tradle", "#1710", 0, "X/6")]),

    ("redactle singular guess with priced hints",
     "I cracked Redactle #1680 in 1 guess!\n🎲 1 | 🔥 2 | Avg 68.39 | Hints👆3, 💬1 | ⏱️ 2m18s\n\nhttps://redactle.net/",
     [("Redactle", "#1680", 1, "1g, 4h (2m18s)")]),

    # --- Chessle ---
    ("chessle medium",
     "Chessle №216 · Medium · ✓ 1/6 · 1m 14s\n🟩🟩🟩\n\nhttps://wordle.global/p/qi4iCGg2_go",
     [("Chessle (Medium)", "#216", 1, "1/6 · 1m 14s")]),
    ("chessle unsolved",
     "Chessle №216 · Medium · X/6 · 1m 54s\nhttps://wordle.global/en/chessle",
     [("Chessle (Medium)", "#216", 0, "X/6 · 1m 54s")]),

    # --- Maptap ---
    ("maptap",
     MAPTAP_SHARE,
     [("Maptap", "November 15", 1, "863 pts")]),
    ("maptap zero is completed, non-hardcoded date (CRLF)",
     MAPTAP_ZERO_SHARE,
     [("Maptap", "December 3", 1, "0 pts")]),

    ("roughly multiple results with independent paths",
     "roughly · Where from? #306\nWhich country?\nMe: better than 97% of players\nroughly · Where from? #307\nWhich country?\nMe: better than 24% of players\n■■\nhttps://roughly.is/d/second123",
     [("Roughly (Where from)", "#306", 1, "Top 3% (97%)"),
      ("Roughly (Where from)", "#307", 1, "~92% · best 24%")]),

    ("farflung with rarity tips",
     "Farflung #49 · 230/500 kmCommon · Common · Common · Common · Rare\n"
     "https://farflung.game/s/fpfcf2?e=49",
     [("Farflung", "#49", 1, "230/500 (Rare)")]),
    ("farflung best rarity is Farflung",
     "Farflung Expedition #50 · 500/500 km · Common · Uncommon · Rare · Elusive · Farflung",
     [("Farflung", "#50", 1, "500/500 (Farflung)")]),
    ("farflung without rarity labels",
     "Farflung #51 · 120/500 km",
     [("Farflung", "#51", 1, "120/500")]),
    ("farflung miss is not the best tip",
     "Farflung #52 · 230/500 kmCommon · Miss · Common · Rare · Elusive",
     [("Farflung", "#52", 1, "230/500 (Elusive)")]),
    ("farflung all misses still complete at zero km",
     "Farflung #53 · 0/500 kmMiss · Miss · Miss · Miss · Miss",
     [("Farflung", "#53", 1, "0/500")]),

    ("krillion",
     "Krillion #137 🦐\n300\n\n🐟🐟🦑🐟🦑🐟🦑",
     [("Krillion", "#137", 1, "300 pts")]),
    ("krillion compact score",
     "Krillion #138 🦐300\n\n🐟🐟🦑🐟🦑🐟🦑",
     [("Krillion", "#138", 1, "300 pts")]),
    ("krillion zero is completed",
     "Krillion #139 🦐\n0\n\n🐟🐟🐟🐟🐟🐟🐟",
     [("Krillion", "#139", 1, "0 pts")]),

    ("ponor",
     "Ponor #62 🤿\n275 b\n\n🐟🦈🐟🫧🐟🐟🐙\n\n"
     "Hraj taky 👉 ponor.cz/?z=s&od=0dtqnms0es",
     [("Ponor", "#62", 1, "275 b")]),
    ("ponor compact score",
     "Ponor #63 🤿700 b\n\n🐟🦈🐟🫧🐟🐟🐙",
     [("Ponor", "#63", 1, "700 b")]),
    ("ponor zero is completed",
     "Ponor #64 🤿\n0 b\n\n🐟🐟🐟🫧🐟🐟🐟",
     [("Ponor", "#64", 1, "0 b")]),
    ("ponor challenge depth share",
     PONOR_CHALLENGE_SHARE,
     [("Ponor", "#63", 1, "290 b")]),
    ("ponor challenge depth with regular thousands spaces",
     PONOR_CHALLENGE_SHARE.replace("\u00a0", " "),
     [("Ponor", "#63", 1, "290 b")]),
    ("ponor malformed depth is ignored",
     PONOR_CHALLENGE_SHARE.replace("2\u00a0900 m", "2 905 m"),
     []),

    ("eraly",
     "Eraly #46 · I travelled to 1709 AD▰▰▰▰▰▱▱▱▱▱ 355/700\n"
     "🟦🟩🟧🟩🟩🟧🟧\nhttps://eraly.io",
     [("Eraly", "#46", 1, "355/700")]),
    ("eraly score on next line",
     "Eraly #47 · I travelled to 1500 AD\n▰▰▰▱▱▱▱▱▱▱ 250/700\n"
     "🟦🟩🟧🟩🟩🟧🟧\nhttps://eraly.io",
     [("Eraly", "#47", 1, "250/700")]),
    ("eraly zero is completed",
     "Eraly #48 · I travelled to 2026 AD▱▱▱▱▱▱▱▱▱▱ 0/700\n"
     "🟥🟥🟥🟥🟥🟥🟥",
     [("Eraly", "#48", 1, "0/700")]),

    # --- Somebodle ---
    ("somebodle",
     "Somebodle #36 · 6/6\n👤🟥🟧🟥🟥🟧🏆\nhttps://somebodle.andromeda-projects.com",
     [("Somebodle", "#36", 1, "6/6")]),
    ("somebodle failed",
     "Somebodle #37 · X/6\nhttps://somebodle.andromeda-projects.com",
     [("Somebodle", "#37", 0, "X/6")]),

    # --- Plain ---
    ("plain",
     "Plain #47 ✈️ 5,583 m\n🎯🟨🟥🎯🟩🟥🟧\nTop 9% today\nCan you beat me? 👇\nhttps://playplain.app/c/EHXMYS",
     [("Plain", "#47", 1, "5,583 m (Top 9%)")]),
    ("plain shortcode airplane",
     "Plain #47 :airplane: 5,583 m\n:dart::yellow_square::red_square::dart::green_square::red_square::orange_square:\nTop 9% today\nCan you beat me? :point_down:\nhttps://playplain.app/c/EHXMYS",
     [("Plain", "#47", 1, "5,583 m (Top 9%)")]),
    ("plain without crowd rank",
     "Plain #48 ✈️ 7,214 m\nhttps://playplain.app/c/ABCDE",
     [("Plain", "#48", 1, "7,214 m")]),
    ("plain zero is completed",
     "Plain #49 0 m\nTop 100% today",
     [("Plain", "#49", 1, "0 m (Top 100%)")]),
    ("plain jetish challenge share",
     "Plain #52 ✈️ 2,989 m\n🎯🟨🟥🟧🟥🟥🟥\nCan you beat me? 👇\nhttps://jetish.com/c/A2JE65",
     [("Plain", "#52", 1, "2,989 m")]),
    ("plain jetish top streak and week log",
     "Plain #53 ✈️ 6,500 m\n🎯🟩🟨🟧🟥🎯🟩\nTop 4% today · 🔥 12-day streak\n"
     "Week log complete: 40,000 m\nCan you beat me? 👇\nhttps://jetish.com/c/ABCDE",
     [("Plain", "#53", 1, "6,500 m (Top 4%)")]),

    # --- Fermi ---
    ("fermi final multiplier and crowd rank",
     FERMI_SHARE,
     [("Fermi", "#135", 1, "4.85× (Top 67%)")]),
    ("fermi without crowd rank",
     FERMI_SHARE.replace(" · top 67%", ""),
     [("Fermi", "#135", 1, "4.85×")]),
    ("fermi tolerant separators and ascii multiplication sign",
     "Fermi • #136\n01 ↑ 9.09x\n02 ↓ 10.9x\n03 ↓ 1.15x\n"
     "─────────\n12.4 x score",
     [("Fermi", "#136", 1, "12.4×")]),
    ("fermi question multipliers alone are not a final score",
     "Fermi · No. 137\n01 ↑ 9.09×\n02 ↓ 10.9×\n03 ↓ 1.15×",
     []),

    # --- Physicsle ---
    ("physicsle",
     "Physicsle #707 1/5\n🟦⬜⬜⬜⬜\ndaily-le.com/physicsle",
     [("Physicsle", "#707", 1, "1/5")]),
    ("physicsle fifth clue",
     "Physicsle #708 5/5\n⬛⬛⬛⬛🟦\ndaily-le.com/physicsle",
     [("Physicsle", "#708", 1, "5/5")]),
    ("physicsle failed",
     "Physicsle #709 X/5\n⬛⬛⬛⬛⬛\ndaily-le.com/physicsle",
     [("Physicsle", "#709", 0, "X/5")]),

    # --- PoopGuessr ---
    ("poopguessr solved",
     POOPGUESSR_SHARE,
     [("PoopGuessr", "#191", 1, "2/6")]),
    ("poopguessr failed",
     "💩 PoopGuessr #192 X/6\n" + "🟩🟥🟨🟩🟥\n" * 6
     + "https://poopguessr.com/",
     [("PoopGuessr", "#192", 0, "X/6")]),
    ("poopguessr official swedish title uses the canonical game",
     "💩 Gissa bajset #191 2/6\n🟩🟥🟨🟩🟥\n🟩🟩🟩🟩🟩\n"
     "https://gissabajset.se/",
     [("PoopGuessr", "#191", 1, "2/6")]),

    # --- AtomixQuest ---
    ("atomixquest supplied share",
     ATOMIXQUEST_SHARE,
     [("AtomixQuest", "08/12", 1, "19/20 ★")]),
    ("atomixquest perfect uses the trophy grade prefix",
     ATOMIXQUEST_SHARE
     .replace("🔼 ★★★★☆", "🔼 ★★★★★")
     .replace("⭐ Excellent — 19/20 ★", "🏆 Perfect — 20/20 ★"),
     [("AtomixQuest", "08/12", 1, "20/20 ★")]),
    ("atomixquest partial day is a valid graded score",
     ATOMIXQUEST_PARTIAL,
     [("AtomixQuest", "09/12", 0, "9/20 ★")]),
    ("atomixquest french labels share the same score lines",
     ATOMIXQUEST_SHARE
     .replace("Daily chemistry game — 4 rounds",
              "Jeu de chimie quotidien — 4 manches")
     .replace("⭐ Excellent — 19/20 ★",
              "⭐ Excellent — 19/20 ★ · meilleur que 72% des joueurs"),
     [("AtomixQuest", "08/12", 1, "19/20 ★")]),
    ("atomixquest optional percentile and streak do not change the score",
     ATOMIXQUEST_SHARE
     .replace("⭐ Excellent — 19/20 ★",
              "⭐ Excellent — 19/20 ★ · top 72% of players")
     .replace("Play now →", "🔥 12-day streak\nPlay now →"),
     [("AtomixQuest", "08/12", 1, "19/20 ★")]),
    ("atomixquest rejects a total that differs from its rounds",
     ATOMIXQUEST_SHARE.replace("19/20 ★", "18/20 ★"),
     []),
    ("atomixquest rejects a missing round",
     ATOMIXQUEST_SHARE.replace("❓ ★★★★★\n", ""),
     []),
    ("atomixquest rejects duplicate round icons",
     ATOMIXQUEST_SHARE.replace("❓ ★★★★★", "🔼 ★★★★★"),
     []),
    ("atomixquest rejects malformed round width",
     ATOMIXQUEST_SHARE.replace("🔼 ★★★★☆", "🔼 ★★★★☆☆"),
     []),
    ("atomixquest rejects a non-native denominator",
     ATOMIXQUEST_SHARE.replace("19/20 ★", "19/21 ★"),
     []),
    ("atomixquest rejects a score without its rounds",
     "AtomixQuest 08/12 ⚗️\n⭐ Excellent — 19/20 ★",
     []),
    ("atomixquest rejects an unplayed zero day",
     "AtomixQuest 10/12 ⚗️\n🔼 ☆☆☆☆☆\n🎯 ☆☆☆☆☆\n"
     "🔽 ☆☆☆☆☆\n❓ ☆☆☆☆☆\n⚗️ Apprentice Chemist — 0/20 ★",
     []),
    ("atomixquest rejects survival shares",
     "AtomixQuest Survival ⚗️\n12 rounds\n3,450 points",
     []),
    ("atomixquest rejects impossible dates",
     ATOMIXQUEST_SHARE.replace("08/12", "32/13"),
     []),

    # --- Shrimply ---
    ("shrimply countries share",
     "Shrimply Countries #97 · 3/6\n🐋🟧🟧🦐\nhttps://shrimply.andromeda-projects.com",
     [("Shrimply (Countries)", "#97", 1, "3/6")]),
    ("shrimply capitals share",
     "Shrimply Capitals #1 · 2/6\n🐋🟧🦐\nhttps://shrimply.andromeda-projects.com",
     [("Shrimply (Capitals)", "#1", 1, "2/6")]),
    ("shrimply combined dailies share both variants",
     "Shrimply Countries #48 · 4/6\n🐋⬜🟨🟧🦐\n"
     "Shrimply Capitals #1 · 2/6\n🐋🟧🦐\nhttps://shrimply.andromeda-projects.com",
     [("Shrimply (Countries)", "#48", 1, "4/6"),
      ("Shrimply (Capitals)", "#1", 1, "2/6")]),
    ("shrimply legacy share without a mode",
     "Shrimply #12 · 4/6\n🐋⬜🟨🟧🦐\nhttps://shrimply.andromeda-projects.com",
     [("Shrimply", "#12", 1, "4/6")]),
    ("shrimply failed share",
     "Shrimply Countries #98 · X/6\n🐋🟥🟥🟥🟥🟥🟥💀\nhttps://shrimply.andromeda-projects.com",
     [("Shrimply (Countries)", "#98", 0, "X/6")]),
    ("shrimply one-guess win",
     "Shrimply Countries #99 · 1/6\n🐋🦐\nhttps://shrimply.andromeda-projects.com",
     [("Shrimply (Countries)", "#99", 1, "1/6")]),
    ("shrimply tolerates spaces in the heat row",
     "Shrimply Countries #100 · 3/6\n🐋 🟧 🟧 🦐\nhttps://shrimply.andromeda-projects.com",
     [("Shrimply (Countries)", "#100", 1, "3/6")]),
    ("shrimply inconsistent heat row still parses flat",
     "Shrimply Countries #101 · 3/6\n🐋🟧🦐\nhttps://shrimply.andromeda-projects.com",
     [("Shrimply (Countries)", "#101", 1, "3/6")]),

    # --- Shellennium ---
    ("shellennium user share",
     "Shellennium #82 · 5/6\n⛳⬜🟨🟨🟥🦀\nhttps://shellennium.andromeda-projects.com",
     [("Shellennium", "#82", 1, "5/6")]),
    ("shellennium official example share",
     "Shellennium #12 · 4/6\n⛳⬜🟨🟧🦀\nhttps://shellennium.andromeda-projects.com",
     [("Shellennium", "#12", 1, "4/6")]),
    ("shellennium failed share",
     "Shellennium #83 · X/6\n⛳🟥🟥🟥🟥🟥🟥💀\nhttps://shellennium.andromeda-projects.com",
     [("Shellennium", "#83", 0, "X/6")]),
    ("shellennium one-guess win",
     "Shellennium #84 · 1/6\n⛳🦀\nhttps://shellennium.andromeda-projects.com",
     [("Shellennium", "#84", 1, "1/6")]),
    ("shellennium inconsistent heat row still parses flat",
     "Shellennium #85 · 3/6\n⛳🟧🦀\nhttps://shellennium.andromeda-projects.com",
     [("Shellennium", "#85", 1, "3/6")]),

    # --- City2City ---
    ("city2city user share",
     "City2City 79\nGuam to Athens\n🟥🟨🟥🟨🟩\n"
     "24h 45m (fastest 20h 05m), 3 flights\nCan you beat my time?\n"
     "https://city2city.goldfishwatercooler.com/?s",
     [("City2City", "#79", 1, "24h 45m (fastest 20h 05m)")]),
    ("city2city matched the fastest possible",
     "City2City 80\nLisbon to Tokyo\n🟩🟩🟩\n"
     "18h 30m (fastest 18h 30m), 2 flights\nI matched the fastest possible. Can you?\n"
     "https://city2city.goldfishwatercooler.com/?s",
     [("City2City", "#80", 1, "18h 30m (fastest 18h 30m)")]),
    ("city2city hard mode shares the same game",
     "City2City 81 · Hard mode\nOslo to Perth\n🟩🟨🟩\n"
     "21h 05m (fastest 19h 40m), 3 flights\nCan you beat my time?\n"
     "https://city2city.goldfishwatercooler.com/?s",
     [("City2City", "#81", 1, "21h 05m (fastest 19h 40m)")]),
    ("city2city sub-hour time skips the hours",
     "City2City 82\nDublin to London\n🟩\n"
     "45m (fastest 1h 05m), 1 flight\nCan you beat my time?\n"
     "https://city2city.goldfishwatercooler.com/?s",
     [("City2City", "#82", 1, "45m (fastest 1h 05m)")]),
    ("city2city gave up after two flights",
     "City2City 83\nCairo to Honolulu\n🟧🟥🟥\n"
     "Showed the route after 2 flights\nCan you find a way?\n"
     "https://city2city.goldfishwatercooler.com/?s",
     [("City2City", "#83", 0, "DNF")]),
    ("city2city gave up before any flight",
     "City2City 84\nLa Paz to Jakarta\n🟥\n"
     "Showed the route before any flight\nCan you find a way?\n"
     "https://city2city.goldfishwatercooler.com/?s",
     [("City2City", "#84", 0, "DNF")]),
    ("city2city earlier-trip replay is skipped",
     "City2City 79 (an earlier trip)\nGuam to Athens\n🟩🟩🟩\n"
     "20h 05m (fastest 20h 05m), 3 flights\nCan you beat my time?\n"
     "https://city2city.goldfishwatercooler.com/?day=78&s",
     []),
    ("city2city missing flights count still parses",
     "City2City 85\nManila to Reykjavik\n🟩🟩🟩🟩\n"
     "26h 10m (fastest 24h 00m)\nCan you beat my time?\n"
     "https://city2city.goldfishwatercooler.com/?s",
     [("City2City", "#85", 1, "26h 10m (fastest 24h 00m)")]),

    # --- Wormillion ---
    ("wormillion daily share",
     "Wormillion #109 · 4,604 pts · Deep Rock\n"
     "🟨🟫🟨🟫🟧⬜🟨🟨🟨⬜\n"
     "378 deep · 36% avg obscurity\n"
     "https://wormillion.app/?daily",
     [("Wormillion", "#109", 1, "4,604 pts (Deep Rock)")]),
    ("wormillion share without a grid line",
     "Wormillion #110 · 1,204 pts · Bedrock\n"
     "203 deep · 12% avg obscurity\n"
     "https://wormillion.app/?daily",
     [("Wormillion", "#110", 1, "1,204 pts (Bedrock)")]),
    ("wormillion share without an obscurity stat",
     "Wormillion #111 · 980 pts · Topsoil\n"
     "154 deep\n"
     "https://wormillion.app/?daily",
     [("Wormillion", "#111", 1, "980 pts (Topsoil)")]),
    ("wormillion zero is completed, not DNF",
     "Wormillion #112 · 0 pts · Bedrock\n"
     "0 deep · 0% avg obscurity\n"
     "https://wormillion.app/?daily",
     [("Wormillion", "#112", 1, "0 pts (Bedrock)")]),
    ("wormillion replay section inside the daily share is ignored",
     "Wormillion #113 · 4,604 pts · Deep Rock\n"
     "🟨🟫🟨🟫🟧⬜🟨🟨🟨⬜\n"
     "378 deep · 36% avg obscurity\n"
     "Replay · 5,100 pts · 420 deep\n"
     "🟩🟩🟦🟦🟦🟦🟦🟦🟦💎\n"
     "https://wormillion.app/?daily",
     [("Wormillion", "#113", 1, "4,604 pts (Deep Rock)")]),
    ("wormillion replay share is skipped",
     "Wormillion #109 replay · 4,820 pts · Deep Rock\n"
     "390 deep · 41% avg obscurity\n"
     "https://wormillion.app/?daily",
     []),
    ("wormillion endless share is skipped",
     "Wormillion endless · 4,238 pts · Bedrock\n"
     "352 deep · 41% avg obscurity\n"
     "https://wormillion.app/",
     []),

    # --- Negatives: must NOT match ---
    ("banter about wordle", "did you play wordle today?", []),
    ("banter about globle", "this globle is impossible", []),
    ("banter about plain", "that's plain wrong", []),
    ("banter about shrimply", "shrimply today was rough", []),
    ("banter about shellennium", "shellennium shell-shocked me", []),
    ("banter about wormillion", "wormillion was deep today", []),
    ("banter about kabloom", "kabloom was steep today", []),
    ("banter about cutle", "cutle was a close shave today", []),
    ("cutle rejects a ratio that does not total 100",
      CUTLE_MISS.replace("61:39", "61:38"),
      []),
    ("cutle rejects mismatched result markers",
      CUTLE_MISS.replace("39 🟥", "39 ✅"),
      []),
    ("cutle rejects a lookalike host",
      CUTLE_PERFECT.replace("pfiffel.com", "pfiffel.example"),
      []),
    ("banter about ponor", "ponor was deep today", []),
    ("banter about city2city", "city2city was brutal today", []),
    ("kabloom rejects another question total",
      "Kabloom #65 · Countries 🌋 7/7\n⭐🧗🧗🧗🧗🧗🧗👑\n"
      "⏱️ Top in 0:38\nhttps://kabloom.io/b/65-7",
      []),
    ("kabloom rejects an impossible correct count",
      KABLOOM_SHARE.replace("8/8", "9/8"),
      []),
    ("kabloom rejects a missing timer",
      "Kabloom #65 · Countries 🌋 8/8 · Golden Summit\n"
      "⭐🧗🧗🧗🧗🧗🧗🧗👑\n"
      "Not one answer wasted.\n"
      "https://kabloom.io/b/65-8",
      []),
    ("kabloom rejects a malformed timer",
      KABLOOM_SHARE.replace("0:38", "0:60"),
      []),
    ("banter about hopwink", "hopwink was a lovely scene today", []),
    ("hopwink rejects another reference total",
      HOPWINK_SHARE.replace("12/15", "12/14"),
      []),
    ("hopwink rejects found references above the total",
      HOPWINK_SHARE.replace("12/15", "16/15"),
      []),
    ("hopwink rejects a missing timer",
      HOPWINK_SHARE.replace(" in 3:47", ""),
      []),
    ("hopwink rejects malformed seconds",
      HOPWINK_SHARE.replace("3:47", "3:60"),
      []),
    ("hopwink rejects a fractional-second suffix",
      HOPWINK_SHARE.replace("3:47", "3:47.5"),
      []),
    ("hopwink rejects an alphanumeric timer suffix",
      HOPWINK_SHARE.replace("3:47", "3:47pm"),
      []),
    ("hopwink rejects malformed h:mm:ss fields",
      HOPWINK_SHARE.replace("3:47", "1:60:03"),
      []),
    ("hopwink rejects a timer that could override one found reference",
      HOPWINK_SHARE.replace("3:47", "277:46:40"),
      []),
    ("banter about wonderhop", "wonderhop was full of surprises today", []),
    ("wonderhop rejects another native total",
      WONDERHOP_SHARE.replace("1680/2800", "1680/2700"),
      []),
    ("wonderhop rejects a score above the native total",
      WONDERHOP_SHARE.replace("1680/2800", "2801/2800"),
      []),
    ("wonderhop rejects a missing rarest-answer line",
      WONDERHOP_SHARE.replace("Rarest answer: 0.02% 🤯\n", ""),
      []),
    ("wonderhop rejects a malformed rarest-answer percentage",
      WONDERHOP_SHARE.replace("0.02%", "0.02"),
      []),
    ("wonderhop rejects an out-of-range rarest-answer percentage",
      WONDERHOP_SHARE.replace("0.02%", "100.01%"),
      []),
    ("wonderhop rarity never leaks from the next share",
      WONDERHOP_SHARE.replace("Rarest answer: 0.02% 🤯\n", "")
      + "\n" + WONDERHOP_SHARE.replace("#88", "#89"),
      [("Wonderhop", "#89", 0, "1680/2800 · rarest 0.02%")]),
    ("trivmount chat mention", "hey did you play Trivmount #40 guys", []),
]


# The compact CASES tuples don't expose rank_score, so verify the ranking key
# explicitly for games where "higher result is better" could be inverted.
# (case name, paste text, expected (game, puzzle_id, solved, rank_score, display_score))
RANK_CASES = [
    ("maptap ranks final score higher-is-better",
     MAPTAP_SHARE,
     [("Maptap", "November 15", 1, -863.0, "863 pts")]),
    ("maptap zero is completed, not DNF",
     MAPTAP_ZERO_SHARE,
     [("Maptap", "December 3", 1, 0.0, "0 pts")]),
    ("history full ranks by negative placements",
     "History in Order №214 · 6/6",
     [("History in Order", "#214", 1, -6.0, "6/6")]),
    ("history partial ranks by negative placements",
     "History in Order №214 · 4/6",
     [("History in Order", "#214", 0, -4.0, "4/6")]),
    ("history uses the native total, not a hardcoded one",
     "History in Order №300 · 8/10",
     [("History in Order", "#300", 0, -8.0, "8/10")]),
    ("magnitudle current serial header ranks higher points better",
     "Size It Up\n#98\nScore: 230/500",
     [("Magnitudle (Size It Up)", "#98", 1, -230.0, "230/500")]),
    ("farflung ranks distance higher-is-better with rarity tiebreak",
     "Farflung #49 · 230/500 kmCommon · Common · Common · Common · Rare\n"
     "https://farflung.game/s/fpfcf2?e=49",
     [("Farflung", "#49", 1, -230.0002, "230/500 (Rare)")]),
    ("farflung same distance ranks best rarity better",
     "Farflung #52 · 140/500 km · Common · Uncommon · Rare · Elusive · Farflung\n"
     "https://farflung.game/s/example?e=52",
     [("Farflung", "#52", 1, -140.0004, "140/500 (Farflung)")]),
    ("krillion ranks final score higher-is-better",
     "Krillion #137 🦐\n300\n\n🐟🐟🦑🐟🦑🐟🦑",
     [("Krillion", "#137", 1, -300.0, "300 pts")]),
    ("ponor ranks final score higher-is-better",
     "Ponor #62 🤿\n275 b\n\n🐟🦈🐟🫧🐟🐟🐙\n\n"
     "Hraj taky 👉 ponor.cz/?z=s&od=0dtqnms0es",
     [("Ponor", "#62", 1, -275.0, "275 b")]),
    ("ponor challenge depth normalizes to native points",
     PONOR_CHALLENGE_SHARE,
     [("Ponor", "#63", 1, -290.0, "290 b")]),
    ("kabloom correct count dominates with time as the tiebreak",
     KABLOOM_SHARE,
     [("Kabloom", "#65", 1, -8 + 38 * 0.000001, "8/8 · 0:38")]),
    ("kabloom equal correct counts carry the timer tiebreak",
     KABLOOM_SHARE.replace("0:38", "0:45"),
     [("Kabloom", "#65", 1, -8 + 45 * 0.000001, "8/8 · 0:45")]),
    ("kabloom partial rank stays below every perfect climb",
     KABLOOM_PARTIAL,
     [("Kabloom", "#66", 0, -6 + 62 * 0.000001, "6/8 · 1:02")]),
    ("kabloom zero remains a valid graded rank",
     KABLOOM_ZERO,
     [("Kabloom", "#67", 0, 123 * 0.000001, "0/8 · 2:03")]),
    ("hopwink found count dominates with time as the tiebreak",
      HOPWINK_SHARE,
      [("Hopwink", "#11", 0, -12 + 227 * 0.000001, "12/15 · 3:47")]),
    ("hopwink equal found counts carry the timer tiebreak",
      HOPWINK_SHARE.replace("3:47", "3:40"),
      [("Hopwink", "#11", 0, -12 + 220 * 0.000001, "12/15 · 3:40")]),
    ("hopwink more found beats a faster smaller count",
      HOPWINK_SHARE.replace("12/15", "13/15").replace("3:47", "9:59"),
      [("Hopwink", "#11", 0, -13 + 599 * 0.000001, "13/15 · 9:59")]),
    ("hopwink h:mm:ss contributes all elapsed seconds",
      HOPWINK_SHARE.replace("3:47", "1:02:03"),
      [("Hopwink", "#11", 0, -12 + 3723 * 0.000001, "12/15 · 1:02:03")]),
    ("hopwink zero remains a valid graded rank",
      HOPWINK_ZERO,
      [("Hopwink", "#11", 0, 260 * 0.000001, "0/15 · 4:20")]),
    ("wonderhop total dominates with rarest answer as the tiebreak",
      WONDERHOP_SHARE,
      [("Wonderhop", "#88", 0, -1680 + 0.02 / 10000, "1680/2800 · rarest 0.02%")]),
    ("wonderhop equal totals carry the rarest-answer tiebreak",
      WONDERHOP_SHARE.replace("0.02%", "0.01%"),
      [("Wonderhop", "#88", 0, -1680 + 0.01 / 10000, "1680/2800 · rarest 0.01%")]),
    ("wonderhop perfect total is solved",
      WONDERHOP_PERFECT,
      [("Wonderhop", "#88", 1, -2800 + 0.02 / 10000, "2800/2800 · rarest 0.02%")]),
    ("wonderhop zero remains a valid graded rank",
      WONDERHOP_ZERO,
      [("Wonderhop", "#88", 0, 0.02 / 10000, "0/2800 · rarest 0.02%")]),
    ("cutle perfect target is the best native score",
     CUTLE_PERFECT,
     [("Cutle", "#401", 1, -50.0, "50:50")]),
    ("cutle miss ranks by the smaller ratio side",
     CUTLE_MISS,
     [("Cutle", "#401", 0, -39.0, "61:39")]),
    ("cutle mirrored ratios tie",
     CUTLE_MISS.replace("61:39", "39:61"),
     [("Cutle", "#401", 0, -39.0, "39:61")]),
    ("cutle winning boundary shares the native score",
     CUTLE_PERFECT.replace("🎉 50:50 🎉", "✅ 48:52 ✅"),
     [("Cutle", "#401", 1, -48.0, "48:52")]),
    ("eraly ranks final score higher-is-better",
     "Eraly #46 · I travelled to 1709 AD▰▰▰▰▰▱▱▱▱▱ 355/700\n"
     "🟦🟩🟧🟩🟩🟧🟧",
     [("Eraly", "#46", 1, -355.0, "355/700")]),
    ("somebodle ranks fewer guesses first",
     "Somebodle #36 · 2/6",
     [("Somebodle", "#36", 1, 2.0, "2/6")]),
    ("metazooa singular guess keeps native rank",
     METAZOOA_ONE_GUESS_SHARE,
     [("Metazooa", "#1234", 1, 1.0, "1 guess")]),
    ("metaflora solved ranks by integer guesses",
     METAFLORA_SHARE,
     [("Metaflora", "#1186", 1, 19.0, "19 guesses")]),
    ("metaflora singular guess keeps native rank",
     METAFLORA_SHARE.replace("19 guesses", "1 guess"),
     [("Metaflora", "#1186", 1, 1.0, "1 guess")]),
    ("metaflora gave up is unsolved DNF",
     "🌿 Plant #1186 🌿\nI gave up after 12 guesses.",
     [("Metaflora", "#1186", 0, 999.0, "DNF")]),
    ("metaflora stumped is unsolved DNF",
     METAFLORA_SHARE.replace(
         "I figured it out in 19 guesses!", "I was stumped by today's game!"
     ),
     [("Metaflora", "#1186", 0, 999.0, "DNF")]),
    ("plain ranks higher altitude first",
     "Plain #47 ✈️ 5,583 m\n🎯🟨🟥🎯🟩🟥🟧\nTop 9% today",
     [("Plain", "#47", 1, -5583.0009, "5,583 m (Top 9%)")]),
    ("plain jetish share without crowd rank",
     "Plain #52 ✈️ 2,989 m\n🎯🟨🟥🟧🟥🟥🟥\nCan you beat me? 👇\nhttps://jetish.com/c/A2JE65",
     [("Plain", "#52", 1, -2989.0, "2,989 m")]),
    ("fermi ranks lower error first with a tiny crowd-rank tiebreak",
     FERMI_SHARE,
     [("Fermi", "#135", 1, 4.8567, "4.85× (Top 67%)")]),
    ("fermi without crowd rank has no tiebreak",
     FERMI_SHARE.replace(" · top 67%", ""),
     [("Fermi", "#135", 1, 4.85, "4.85×")]),
    ("fermi lower crowd rank wins only an exact multiplier tie",
     FERMI_SHARE.replace("top 67%", "top 12%"),
     [("Fermi", "#135", 1, 4.8512, "4.85× (Top 12%)")]),
    ("physicsle ranks fewer revealed clues first",
     "Physicsle #707 1/5\n🟦⬜⬜⬜⬜\ndaily-le.com/physicsle",
     [("Physicsle", "#707", 1, 1.0, "1/5")]),
    ("poopguessr ranks fewer guesses first",
     POOPGUESSR_SHARE,
     [("PoopGuessr", "#191", 1, 2.0, "2/6")]),
    ("poopguessr failure uses the shared DNF sentinel",
     "💩 PoopGuessr #192 X/6",
     [("PoopGuessr", "#192", 0, 99.0, "X/6")]),
    ("atomixquest ranks higher star totals first",
     ATOMIXQUEST_SHARE,
     [("AtomixQuest", "08/12", 1, -19.0, "19/20 ★")]),
    ("atomixquest partial remains a measurable graded result",
     ATOMIXQUEST_PARTIAL,
     [("AtomixQuest", "09/12", 0, -9.0, "9/20 ★")]),

    # --- Shrimply ---
    ("shrimply ranks fewer guesses first with a heat tiebreak",
     "Shrimply Countries #97 · 3/6\n🐋🟧🟧🦐",
     [("Shrimply (Countries)", "#97", 1, 3 + 2 / 7, "3/6")]),
    ("shrimply hotter misses rank better at equal guesses",
     "Shrimply Countries #97 · 3/6\n🐋🟥🟥🦐",
     [("Shrimply (Countries)", "#97", 1, 3.0, "3/6")]),
    ("shrimply coldest misses stay under the next guess count",
     "Shrimply Countries #97 · 2/6\n🐋⬜🦐",
     [("Shrimply (Countries)", "#97", 1, 2.75, "2/6")]),
    ("shrimply one-guess win has no heat tiebreak",
     "Shrimply Countries #99 · 1/6\n🐋🦐",
     [("Shrimply (Countries)", "#99", 1, 1.0, "1/6")]),
    ("shrimply failure uses the shared DNF sentinel",
     "Shrimply Countries #98 · X/6",
     [("Shrimply (Countries)", "#98", 0, 99.0, "X/6")]),
    ("shrimply inconsistent heat row falls back to flat tries",
     "Shrimply Countries #101 · 3/6\n🐋🟧🦐",
     [("Shrimply (Countries)", "#101", 1, 3.0, "3/6")]),

    # --- Shellennium ---
    ("shellennium ranks with the shared heat tiebreak",
     "Shellennium #82 · 5/6\n⛳⬜🟨🟨🟥🦀",
     [("Shellennium", "#82", 1, 5 + 7 / 13, "5/6")]),
    ("shellennium hotter misses rank better at equal guesses",
     "Shellennium #12 · 4/6\n⛳🟥🟥🟥🦀",
     [("Shellennium", "#12", 1, 4.0, "4/6")]),
    ("shellennium coldest misses stay under the next guess count",
     "Shellennium #86 · 2/6\n⛳⬜🦀",
     [("Shellennium", "#86", 1, 2.75, "2/6")]),
    ("shellennium failure uses the shared DNF sentinel",
     "Shellennium #83 · X/6",
     [("Shellennium", "#83", 0, 99.0, "X/6")]),

    # --- City2City ---
    ("city2city ranks lower minutes first",
     "City2City 79\nGuam to Athens\n🟥🟨🟥🟨🟩\n24h 45m (fastest 20h 05m), 3 flights",
     [("City2City", "#79", 1, 1485.0, "24h 45m (fastest 20h 05m)")]),
    ("city2city fastest bracket does not break ties",
     "City2City 86\nRome to Auckland\n🟩🟩🟩\n19h 00m (fastest 17h 15m), 2 flights",
     [("City2City", "#86", 1, 1140.0, "19h 00m (fastest 17h 15m)")]),
    ("city2city gave up uses the shared DNF sentinel",
     "City2City 83\nCairo to Honolulu\n🟧🟥🟥\nShowed the route after 2 flights",
     [("City2City", "#83", 0, 10000.0, "DNF")]),

    # --- Wormillion ---
    ("wormillion ranks higher points first with an obscurity tiebreak",
     "Wormillion #109 · 4,604 pts · Deep Rock\n"
     "🟨🟫🟨🟫🟧⬜🟨🟨🟨⬜\n"
     "378 deep · 36% avg obscurity",
     [("Wormillion", "#109", 1, -4604.0 - 36 / 10000, "4,604 pts (Deep Rock)")]),
    ("wormillion more obscure average wins an equal-points tie",
     "Wormillion #114 · 4,604 pts · Deep Rock\n"
     "378 deep · 41% avg obscurity",
     [("Wormillion", "#114", 1, -4604.0 - 41 / 10000, "4,604 pts (Deep Rock)")]),
    ("wormillion without an obscurity stat ranks flat",
     "Wormillion #111 · 980 pts · Topsoil\n154 deep",
     [("Wormillion", "#111", 1, -980.0, "980 pts (Topsoil)")]),
]


def roughly_grid_tiebreak_checks() -> tuple[int, list[str]]:
    """Verify the midpoint average stays primary and the native best only breaks ties."""
    failures: list[str] = []
    checks = 0

    def check(name, actual, expected):
        nonlocal checks
        checks += 1
        if actual != expected:
            failures.append(f"{name}\n  expected: {expected!r}\n  got:      {actual!r}")

    def check_close(name, actual, expected, tolerance=1e-9):
        nonlocal checks
        checks += 1
        if not isinstance(actual, (int, float)) or abs(actual - expected) > tolerance:
            failures.append(f"{name}\n  expected: {expected!r} (+-{tolerance})\n  got:      {actual!r}")

    # Full user example: grid midpoint ~65% is primary, best 95% is the tiny tiebreak.
    full = parse_all_games(ROUGHLY_FULL_SHARE)
    check("full share count", len(full), 1)
    result = full[0]
    check("full game/mode", result["game"], "Roughly (Where)")
    check("full puzzle id", result["puzzle_id"], "#321")
    check("full solved", result["solved"], 1)
    check_close("full base rank keeps midpoint average", result["base_rank_score"], -65.0)
    check_close("full rank adds best/10000 tiebreak", result["rank_score"], -65.0095)
    check("full display keeps coarse midpoint estimate", result["display_score"],
          "~65% · best 95%")
    check("full duel url", result["extra_url"], "https://roughly.is/d/er6zn2erwp")

    # Same grid mean, different native best: primary tie, higher exact percentile wins.
    low = parse_all_games(ROUGHLY_SAME_GRID_LOW_BEST)[0]
    check("same-grid low display", low["display_score"], "~65% · best 60%")
    check_close("same-grid midpoint tie", low["base_rank_score"], result["base_rank_score"], 0.0)
    check("same-grid higher best strictly outranks", low["rank_score"] > result["rank_score"], True)
    check_close("same-grid rank gap is only the percentile delta",
                result["rank_score"] - low["rank_score"], -(95 - 60) / 10000.0)

    # Legacy no-grid share: ordinary percentile ranking, no second tiebreak.
    legacy = parse_all_games(ROUGHLY_LEGACY_SHARE)[0]
    check("legacy game/mode", legacy["game"], "Roughly (Where from)")
    check("legacy rank", legacy["rank_score"], -97.0)
    check("legacy base rank", legacy["base_rank_score"], -97.0)
    check("legacy display", legacy["display_score"], "Top 3% (97%)")
    check("legacy duel url", legacy["extra_url"], "https://roughly.is/d/abC123")

    # Existing all-round grid fixture keeps its midpoint value and gains the best label.
    all_round = parse_all_games(ROUGHLY_ALL_ROUND_GRID)[0]
    check_close("all-round grid base rank", all_round["base_rank_score"], -79.0)
    check_close("all-round grid rank", all_round["rank_score"], -79.0099)
    check("all-round grid display", all_round["display_score"], "~79% · best 99%")
    check("all-round grid duel url", all_round["extra_url"], "https://roughly.is/d/cqsdamg898")

    # Multi-share scoping: each tail keeps its own mode, grid, and duel link.
    multi = parse_all_games(ROUGHLY_MULTI_SHARE)
    check("multi-share count", len(multi), 2)
    check("multi-share urls", [m["extra_url"] for m in multi],
          [None, "https://roughly.is/d/second123"])
    check("multi-share displays", [m["display_score"] for m in multi],
          ["Top 3% (97%)", "~92% · best 24%"])
    check_close("multi-share no-grid rank", multi[0]["rank_score"], -97.0)
    check_close("multi-share grid base rank", multi[1]["base_rank_score"], -92.5)
    check_close("multi-share grid rank", multi[1]["rank_score"], -92.5024)

    return checks, failures


def fermi_tiebreak_checks() -> tuple[int, list[str]]:
    """The final multiplier dominates; top-% only breaks an exact tie."""
    failures: list[str] = []
    checks = 0

    def check(name, actual, expected):
        nonlocal checks
        checks += 1
        if actual != expected:
            failures.append(f"{name}\n  expected: {expected!r}\n  got:      {actual!r}")

    baseline = parse_all_games(FERMI_SHARE)[0]
    better_multiplier = parse_all_games(
        FERMI_SHARE.replace("4.85× score · top 67%", "4.84× score · top 99%")
    )[0]
    better_crowd_rank = parse_all_games(
        FERMI_SHARE.replace("top 67%", "top 12%")
    )[0]
    no_crowd_rank = parse_all_games(
        FERMI_SHARE.replace(" · top 67%", "")
    )[0]
    check("lower final error beats a worse crowd rank",
          better_multiplier["rank_score"] < baseline["rank_score"], True)
    check("same error prefers the lower top percentage",
          better_crowd_rank["rank_score"] < baseline["rank_score"], True)
    check("crowd rank is a tiebreak, not a required field",
          no_crowd_rank["rank_score"], 4.85)
    return checks, failures


def kabloom_tiebreak_checks() -> tuple[int, list[str]]:
    """Correct answers dominate; elapsed time only orders equal scores."""
    failures: list[str] = []
    checks = 0

    def check(name, actual, expected):
        nonlocal checks
        checks += 1
        if actual != expected:
            failures.append(f"{name}\n  expected: {expected!r}\n  got:      {actual!r}")

    baseline = parse_all_games(KABLOOM_SHARE)[0]
    faster_equal = parse_all_games(KABLOOM_SHARE.replace("0:38", "0:31"))[0]
    slower_equal = parse_all_games(KABLOOM_SHARE.replace("0:38", "0:45"))[0]
    fast_partial = parse_all_games(
        KABLOOM_PARTIAL.replace("6/8", "7/8").replace("1:02", "0:01")
    )[0]
    check("a faster equal-correct climb ranks first",
          faster_equal["rank_score"] < baseline["rank_score"], True)
    check("a slower equal-correct climb ranks behind",
          baseline["rank_score"] < slower_equal["rank_score"], True)
    check("a perfect climb beats a faster partial climb",
          baseline["rank_score"] < fast_partial["rank_score"], True)
    check("only the perfect climb is solved",
          (baseline["solved"], fast_partial["solved"]), (1, 0))
    return checks, failures


def hopwink_tiebreak_checks() -> tuple[int, list[str]]:
    """Found references dominate; elapsed time only orders equal counts."""
    failures: list[str] = []
    checks = 0

    def check(name, actual, expected):
        nonlocal checks
        checks += 1
        if actual != expected:
            failures.append(f"{name}\n  expected: {expected!r}\n  got:      {actual!r}")

    baseline = parse_all_games(HOPWINK_SHARE)[0]
    faster_equal = parse_all_games(HOPWINK_SHARE.replace("3:47", "3:40"))[0]
    slower_equal = parse_all_games(HOPWINK_SHARE.replace("3:47", "3:55"))[0]
    more_found_slower = parse_all_games(
        HOPWINK_SHARE.replace("12/15", "13/15").replace("3:47", "9:59")
    )[0]
    perfect_slow = parse_all_games(HOPWINK_PERFECT.replace("3:47", "59:59"))[0]
    fast_partial = parse_all_games(
        HOPWINK_SHARE.replace("12/15", "14/15").replace("3:47", "0:01")
    )[0]
    near_limit = parse_all_games(
        HOPWINK_SHARE.replace("12/15", "14/15").replace("3:47", "277:46:39")
    )[0]
    fast_lower_count = parse_all_games(
        HOPWINK_SHARE.replace("12/15", "13/15").replace("3:47", "0:01")
    )[0]
    check("a faster equal-found scene ranks first",
          faster_equal["rank_score"] < baseline["rank_score"], True)
    check("a slower equal-found scene ranks behind",
          baseline["rank_score"] < slower_equal["rank_score"], True)
    check("more found references beat a faster smaller count",
          more_found_slower["rank_score"] < baseline["rank_score"], True)
    check("a perfect scene beats a much faster partial scene",
          perfect_slow["rank_score"] < fast_partial["rank_score"], True)
    check("a sub-million-second fraction cannot erase a found-count edge",
          near_limit["rank_score"] < fast_lower_count["rank_score"], True)
    check("only the perfect scene is solved",
          (perfect_slow["solved"], fast_partial["solved"]), (1, 0))
    return checks, failures


def wonderhop_tiebreak_checks() -> tuple[int, list[str]]:
    """Total score dominates; lower rarest-answer percentage orders ties."""
    failures: list[str] = []
    checks = 0

    def check(name, actual, expected):
        nonlocal checks
        checks += 1
        if actual != expected:
            failures.append(f"{name}\n  expected: {expected!r}\n  got:      {actual!r}")

    baseline = parse_all_games(WONDERHOP_SHARE)[0]
    rarer_equal = parse_all_games(WONDERHOP_SHARE.replace("0.02%", "0.01%"))[0]
    less_rare_equal = parse_all_games(WONDERHOP_SHARE.replace("0.02%", "0.03%"))[0]
    higher_total_less_rare = parse_all_games(
        WONDERHOP_SHARE.replace("1680/2800", "1681/2800").replace("0.02%", "99%")
    )[0]
    lower_total_rarer = parse_all_games(
        WONDERHOP_SHARE.replace("1680/2800", "1679/2800").replace("0.02%", "0%")
    )[0]
    common_equal = parse_all_games(WONDERHOP_SHARE.replace("0.02%", "100%"))[0]
    perfect_common = parse_all_games(WONDERHOP_PERFECT.replace("0.02%", "100%"))[0]
    near_perfect_rare = parse_all_games(
        WONDERHOP_SHARE.replace("1680/2800", "2799/2800").replace("0.02%", "0%")
    )[0]
    check("a lower rarest-answer percentage wins an equal total",
          rarer_equal["rank_score"] < baseline["rank_score"], True)
    check("a higher rarest-answer percentage loses an equal total",
          baseline["rank_score"] < less_rare_equal["rank_score"], True)
    check("a higher total beats a much lower rarest-answer percentage",
          higher_total_less_rare["rank_score"] < baseline["rank_score"], True)
    check("a lower total cannot use rarity to pass a higher total",
          baseline["rank_score"] < lower_total_rarer["rank_score"], True)
    check("even a 100 percent rarity cannot erase a one-point total edge",
          common_equal["rank_score"] < lower_total_rarer["rank_score"], True)
    check("a perfect total beats a near-perfect rarer result",
          perfect_common["rank_score"] < near_perfect_rare["rank_score"], True)
    check("only the perfect total is solved",
          (perfect_common["solved"], baseline["solved"]), (1, 0))
    return checks, failures


def main() -> int:
    failures = 0
    for name, text, expected in CASES:
        got = parse_all_games(text)
        got_tuples = [(g["game"], g["puzzle_id"], g["solved"], g["display_score"]) for g in got]
        if got_tuples != expected:
            failures += 1
            print(f"FAIL {name}")
            print(f"  text:     {text!r}")
            print(f"  expected: {expected}")
            print(f"  got:      {got_tuples}")
        else:
            printable = [f"{g} {d}" for g, _, _, d in expected] or ["(no match)"]
            print(f"ok   {name}: {', '.join(printable)}")
    for name, text, expected in RANK_CASES:
        got = parse_all_games(text)
        got_tuples = [(g["game"], g["puzzle_id"], g["solved"], g["rank_score"], g["display_score"]) for g in got]
        if got_tuples != expected:
            failures += 1
            print(f"FAIL {name} (rank_score)")
            print(f"  text:     {text!r}")
            print(f"  expected: {expected}")
            print(f"  got:      {got_tuples}")
        else:
            printable = [f"{g} rank={r} {d}" for g, _, _, r, d in expected] or ["(no match)"]
            print(f"ok   {name}: {', '.join(printable)}")
    total = len(CASES) + len(RANK_CASES)
    extra_total, extra_failures = roughly_grid_tiebreak_checks()
    total += extra_total
    failures += len(extra_failures)
    for failure in extra_failures:
        print(f"FAIL {failure}")
    if not extra_failures:
        print(f"ok   roughly grid midpoint primary / best-round tiebreak ({extra_total} checks)")
    fermi_total, fermi_failures = fermi_tiebreak_checks()
    total += fermi_total
    failures += len(fermi_failures)
    for failure in fermi_failures:
        print(f"FAIL {failure}")
    if not fermi_failures:
        print(f"ok   Fermi final multiplier primary / crowd-rank tiebreak ({fermi_total} checks)")
    kabloom_total, kabloom_failures = kabloom_tiebreak_checks()
    total += kabloom_total
    failures += len(kabloom_failures)
    for failure in kabloom_failures:
        print(f"FAIL {failure}")
    if not kabloom_failures:
        print(f"ok   Kabloom correct count primary / timer tiebreak ({kabloom_total} checks)")
    hopwink_total, hopwink_failures = hopwink_tiebreak_checks()
    total += hopwink_total
    failures += len(hopwink_failures)
    for failure in hopwink_failures:
        print(f"FAIL {failure}")
    if not hopwink_failures:
        print(f"ok   Hopwink found count primary / timer tiebreak ({hopwink_total} checks)")
    wonderhop_total, wonderhop_failures = wonderhop_tiebreak_checks()
    total += wonderhop_total
    failures += len(wonderhop_failures)
    for failure in wonderhop_failures:
        print(f"FAIL {failure}")
    if not wonderhop_failures:
        print(f"ok   Wonderhop total primary / rarest-answer tiebreak ({wonderhop_total} checks)")
    print(f"\n{total - failures}/{total} cases passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
