---
name: discord-bot-github-fetch
description: >-
  The league's Discord bot in discord_bot/: how to extend, test, start and host
  it. Use when adding or changing a bot command, running or testing the bot,
  reading an error from its start or from a command, or setting up its Discord
  invite, its tokens or its host.
---

# The league's Discord bot

A `discord.py` command bot. A league member runs a command, the bot reads the
published snapshot (`data/*.parquet`) from this repository through the GitHub
API, and it answers in Discord, privately unless the member shares it.

**It is offline since December 2026.** Its next host is the owner's choice in
February 2027 (#875).

| For | Read |
|---|---|
| the standards every change keeps: commands, data access, privacy, embed limits, failures | `discord_bot/CLAUDE.md` |
| the commands, the variables, the files, the deploy steps | `discord_bot/README.md` |
| a table's grain and columns | `docs/reference/data-model.md`, `docs/data_model.yml` |

A PR that changes what this file says corrects it.

## Add or change a command

1. Write a module with one cog and one `@commands.hybrid_command`, shaped like
   `cap.py`. Its `build_<name>_embeds(cfg, ...)` fetches with
   `github_fetch.fetch_parquet`, builds `(name, value)` fields and returns
   `render.paginate_fields(...)`, with the source's credit in the footer
   (`render.with_credit`).
2. The command method only awaits `delivery.respond_with_embeds(ctx, share,
   build_fn, ...)`. That gives the defer, the fetch off the event loop, the
   private reply and the generic error. Raise `delivery.CommandError` for what
   the member can fix: its text is shown to them.
3. Register `setup_<name>` in `setup_hook` of `bot.py`. The next start syncs the
   slash command to the league's server at once.
4. Add its tests (below), and its section in `discord_bot/README.md`.

**Reading the tables:**

- **A figure is read as published.** The ETL computes each cap figure once;
  `capmath.py` only reads `fact_team_cap` and the stored `cap_hit` (ADR-0016's
  #97 amendment). A command that needs a new figure needs a new column from the
  ETL first.
- **A ranking board is one format, one source and the latest `snapshot_date`.**
  `fact_dynasty_ranking_metrics` holds every source, format and week in one
  table. `rankings.py` and `player.py` show how to filter it.
- **A command that joins players takes name, team and position from
  `dim_nfl_players`,** on `gsis_id`, and groups by `position_group`, the league's
  position. A table that carries its own name and position is shown as published:
  `/contract-moves` reads `fact_contract_move` and joins no player.
- `fetch_parquet` returns the cached frame itself: copy it before changing it.

## Test

```bash
python -m pytest discord_bot/tests/
```

It needs the packages of `discord_bot/requirements.lock`, in an environment of
the bot's own (`discord_bot/.botvenv/`, gitignored); the ETL's `.venv` has no
`discord`. CI runs the same line as `bot-tests`, a required check.

No test needs a token or a network. `tests/test_offline_smoke.py` replaces
`fetch_parquet` with a read of the local `data/`, builds the embeds and checks
Discord's limits. **Each module imports `fetch_parquet` by name, so each new
module is patched by name,** on that file's list or in its own test: one that is
missed calls GitHub.

A slash command can be run only in a Discord client. A live look is `python
bot.py` in `discord_bot/`, then the command typed in Discord.

## First start in Discord

The owner's steps, once per bot, in Discord's Developer Portal. The bot cannot
start until all four are done.

1. **Token:** Bot, Reset Token. It is a bot's token; Discord bans automated user
   accounts.
2. **Intent:** Bot, Privileged Gateway Intents, Message Content on.
3. **Invite:** OAuth2, URL Generator, Guild Install, with the scopes `bot` and
   `applications.commands` and exactly five permissions (integer `85056`): View
   Channels, Send Messages, Embed Links, Read Message History, Add Reactions.
   Never Administrator.
4. **Server id:** `DISCORD_GUILD_ID` is the server the bot was invited to.

The GitHub token is fine-grained, for this repository alone, with Contents read
only. Its end date is written down when it is made. The owner enters each value;
an agent names a secret and never prints it.

## When it fails

| Sign | Cause | What ends it |
|---|---|---|
| `Configuration error` at the start | a missing or malformed variable, named in the line | set it, start again |
| `Discord login failed` | the bot token is wrong or was reset | a new token |
| `Message Content intent is not enabled` | step 2 above | the switch in the portal |
| login works, then `Slash-command sync was refused` (403, code 50001) | the invite lacks `applications.commands`, or the server id is another one | step 3 or 4; never a code change |
| every data command answers "Couldn't reach the data right now", and the log has a 401 from GitHub | the GitHub token has expired | a new token and a restart: it is read at the start only |
| the same answer, with a 403 | GitHub's rate limit | wait; the cache holds a table for ten minutes |

## Host

- The bot is one process that holds a connection open, so it needs a host that
  is always on. It has no port and no domain. GitHub Actions can't hold it.
- **The crash-loop guard has two halves; keep both.** `bot.py` exits at once on
  a fault that a restart can't cure, and `railway.json` ends the restarts after
  five. Without them a bad token hits Discord's login again and again, and
  Discord limits the token.
- Railway is the planned host: the steps are in `discord_bot/README.md`, and the
  `use-railway` skill runs them. A deploy is done when the newest deployment
  says `SUCCESS`, the bot shows as online and `/rankings` answers.
