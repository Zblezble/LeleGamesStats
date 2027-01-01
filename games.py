"""Game registry: icons, descriptions, links — and what's currently enabled."""
import random
import re

from datetime import date, datetime

import config

# Base names are matched by prefix, so modes like "Roughly (Where from)"
# and "Magnitudle (Size It Up)" resolve to their base game too.
GAME_META = {
    "Wordle": {"icon": "🟩", "desc": "daily 5-letter word, 6 tries", "url": "https://www.nytimes.com/games/wordle"},
    "Worldle": {"icon": "🗺️", "desc": "guess the country from its outline", "url": "https://worldle.teuteuf.fr"},
    "Flagle": {"icon": "🚩", "desc": "guess the country's flag in 6 tries", "url": "https://www.flagle.io/"},
    "Globle": {"icon": "🌎", "desc": "hot/cold country guessing", "url": "https://globle-game.com"},
    "Travle": {"icon": "✈️", "desc": "connect two countries across borders", "url": "https://travle.earth/"},
    "Metazooa": {"icon": "🐾", "desc": "guess the animal from its taxonomy", "url": "https://metazooa.com"},
    "Metaflora": {"icon": "🌿", "desc": "guess the plant from its taxonomy", "url": "https://flora.metazooa.com"},
    "Redactle": {"icon": "████", "desc": "unredact the hidden Wikipedia article", "url": "https://redactle.net"},
    "Songless": {"icon": "🎵", "desc": "guess songs from short clips, per genre", "url": "https://lessgames.com/songless"},
    "Centumth": {"icon": "💯", "desc": "100-question daily knowledge quiz", "url": "https://centumth.com"},
    "Roughly": {"icon": "📏", "desc": "daily estimation duels", "url": "https://roughly.is"},
    "Magnitudle": {"icon": "📐", "desc": "size-it-up estimation rounds", "url": "https://magnitudle.com"},
    "Majority": {"icon": "🗳️", "desc": "guess what the crowd picked", "url": "https://www.majoritygame.com/"},
    "Trivmount": {"icon": "🏔️", "desc": "12 trivia questions to the summit", "url": "https://trivmount.com/"},
    "Thursday Thirty": {"icon": "🧠", "desc": "30-question weekly quiz, Thursdays", "url": "https://t30.teuteuf.fr/",
                        "days": {3}},  # Thursday (Monday=0) — shows in /missing on this day only
    "Songspot": {"icon": "🎧", "desc": "guess 5 songs for daily points", "url": "https://songspot.co/daily"},
    "Regionle": {"icon": "🧭", "desc": "find the mystery region in 7 guesses", "url": "https://regionle.io/"},
    "Mathle": {"icon": "➗", "desc": "find the hidden equation in 6 tries", "url": "https://wordle.global/en/mathle"},
    "History in Order": {"icon": "🕰️", "desc": "put seven events in order with 3 chances", "url": "https://wordle.global/en/history-order"},
    "Tradle": {"icon": "🚢", "desc": "guess which country exports the goods", "url": "https://tradle.net/"},
    "Chessle": {"icon": "♞", "desc": "solve a chess position in six attempts", "url": "https://wordle.global/en/chessle"},
    "Maptap": {"icon": "📍", "desc": "daily geography puzzle", "url": "https://maptap.gg/"},
    "Farflung": {"icon": "🛰️", "desc": "daily five-pin geography expedition", "url": "https://farflung.game/"},
    "Fermi": {"icon": "🧪", "desc": "three daily estimation questions, lowest error wins", "url": "https://fermi.gg"},
    "Krillion": {"icon": "🦐", "desc": "seven daily rare-answer prompts", "url": "https://krillion.io/"},
    "Kabloom": {"icon": "🌋", "desc": "eight-question daily volcano climb", "url": "https://kabloom.io/"},
    "Hopwink": {"icon": "🖼️", "desc": "find 15 hidden references in a pixel-art scene", "url": "https://hopwink.io/"},
    "Wonderhop": {"icon": "🐸", "desc": "four daily rare-answer categories", "url": "https://wonderhop.io/"},
    "Cutle": {"icon": "✂️", "desc": "cut the daily shape as close to 50:50 as possible", "url": "https://pfiffel.com/cutle"},
    "Ponor": {"icon": "🤿", "desc": "seven daily rare-answer prompts in Czech", "url": "https://ponor.cz/"},
    "Eraly": {"icon": "⏳", "desc": "daily historical time-travel quiz", "url": "https://eraly.io"},
    "Somebodle": {"icon": "👤", "desc": "guess the daily historical figure in 6 tries", "url": "https://somebodle.andromeda-projects.com"},
    "Plain": {"icon": "🛩️", "desc": "Jetish: seven daily number targets", "url": "https://jetish.com"},
    "Physicsle": {"icon": "⚛️", "desc": "identify a physics phenomenon from 5 clues", "url": "https://daily-le.com/physicsle"},
    "PoopGuessr": {"icon": "💩", "desc": "identify the animal from five clues in 6 tries", "url": "https://poopguessr.com/"},
    "AtomixQuest": {"icon": "⚗️", "desc": "daily chemistry game, 4 rounds", "url": "https://atomixquest.com/"},
    "City2City": {"icon": "🛫", "desc": "connect two cities by nonstop flights, fastest wins", "url": "https://city2city.goldfishwatercooler.com/"},
    "Shrimply": {"icon": "🐋", "desc": "guess the daily country from clues in 6 tries", "url": "https://shrimply.andromeda-projects.com"},
    "Shellennium": {"icon": "🦀", "desc": "pin the daily historical event in 6 tries", "url": "https://shellennium.andromeda-projects.com"},
    "Wormillion": {"icon": "🪱", "desc": "dig for obscure places in ten daily rounds", "url": "https://wormillion.app/"},
}


