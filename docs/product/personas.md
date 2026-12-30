# Personas

Three roles use the league's tools: the owner, the commissioner and the app
admin. For each: what they need, what they do today, what they may and may not
do, and what the record does not settle. What the tools are is in
[context.md](context.md); the outline is in [README.md](README.md).

## Reading this page

- **A persona is a role, never a person.** No name, team or account appears.
- **One person may hold several roles.** The page opens on the lowest one the
  person holds (owner, then commissioner, then app admin), and switching
  narrows what the page shows and grants nothing
  ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 1).
  The front page's panel for the reader says what each role held may do, for
  example "As a commissioner: settle the review queue"
  ([`app.js`](../../mouserat_trade-bud/frontend/app.js)).
- **A visitor with no sign-in gets no persona.** Such a visitor can open the
  front page, which is the league's overview (the dates and the teams, team by
  team), the sign-in and the trade tool, and nothing else
  ([`app.html`](../../mouserat_trade-bud/frontend/app.html);
  [#999](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/999)).
  A person who signs in and holds no team and no role reads the overview and the
  words "You have no team here", and reads only what is shared or public
  ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 1;
  [`app.html`](../../mouserat_trade-bud/frontend/app.html)).
- **Built, decided, planned.** Each line says which, where it matters. The
  database policies are the boundary; a page only shows or hides
  ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 7).
- **The league's principles bind all three roles**, the commissioner included
  ([PRINCIPLES.md](../PRINCIPLES.md)).

## Owner

A person the owner crosswalk links to a team. Co-owners are allowed, and one
person may own more than one team
([ADR-0025](../adr/0025-owner-write-path-contract-choices.md) decision 5).

### What they need

- **To record their contract choices before the deadline.** At the re-sign
  deadline each owner decides, for every Year-2 player, to re-sign or decline,
  and for every free-agent pickup, to keep or let go. Before the app those
  choices "exist only in chat"
  ([ADR-0025](../adr/0025-owner-write-path-contract-choices.md) Context;
  [bylaws](../league/BYLAWS-2026-27.md) 5.2, 12.2, 12.3).
- **Their choices private until they choose otherwise.** Private by default,
  shared by a toggle per team, public once the deadline passes
  ([ADR-0025](../adr/0025-owner-write-path-contract-choices.md) decision 3).
- **One place for their contracts, cap and dead money,** with the record
  behind each number: their own teams first, any team or the whole league by a
  picker, and each drop with its date and charge
  ([#868](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/868),
  Why and point 10;
  [#867](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/867), Why;
  [PRINCIPLES.md](../PRINCIPLES.md) principle 4).
- **Information for a trade, and no verdict.** The trade tool gives each
  team's surplus and need and what a trade does to both caps; the choice stays
  the owner's ([`app.html`](../../mouserat_trade-bud/frontend/app.html);
  [PRINCIPLES.md](../PRINCIPLES.md) principle 2).
- **To fix a mistake, and to see that a commissioner did.** An owner may change
  a commissioner's entry back while the window is open, and reads who acted,
  when, why and with which note
  ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 4).

### What they do today

- **Sign in with Discord** and open the pages their roles allow
  ([`desk.js`](../../mouserat_trade-bud/frontend/desk.js)). Built.
