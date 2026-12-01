# Privacy Policy — LeleGamesStats

**Last updated:** December 1, 2026

## 1. Who operates the bot

LeleGamesStats is a Discord puzzle-game leaderboard bot operated by the maintainer of [Zblezble/LeleGamesStats](https://github.com/Zblezble/LeleGamesStats) for a private friend group. Questions and privacy requests can be initiated through [GitHub Issues](https://github.com/Zblezble/LeleGamesStats/issues); see **Section 8** for how to do so without posting personal information publicly.

This policy describes the currently published bot implementation and its intended deployment on [Bot-Hosting.net](https://bot-hosting.net/). It covers data processed by this bot, not data Discord or third-party game sites independently collect under their own policies.

## 2. What the bot reads and collects

The bot uses Discord's **Message Content** and **Server Members** intents. It does not process direct messages or voice conversations through its game-result handler.

- **Messages it examines:** The bot examines text messages in the configured score channel. **If `SCORE_CHANNEL_ID` is unset, it can examine messages in every guild text channel it can access.** It checks message content for supported puzzle-game results.
- **Recognized game submissions:** For recognized results, the SQLite database stores the sender's Discord **user ID**, Discord **display name**, original submitted message text, a parsed summary, submission status, and a timestamp in an ingest audit log (`ingest_log`).
- **Scores and game history:** It stores board date, user ID and display name, game and puzzle identifiers, solved/unsolved status, ranking and displayed scores, optional game-related URL, ingest-log reference, and timestamp (`scores`).
- **Commands and moderation:** Score removals and manual forfeits generate audit-log entries with the actor's identity and relevant action details. `/undo` marks an ingest as undone without deleting its original log entry. An optional first-attempt penalty feature stores user ID, display name, date, and penalty reason (`prisoners`).
- **Bot and channel configuration:** The database stores identifiers for score channels and bot-posted board/wrap messages, board dates, and channel layout choices.

**Unrecognized messages** are not intentionally saved to the SQLite database. However, **when debug logging is enabled**, their author display name and complete message content can be printed to the application's console log. Debug logging can also include information about recognized ingests. Console output may be retained by the hosting provider.

## 3. Why the data is used

The information is used to parse and record game results; maintain daily and weekly boards; calculate scores, comparisons, personal statistics, participation, difficulty, and trends; support corrections and auditing; and create optional game-related messages.

The bot does not use this information for advertising, profiling for marketing, or sale of personal data.

## 4. What other members and administrators can see

Daily leaderboards, wraps, weekly summaries, head-to-head comparisons, certain statistics, corrections, and optional penalty announcements may be visible to members of the Discord server. Some commands give private ("ephemeral") responses unless a user chooses to publish them.

Members with **Manage Messages** permission can use `/export` to receive a private CSV containing up to 31 days of stored score records, including user IDs, display names, game results, timestamps, and game-related URLs. They may retain copies outside the bot.

The operator has access to the bot's hosting environment and database. The bot sends messages and results through Discord to provide its features.

## 5. Hosting and service providers

The current private deployment is hosted on **Bot-Hosting.net**. Its persistent `scores.db` SQLite database, application files, console output, and any host-managed backups are processed on the hosting provider's infrastructure. The hosting provider may handle stored data and backups according to its own terms and privacy practices. The application does not itself encrypt the SQLite database. Consult the hosting provider's published policies for current details about infrastructure, storage locations, and backup handling.

The bot may download preselected GIF files from external websites for occasional game-related messages. It does not intentionally send user IDs or submitted message text to those GIF providers.

## 6. Retention and deletion limits

Game results and audit records have **no automatic expiry in the current code**. They remain in the database until manually removed or the database is deleted. This supports historical leaderboards but also means old submissions can remain stored indefinitely without operator intervention.

Deleting a recognized original message from a Discord channel is **channel cleanup, not database deletion**. Replacing a score, using `/undo`, or an administrator using `/remove` can change or delete score rows but **does not remove the corresponding raw text or identity information from `ingest_log`**. There is currently **no self-service command to erase all records for a user**.

The operator may need to remove information manually from multiple tables and consider console logs and backups. Copies already posted in Discord, downloaded as CSV, or held in backups are not necessarily removed when active database entries are deleted. Host-managed backup retention is governed by the hosting provider's policies.

## 7. Single-server limitation

LeleGamesStats is designed for **one private group and one database**. The SQLite database is **not partitioned by Discord guild or channel**. If the same bot instance is allowed to process submissions from more than one server, scores may be mixed in leaderboards, statistics, and administrator exports. Other servers should **not** install this hosted instance without permission from its operator.

## 8. Requests for access, correction, or deletion

You can ask the operator to provide, correct, or delete personal data associated with your Discord account. **Requests are handled manually:** there is no automated full-account deletion or export feature for individual users.

To start a request, visit [LeleGamesStats Issues](https://github.com/Zblezble/LeleGamesStats/issues) and ask for a **private contact method**. GitHub issues are public: **do not post private messages, personal details, or account verification information in an issue**. The operator may need to verify that a request comes from the relevant Discord account before disclosing or deleting records.

The operator should also explain any limitations involving copies outside the active database. Where applicable, you may have further data-protection rights under local law, including the right to raise concerns with a supervisory authority.

## 9. Security

Access to the SQLite database and application logs depends on the bot operator's and hosting provider's controls. The database is not application-level encrypted. No service can guarantee absolute security; users should avoid including sensitive personal information in puzzle submissions.

## 10. Policy changes and contact

This policy may be updated when the bot's functionality, deployment, or data-handling practices change. The latest version will be available in this repository.

Contact: [LeleGamesStats Issues](https://github.com/Zblezble/LeleGamesStats/issues). For privacy matters, request a private communication channel first.