def game_available_on(name: str, weekday: int) -> bool:
    """Scheduled games only appear on their play days in /missing (def: always available)."""
    days = GAME_META.get(name, {}).get("days")
    return True if days is None else weekday in days


def is_game_disabled(game_name: str) -> bool:
    """Whether this game is permanently off via DISABLED_GAMES (prefix rule)."""
    folded = (game_name or "").strip().casefold()
    return any(folded.startswith(disabled) for disabled in config.DISABLED_GAMES)


def _canonical_base(folded_name: str) -> str:
    """Longest registry name that prefixes the folded game name, else itself."""
    matches = [name for name in GAME_META if folded_name.startswith(name.casefold())]
    return max(matches, key=len) if matches else folded_name


_WARNED_UNKNOWN_ROTATION: set[str] = set()
_WARNED_INVALID_ROTATION: set[str] = set()


def _rotation_entries() -> list[tuple[str, date | None]]:
    """Return configured ``(game, optional start date)`` rotation entries.

    ``Game@YYYY-MM-DD`` joins the rotation on that date. Until then it behaves
    like an ordinary non-rotation game, so scheduling an addition cannot change
    the current day's pool, pick, or ingest gating.
    """
    entries, seen, unknown, invalid = [], set(), [], []
    for raw_entry in config.ROTATION_GAMES:
        raw = raw_entry.strip()
        name_text, separator, start_text = raw.rpartition("@")
        start = None
        if separator:
            try:
                start = datetime.strptime(start_text, "%Y-%m-%d").date()
            except ValueError:
                if raw not in invalid:
                    invalid.append(raw)
                continue
            if not name_text.strip():
                if raw not in invalid:
                    invalid.append(raw)
                continue
        else:
            name_text = raw
        folded = name_text.strip().casefold()
        match = next((name for name in GAME_META if name.casefold() == folded), None)
        if match is None:
            if raw not in unknown:
                unknown.append(raw)
            continue
        if match in seen or is_game_disabled(match):
            continue
        seen.add(match)
        entries.append((match, start))
    if set(unknown) - _WARNED_UNKNOWN_ROTATION:
        _WARNED_UNKNOWN_ROTATION.update(unknown)
        print(f"Warning: ignoring unknown ROTATION_GAMES entries: {', '.join(unknown)}")
    if set(invalid) - _WARNED_INVALID_ROTATION:
        _WARNED_INVALID_ROTATION.update(invalid)
        print(f"Warning: ignoring invalid ROTATION_GAMES entries: {', '.join(invalid)}")
    return entries


