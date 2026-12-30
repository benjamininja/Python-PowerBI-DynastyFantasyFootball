# League Discord Bot

A discord.py command bot that fetches dynasty data from this GitHub repo and
posts formatted rankings in the league server. How to extend, test, start and
host it is in the `discord-bot-github-fetch` skill
([SKILL.md](../.claude/skills/discord-bot-github-fetch/SKILL.md)).

## Commands

All commands are **hybrid** (slash `/cmd` + prefix `!cmd`) and **private by
default** — the result goes only to you (slash → ephemeral with a "Post
publicly" button; prefix in a public channel → DM). Pass `share: true` to post
publicly in one step.

### `/rankings` — format-scoped, per-position dynasty board

| Arg | Default | Notes |
|---|---|---|
| `fmt` | `SF` (`TEPP` when `position` is `DL`, `LB` or `DB`) | League format: `SF` or `TEPP`. |
| `position` | all | Filter to one position (e.g. `QB`, `LB`). |
| `source` | best for format | `DynastySharks` for SF/TEPP. |
| `limit` | `10` | Players per position (max 25). |

Why format-scoped: one board = one format. The SF and TEPP boards hold offense
(`QB`/`RB`/`WR`/`TE`) and defense (`DL`/`LB`/`DB`). A player stands on the board
of the league's position, in the order of DraftSharks' overall dynasty rank,
numbered from 1 within each position. Defense has no format of its own:
ask for it with `position`, for example `/rankings position:LB`. Only the
dynasty rank is shown; the redraft and rest-of-season ranks DraftSharks also
publishes in TEPP are not. A defensive position asked when the latest snapshot
holds no DL, LB or DB rank replies `No IDP ranking source yet.`

### `/player <name>` — single-player card

Resolves a name (normalize + substring; asks you to disambiguate a collision
like the two Josh Allens), then shows dynasty ranks + value per source (for the
player's format — TEPP for defense, SF otherwise), composite ADP, and
the player's contract in our league if rostered.

### `/cap` — league salary-cap standings

Every team's spend and remaining cap, grouped by conference (division names from
`dim_division`), sorted by current spend.

### `/roster <team>` — a team's roster + contracts

Resolve a team by name (or part of it); players listed by cap hit with contract
and salary. A team that hasn't drafted yet gets a friendly note with its
available cap instead of an empty board.

### `/contract-moves <list> [team]` — the contract moves due

One of three lists, `minor-to-1st`, `expiring` or `decision`, for the league or
for one team, as published in `fact_contract_move`.

## Configuration

Copy `.env.example` → `.env` and fill in real values (`.env` is gitignored).

| Var | Purpose |
|---|---|
| `DISCORD_BOT_TOKEN` | Bot token (Developer Portal → Bot → Reset Token) |
| `DISCORD_GUILD_ID` | League server id (Developer Mode → right-click server → Copy ID) |
| `GITHUB_PAT` | Fine-grained PAT, Contents read-only, this repo |
| `GITHUB_OWNER` / `GITHUB_REPO` / `GITHUB_REF` | Repo + branch to read (defaults baked in) |
| `DISCORD_COMMAND_PREFIX` | Prefix-command prefix, default `!` |

**Discord portal:** enable the **Message Content** privileged intent
(Bot → Privileged Gateway Intents). The bot always asks for it, for the
`!`-prefix commands, and exits at the start when it is off.

## Run locally

```bash
cd discord_bot
pip install -r requirements.txt
python bot.py
```

The bot logs in over the gateway and stays running. Slash commands sync to your
guild on startup (instant). A local run is for testing.

## Deploy (Railway)

**The bot is offline since December 2026.** It ran only on the owner's PC.
Railway is the planned host, not a current one, and a merge to `main` puts no
bot change live. The steps below are the planned deploy.

Persistent worker, to be deployed from this GitHub repo. The steps in Discord
that come first, and the error signs, are in the skill.

1. Create a Railway service from the connected repo.
2. Set `rootDirectory` = `discord_bot`.
3. Set the env vars above as **service variables** (never commit them).
4. Start command and restart policy come from `railway.json` (`python bot.py`,
   `ON_FAILURE` capped at 5 retries so a bad token/config can't crash-loop).
5. No HTTP port / domain needed — it's a gateway worker.
6. Verify the deployment reaches **SUCCESS** and the bot shows online.

## Layout

```
config.py         # env → Config; fails loud on missing required vars
github_fetch.py   # GitHub contents API → DataFrame, TTL cache (all data access)
delivery.py       # privacy routing + ShareView + respond_with_embeds wrapper
render.py         # embed pagination + null-safe cell formatting (shared)
rankings.py       # /rankings cog + query
player.py         # /player cog + query
cap.py            # /cap cog + query
roster.py         # /roster cog + query
capmath.py        # readers of the published cap tables, for cap.py and roster.py
contract_cmd.py   # /contract-moves cog + query
contract_moves.py # the lines and texts of a contract list
bot.py            # entrypoint: intents, cog registration, guild sync, gateway
railway.json      # start command + bounded restart policy (deploy contract)
tests/            # no-network tests; test_offline_smoke.py builds embeds, asserts limits
```

## Test (offline, no Discord/network)

```bash
.botvenv/Scripts/python.exe -m pytest tests/
```

`tests/test_offline_smoke.py` reads the local `data/` parquet in place of
`fetch_parquet`, builds the embeds, and asserts Discord's limits — also catches
schema drift.

## Extend

The steps for a new command are in the skill, "Add or change a command".
