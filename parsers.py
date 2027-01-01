"""Game result parsers. parse_all_games scans a message and returns one dict per result:
{game, puzzle_id, solved (1/0), rank_score (LOWER IS ALWAYS BETTER), display_score, extra_url}
"""
import math
import re

import config
import games

# Farflung rarity names, from least to most valuable. A miss is a valid pin
# result worth zero km, but is never the "best tip". The index only provides a
# tiny same-distance leaderboard tiebreak; the chart uses kilometers directly.
FARFLUNG_RARITIES = ("Common", "Uncommon", "Rare", "Elusive", "Farflung")
FARFLUNG_MISS = "Miss"
_FARFLUNG_TIP_PATTERN = "|".join((FARFLUNG_MISS, *FARFLUNG_RARITIES))

# Andromeda Projects guess dailies (Shrimply, Shellennium) share one heat
# scale: each miss is one band, cold to hot, and a win ends on the game's
# mascot marker. Hotter misses mean the player got close sooner, so a solved
# run's rank adds a fraction below the next integer for the heat left on the
# table. A missing or inconsistent heat row falls back to the flat tries.
_HEAT_BANDS = {"⬜": 0, "🟨": 1, "🟧": 2, "🟥": 3}


def _c2c_duration(minutes: int) -> str:
    """City2City's own duration(): hours and two-digit minutes, or bare minutes."""
    if minutes >= 60:
        return f"{minutes // 60}h {minutes % 60:02d}m"
    return f"{minutes}m"


# A City2City time line: "24h 45m (fastest 20h 05m), 3 flights". The fastest
# bracket and the flight count are optional; sub-hour times skip the hours.
_C2C_TIME_LINE = re.compile(
    r"^(?:(\d+)\s*h\s+)?(\d{1,2})\s*m"
    r"(?:\s*\(\s*fastest\s+(?:(\d+)\s*h\s+)?(\d{1,2})\s*m\s*\))?"
    r"(?:,\s*(\d+)\s+flights?)?\s*$", re.IGNORECASE
)
_C2C_GAVE_UP = re.compile(
    r"^Showed the route (?:after\s+(\d+)\s+flights?|before any flight)\s*$",
    re.IGNORECASE
)


def _heat_tiebreak_rank(tries: int, heat_row: str | None, start: str, win: str) -> float:
    """Flat tries rank, tightened when the share's heat row is consistent.

    A win's row is its misses (hottest is closest) followed by the win marker;
    a one-guess win has no misses and no tiebreak.
    """
    rank = float(tries)
    if not heat_row:
        return rank
    emojis = re.findall(f"[{start}{''.join(_HEAT_BANDS)}{win}💀]", heat_row)
    if emojis and emojis[0] == start:
        emojis = emojis[1:]
    if (len(emojis) == tries and emojis[-1] == win
            and all(square in _HEAT_BANDS for square in emojis[:-1])):
        misses = emojis[:-1]
        total = 3 * len(misses)
        if total:
            rank += (total - sum(_HEAT_BANDS[square] for square in misses)) / (total + 1)
    return rank


