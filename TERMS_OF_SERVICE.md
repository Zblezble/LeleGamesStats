# Terms of Service — LeleGamesStats

**Last updated:** December 1, 2026

## 1. About the bot

LeleGamesStats is a privately operated Discord bot that processes shared puzzle-game results, maintains daily leaderboards, and provides statistics, history, and group recaps. It is maintained through the [LeleGamesStats GitHub repository](https://github.com/Zblezble/LeleGamesStats).

These terms apply to use of the running Discord bot. The separate [source-code license](LICENSE) governs reuse of its code.

## 2. Intended use and access

The hosted bot is intended for a designated private Discord group, not as a general-purpose multi-server service. The current database is **not separated by Discord server**. Do not invite this deployment to another server without the operator's permission.

Users must follow [Discord's Terms of Service](https://discord.com/terms) and [Community Guidelines](https://discord.com/guidelines), respect other members, and avoid submitting spam, malicious content, or other people's private information.

The operator may limit access, remove the bot from a server, or discontinue the service.

## 3. What the bot does

In text channels it is configured to monitor, the bot examines messages for supported puzzle-game results. For recognized results, it stores game information and the original submitted text, may delete the original Discord message, and updates the daily board. It also offers score corrections, statistics, comparisons, recent-history charts, exports, and daily/weekly summaries.

Some results, rankings, head-to-head comparisons, and optional game-related penalties are posted visibly in the Discord server. The bot's calculations and presentation may contain errors and can change over time.

Deleting a submitted message from Discord, or using `/undo` or `/remove`, does **not** necessarily erase related information from the bot's database or audit log. See the [Privacy Policy](PRIVACY_POLICY.md).

## 4. Server administration

Server administrators are responsible for deciding where to authorize the bot and which permissions it receives. The bot may require permission to read messages and delete recognized score submissions in its configured channel.

The operator and server administrators may correct or remove game results where necessary for the group leaderboard. Administrative score exports can include other members' game results and Discord identifiers.

## 5. Availability and changes

The bot is made available without charge for its intended private use, on an **"as is"** and **"as available"** basis. Continuous availability, uninterrupted access, permanent storage of results, and error-free rankings are not guaranteed.

Features, supported games, and these terms may be changed. The latest terms will be published in this repository.

## 6. Privacy

The [Privacy Policy](PRIVACY_POLICY.md) explains what data is examined and stored, where it is hosted, who can view it, how long it may be retained, and how to request access, correction, or deletion.

## 7. Liability

To the extent permitted by applicable law, the operator is not liable for losses caused by outages, incorrect scores, or loss of stored game history. Nothing in these terms excludes rights or liabilities that cannot legally be excluded.

## 8. Contact

For questions about these terms or the bot, open an issue at [LeleGamesStats Issues](https://github.com/Zblezble/LeleGamesStats/issues). Do not post passwords, private messages, or other sensitive information in a public issue.
