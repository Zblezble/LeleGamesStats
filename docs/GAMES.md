# Supported games

`/games` is the live in-Discord catalog of currently enabled games. This page is a browsable snapshot of the base registry in [`games.py`](../games.py); use the command for the current list in your server.

## Game catalog

| Icon | Game | Description | Play |
|---|---|---|---|
| ⚗️ | AtomixQuest | Daily chemistry game with four 5-star rounds. | [Play](https://atomixquest.com/) |
| 💯 | Centumth | 100-question daily knowledge quiz. | [Play](https://centumth.com) |
| 🛫 | City2City | Connect two cities by nonstop flights, fastest wins. | [Play](https://city2city.goldfishwatercooler.com/) |
| ♞ | Chessle | Solve a chess position in six attempts. | [Play](https://wordle.global/en/chessle) |
| ✂️ | Cutle | Cut the daily shape as close to 50:50 as possible. | [Play](https://pfiffel.com/cutle) |
| ⏳ | Eraly | Daily historical time-travel quiz. | [Play](https://eraly.io) |
| 🛰️ | Farflung | Daily five-pin geography expedition. | [Play](https://farflung.game/) |
| 🧪 | Fermi | Three daily estimation questions; lower error wins. | [Play](https://fermi.gg) |
| 🚩 | Flagle | Guess the country's flag in 6 tries. | [Play](https://www.flagle.io/) |
| 🌎 | Globle | Hot/cold country guessing. | [Play](https://globle-game.com) |
| 🕰️ | History in Order | Put seven events in order with 3 chances. | [Play](https://wordle.global/en/history-order) |
| 🖼️ | Hopwink | Find 15 hidden references in a pixel-art scene; most found wins, fastest breaks ties. | [Play](https://hopwink.io/) |
| 🌋 | Kabloom | Eight-question daily volcano climb; most correct wins, fastest breaks ties. | [Play](https://kabloom.io/) |
| 🦐 | Krillion | Seven daily rare-answer prompts. | [Play](https://krillion.io/) |
| 📐 | Magnitudle | Size-it-up estimation rounds. | [Play](https://magnitudle.com) |
| 🗳️ | Majority | Guess what the crowd picked. | [Play](https://www.majoritygame.com/) |
| 📍 | Maptap | Daily geography puzzle. | [Play](https://maptap.gg/) |
| ➗ | Mathle | Find the hidden equation in 6 tries. | [Play](https://wordle.global/en/mathle) |
| 🐾 | Metazooa | Guess the animal from its taxonomy. | [Play](https://metazooa.com) |
| 🌿 | Metaflora | Guess the plant from its taxonomy. | [Play](https://flora.metazooa.com) |
| ⚛️ | Physicsle | Identify a physics phenomenon from five progressive clues. | [Play](https://daily-le.com/physicsle) |
| 🛩️ | Plain | Jetish: guess closest to seven daily number targets. | [Play](https://jetish.com) |
| 🤿 | Ponor | Czech daily dive for seven rare answers. | [Play](https://ponor.cz/) |
| 💩 | PoopGuessr | Identify the animal from five clues in 6 tries. | [Play](https://poopguessr.com/) |
| `████` | Redactle | Unredact the hidden Wikipedia article. | [Play](https://redactle.net) |
| 🧭 | Regionle | Find the mystery region in 7 guesses. | [Play](https://regionle.io/) |
| 📏 | Roughly | Daily estimation duels. | [Play](https://roughly.is) |
| 🦀 | Shellennium | Pin the daily historical event in 6 tries. | [Play](https://shellennium.andromeda-projects.com) |
| 🐋 | Shrimply | Guess the daily country from clues in 6 tries. | [Play](https://shrimply.andromeda-projects.com) |
| 🎵 | Songless | Guess songs from short clips, per genre. | [Play](https://lessgames.com/songless) |
| 🎧 | Songspot | Guess 5 songs for daily points. | [Play](https://songspot.co/daily) |
| 👤 | Somebodle | Guess the daily historical figure in 6 tries. | [Play](https://somebodle.andromeda-projects.com) |
| 🧠 | Thursday Thirty | 30-question weekly quiz, on Thursdays. | [Play](https://t30.teuteuf.fr/) |
| 🚢 | Tradle | Guess which country exports the goods. | [Play](https://tradle.net/) |
| ✈️ | Travle | Connect two countries across borders. | [Play](https://travle.earth/) |
| 🏔️ | Trivmount | 12 trivia questions to the summit. | [Play](https://trivmount.com/) |
| 🐸 | Wonderhop | Four daily rare-answer categories. | [Play](https://wonderhop.io/) |
| 🟩 | Wordle | Daily 5-letter word, 6 tries. | [Play](https://www.nytimes.com/games/wordle) |
| 🪱 | Wormillion | Dig for obscure places in ten daily rounds. | [Play](https://wormillion.app/) |
| 🗺️ | Worldle | Guess the country from its outline. | [Play](https://worldle.teuteuf.fr) |

## Variants

Variants resolve to their base game for catalog metadata, while meaningful modes can keep distinct stored names and history.

| Base game | Variant | Registry note |
|---|---|---|
| Chessle | `Chessle (Medium)` | Preferred variant for Chessle history charts. |
| Magnitudle | `Magnitudle (Size It Up)` | Preferred variant for Magnitudle history charts. |
| Roughly | `Roughly (Where from)` | Separate score-chart family for the actively played Where-from grid shares. `Roughly (Where)` is an alias for the same chart family. |

## Scheduling and resets

- **Thursday Thirty** is a weekly quiz. It appears in `/missing` only on Thursdays, but a shared result still counts on any day it is posted.
- **Redactle** resets at **17:00**. The `/games` footer notes midnight in the viewer's local time as the general reset time for games.

## Disabled games

Configured entries in `DISABLED_GAMES` can hide games from `/games` and `/missing`. This snapshot lists the full base registry regardless of local configuration.

## Related documentation

- [Project README](../README.md)
- [Command reference](COMMANDS.md)
- [Scoring and difficulty](SCORING.md)
- [Game registry source: `GAME_META` and related registries](../games.py)