def parse_all_games(text: str, board_date: str | None = None) -> list[dict]:
    """Parse every supported result in ``text``.

    ``board_date`` is the day the caller will store the results under. Passing
    it keeps rotation gating on that same day even if midnight passes while the
    message is being handled; when omitted, the current board date is used.
    """
    results = []

    # 1. METAZOOA (Animal #1190); stumped means the player ran out of guesses.
    for m in re.finditer(
        r"Animal #(\d+).*?\n(?:I figured it out in (\d+) guess(?:es)?!"
        r"|I gave up[^\n]*|I was stumped[^\n]*)",
        text, re.IGNORECASE
    ):
        pid, guesses = m.group(1), m.group(2)
        solved = 1 if guesses else 0
        g_val = int(guesses) if guesses else 999
        results.append({
            "game": "Metazooa",
            "puzzle_id": f"#{pid}",
            "solved": solved,
            "rank_score": float(g_val),
            "display_score": (
                f"{g_val} {'guess' if g_val == 1 else 'guesses'}"
            ) if solved else "DNF",
            "extra_url": None
        })

    # 1b. METAFLORA (Plant #1186); same taxonomy mechanics as Metazooa. Stumped
    # means the player ran out of guesses; solved runs use 1-20 guesses.
    for m in re.finditer(
        r"Plant #(\d+).*?\n(?:I figured it out in (\d+) guess(?:es)?!"
        r"|I gave up[^\n]*|I was stumped[^\n]*)",
        text, re.IGNORECASE
    ):
        pid, guesses = m.group(1), m.group(2)
        solved = 1 if guesses else 0
        g_val = int(guesses) if guesses else 999
        results.append({
            "game": "Metaflora",
            "puzzle_id": f"#{pid}",
            "solved": solved,
            "rank_score": float(g_val),
            "display_score": (
                f"{g_val} {'guess' if g_val == 1 else 'guesses'}"
            ) if solved else "DNF",
            "extra_url": None
        })

    # 2. CENTUMTH (Centumth Nov 2, 2026 - Topic ... Total: 217/490)
    for m in re.finditer(
        r"Centumth ([A-Za-z]+ \d+, \d{4}) - ([^\n]+)\n(?:[^\n]+\n)?Total:\s*(\d+)/490",
        text
    ):
        date_str, topic, pts = m.group(1), m.group(2).strip(), int(m.group(3))
        results.append({
            "game": "Centumth",
            "puzzle_id": f"{date_str} ({topic[:22]}..)" if len(topic) > 22 else f"{date_str} ({topic})",
            "solved": 1 if pts > 0 else 0,
            "rank_score": float(-pts),  # Higher points = lower rank_score
            "display_score": f"{pts}/490",
            "extra_url": None
        })

    # 3. REDACTLE (Redactle #1670 — stats may be on the same line or the next one;
    # hint cost is 10 guesses per 👆 and 100 guesses per 💬. Shares may start
    # with either I or We.)
    for m in re.finditer(
        r"(?:I|We) (cracked|gave up on) Redactle #(\d+) (?:in|after) (\d+) guess(?:es)?\b([^\n]*)(?:\n([^\n]+))?",
        text
    ):
        status, pid, guesses = m.group(1), m.group(2), int(m.group(3))
        # A next-line stats block is preferred over the punctuation-only tail
        # captured from the share sentence.
        stats_line = m.group(5) or m.group(4) or ""
        solved = 1 if status == "cracked" else 0
        arrow_hints, chat_hints = 0, 0
        h_match = re.search(r"Hints👆(\d+),\s*💬(\d+)", stats_line)
        if h_match:
            arrow_hints, chat_hints = int(h_match.group(1)), int(h_match.group(2))
        else:
            # The generic "Hints: N" format counts all hints at the 👆 price.
            h2_match = re.search(r"Hints:\s*(\d+)", stats_line)
            if h2_match:
                arrow_hints = int(h2_match.group(1))
        hints = arrow_hints + chat_hints
        hint_penalty = arrow_hints * 10 + chat_hints * 100
        # Parse time: "⏱️ 6m16s" (emoji with or without variation selector)
        t_match = re.search(r"⏱️?\s*(?:(\d+)h)?(?:(\d+)m)?(\d+)s", stats_line)
        secs = 0
        if t_match:
            secs = (int(t_match.group(1) or 0) * 3600 +
                    int(t_match.group(2) or 0) * 60 +
                    int(t_match.group(3) or 0))
        time_str = re.search(r"⏱️?\s*([0-9hms]+)", stats_line)
        t_disp = f" ({time_str.group(1)})" if time_str else ""
        h_disp = f", {hints}h" if hints > 0 else ""

        # Solved beats unsolved; then fewer guesses, fewer hints, faster time
        base = guesses if solved else (10000 + guesses)
        rank_score = base + hint_penalty + (secs * 0.000001)

        results.append({
            "game": "Redactle",
            "puzzle_id": f"#{pid}",
            "solved": solved,
            "rank_score": rank_score,
            "display_score": f"{guesses}g{h_disp}{t_disp}" if solved else f"DNF ({guesses}g)",
            "extra_url": None
        })

    # 4. FLAGLE (#Flagle #1715 (02.11.2026) 3/6)
    for m in re.finditer(
        r"#Flagle #(\d+)\s*\([^)]+\)\s*([1-6X])/6\s*\n((?:[🟥🟩⬛⬜]+\n?)+)([^\n]*)",
        text
    ):
        pid, score_ch, _grid, bonus_line = m.group(1), m.group(2), m.group(3), m.group(4).strip()
        solved = 0 if score_ch == "X" else 1
        tries = int(score_ch) if solved else 99
        # Count bonus emojis if present (e.g., 🗺️🛡️⛳️🧭🪙)
        bonus_emojis = "".join(c for c in bonus_line if c in "🗺️🛡️⛳🧭🪙")
        bonus_count = len([c for c in bonus_line if c in "🗺🛡⛳🧭🪙"])
        rank_score = float(tries) - (bonus_count * 0.05)
        disp = f"{score_ch}/6" + (f" {bonus_emojis}" if bonus_emojis else "")
        results.append({
            "game": "Flagle",
            "puzzle_id": f"#{pid}",
            "solved": solved,
            "rank_score": rank_score,
            "display_score": disp,
            "extra_url": None
        })

    # 5. WORLDLE (#Worldle #1746 (02.11.2026) 4/6 (100%))
    for m in re.finditer(
        r"#Worldle #(\d+)\s*\([^)]+\)\s*([1-6X])/6\s*\((\d+)%\)",
        text
    ):
        pid, score_ch, pct = m.group(1), m.group(2), int(m.group(3))
        solved = 0 if score_ch == "X" else 1
        tries = int(score_ch) if solved else 99
        rank_score = float(tries) - (pct * 0.001)
        results.append({
            "game": "Worldle",
            "puzzle_id": f"#{pid}",
            "solved": solved,
            "rank_score": rank_score,
            "display_score": f"{score_ch}/6 ({pct}%)",
            "extra_url": None
        })

    # 6. TRAVLE (#travle #1419 +4 (3 rady))
    # Scored/failed-with-X form. The score must be separated from the puzzle id,
    # otherwise "#1421 (3 pryč)" would misparse as id #142 with score 1.
    for m in re.finditer(
        r"#travle #(\d+)\s+([+\-]?\d+|X)(?:\s*\(([^)]+)\))?",
        text, re.IGNORECASE
    ):
        pid, score_str, note = m.group(1), m.group(2), m.group(3)
        solved = 0 if score_str.upper() == "X" else 1
        extra_guesses = int(score_str) if solved else 999
        hints = 0
        if note:
            h_m = re.search(r"(\d+)\s*(?:rad|hint)", note, re.IGNORECASE)
            if h_m:
                hints = int(h_m.group(1))
        # Hints cost like guesses, increasingly: 1st +1, 2nd +2, 3rd +3 (triangular)
        rank_score = float(extra_guesses) + (hints * (hints + 1) / 2)
        note_disp = f" ({note})" if note else ""
        results.append({
            "game": "Travle",
            "puzzle_id": f"#{pid}",
            "solved": solved,
            "rank_score": rank_score,
            "display_score": f"{score_str}{note_disp}",
            "extra_url": None
        })

    # 6b. TRAVLE unfinished run: "#travle #1421 (3 pryč)" / "(3 away)" — no score,
    # just a note saying how far from connecting (any locale). DNF, ranked by distance.
    for m in re.finditer(
        r"#travle #(\d+)\s*\(([^)]+)\)",
        text, re.IGNORECASE
    ):
        pid, note = m.group(1), m.group(2)
        away_m = re.match(r"\s*(\d+)", note)
        away = int(away_m.group(1)) if away_m else 499
        results.append({
            "game": "Travle",
            "puzzle_id": f"#{pid}",
            "solved": 0,
            "rank_score": float(500 + away),  # after all successes; closer finish = better
            "display_score": f"DNF ({note})",
            "extra_url": None
        })

    # 7. GLOBLE (🌎 Nov 1, 2026 🌍 ... N grid rows ... 🟩 = 3)
    for m in re.finditer(
        r"[🌎🌍🌏]\s*([A-Za-z]+ \d+, \d{4})\s*[🌎🌍🌏].*?\n(?:[^\n]*\n)*?[🟧🟥🟨🟩⬜⬛]+\s*=\s*(\d+)",
        text
    ):
        date_str, guesses = m.group(1), int(m.group(2))
        results.append({
            "game": "Globle",
            "puzzle_id": date_str,
            "solved": 1,
            "rank_score": float(guesses),
            "display_score": f"{guesses} guesses",
            "extra_url": None
        })

    # 8. ROUGHLY (roughly · Where from? #306 ... Me: better than 97% of players ... https://roughly.is/d/xxxx)
    # The headline percentage is the best round only. The symbol grid gives all rounds:
    # □ <30%, ▧ 30-59%, ▣ 60-84%, ■ 85%+. The game itself doesn't publish
    # a numeric score in this share text, so estimate it from tier midpoints.
    ROUGHLY_TIER_SCORES = {"□": 0.15, "▧": 0.45, "▣": 0.725, "■": 0.925}
    for m in re.finditer(
        r"roughly\s*·\s*([^\n#]+)#(\d+)\s*\n([^\n]+)\nMe:\s*better than (\d+)% of players",
        text, re.IGNORECASE
    ):
        submode = m.group(1).strip().rstrip("?")
        pid = m.group(2)
        pct = int(m.group(4))
        # No-grid shares carry a percentage, not a ratio.
        # Bucketed grid shares already carry a 0..1 estimate.
        # Normalize both to the same scale before comparing them.
        best_pct = pct
        score = pct / 100.0
        display = f"Top {100 - pct}% ({pct}%)"

        # Restrict grid and duel-link parsing to this share only, never the next result.
        tail = text[m.end():]
        next_header = re.search(r"\nroughly\s*·", tail, re.IGNORECASE)
        segment = tail[:next_header.start() if next_header else len(tail)]
        link = re.search(r"https://roughly\.is/d/[a-zA-Z0-9]+", segment)
        duel_url = link.group(0) if link else None
        has_grid = bool(grid_match := re.search(r"(?:^|\n)\s*([□▧▣■]{2,})\s*(?:\n|$)", segment))
        if has_grid:
            tiers = [ROUGHLY_TIER_SCORES[s] for s in grid_match.group(1)]
            score = sum(tiers) / len(tiers)
            display = f"~{score:.0%} · best {best_pct}%"
        # The grid midpoint average is the primary quality. The exact best-round
        # percentile only breaks ties between shares with the same grid average,
        # so it is weighted far below one grid point.
        rank_score = -score * 100
        if has_grid:
            rank_score -= best_pct / 10000.0
        results.append({
            "game": f"Roughly ({submode})",
            "puzzle_id": f"#{pid}",
            "solved": 1,
            "rank_score": rank_score,
            # Coarse pre-tiebreak key so integral grid estimates still trigger
            # curated gif scores. Never persisted; callers store rank_score.
            "base_rank_score": -score * 100,
            "display_score": display,
            "extra_url": duel_url
        })

    # 9. SONGLESS (Songless #431 + multi-row blocks)
    for m in re.finditer(
        r"Songless #(\d+)\s*\n+((?:[⬜🟨🟩🟥⬛]+\s*\[[^\]]+\]\s*\n?)+)",
        text
    ):
        pid, block = m.group(1), m.group(2).strip()
        rows = [r.strip() for r in block.split("\n") if r.strip()]
        total_songs = len(rows)
        solved_songs = 0
        total_tries = 0
        cat_details = []

        for r in rows:
            cat_m = re.search(r"([⬜🟨🟩🟥⬛]+)\s*\[([^\]]+)\]", r)
            if not cat_m:
                continue
            grid, cat_name = cat_m.group(1), cat_m.group(2)
            short_cat = cat_name[:3]
            if "🟩" in grid:
                solved_songs += 1
                try_pos = grid.index("🟩") + 1
                total_tries += try_pos
                cat_details.append(f"{short_cat}:{try_pos}")
            else:
                total_tries += 6
                cat_details.append(f"{short_cat}:X")

        # More solved songs wins; fewer total tries breaks ties
        rank_score = float(-solved_songs * 100 + total_tries)
        detail_str = " ".join(cat_details)
        results.append({
            "game": "Songless",
            "puzzle_id": f"#{pid}",
            "solved": 1 if solved_songs > 0 else 0,
            "rank_score": rank_score,
            "display_score": f"{solved_songs}/{total_songs} ({detail_str})",
            "extra_url": None
        })

    # 10. WORDLE (Pasted text: Wordle 1958 5/6)
    for m in re.finditer(r"Wordle\s+(\d[\d,]*)\s+([1-6X])/6", text):
        pid = m.group(1).replace(",", "")
        score_ch = m.group(2)
        solved = 0 if score_ch == "X" else 1
        tries = int(score_ch) if solved else 99
        results.append({
            "game": "Wordle",
            "puzzle_id": f"#{pid}",
            "solved": solved,
            "rank_score": float(tries),
            "display_score": f"{score_ch}/6",
            "extra_url": None
        })

    # 11. MAGNITUDLE (Magnitudle — Size It Up \n 2026-11-03 \n Score: 199/500 + grid rows)
    for m in re.finditer(
        r"Magnitudle\s*[—–-]\s*([^\n]+)\n(\d{4}-\d{2}-\d{2})\s*\n+\s*Score:\s*(\d+)/500",
        text
    ):
        submode = m.group(1).strip()
        date_str, pts = m.group(2), int(m.group(3))
        results.append({
            "game": f"Magnitudle ({submode})",
            "puzzle_id": date_str,
            "solved": 1 if pts > 0 else 0,
            "rank_score": float(-pts),  # Higher points = lower rank_score
            "display_score": f"{pts}/500",
            "extra_url": None
        })

    # Current Size It Up shares omit the "Magnitudle —" prefix and use a
    # numeric puzzle id instead of an ISO date. Allow blank/CRLF-separated lines.
    for m in re.finditer(
        r"^[ \t]*Size It Up\s+#(\d+)\s+Score:\s*(\d+)/500",
        text, re.IGNORECASE | re.MULTILINE
    ):
        pid, pts = m.group(1), int(m.group(2))
        results.append({
            "game": "Magnitudle (Size It Up)",
            "puzzle_id": f"#{pid}",
            "solved": 1 if pts > 0 else 0,
            "rank_score": float(-pts),
            "display_score": f"{pts}/500",
            "extra_url": None
        })

    # 12. MAJORITY (Majority #64 \n ☆⭐☆☆⭐ \n 2/5 majorities · 52% crowd sync)
    # The percentage may be mangled ("64kkk%") — tolerate a few junk chars before "%".
    # Newer shares can insert a "Bonus round" line between the grid and result.
    for m in re.finditer(
        r"Majority #(\d+)\s*\n(?:[☆⭐]+\s*\n)?(?:Bonus round:\s*[^\n]*\r?\n)?(\d+)/(\d+) majorities · (\d+)[^\d%]{0,5}% crowd sync",
        text
    ):
        pid, maj, total, sync = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4))
        results.append({
            "game": "Majority",
            "puzzle_id": f"#{pid}",
            "solved": 1 if maj > 0 else 0,
            "rank_score": float(-maj * 100 - sync),  # More majorities + higher sync = better
            "display_score": f"{maj}/{total} ({sync}%)",
            "extra_url": None
        })

    # 13. TRIVMOUNT (Trivmount #40 11/12 | #40 ⛰️ 12/12 | #40 ⛰️ SUMMIT + grid row)
    # A win is a perfect climb (total/total), which the share text renders as "SUMMIT".
    # The ⛰️ marker and other decoration between id and score are tolerated.
    for m in re.finditer(
        r"Trivmount #(\d+)[^\d/\n]*(?:(\d+)/(\d+)|(SUMMIT))(?:\s*\n([⬜🟨🟩🟥🟧⬛]+))?",
        text
    ):
        pid = m.group(1)
        if m.group(4):  # SUMMIT = perfect run; take the length from the grid row
            grid = m.group(5) or ""
            total = len(grid) if grid else 12
            correct = total
        else:
            correct, total = int(m.group(2)), int(m.group(3))
        frac = correct / total if total else 0.0
        solved = 1 if total > 0 and correct == total else 0
        results.append({
            "game": "Trivmount",
            "puzzle_id": f"#{pid}",
            "solved": solved,
            "rank_score": (-frac * 100) if solved else (10000 - frac * 100),
            "display_score": f"{correct}/{total}",
            "extra_url": None
        })

    # 13b. KABLOOM (Kabloom #65 · Countries 🌋 8/8 · Golden Summit
    # ⭐🧗🧗🧗🧗🧗🧗🧗👑
    # ⏱️ Top in 0:38 · faster than 90%)
    # Correct answers dominate. The native timer is a strict tiebreak, so an
    # equal-correct slower climb cannot pass a faster one. Category, summit
    # title, result emoji and crowd text are presentation-only. Only the
    # eight-question format is supported; untimed/malformed shares are ignored
    # rather than inventing a neutral time that could beat a real result.
    kabloom_header = re.compile(
        r"^[ \t]*Kabloom[ \t]+#(\d+)\b[^\r\n]*?"
        r"(\d{1,2})[ \t]*/[ \t]*(\d{1,2})(?![\d/])[^\r\n]*\r?$",
        re.IGNORECASE | re.MULTILINE,
    )
    kabloom_timer = re.compile(
        r"^[ \t]*⏱(?:️)?[ \t]*Top[ \t]+in[ \t]+(\d+):([0-5]\d)(?!\d).*$",
        re.IGNORECASE,
    )
    for m in kabloom_header.finditer(text):
        pid, correct, total = m.group(1), int(m.group(2)), int(m.group(3))
        if total != 8 or not 0 <= correct <= total:
            continue
        elapsed = None
        for line in text[m.end():].splitlines()[1:5]:
            if not line.strip() or line.lstrip().startswith("http"):
                break
            if re.match(r"^[ \t]*Kabloom\b", line, re.IGNORECASE):
                break
            timer = kabloom_timer.match(line)
            if timer:
                elapsed = int(timer.group(1)) * 60 + int(timer.group(2))
                break
        # Keep the time fraction strictly below one correct answer. The native
        # game is far below this ceiling; rejecting it protects the primary key.
        if elapsed is None or elapsed >= 1_000_000:
            continue
        minutes, seconds = divmod(elapsed, 60)
        results.append({
            "game": "Kabloom",
            "puzzle_id": f"#{pid}",
            "solved": 1 if correct == total else 0,
            "rank_score": -float(correct) + elapsed * 0.000001,
            "display_score": f"{correct}/{total} · {minutes}:{seconds:02d}",
            "extra_url": None
        })

    # 13c. HOPWINK (Hopwink #11 · 12/15 in 3:47
    # 🟩🟩🟨🟩🟩
    # 🟩🟩🟩🟩🟩
    # 🟩🟩⬜⬜⬜
    # Can you beat it? https://hopwink.io/)
    # Found references dominate; the native timer only breaks equal-found ties.
    # The header is authoritative, so the emoji grid is presentation-only. Only
    # the native 15-reference daily format is supported. English "in" and French
    # "en" share the same validation, including optional h:mm:ss timers.
    hopwink_header = re.compile(
        r"^[ \t]*Hopwink[ \t]+#(\d+)\b[^\r\n]*?"
        r"(?<![\d/])(\d{1,2})[ \t]*/[ \t]*(\d{1,2})(?![\d/])"
        r"[ \t]+(?:in|en)[ \t]+"
        r"(\d+):([0-5]\d)(?::([0-5]\d))?(?=$|\s)[^\r\n]*\r?$",
        re.IGNORECASE | re.MULTILINE,
    )
    for m in hopwink_header.finditer(text):
        pid, found, total = m.group(1), int(m.group(2)), int(m.group(3))
        if total != 15 or not 0 <= found <= total:
            continue
        if m.group(6) is None:
            elapsed = int(m.group(4)) * 60 + int(m.group(5))
        else:
            elapsed = (int(m.group(4)) * 3600
                       + int(m.group(5)) * 60 + int(m.group(6)))
        # Keep the time fraction strictly below one found reference. The native
        # game is far below this ceiling; rejecting it protects the primary key.
        if elapsed >= 1_000_000:
            continue
        if m.group(6) is None:
            timer = f"{elapsed // 60}:{elapsed % 60:02d}"
        else:
            timer = f"{int(m.group(4))}:{int(m.group(5)):02d}:{int(m.group(6)):02d}"
        results.append({
            "game": "Hopwink",
            "puzzle_id": f"#{pid}",
            "solved": 1 if found == total else 0,
            "rank_score": -float(found) + elapsed * 0.000001,
            "display_score": f"{found}/{total} · {timer}",
            "extra_url": None
        })

    # 13d. CUTLE (Cutle #401: 🎉 50:50 🎉 (2026-12-29) - https://pfiffel.com/cutle)
    # The native score is the smaller side of the rounded ratio, so 50:50 is
    # best and 49:51 / 51:49 are equivalent. The site counts 48:52 through
    # 52:48 as wins; every valid ratio still competes as a graded result.
    # Archive shares may carry " Best" and a ?d=YYYY-MM-DD URL. The date and
    # emoji are presentation; the ratio must still be two whole percentages
    # that sum to 100.
    cutle_line = re.compile(
        r"^[ \t]*Cutle[ \t]+#(\d+)(?:[ \t]+Best)?:[ \t]*"
        r"(\S+)[ \t]+(\d{1,3})[ \t]*:[ \t]*(\d{1,3})[ \t]+(\S+)[ \t]*"
        r"\(\d{4}-\d{2}-\d{2}\)[ \t]*-[ \t]*"
        r"https?://(?:www\.)?pfiffel\.com/cutle"
        r"(?:/\?d=\d{4}-\d{2}-\d{2})?/?[ \t]*$",
        re.IGNORECASE | re.MULTILINE,
    )
    for m in cutle_line.finditer(text):
        pid, left_mark, left, right, right_mark = (
            m.group(1), m.group(2), int(m.group(3)), int(m.group(4)), m.group(5)
        )
        if left_mark != right_mark or left + right != 100:
            continue
        score = min(left, right)
        results.append({
            "game": "Cutle",
            "puzzle_id": f"#{pid}",
            "solved": 1 if score >= 48 else 0,
            "rank_score": -float(score),
            "display_score": f"{left}:{right}",
            "extra_url": None
        })

    # 13e. WONDERHOP (Wonderhop #88 · 1680/2800
    # ☁️ 🟨🟨🟨⭐🟨⭐🟧 470 ... Rarest answer: 0.02% 🤯)
    # The header total is authoritative and capped at 2800. A lower rarest-answer
    # percentage is a strict same-total tiebreak; malformed or missing rarity is
    # ignored rather than assigned a value that could beat a genuine result.
    # Only a perfect 2800/2800 is solved, while every valid lower total remains
    # a graded partial.
    wonderhop_header = re.compile(
        r"^[ \t]*Wonderhop[ \t]+#(\d+)\b[^\r\n]*?"
        r"(?<![\d/])(\d{1,4})[ \t]*/[ \t]*(\d{4})(?![\d/])[^\r\n]*\r?$",
        re.IGNORECASE | re.MULTILINE,
    )
    wonderhop_rarity = re.compile(
        r"^[ \t]*Rarest[ \t]+answer[ \t]*:[ \t]*"
        r"(\d{1,3}(?:\.\d+)?)[ \t]*%",
        re.IGNORECASE,
    )
    wonderhop_headers = list(wonderhop_header.finditer(text))
    for index, m in enumerate(wonderhop_headers):
        pid, score, maximum = m.group(1), int(m.group(2)), int(m.group(3))
        if maximum != 2800 or not 0 <= score <= maximum:
            continue
        end = (wonderhop_headers[index + 1].start()
               if index + 1 < len(wonderhop_headers) else len(text))
        rarity_text = None
        for line in text[m.end():end].splitlines()[1:9]:
            stripped = line.strip()
            if not stripped or "://" in stripped:
                break
            if re.match(r"^Wonderhop\b", stripped, re.IGNORECASE):
                break
            rarity_match = wonderhop_rarity.match(line)
            if rarity_match:
                rarity_text = rarity_match.group(1)
                break
        if rarity_text is None:
            continue
        rarity = float(rarity_text)
        if not math.isfinite(rarity) or not 0 <= rarity <= 100:
            continue
        results.append({
            "game": "Wonderhop",
            "puzzle_id": f"#{pid}",
            "solved": 1 if score == maximum else 0,
            "rank_score": -float(score) + rarity / 10000.0,
            "display_score": f"{score}/{maximum} · rarest {rarity_text}%",
            "extra_url": None
        })

    # 14. THURSDAY THIRTY (I just completed Thursday Thirty Week 33!🧠 22/30 (73%))
    # teuteuf weekly quiz; ratio scored, replayable any day (scheduled on Thursdays in /missing).
    # The 🧠 marker may be absent, and whitespace/newlines are allowed between
    # the week number, the marker, and the score (real share format varies by client).
    for m in re.finditer(
        r"Thursday Thirty Week (\d+)(?:!|\.)?\s*🧠?\s*(\d+)/(\d+)(?:\s*\((\d+)%\))?",
        text, re.IGNORECASE
    ):
        week, correct, total = int(m.group(1)), int(m.group(2)), int(m.group(3))
        solved = 1 if correct > 0 else 0
        ratio = correct / total if total else 0.0
        results.append({
            "game": "Thursday Thirty",
            "puzzle_id": f"Week {week}",
            "solved": solved,
            "rank_score": (-ratio * 100) if solved else 10000.0,
            "display_score": f"{correct}/{total} ({int(ratio * 100)}%)",
            "extra_url": None
        })

    # 15. SONGSPOT (songspot · Daily Challenge · Nov 9, 2026)
    for m in re.finditer(
        r"songspot\s*[·•\-]\s*Daily Challenge\s*[·•\-]\s*([A-Za-z]+ \d{1,2}, \d{4})"
        r"\s*\n\s*(\d+)/(\d+)\s*[·•]\s*([\d,]+)\s*/\s*([\d,]+)\s*pts",
        text, re.IGNORECASE
    ):
        date_str, known, total = m.group(1), int(m.group(2)), int(m.group(3))
        pts_text, max_pts = m.group(4), m.group(5)
        pts = int(pts_text.replace(",", ""))
        max_pts_num = int(max_pts.replace(",", ""))
        solved = 1 if known > 0 else 0
        # Songs known drives placement; points are only the tiebreaker.
        rank_score = -(known / total) * 100 if solved else 10000.0
        if max_pts_num:
            rank_score -= (pts / max_pts_num) * 0.001
        results.append({
            "game": "Songspot",
            "puzzle_id": date_str,
            "solved": solved,
            "rank_score": rank_score,
            "display_score": f"{known}/{total} · {pts_text} pts",
            "extra_url": None
        })

    # 16. REGIONLE (Regionle #143 4/7, or a named special such as US States).
    # Any named mode forms its own result group even when the puzzle id is reused.
    for m in re.finditer(
        r"Regionle(?:[ \t]+([^#\n]+?))?[ \t]+#(\d+)\s+([1-7X])/7",
        text, re.IGNORECASE
    ):
        mode, pid, score_ch = m.group(1), m.group(2), m.group(3).upper()
        solved = 0 if score_ch == "X" else 1
        tries = int(score_ch) if solved else 99
        results.append({
            "game": f"Regionle ({mode.strip()})" if mode else "Regionle",
            "puzzle_id": f"#{pid}",
            "solved": solved,
            "rank_score": float(tries),
            "display_score": f"{score_ch}/7",
            "extra_url": None
        })

    # 17. MATHLE (Mathle №214 4/6 + grid; also accepts the plain '#' id form)
    for m in re.finditer(r"Mathle\s+(?:№|#)\s*(\d+)\s+([1-6Xx])/6", text):
        pid, score_ch = m.group(1), m.group(2).upper()
        solved = 0 if score_ch == "X" else 1
        tries = int(score_ch) if solved else 99
        results.append({
            "game": "Mathle",
            "puzzle_id": f"#{pid}",
            "solved": solved,
            "rank_score": float(tries),
            "display_score": f"{score_ch}/6",
            "extra_url": None
        })

    # 18. HISTORY IN ORDER (History in Order №214 · 6/6 + timeline grid)
    for m in re.finditer(
        r"History in Order\s+(?:№|#)\s*(\d+)\s*(?:[·•]\s*)?(\d+)\s*/\s*(\d+)",
        text, re.IGNORECASE
    ):
        pid, placed, total = m.group(1), int(m.group(2)), int(m.group(3))
        solved = 1 if total > 0 and placed == total else 0
        # More correctly placed events wins, including partial runs. Negative
        # placements keep lower-is-better ordering; display_score stays native N/M.
        # A malformed place count never becomes a competitive graded result.
        valid = total > 0 and 0 <= placed <= total
        results.append({
            "game": "History in Order",
            "puzzle_id": f"#{pid}",
            "solved": solved,
            "rank_score": float(-placed) if valid else 10000.0,
            "display_score": f"{placed}/{total}",
            "extra_url": None
        })

    # 19. TRADLE (#Tradle #1710 3/6 — country exporting a product)
    for m in re.finditer(r"#Tradle #(\d+)\s+([1-6Xx])/6", text, re.IGNORECASE):
        pid, score_ch = m.group(1), m.group(2).upper()
        solved = 0 if score_ch == "X" else 1
        tries = int(score_ch) if solved else 99
        results.append({
            "game": "Tradle",
            "puzzle_id": f"#{pid}",
            "solved": solved,
            "rank_score": float(tries),
            "display_score": f"{score_ch}/6",
            "extra_url": None
        })

    # 20. CHESSLE (Chessle №216 · Medium · ✓ 1/6 · 1m 14s)
    # Attempts win first; time is only a small tiebreak. Level stays in the game label.
    for m in re.finditer(
        r"Chessle\s+(?:№|#)\s*(\d+)\s*[·•]\s*([^·•\n]+?)\s*[·•]\s*"
        r"(?:[✓✗xX]\s*)?([1-6Xx])\s*/\s*(\d+)(?:\s*[·•]\s*([0-9hms ]+))?",
        text, re.IGNORECASE
    ):
        pid, level, score_ch, time_str = m.group(1), m.group(2).strip(), m.group(3).upper(), (m.group(5) or "").strip()
        solved = 0 if score_ch == "X" else 1
        tries = int(score_ch) if solved else 99
        secs = 0
        if time_str:
            totals = {unit: 0 for unit in "hms"}
            for value, unit in re.findall(r"(\d+)\s*([hms])", time_str):
                totals[unit] += int(value)
            secs = totals["h"] * 3600 + totals["m"] * 60 + totals["s"]
        results.append({
            "game": f"Chessle ({level})" if level else "Chessle",
            "puzzle_id": f"#{pid}",
            "solved": solved,
            "rank_score": float(tries) + (secs * 0.000001),
            "display_score": f"{score_ch}/6" + (f" · {time_str}" if time_str else ""),
            "extra_url": None
        })

    # 21. MAPTAP (www.maptap.gg November 15 · emoji-annotated round values ·
    # Final score: 863). The final score is the only authoritative result; the
    # per-round values are not summed. Higher final score is better, so rank_score
    # is negated. A completed share of 0 is still a finished result, and the
    # native header date is kept as-is (no invented year).
    for m in re.finditer(
        r"(?:www\.)?maptap\.gg\s+([A-Za-z]+ \d{1,2})[^\n]*\r?\n"
        r"(?:[^\n]*\r?\n){0,3}?Final score:\s*([\d,]+)",
        text, re.IGNORECASE
    ):
        date_str, pts_text = m.group(1), m.group(2)
        pts = int(pts_text.replace(",", ""))
        results.append({
            "game": "Maptap",
            "puzzle_id": date_str,
            "solved": 1,  # A published final score is a completed run, including 0.
            "rank_score": float(-pts),  # Higher final score = lower rank_score.
            "display_score": f"{pts_text} pts",
            "extra_url": None
        })

    # 22. FARFLUNG (Farflung #49 · 230/500 kmCommon · ... · Rare). Kilometers
    # are the authoritative score. Rarity labels are retained as the best valid
    # tip and provide a small same-distance rank tiebreak only. A Miss is a
    # valid zero-distance pin and never counts as the best tip.
    for m in re.finditer(
        rf"Farflung\s+(?:Expedition\s+)?#(\d+)\s*·\s*(\d+)\s*/\s*(\d+)\s*km"
        rf"(?:\s*(?:·\s*)?((?:{_FARFLUNG_TIP_PATTERN})"
        rf"(?:\s*·\s*(?:{_FARFLUNG_TIP_PATTERN})){{4}}))?",
        text, re.IGNORECASE
    ):
        pid, km_text, edge_text, tips_text = (
            m.group(1), m.group(2), m.group(3), m.group(4)
        )
        km, edge_km = int(km_text), int(edge_text)
        tips = re.findall(_FARFLUNG_TIP_PATTERN, tips_text or "", re.IGNORECASE)
        valid_tips = [tip for tip in tips
                      if tip.casefold() != FARFLUNG_MISS.casefold()]
        best_tip = ""
        tip_bonus = 0.0
        if valid_tips:
            best_index = max(
                next(i for i, name in enumerate(FARFLUNG_RARITIES)
                     if name.casefold() == tip.casefold())
                for tip in valid_tips
            )
            best_tip = FARFLUNG_RARITIES[best_index]
            tip_bonus = best_index / 10000.0
        display = f"{km}/{edge_km}"
        if best_tip:
            display += f" ({best_tip})"
        results.append({
            "game": "Farflung",
            "puzzle_id": f"#{pid}",
            "solved": 1,
            "rank_score": float(-km - tip_bonus),
            "display_score": display,
            "extra_url": None
        })

    # 23. KRILLION (Krillion #137 🦐300 or Krillion #137 🦐\n300). The final
    # score is the only authoritative result; the emoji row is presentation-only.
    # Rare answers sink the score deeper, so higher scores win and rank_score
    # is negated. A completed 0 is still a finished result, not a DNF.
    for m in re.finditer(
        r"Krillion\s+#(\d+)\s*🦐\s*(\d{1,3})\b",
        text, re.IGNORECASE
    ):
        pid, pts = m.group(1), int(m.group(2))
        results.append({
            "game": "Krillion",
            "puzzle_id": f"#{pid}",
            "solved": 1,  # A published final score is completed, including 0.
            "rank_score": float(-pts),  # Higher final score = lower rank_score.
            "display_score": f"{pts} pts",
            "extra_url": None
        })

    # 23b. PONOR (Ponor #62 🤿\n275 b). Czech variant of Krillion: the final
    # score in ``b`` is authoritative, higher rarity points win, and a completed
    # zero is valid. The sea-emoji row is presentation-only.
    for m in re.finditer(
        r"Ponor\s+#(\d+)\s*🤿\s*(\d{1,3})\s*b\b",
        text, re.IGNORECASE
    ):
        pid, pts = m.group(1), int(m.group(2))
        results.append({
            "game": "Ponor",
            "puzzle_id": f"#{pid}",
            "solved": 1,
            "rank_score": float(-pts),
            "display_score": f"{pts} b",
            "extra_url": None
        })

    # 23c. PONOR CHALLENGE (Vyzývám tě! Ponor #63 🦐
    # Čekám v hloubce 2 900 m. Dostaneš se hlouběji?). Challenge shares publish
    # depth instead of points; Ponor uses 10 m per native point. Normalize back
    # to ``b`` so rankings and history charts share the ordinary score scale.
    for m in re.finditer(
        r"Ponor\s+#(\d+)\b[^\n]*\r?\n\s*Čekám\s+v\s+hloubce\s+"
        r"(\d{1,3}(?:[ \u00a0\u202f]\d{3})+|\d+)\s*m\b",
        text, re.IGNORECASE
    ):
        metres = int(re.sub(r"[ \u00a0\u202f]", "", m.group(2)))
        if metres % 10:
            continue
        pid, pts = m.group(1), metres // 10
        results.append({
            "game": "Ponor",
            "puzzle_id": f"#{pid}",
            "solved": 1,
            "rank_score": float(-pts),
            "display_score": f"{pts} b",
            "extra_url": None
        })

    # 24. ERALY (Eraly #46 · I travelled to 1709 AD / ▰▰▰... 355/700).
    # The final score is the only authoritative result; the progress squares and
    # emoji row are presentation-only. Higher travel scores mean closer answers,
    # so rank_score is negated. A completed 0 is still a finished result.
    for m in re.finditer(
        r"Eraly\s+#(\d+)(?:\s*\(Archive\))?(?:\s*🎃)?\s*·\s*I\s+travell?ed\s+to\b"
        r"[^\n]*(?:\r?\n)?\s*[▰▱]{1,10}\s*(\d{1,3})\s*/\s*700\b",
        text, re.IGNORECASE
    ):
        pid, pts = m.group(1), int(m.group(2))
        results.append({
            "game": "Eraly",
            "puzzle_id": f"#{pid}",
            "solved": 1,  # A published final score is completed, including 0.
            "rank_score": float(-pts),  # Higher final score = lower rank_score.
            "display_score": f"{pts}/700",
            "extra_url": None
        })

    # 25. SOMEBODLE (Somebodle #36 · 6/6). Like Wordle for famous people:
    # fewer guesses win and X/6 is a DNF. The emoji row is presentation-only.
    for m in re.finditer(
        r"Somebodle\s+#(\d+)\s*·?\s*([1-6X])\s*/\s*6\b",
        text, re.IGNORECASE
    ):
        pid, score_ch = m.group(1), m.group(2).upper()
        solved = 0 if score_ch == "X" else 1
        tries = int(score_ch) if solved else 99
        results.append({
            "game": "Somebodle",
            "puzzle_id": f"#{pid}",
            "solved": solved,
            "rank_score": float(tries),
            "display_score": f"{score_ch}/6",
            "extra_url": None
        })

    # 26. PLAIN / JETISH (Plain #52 ✈️ 2,989 m). Jetish kept the Plain
    # header. The final altitude is the only authoritative result; higher is
    # better (10 m per point, ceiling 10,000 m). A lower "Top N% today" crowd
    # rank is a tiny tiebreak when shared; it may share a line with a streak.
    # Emoji, streak, and week-log lines are presentation-only. The :airplane:
    # shortcode is accepted next to the real emoji. A completed 0 m is not a DNF.
    for m in re.finditer(
        r"Plain\s+#(\d+)\s*(?::airplane:|✈\ufe0f?)?\s*([\d,]{1,7})\s*m\b"
        r"(?:(?:\r?\n[^\n]*){0,4}?\r?\nTop\s*(\d{1,3})\s*%\s*today\b)?",
        text, re.IGNORECASE
    ):
        pid, altitude_text = m.group(1), m.group(2)
        altitude = int(altitude_text.replace(",", ""))
        top_pct = int(m.group(3)) if m.group(3) else None
        rank = -(altitude + (top_pct / 10000 if top_pct else 0))
        display = f"{altitude_text} m" + (f" (Top {top_pct}%)" if top_pct else "")
        results.append({
            "game": "Plain",
            "puzzle_id": f"#{pid}",
            "solved": 1,  # A published altitude is completed, including 0 m.
            "rank_score": rank,
            "display_score": display,
            "extra_url": None
        })

    # 27. FERMI (Fermi · No. 135 ... 4.85× score · top 67%). The final displayed
    # error multiplier is authoritative: lower is better. The three per-question
    # multipliers are presentation-only, not attempts and never summed. A lower
    # optional "top N%" crowd rank breaks exact-score ties; its divisor keeps it
    # below the native two-decimal score increment. A posted final score,
    # including 0, is completed rather than a DNF. Tolerate common separators
    # and an ASCII x while displaying the native multiplication sign.
    for m in re.finditer(
        r"Fermi[ \t]*(?:[·•・‧|—–-][ \t]*)?(?:No\.?|#)[ \t]*(\d+)\b[^\r\n]*"
        r"(?:\r?\n[^\r\n]*){0,15}?\r?\n[ \t]*"
        r"(\d[\d,]*(?:\.\d+)?)[ \t]*[×x][ \t]*score\b"
        r"(?:[ \t]*(?:[·•・‧|—–-]|[ \t]+)[ \t]*top[ \t]*(\d{1,3})[ \t]*%)?",
        text, re.IGNORECASE
    ):
        pid, score_text = m.group(1), m.group(2)
        score = float(score_text.replace(",", ""))
        if not math.isfinite(score):
            continue
        top_pct = int(m.group(3)) if m.group(3) else None
        if top_pct is not None and not 1 <= top_pct <= 99:
            top_pct = None
        rank = round(
            score + (top_pct / 10000 if top_pct is not None else 0.0), 4
        )
        display = f"{score_text}×"
        if top_pct is not None:
            display += f" (Top {top_pct}%)"
        results.append({
            "game": "Fermi",
            "puzzle_id": f"#{pid}",
            "solved": 1,
            "rank_score": rank,
            "display_score": display,
            "extra_url": None
        })

    # 28. PHYSICSLE (Physicsle #707 1/5). Five progressive clues; fewer clues
    # win and X/5 is a DNF. The blue correct-clue / black / white grid is
    # presentation-only. daily-le.com/physicsle shares omit the URL scheme.
    for m in re.finditer(
        r"Physicsle\s+#(\d+)\s*([1-5X])\s*/\s*5\b",
        text, re.IGNORECASE
    ):
        pid, score_ch = m.group(1), m.group(2).upper()
        solved = 0 if score_ch == "X" else 1
        tries = int(score_ch) if solved else 99
        results.append({
            "game": "Physicsle",
            "puzzle_id": f"#{pid}",
            "solved": solved,
            "rank_score": float(tries),
            "display_score": f"{score_ch}/5",
            "extra_url": None
        })

    # 29. POOPGUESSR (💩 PoopGuessr #191 2/6). Six guesses identify an animal;
    # the class / diet / habitat / region / size grid is presentation-only.
    # X/6 is a DNF. The official Swedish title Gissa bajset is accepted but
    # stored under the same canonical game so both shares share one board.
    for m in re.finditer(
        r"^[ \t]*💩[ \t]*(?:PoopGuessr|Gissa[ \t]+bajset)[ \t]+#(\d+)"
        r"[ \t]+([1-6X])[ \t]*/[ \t]*6[ \t]*\r?$",
        text, re.IGNORECASE | re.MULTILINE
    ):
        pid, score_ch = m.group(1), m.group(2).upper()
        if int(pid) < 1:
            continue
        solved = 0 if score_ch == "X" else 1
        tries = int(score_ch) if solved else 99
        results.append({
            "game": "PoopGuessr",
            "puzzle_id": f"#{pid}",
            "solved": solved,
            "rank_score": float(tries),
            "display_score": f"{score_ch}/6",
            "extra_url": None
        })

    # 30. ATOMIXQUEST (AtomixQuest 08/12 ⚗️ ... four rounds ... 19/20 ★).
    # Four modes each award up to five stars; the final total is their sum.
    # The native share always includes all four rows, even unplayed ☆☆☆☆☆
    # rounds. Partial days are valid, but 0/20 means nothing was played.
    atomix_header = re.compile(
        r"^[ \t]*AtomixQuest[ \t]+(\d{1,2})/(\d{1,2})(?![\d/])[^\r\n]*\r?$",
        re.IGNORECASE | re.MULTILINE,
    )
    atomix_round = re.compile(
        r"^[ \t]*([🔼🎯🔽❓])\ufe0f?[ \t]+([★☆]{5})[ \t]*\r?$"
    )
    atomix_score = re.compile(
        r"^[ \t]*(?:🏆|⭐|👍|✅|⚗)\ufe0f?[ \t]+[^—\r\n]*?—[ \t]*"
        r"(\d{1,2})[ \t]*/[ \t]*20[ \t]*★[^\r\n]*$"
    )
    atomix_icons = {"🔼", "🎯", "🔽", "❓"}
    days_in_month = (31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    headers = list(atomix_header.finditer(text))
    for index, header in enumerate(headers):
        day, month = int(header.group(1)), int(header.group(2))
        if not 1 <= month <= 12 or not 1 <= day <= days_in_month[month - 1]:
            continue
        end = headers[index + 1].start() if index + 1 < len(headers) else len(text)
        rounds = {}
        totals = []
        # The official share is about twelve lines; leave room for spacing and
        # optional streak text without scanning into unrelated later results.
        for line in text[header.end():end].splitlines()[:16]:
            if match := atomix_round.match(line):
                icon, cells = match.group(1), match.group(2)
                rounds[icon] = None if icon in rounds else cells.count("★")
                continue
            if match := atomix_score.match(line):
                totals.append(int(match.group(1)))
        if set(rounds) != atomix_icons or any(
                value is None for value in rounds.values()):
            continue
        if len(totals) != 1:
            continue
        total = sum(rounds.values())
        if not 1 <= total <= 20 or totals[0] != total:
            continue
        complete = all(value >= 1 for value in rounds.values())
        results.append({
            "game": "AtomixQuest",
            "puzzle_id": f"{day:02d}/{month:02d}",
            "solved": 1 if complete else 0,
            "rank_score": float(-total),
            "display_score": f"{total}/20 ★",
            "extra_url": None
        })

    # 31. SHRIMPLY (Shrimply Countries #97 · 3/6 + heat row). Guess the daily
    # country from clues in 6 tries: fewer guesses win and X/6 is a DNF (99).
    # Capitals is a sibling daily, parsed as its own variant. The share's heat
    # row breaks ties between equal guess counts — hotter misses mean the
    # player got close sooner — so a solved run's rank adds a fraction below
    # the next integer for the heat left on the table (⬜ < 🟨 < 🟧 < 🟥).
    # A missing or inconsistent heat row falls back to the flat guess count.
    for m in re.finditer(
        r"Shrimply(?:\s+(Countries|Capitals))?\s+#(\d+)\s*·?\s*([1-6X])\s*/\s*6\b"
        r"(?:\s*\n[^\S\n]*((?:[🐋⬜🟨🟧🟥🦐💀][^\S\n]*)+))?",
        text, re.IGNORECASE
    ):
        mode, pid, score_ch, heat_row = m.group(1), m.group(2), m.group(3).upper(), m.group(4)
        solved = 0 if score_ch == "X" else 1
        tries = int(score_ch) if solved else 99
        rank = _heat_tiebreak_rank(tries, heat_row, "🐋", "🦐")
        results.append({
            "game": f"Shrimply ({mode.title()})" if mode else "Shrimply",
            "puzzle_id": f"#{pid}",
            "solved": solved,
            "rank_score": rank,
            "display_score": f"{score_ch}/6",
            "extra_url": None
        })

    # 33. SHELLENNIUM (Shellennium #82 · 5/6 + heat row). A Shrimply fork:
    # pin the daily historical event in 6 tries; fewer guesses win and X/6 is
    # a DNF (99). The share's heat row breaks equal-guess ties on the same
    # scale as Shrimply (⬜ < 🟨 < 🟧 < 🟥), a win ending on the crab 🦀.
    for m in re.finditer(
        r"Shellennium\s+#(\d+)\s*·?\s*([1-6X])\s*/\s*6\b"
        r"(?:\s*\n[^\S\n]*((?:[⛳⬜🟨🟧🟥🦀💀][^\S\n]*)+))?",
        text, re.IGNORECASE
    ):
        pid, score_ch, heat_row = m.group(1), m.group(2).upper(), m.group(3)
        solved = 0 if score_ch == "X" else 1
        tries = int(score_ch) if solved else 99
        rank = _heat_tiebreak_rank(tries, heat_row, "⛳", "🦀")
        results.append({
            "game": "Shellennium",
            "puzzle_id": f"#{pid}",
            "solved": solved,
            "rank_score": rank,
            "display_score": f"{score_ch}/6",
            "extra_url": None
        })

    # 34. CITY2CITY (City2City 79 + time line). Fly two cities apart on real
    # nonstop flights: the lowest total trip time wins. The "(fastest …)"
    # bracket names the day's best possible trip — the same for everyone that
    # day, so it cannot break ties; matching it is a perfect run. The route
    # chips are presentation-only. A gave-up share ("Showed the route …") is
    # a DNF (10000). Earlier-trip replays and RouteNGdle shares never parse.
    for m in re.finditer(r"City2City\s+(\d+)(?!\d)(?!\s*\(an earlier trip\))",
                         text, re.IGNORECASE):
        pid = m.group(1)
        played = gave_up = None
        for line in text[m.end():].splitlines()[1:7]:
            stripped = line.strip()
            if not stripped or stripped.lower().startswith("http"):
                break
            if played is None:
                played = _C2C_TIME_LINE.match(stripped)
            if gave_up is None and not played:
                gave_up = _C2C_GAVE_UP.match(stripped)
        if gave_up is not None:
            results.append({
                "game": "City2City",
                "puzzle_id": f"#{pid}",
                "solved": 0,
                "rank_score": 10000.0,  # The shared time-based DNF sentinel.
                "display_score": "DNF",
                "extra_url": None
            })
            continue
        if played is None:
            continue
        minutes = int(played.group(1) or 0) * 60 + int(played.group(2))
        if minutes <= 0:
            continue  # No trip takes zero minutes; refuse nonsense.
        fastest = None
        if played.group(3) or played.group(4):
            fastest = (int(played.group(3) or 0) * 60
                       + int(played.group(4) or 0))
        display = _c2c_duration(minutes)
        if fastest:
            display += f" (fastest {_c2c_duration(fastest)})"
        results.append({
            "game": "City2City",
            "puzzle_id": f"#{pid}",
            "solved": 1,
            "rank_score": float(minutes),
            "display_score": display,
            "extra_url": None
        })

    # 32. WORMILLION (Wormillion #109 · 4,604 pts · Deep Rock + stats line).
    # Name obscure places in ten daily rounds: the published points are
    # authoritative and higher is better; a completed 0 is not a DNF. Equal
    # scores are ordered by avg obscurity — a more obscure average dug deeper,
    # so it lowers the rank by a fraction below one point. The round grid and
    # the depth line are presentation-only. Replay and endless shares never
    # parse: only the official daily dig counts.
    for m in re.finditer(
        r"Wormillion\s+#(\d+)\s*·\s*([\d,]+)\s*pts\s*·\s*([^\n·]+)",
        text, re.IGNORECASE
    ):
        pid, pts_text, stratum = m.group(1), m.group(2), m.group(3).strip()
        pts = int(pts_text.replace(",", ""))
        # The stats line ("378 deep · 36% avg obscurity") sits below the grid;
        # scan the next few share lines, stopping at the link.
        pct = None
        for line in text[m.end():].splitlines()[1:4]:
            if pct is None and (pct_match := re.search(r"(\d{1,3})%\s*avg obscurity", line)):
                pct = int(pct_match.group(1))
                break
            if line.lstrip().startswith("http") or not line.strip():
                break
        rank = float(-pts)
        if pct is not None:
            rank -= pct / 10000
        results.append({
            "game": "Wormillion",
            "puzzle_id": f"#{pid}",
            "solved": 1,  # A published final score is completed, including 0.
            "rank_score": rank,
            "display_score": f"{pts:,} pts ({stratum})",
            "extra_url": None
        })

    if config.DISABLED_GAMES or config.DAILY_ROTATION_ENABLED:
        results = [r for r in results
                   if games.is_game_enabled(r["game"], board_date=board_date)]
    return results