def rotation_pool(board_date: str | None = None) -> list[str]:
    """Canonical rotation-candidate names, in config order, deduped.

    With no date, every configured game is returned, including future-dated
    entries. With a date, only games whose rotation has started by that day are
    returned. Unknown/invalid entries are warned about once per process; games
    that are also permanently disabled are skipped, because DISABLED_GAMES
    always wins.
    """
    entries = _rotation_entries()
    if board_date is None:
        return [name for name, _start in entries]
    try:
        day = datetime.strptime(board_date, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return []
    return [name for name, start in entries if start is None or day >= start]


_ROTATION_EPOCH = date(2024, 1, 1)


def daily_rotation_game(board_date: str | None = None) -> str | None:
    """The one rotation game available on the given date (default: today).

    Deterministic round-robin: each cycle shuffles the pool with the cycle
    number as seed, so every game returns exactly once per cycle, picks are
    stable across restarts, and past dates stay reproducible. If a new cycle
    would start with the previous cycle's last pick, its order is rotated by
    one so the same game never repeats on consecutive days.

    Entries with a future ``@YYYY-MM-DD`` start date are absent from the pool
    until that day, so scheduling an addition cannot reshuffle today's pick.
    """
    if not config.DAILY_ROTATION_ENABLED:
        return None
    try:
        parsed = datetime.strptime(board_date or config.today_str(), "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None
    pool = rotation_pool(parsed.isoformat())
    if not pool:
        return None
    cycle, index = divmod((parsed - _ROTATION_EPOCH).days, len(pool))
    order = list(pool)
    random.Random(f"daily-rotation:{cycle}").shuffle(order)
    previous = list(pool)
    random.Random(f"daily-rotation:{cycle - 1}").shuffle(previous)
    if order[0] == previous[-1]:
        order.append(order.pop(0))
    return order[index]


def is_game_enabled(game_name: str, board_date: str | None = None) -> bool:
    """Whether ingest accepts this game on the given board date (default: today).

    Disabled games never parse. Rotation games parse only on their rotation
    day; every other game is always accepted. Future-dated entries behave as
    ordinary games until their start date, then follow the rotation. Callers
    that already computed a board date should pass it through so a midnight
    rollover cannot split the ingest decision from the stored day.
    """
    if is_game_disabled(game_name):
        return False
    if config.DAILY_ROTATION_ENABLED:
        configured = rotation_pool()
        base = _canonical_base((game_name or "").strip().casefold())
        if base in configured:
            day_text = board_date or config.today_str()
            try:
                datetime.strptime(day_text, "%Y-%m-%d")
            except (TypeError, ValueError):
                return False
            if base not in rotation_pool(day_text):
                # Scheduled to join later: until then it is an ordinary game.
                return True
            return daily_rotation_game(day_text) == base
    return True


def get_game_meta(game_name: str) -> dict:
    for key, meta in GAME_META.items():
        if game_name.startswith(key):
            return meta
    return {"icon": "🧩", "desc": "", "url": ""}


# Registry minus any games turned off via DISABLED_GAMES — drives /games and /missing.
ACTIVE_GAME_META = {k: v for k, v in GAME_META.items() if k.lower() not in config.DISABLED_GAMES}

# Games with a reliable parsed attempt count and a fixed attempt maximum. These
# power the personal fixed-attempt history chart. Songless is deliberately
# absent: its displayed fraction counts solved songs, not attempts used.
FIXED_ATTEMPT_GAMES = {
    "Wordle": {"max_attempts": 6},
    "Worldle": {"max_attempts": 6},
    "Flagle": {"max_attempts": 6},
    "Tradle": {"max_attempts": 6},
    "Mathle": {"max_attempts": 6},
    "Regionle": {"max_attempts": 7},
    "Chessle": {"max_attempts": 6},
    "Somebodle": {"max_attempts": 6},
    "Physicsle": {"max_attempts": 5},
    "PoopGuessr": {"max_attempts": 6},
    "Shrimply": {"max_attempts": 6},
    "Shellennium": {"max_attempts": 6},
    # Travle's native score is extra guesses, where +0 is a perfect run.
    "Travle": {"max_attempts": 14, "zero_is_best": True},
}


def fixed_attempt_family(game_name: str) -> str | None:
    """Return the chart family for an exact game or its meaningful submode."""
    folded = (game_name or "").strip().casefold()
    for family in FIXED_ATTEMPT_GAMES:
        family_folded = family.casefold()
        if folded == family_folded or folded.startswith(family_folded + " ("):
            return family
    return None


# Score-based history charts. ``max_score`` is the nominal maximum where one
# exists; None means the native displayed denominator/score range can vary.
SCORE_CHART_GAMES = {
    "Trivmount": {"renderer": "fixed_score", "max_score": 12, "unit": "correct"},
    "AtomixQuest": {"renderer": "fixed_score", "max_score": 20, "unit": "stars"},
    "History in Order": {"renderer": "fixed_score", "max_score": None, "unit": "correct"},
    "Majority": {"renderer": "fixed_score", "max_score": 5, "unit": "majorities"},
    "Songspot": {"renderer": "fixed_score", "max_score": 5, "unit": "songs"},
    # Songless stores solved songs; the tries detail is a leaderboard tiebreak only.
    "Songless": {
        "renderer": "fixed_score", "max_score": 5, "unit": "songs",
        "zero_axis": True,
    },
    "Centumth": {"renderer": "scaled_score", "max_score": 490, "unit": "pts"},
    "Magnitudle": {"renderer": "scaled_score", "max_score": 500, "unit": "pts"},
    "Maptap": {"renderer": "scaled_score", "max_score": None, "unit": "pts"},
    # Wormillion's scoring was rebalanced ("scores run higher than before");
    # the published points are authoritative and there is no nominal maximum.
    "Wormillion": {"renderer": "scaled_score", "max_score": None, "unit": "pts"},
    # City2City's fastest-possible bracket is the same for everyone that day,
    # so raw minutes order fairly; runaways (an open tab) cap the axis.
    "City2City": {
        "renderer": "scaled_score", "max_score": None, "unit": "min",
        "lower_is_better": True, "cap_outliers": True,
    },
    # Weekly history uses one column per Thursday, not one per calendar day.
    "Thursday Thirty": {
        "renderer": "scaled_score", "max_score": 30, "unit": "correct",
        "fixed_axis": True, "weekly": True,
        "trend_period_days": config.GAME_TREND_WEEKLY_DAYS,
    },
    # ``max_score`` is Redactle's default axis, not a hard maximum. Successful
    # shares store raw guesses; DNFs never use their 10000+ sentinel.
    "Redactle": {
        "renderer": "scaled_score", "max_score": 100, "unit": "guesses",
        "lower_is_better": True, "cap_outliers": True, "show_hints": True,
    },
    # Only the actively played Where-from grid shares are charted; How-big and
    # legacy headline-only shares use incompatible scales and stay excluded.
    "Roughly (Where from)": {
        "renderer": "scaled_score", "max_score": 100, "unit": "%",
        "fixed_axis": True, "estimated": True, "axis_suffix": "%",
        "axis_label": "Estimated grid average (higher = better)",
    },
    # Farflung distance is primary; the best rarity is only a tiny rank tiebreak.
    "Farflung": {
        "renderer": "scaled_score", "max_score": 500, "unit": "km",
        "fixed_axis": True, "axis_label": "Distance (higher = better)",
    },
    # Krillion's total depth score is primary; higher means rarer/deeper.
    "Krillion": {
        "renderer": "scaled_score", "max_score": 700, "unit": "pts",
        "fixed_axis": True, "axis_label": "Depth (higher = better)",
    },
    # Kabloom charts correct answers only; elapsed time is a rank tiebreak.
    "Kabloom": {
        "renderer": "fixed_score", "max_score": 8, "unit": "correct",
        "zero_axis": True,
    },
    # Hopwink charts found references only; elapsed time is a rank tiebreak.
    "Hopwink": {
        "renderer": "fixed_score", "max_score": 15, "unit": "found",
        "zero_axis": True, "exact_max": True,
    },
    # Wonderhop's total is charted on a compact fixed 0–2800 axis. A
    # fixed_score renderer would emit one row per point and overflow Discord.
    "Wonderhop": {
        "renderer": "scaled_score", "max_score": 2800, "unit": "pts",
        "fixed_axis": True, "axis_label": "Score (higher = better)",
    },
    # Cutle stores the native ratio (e.g. 61:39); charts use the smaller side,
    # which is the game's own 0–50 score where 50 is a perfect cut.
    "Cutle": {
        "renderer": "fixed_score", "max_score": 50, "unit": "balance",
        "zero_axis": True, "score_mode": "balanced_ratio",
    },
    # Ponor shares publish native ``b`` values; score displays normalize the
    # unit to ``pts``, matching Krillion.
    "Ponor": {
        "renderer": "scaled_score", "max_score": 700, "unit": "pts",
        "fixed_axis": True, "axis_label": "Depth (higher = better)",
    },
    # Eraly's travel score is out of 700; higher means closer historical answers.
    "Eraly": {
        "renderer": "scaled_score", "max_score": 700, "unit": "pts",
        "fixed_axis": True, "axis_label": "Travel (higher = better)",
    },
    # Plain's final altitude is the only authoritative result; higher is better.
    # The top-% crowd rank is only a tiny parser tiebreak and is not charted.
    "Plain": {
        "renderer": "scaled_score", "max_score": 10000, "unit": "m",
        "fixed_axis": True, "axis_label": "Altitude (higher = better)",
    },
    # Fermi's final displayed error multiplier is authoritative; lower is
    # better. The optional top-% crowd rank is only a parser tiebreak and is
    # not charted. There is no fixed maximum, so the axis follows the period.
    "Fermi": {
        "renderer": "scaled_score", "max_score": None, "unit": "×",
        "lower_is_better": True, "axis_suffix": "×",
        "axis_label": "Error multiplier (lower = better)",
    },
}


# Aliases keep parser variants chartable without changing their stored names.
SCORE_CHART_ALIASES = {
    "Roughly (Where)": "Roughly (Where from)",
}
_SCORE_CHART_ALIASES_FOLDED = {
    source.casefold(): target for source, target in SCORE_CHART_ALIASES.items()
}


def score_chart_family(game_name: str) -> str | None:
    """Return the score-chart family for an exact game or meaningful submode."""
    folded = (game_name or "").strip().casefold()
    # Older/newer Roughly shares may label the same Where-from mode as "Where".
    # Keep the stored game names intact, but resolve them to the chart family.
    folded = _SCORE_CHART_ALIASES_FOLDED.get(folded, folded).casefold()
    for family in SCORE_CHART_GAMES:
        family_folded = family.casefold()
        if folded == family_folded or folded.startswith(family_folded + " ("):
            return family
    return None


# Open-ended guess-count charts. ``default_max`` is the minimum Y-axis height;
# the chart scales up to the largest valid guess count in the period.
GUESS_CHART_GAMES = {
    "Globle": {"renderer": "scaled_guess", "default_max": 10, "unit": "guesses"},
    # Metazooa's stumped shares are DNF; valid solved runs use 1-20 guesses.
    "Metazooa": {
        "renderer": "scaled_guess", "default_max": 10, "max_attempts": 20,
        "unit": "guesses",
    },
    # Metaflora shares Metazooa's 1-20 guess taxonomy mechanics.
    "Metaflora": {
        "renderer": "scaled_guess", "default_max": 10, "max_attempts": 20,
        "unit": "guesses",
    },
}


def guess_chart_family(game_name: str) -> str | None:
    """Return the guess-chart family for an exact game or meaningful submode."""
    folded = (game_name or "").strip().casefold()
    for family in GUESS_CHART_GAMES:
        family_folded = family.casefold()
        if folded == family_folded or folded.startswith(family_folded + " ("):
            return family
    return None


# Selection stays at the family level, while these chart families read their
# one actively played native variant.
CHART_PREFERRED_VARIANTS = {
    "Chessle": "Chessle (Medium)",
    "Magnitudle": "Magnitudle (Size It Up)",
}


def chart_preferred_variant(family: str) -> str | None:
    """Return the actively played variant used for a chart family, if any."""
    return CHART_PREFERRED_VARIANTS.get(family)


def get_game_icon(game_name: str) -> str:
    return get_game_meta(game_name)["icon"]


# Games where every posted score competes for daily podium points, ranked by
# closeness (no elimination). All other games stay elimination-style: only
# solved runs score points. Stats/'win' semantics are per-parser and unchanged.
# History in Order partials compete, but only a full match is solved (a win/crown).
GRADED_GAMES = {
    "Trivmount", "History in Order", "AtomixQuest", "Kabloom", "Hopwink",
    "Wonderhop", "Cutle",
}


def is_ranked_result(game: str, solved: int, rank_score) -> bool:
    """Whether a stored result competes for daily placement and podium points.

    Solved results compete through the ordinary elimination path. Unsolved
    results compete only in graded games. History in Order uses negative
    placements for genuine numeric partials, so only rank_score <= 0 is
    eligible; legacy DNF/forfeit sentinels and malformed scores stay out.
    Nonnumeric rank keys never compete.
    """
    if not isinstance(rank_score, (int, float)) or isinstance(rank_score, bool):
        return False
    if solved:
        return True
    if game == "History in Order":
        return rank_score <= 0
    return game in GRADED_GAMES and rank_score < 10000


# Curated difficult games whose native maximum earns the public GIF.
# A known cap alone is not enough: easy perfect scores stay excluded.
# Chart axes and leaderboard tiebreaks never define these fixed maxima.
_PERFECT_SCORE_RULES = {
    "Eraly": ("ratio", 700),
    "Farflung": ("ratio", 500),
    "Magnitudle": ("ratio", 500),
    "Maptap": ("points", 1000),
    "Wonderhop": ("ratio", 2800),
}
_RATIO_SCORE = re.compile(r"^\s*(\d[\d,]*)\s*/\s*(\d[\d,]*)")
_POINTS_SCORE = re.compile(r"^\s*(\d[\d,]*)\s*pts\b", re.IGNORECASE)


def _score_number(text: str) -> int:
    return int(text.replace(",", ""))


def is_max_score(result: dict) -> bool:
    """Return whether a curated difficult game has its native-maximum score.

    The native display is authoritative: rank_score also contains leaderboard
    tiebreaks (rarity, crowd percentage, tries, points), which must not turn a
    perfect primary score into a near miss or vice versa. Every eligible game
    has a fixed native maximum, including Farflung's 500 km.
    """
    if not isinstance(result, dict):
        return False
    solved = result.get("solved")
    if isinstance(solved, bool) or solved != 1:
        return False
    game = result.get("game")
    if not isinstance(game, str):
        return False
    # Parsed names are canonical; only the optional mode suffix is stripped.
    rule = _PERFECT_SCORE_RULES.get(game.split(" (", 1)[0])
    if rule is None:
        return False
    display = result.get("display_score")
    if not isinstance(display, str):
        return False

    kind, native_max = rule
    if kind == "ratio":
        match = _RATIO_SCORE.match(display)
        if not match:
            return False
        score, maximum = _score_number(match.group(1)), _score_number(match.group(2))
        if maximum != native_max:
            return False
        return score == maximum

    match = _POINTS_SCORE.match(display)
    return bool(match and _score_number(match.group(1)) == native_max)


# Playful public acknowledgements for exact integer results. Curated static links,
# no external image API requested. URLs were validated to serve actual GIFs.
# Curated set of comparable games for cross-game daily difficulty.
# Open-ended guessing games (Redactle, Metazooa, Metaflora, Globle, Travle,
# Roughly) are excluded because their native scores are not comparable to a
# 6-try puzzle: 40 guesses is a perfectly normal Redactle, not the hardest
# game ever.
DIFFICULTY_GAMES = {
    "Wordle", "Worldle", "Flagle", "Regionle", "Mathle", "Trivmount", "Tradle", "Chessle", "History in Order",
    "Thursday Thirty", "Songless", "Songspot", "Centumth", "Majority", "Magnitudle",
    "Somebodle", "Physicsle", "PoopGuessr", "AtomixQuest", "Shrimply",
    "Shellennium", "Kabloom", "Hopwink", "Wonderhop", "Cutle",
}

# First-guess games where hitting on attempt #1 triggers the optional prison mechanic.
# Only native parsed scores from genuine posts are considered; /forfeit cannot enter.
PRISON_GAMES = {"Globle", "Regionle", "Metazooa", "Metaflora", "Redactle"}


def is_first_try(result: dict) -> bool:
    """Detect a first-attempt win in an eligible base game, including its modes."""
    base_game = (result.get("game") or "").split(" (", 1)[0]
    if not result.get("solved") or base_game not in PRISON_GAMES:
        return False
    rank = result.get("rank_score")
    if not isinstance(rank, (int, float)):
        return False
    if base_game == "Flagle":
        return rank <= 1.0
    if base_game == "Redactle":
        # Timer seconds are a fractional tiebreak, not extra guesses: 1g12s is FIRST TRY.
        return rank < 2.0
    return abs(rank - 1.0) < 1e-6

MEME_SCORES = {
    42: {"caption": "The answer to everything.", "url": "https://media1.tenor.com/m/T-weCEHq2BgAAAAC/life-the-universe-and-everything-hitchhikers-guide-to-the-galaxy.gif"},
    67: {"caption": "Six seven.", "url": "https://media1.tenor.com/m/gJR-HQLJ2isAAAAd/petr-pavel-67-petr-pavel.gif"},
    69: {"caption": "Nice.", "url": "https://media1.tenor.com/m/6vjzHxepwDkAAAAC/pout-kiss.gif"},
    420: {"caption": "Blaze it.", "url": "https://media.tenor.com/ev8UUqNOIm0AAAAi/snoop-dogg-dance.gif"},
}
