# Context: GM Desk, the trade tool and the bot

What the league's tools are, who uses them, what they do not do, and the
league's principles they keep. The roles are in [personas.md](personas.md); the
outline is in [README.md](README.md).

Football is the only league these pages cover. The app is built to carry
baseball and basketball too (see the open questions below), and no page here
covers them.

## The three tools

| Tool | What it is | Who opens it | Sign-in | State today |
|---|---|---|---|---|
| **GM Desk** | The league's front office for what Fantrax does not run: contracts and re-signs, the cap and dead money, and the commissioners' work ([`app.html`](../../mouserat_trade-bud/frontend/app.html)). Its pages: the overview of the league (the front page), Contracts, the review queue, and the two older pages, the owner's contract choices and the owner's team cap and dead money. | Everyone for the overview and the trade tool, an owner of a team for Contracts, a commissioner or an app admin for the review queue. | Discord, through Supabase Auth, kept for the tab only ([ADR-0025](../adr/0025-owner-write-path-contract-choices.md) decision 2; [ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 8) | Live. It is the site's front page ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 8, amended 2026-12-24). The Contracts page saves an owner's Keep and Let go and has the share switch, while a window is open ([`contracts.js`](../../mouserat_trade-bud/frontend/contracts.js)); [#868](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/868) stays open for the retirement of the two older pages. |
| **The trade tool** (Trade-Bud) | A dynasty trade diagnostic: each team's surplus and need, and what a trade does to both caps ([`trade.html`](../../mouserat_trade-bud/frontend/trade.html)). A read-only calculator over precomputed JSON, with no server and no writes ([ADR-0012](../adr/0012-static-export-for-trade-bud.md)). | Anyone with the link. | None. Its tab in the banner is open to everyone ([`desk.js`](../../mouserat_trade-bud/frontend/desk.js)). | Live, as an open page in GM Desk's menu ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 8, amended 2026-12-24). Its valuations follow [ADR-0013](../adr/0013-trade-bud-valuation-model.md). |
| **The Discord bot** | Five commands that read the published snapshot: `rankings`, `player`, `roster`, `cap` and `contract-moves` ([`discord_bot/README.md`](../../discord_bot/README.md) lists the first four; [`contract_cmd.py`](../../discord_bot/contract_cmd.py) holds the fifth). | Members of the league's Discord server. | None of its own. | **Offline since December 2026.** It ran only on the owner's PC, and Railway is the planned host, not a current one ([discord_bot/CLAUDE.md](../../discord_bot/CLAUDE.md)). Where it runs is a decision for February 2027 ([#875](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/875)). |

## Who uses them

- **Owner.** A person the owner crosswalk links to a team. Co-owners are
  allowed ([ADR-0025](../adr/0025-owner-write-path-contract-choices.md)
  decision 5; [ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 1).
- **Commissioner.** A person with a `commissioner` role row for a league
  ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 2).
- **App admin.** A person with an `app_admin` role row, which covers every
  league ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 2, amended 2026-11-26).
- **A visitor with no sign-in** has no role and no persona. What a visitor can
  open is the trade tool, the front page and the sign-in button.

One person may hold several roles, and the app opens on the lowest:
owner, then commissioner, then app admin
([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 1).
The rest is in [personas.md](personas.md).

## What the tools do not do

- **They decide nothing for an owner.** The tools inform; no feature issues a
  verdict or acts on an owner's behalf
  ([PRINCIPLES.md](../PRINCIPLES.md) principles 2 and 5, and its builders' table).
  The Contracts page never shows a verdict or a risk badge
  ([#868](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/868)).
- **They write nothing to Fantrax.** Decisions made in the app are saved in
  the project's own database ([DATA-USE.md](../DATA-USE.md) section 3).
- **The app writes only in its own schema, `app`**
  ([ADR-0025](../adr/0025-owner-write-path-contract-choices.md) decision 1,
  amended 2026-11-29). The bot and the trade tool write nothing
  ([discord_bot/CLAUDE.md](../../discord_bot/CLAUDE.md);
  [ADR-0012](../adr/0012-static-export-for-trade-bud.md)).
- **A private choice stays private until its deadline,** unless the team
  shares it. The page only shows or hides; the database policies are the
  boundary ([ADR-0025](../adr/0025-owner-write-path-contract-choices.md)
  decision 3; [ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 7).
- **No page reads a Discord id.** An id is owner PII and stays in `shared`
  ([ADR-0025](../adr/0025-owner-write-path-contract-choices.md) decision 5;
  [mouserat_trade-bud/CLAUDE.md](../../mouserat_trade-bud/CLAUDE.md)).
- **The masking and the blind commissioner write bind the app's roles only.**
  The account that holds the Supabase project is outside them, an accepted
  consequence recorded in the ADRs
  ([ADR-0025](../adr/0025-owner-write-path-contract-choices.md) and
  [ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md), Consequences).

## The league's principles the tools keep

From [PRINCIPLES.md](../PRINCIPLES.md). They bind every owner, the commissioner
included.

| # | Principle | What it means for a tool |
|---|---|---|
| 1 | We ask why before what | A design change has a recorded reason: an ADR or a grilling ticket |
| 2 | Nothing great happens without individual effort | The tools give every owner the same information and never decide |
| 3 | Stay vigilant | Rules have hard edges, enforced by machine: the deadline and the team match are checked by the database, not the page ([ADR-0025](../adr/0025-owner-write-path-contract-choices.md) Context) |
| 4 | Trust is optional, evidence is mandatory | A number traces to a record. A choice row says who changed it last and when ([ADR-0025](../adr/0025-owner-write-path-contract-choices.md) decision 3); a commissioner's entry is marked as one ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 4) |
| 5 | Soft-hand libertarianism | Few rules, enforced exactly. No lineup policing, and only a commissioner can veto a trade, as an exception; a tool shows the values and gives no verdict. Does not apply to collusion or owner privacy |

## What is published and what is not

The league's data and the numbers the project computes are published, and a
source's data only where its terms allow, with credit. Owners' personal
details, real-money amounts outside the bylaws' own prices, raw captures of
other sites' pages and source data its terms do not allow are never published
([DATA-USE.md](../DATA-USE.md) section 4). Every page of the app credits its
sources and links that page (for example [`contracts.html`](../../mouserat_trade-bud/frontend/contracts.html)).

## Open questions

1. **Who is the trade tool for?** It is open to everyone with no sign-in
   ([`desk.js`](../../mouserat_trade-bud/frontend/desk.js)), and the site is public
   ([ADR-0012](../adr/0012-static-export-for-trade-bud.md)). The record does
   not say whether a visitor who is not in the league is an intended user or
   only a tolerated one.
2. **Who may use the bot?** It is registered to the league's Discord server
   (`DISCORD_GUILD_ID` in [`discord_bot/README.md`](../../discord_bot/README.md)). The
   record does not say whether every member of the server, owner or not, is an
   intended user. It is offline today, so the question waits on
   [#875](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/875).
3. **What does a stored `owner` role give?** It is loaded and grants nothing
   yet; a team's write rights still come from the crosswalk. "What an `owner`
   row gives is decided after the commissioner's action is built"
   ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 2, amended 2026-11-26).
4. **The other leagues.** Roles name a league, and an app admin covers all of
   them ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 2). A baseball and a
   basketball league are planned ([#658](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/658),
   [DATA-USE.md](../DATA-USE.md) section 1), and what their roles need is not in
   the record.