- **Read the league at a glance** on the front page: what is coming up in the
  league, worded for an owner ("Set your lineup for week N", "Keep or let go your
  free agent pickups"), their own teams with each cap room, and every team's cap
  room, age, activity and rank at each position
  ([`app.js`](../../mouserat_trade-bud/frontend/app.js);
  [journey](journeys/league-overview.md)). Built. The page shows figures and gives no
  verdict.
- **Make and change contract choices,** share a team's choices, and read other
  teams' shared or passed choices, on one page: the Contracts page
  ([`contracts.js`](../../mouserat_trade-bud/frontend/contracts.js))
  ([ADR-0025](../adr/0025-owner-write-path-contract-choices.md) decision 3). Built.
  No window is open to test it live today: the live test waits for the first
  open window
  ([#1030](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1030)).
- **Read their team's cap and dead money, this season and the next,** on the
  Contracts page
  ([#868](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/868)). Built.
- **Read contracts** for own teams, any team or the whole league
  ([`contracts.html`](../../mouserat_trade-bud/frontend/contracts.html)). Built. The two
  older pages, the choices page and the team page, now send the visitor on to
  it. One piece is still open: the locked decisions and next season's
  contracts
  ([#964](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/964)).
- **Use the trade tool,** with no sign-in
  ([`trade.html`](../../mouserat_trade-bud/frontend/trade.html)). Built.
- **Ask the bot** for rankings, a player, the cap, a roster or contract moves
  ([`discord_bot/README.md`](../../discord_bot/README.md);
  [`contract_cmd.py`](../../discord_bot/contract_cmd.py)). The bot has been offline
  since December 2026
  ([discord_bot/CLAUDE.md](../../discord_bot/CLAUDE.md)).

### What they may do

- Insert and update a choice row of a team the crosswalk links to them, while
  the deadline of that row's season and choice kind has not passed
  ([ADR-0025](../adr/0025-owner-write-path-contract-choices.md) decision 3).
- Switch their team's sharing on or off while at least one window is open
  (same decision).
- Read every row of their own team, and another team's rows while that team
  shares or once the deadline has passed (same decision).
- Overwrite a commissioner's entry while the window is open; the row returns
  to origin `app`
  ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 4).
  Decided; the commissioner's action is not built.
- Read a commissioner action on their team: its reason, who acted and when,
  and its note (same decision). Decided; not built.

### What they may not do

- Write after the deadline, write another team's row, delete a choice, or
  write `locked_value`
  ([ADR-0025](../adr/0025-owner-write-path-contract-choices.md) decisions 3 and 6).
- Read another team's private choice before its deadline, unless the team shares
  it (same decisions).
- Read a Discord id; no page does
  ([mouserat_trade-bud/CLAUDE.md](../../mouserat_trade-bud/CLAUDE.md)).
- Be given a verdict or a decision by a tool
  ([PRINCIPLES.md](../PRINCIPLES.md) principles 2 and 5).

### Open questions

1. **The Year-2 re-sign choice is not designed.** Its rule waits for
   [#560](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/560), and no
   second-year contract exists before 2027-28; the Contracts page shows none
   ([#868](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/868), "Settled").
2. **How an owner learns that a window is open or about to close.** The Contracts
   page has a window line ([#868](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/868)).
   The record shows no notice sent to an owner.
3. **What an owner decides with the trade tool,** beyond what it shows. The
   record says what the tool computes
   ([ADR-0012](../adr/0012-static-export-for-trade-bud.md),
   [ADR-0013](../adr/0013-trade-bud-valuation-model.md)), not what an owner
   comes to settle.
4. **Whether the owner needs the bot now that it is offline,** and which of its
   five commands an owner used. Not in the record
   ([#875](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/875) decides where it runs).

## Commissioner

A person with a `commissioner` role row for a league. A commissioner is an
owner too, and holds no edge over other owners
([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) Context;
[PRINCIPLES.md](../PRINCIPLES.md), "They bind every owner, the commissioner included").

### What they need

- **To keep the league's rules working on Fantrax,** which the app does not
  run: approve trades, intervene in a "catastrophic imbalance", unlock the minor
  league exemptions after the startup draft, trigger "Recalculate Salaries" at
  the Year 2 window, and monitor the treasury
  ([bylaws](../league/BYLAWS-2026-27.md) 6.3, 6.4, 7.3, 11.5.2, 15.1).
- **To fix an absent owner's choice or a mis-click, with a trace.** The owner
  chose in-app writes, before and after a deadline, "for the absent owner and
  the mis-click", with a reason from a list and a dated note
  ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md)
  decision 4 and Alternatives).
- **One page of what the pipeline could not link, and one click to settle each.**
  A commissioner of the football league is the default resolver
  ([#788](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/788), Why;
  [ADR-0025](../adr/0025-owner-write-path-contract-choices.md) decision 1, amended 2026-11-29).
- **Lists of their own,** which stood "on none" of the pages
  ([#868](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/868), Why).
  The Contracts page says that the commissioners make a minor-to-1st move and
  the owner has nothing to do ([`contracts.js`](../../mouserat_trade-bud/frontend/contracts.js)).
- **To be unable to see a rival's choice before the deadline.** The edge stays
  closed by machine: the commissioner writes blind
  ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 4;
  [PRINCIPLES.md](../PRINCIPLES.md) principle 3).

### What they do today

- **On Fantrax, outside the app:** the acts of the bylaws above. A commissioner
  also downloads the league's transaction history by hand, about once a week
  ([DATA-USE.md](../DATA-USE.md) section 3).
- **In GM Desk:** sign in; the front page's panel says "As a commissioner: settle the
  review queue" and, for a commissioner of football, the dates start with one line for
  each list of contract moves due now, with the words "The commissioners make these
  moves in Fantrax."
  ([`app.js`](../../mouserat_trade-bud/frontend/app.js)); the owner pages for any team the
  commissioner also owns. Built.
- **On the review-queue page,** a commissioner of the football league opens
  "Review queue" from the GM Desk banner
  ([`desk.js`](../../mouserat_trade-bud/frontend/desk.js);
  [`review.html`](../../mouserat_trade-bud/frontend/review.html)). The page lists
  the open rows of three queues: new rookie names, Fantrax players and dynasty
  ranking players. Each row shows the new name, the best candidate and its
  score. "Same player", "Different player: he is new" and "Not sure" save with one
  click; "Same player" can't be pressed on a row with no guess. "Different player:
  pick him" opens a search by name, and a click on a player found there saves. The page also lists the
  open review findings, read only. A decision is stored at the next daily run;
  until then the commissioner may undo their own
  ([`review.js`](../../mouserat_trade-bud/frontend/review.js);
  [#788](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/788), "What is live").
  Built. The database half is the four open-review views and
  `app.review_decision`
  ([migration](../../supabase/migrations/20261129190000_review_read_and_decision.sql)).
- **The commissioner's action is not built,** database half or page. Both
  are held
  ([#663](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/663),
  [#1024](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1024)).
  Today the Contracts page, for anyone with no team, shows only a line that
  says they own no team in GM Desk and there are no contracts for them to see
  ([`contracts.js`](../../mouserat_trade-bud/frontend/contracts.js);
  [#1024](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1024), point 2).

### What they may do

- Write a decision on a review-queue row, and read the open review rows, for a
  commissioner of the football league. Nothing is deleted; the person who
  decided may withdraw a decision until a run has applied it
  ([ADR-0025](../adr/0025-owner-write-path-contract-choices.md) decision 6, amended 2026-11-29;
  [ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 10 point 1).
  Built: database and page. The page lets in a commissioner of the football
  league and an app admin, and no one else
  ([`desk.js`](../../mouserat_trade-bud/frontend/desk.js), `mayReview`).
- Enter or change a team's choices through an action while the window is `open`
  or `passed`: one team, one season, one reason from a list, one note that may
  not be empty
  ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 4).
  Decided; not built.
- Read an action's reason, who acted and when, and its note, with the team's
  owners (same decision). Decided; not built.
- **Veto a trade on Fantrax, as an exception:** for a "catastrophic imbalance",
  on judgement, with the reason stated first. As a rule nobody steps into a
  trade, and nobody but a commissioner can: there is no owner vote
  ([bylaws](../league/BYLAWS-2026-27.md) 6.3, 6.4;
  [PRINCIPLES.md](../PRINCIPLES.md) principles 1 and 5; the owner's ruling of
  2026-12-27, [#1042](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1042#issuecomment-8121274675),
  and [the ruling in the owner's own words](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1042#issuecomment-8121280512)).
  The tools show the values and give no verdict.

### What they may not do

- Act on a team they own. A sole commissioner falls back to the owner's
  SQL-editor hand path, which the history records
  ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 4).
- Read or write another team's rows of `app.contract_choices` directly, or see
  what an owner had chosen before a deadline (same decision).
- Write outside an action, or when the window is `none` or `final`
  ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decisions 4 and 6).
- Read a Discord id, or take a role from the sign-in token
  ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 2).
- Use the commissioner role in another league: a role row names one league
  (same decision).

### Open questions

1. **A status board of open choices per team.** ADR-0026 lists it as undecided
   ([decision 10 point 4](../adr/0026-app-roles-commissioner-actions-and-phases.md)), and
   [#663](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/663)
   says it is not built. Whether a commissioner needs it is not in the record.
2. **Whether an action's reason is published with the choice.** Today only the
   origin is
   ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 10 point 5).
3. **What a commissioner needs from the app for the Fantrax acts above,** if
   anything. The record has the acts, and no ticket that gives them a page.
4. **More than one commissioner.** The bylaws were written by "the commissioners"
   ([bylaws](../league/BYLAWS-2026-27.md), source line); how many role rows a league
   holds is not in the record.

## App admin

A person with an `app_admin` role row, which covers all leagues. "One person
runs the app"
([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) Context;
decision 2, amended 2026-11-26).

### What they need

- **To check one owner's access when that owner says the page does not work:**
  what the owner's page offers in the present window, how many people are
  linked to the team, and whether any has signed in. Never a choice before its
  deadline
  ([#1025](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1025), "What an owner gets";
  [ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 3).
- **To settle a review-queue row,** as a resolver beside the commissioner, and to
  see the rows a commissioner marked Not sure
  ([#788](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/788);
  [ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 3, amended 2026-11-29).
- **Not to be a button for reading a rival's private choice.** The owner
  rejected a live view with full values for the masked form
  ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) Alternatives).

### What they do today

- **Sign in** and read "As an app admin: settle the review queue" in the front
  page's panel
  ([`app.js`](../../mouserat_trade-bud/frontend/app.js)). Built.
- **Settle review-queue rows on the review-queue page,** opened from "Review
  queue" in the GM Desk banner
  ([`review.html`](../../mouserat_trade-bud/frontend/review.html);
  [`desk.js`](../../mouserat_trade-bud/frontend/desk.js);
  [#788](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/788)).
  The steps are the commissioner's: "Same player", "Different player: pick him",
  "Different player: he is new" or "Not sure" on each open row. An app admin may also undo any decision, and a
  row marked Not sure stays open for the app admin
  ([`review.js`](../../mouserat_trade-bud/frontend/review.js)). Built.
- **The masked view-as is not built.** The database half
  ([#664](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/664))
  and the page half
  ([#1025](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1025))
  are held.
- Read the same pages as any signed-in person
  ([`app.html`](../../mouserat_trade-bud/frontend/app.html)).

### What they may do

- Write a decision on a review-queue row, and withdraw a decision until a run
  has applied it
  ([ADR-0025](../adr/0025-owner-write-path-contract-choices.md) decision 6, amended 2026-11-29;
  [ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 10 point 1).
  Built: database and page, which lets in an app admin
  ([`desk.js`](../../mouserat_trade-bud/frontend/desk.js), `mayReview`).
- Read a masked view of a team: how many identities are linked, how many have
  signed in, each window's state and how many choice rows exist
  ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 3). Decided; not built.
- Switch between their own roles, and view the page as another role would,
  read-only and masked
  ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 1).
  Both decided, not built: the role switch is
  [#1024](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1024),
  the view-as is [#1025](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1025).

### What they may not do

- Write a team's choices, except through another role they also hold
  ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 3, amended 2026-11-29).
- Read a Discord id, or another team's choice values before the row's deadline
  or before the team shares (same decision).
- Act as another person, or mimic a window's state, in the live app. Those exist
  only in the browser run, on made-up data, and no impersonation code is in the page
  ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decisions 1 and 7;
  [#665](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/665)).
- Take a role from the sign-in token
  ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 2).

### Open questions

1. **What an app admin needs beyond the masked view and the review queue.** The
   record names those two and no other page for this role.
2. **How an app admin is told that a role load changed.** A scheduled run's
   notice says when a count changed
   ([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md) decision 2,
   amended 2026-11-25); who reads that notice is not in the record.
