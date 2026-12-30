# `discord_bot/` — bot standards

How to extend, test, start and host the bot: the `discord-bot-github-fetch`
skill (`.claude/skills/discord-bot-github-fetch/SKILL.md`). A PR that changes
what it says corrects it.

- **Commands**: `@commands.hybrid_command` (slash + prefix from one
  definition). Slash needs no privileged intent; prefix needs Message Content
  intent ON.
- **Data access**: `github_fetch.py` — authenticated GitHub Contents API
  (PAT scoped **Contents: Read-only, this repo only**), TTL-cached. The bot
  performs **no writes** to GitHub, ever. Don't add a second ad-hoc fetch path
  — extend `github_fetch.py`.
- **Privacy-by-default**: replies are ephemeral unless the user opts in via
  the `share:true` slash option or the `ShareView` "Post publicly" button.
  Prefix commands in a public channel DM the requester instead (📬 react;
  redirect if DMs closed). Routing goes through `deliver_embeds`/
  `deliver_text` — reuse, don't fork new delivery paths.
- **Embed limits**: build against `len(discord.Embed)` (Discord's own
  accounting of title+fields+footer vs the 6000-char total cap) and
  `MAX_FIELDS_PER_EMBED`/`MAX_FIELD_VALUE`, not a hand-summed estimate.
  Render with `pd.isna`-aware formatting — pandas `NaN`/`pd.NA` break naive
  `x or ""` / `int(x)`.
- **Failure modes**: fail fast at startup on `LoginFailure` /
  `PrivilegedIntentsRequired` (`SystemExit(1)` in `main`) and slash-sync
  `Forbidden` (in `setup_hook`, not the whole gateway). Runtime errors during
  a command: generic user-facing message + `log.exception` server-side —
  never leak stack traces or data into the reply.
- **Deploy**: the bot is offline since December 2026; it ran only on the
  owner's PC, Railway is the planned host and not a current one, and a merge to
  `main` puts no bot change live. The planned deploy: Railway,
  `rootDirectory: discord_bot`, secrets as service
  variables (never baked into image/repo). `railway.json` is the **single**
  start-command source — no `Procfile` (Railway silently prefers it and will
  override `railway.json`). Bounded restarts (`ON_FAILURE`,
  `restartPolicyMaxRetries: 5`).
