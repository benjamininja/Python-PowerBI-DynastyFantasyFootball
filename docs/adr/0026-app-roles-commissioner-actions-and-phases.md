# App roles, commissioner actions and choice-window phases: who may do what in the owners' app

- Status: accepted. The owner approved it at review and it merged on 2026-11-24 (PR #660); not yet built. The design was settled with the owner on [#654](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/654) on 2026-11-23, by button in the planner's chat; each answer is a comment on that ticket. Nine answers are the owner's words. The points marked *(planner)* are the planner's rulings. Docs only: nothing in this ADR is built by the PR that records it.
- Date: 2026-11-23
- Amended: 2026-11-25 (the scheduled run loads the two access tables; decision 2) and 2026-11-26 by the owner ([#721](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/721), by button and in his own words in the planner's chat): the team-manifest workbook holds three leagues on purpose, and the access tables take all three. The fourth standing is named app admin (`app_admin`), `owner` is a stored role, every role row names a league, one team list for every league is in `shared`, and the league key is the project's own. The notes are under the Context, decisions 1, 2, 3 and 10, and the Consequences. Where older text of this ADR says site admin or `site_admin`, read app admin and `app_admin`. Not yet built. Amended again 2026-12-21 by the owner ([#791](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/791)): the app is named GM Desk (decision 8 and open point 6). Amended 2026-12-24 by the owner ([#869](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/869)): GM Desk is the front page now (decision 8). Amended 2026-12-28 by the owner ([#1065](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1065)): GM Desk is one app with one look, its front page is the league overview, and Trade-Bud goes behind league membership (decision 8). Amended again 2026-12-28 by the owner ([#1111](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1111)): a commissioner sets the league's dates in GM Desk (decision 4), with four corrections to that day's note under decision 8.
- Amends:
  - [ADR-0025](0025-owner-write-path-contract-choices.md): decision 3 (a third `origin`, a history of every row version, the commissioner's tables), decision 4 (a second stored instant, `final`), decision 6 (roles, a role table, new functions and grants), decision 9 (the page's address, its session, its content security policy, and `trade.html` with no dependency) and decision 10 point 1 (ruled: the published table carries no `locked_value`).
  - [ADR-0018](0018-supabase-schema-and-rls.md): decision 9 (`authenticated` gains the grants named here) and decision 10 (owner PII in `shared` is now in three tables, and the hash list gains the role table's ids).
  - [ADR-0015](0015-etl-on-github-actions-owner-pii-confined.md): decision 4 (three tables, same confinement).
- Builds on: [ADR-0024](0024-season-rollover-2027.md) decision 5 (the rollover contract step reads the choices; it now reads only `final` ones).
- Scope:
  - `docs/data_model.yml` and `scripts/generate_migrations.py` (new tables, policies, trigger functions, a definer flag for trigger functions)
  - `supabase/migrations/`, `tests/test_migrations_apply.py`, a new tracked role, phase and action table
  - `scripts/print_choice_deadline.py` and a new loader for the role table
  - `mouserat_trade-bud/` (the choices page) and a new browser run in CI
  - The site's address (a custom domain) and the Supabase URL settings that name it

## Context

- **ADR-0025 knows one kind of signed-in person: an owner.** The league also has commissioners, and one person runs the app. The owner asked (#654) to walk through the app from any perspective, to check one person's access, to switch between his own roles with the lowest shown first, and to have every button of every role in every phase tested.
- **That ask is four separate powers,** with very different risk:

  | Power | What it is | Risk |
  |---|---|---|
  | Role switch | A person picks which of their own roles is active | None: it only narrows |
  | View-as | Seeing the page as another role or team sees it, read-only | A read of private choices, unless masked |
  | Act-as | Saving a choice as another person | `changed_by` stops proving who chose |
  | Phase mimic | Seeing the app as window open, deadline passed, and so on | Not possible live: the phase is the database's clock, and a passed deadline cannot be moved (ADR-0025 decision 4) |

- **Commissioners are owners too.** A commissioner who can read a rival's choices before a deadline has an edge. [Principle 3](../PRINCIPLES.md) binds the commissioner and asks for edges kept by machine.
- **A role that can update a row through the Data API can read it.** PostgreSQL applies the SELECT policies to an UPDATE that has a WHERE clause, and to the existing row of an `INSERT ... ON CONFLICT DO UPDATE` (the CREATE POLICY reference, policies applied by command type). A plain INSERT that returns nothing needs no SELECT policy.
- **Supabase's guidance on definer functions.** Its row-level security guide says never to create a `SECURITY DEFINER` function in an exposed schema, and to pin `search_path` to empty on every one. ADR-0025 already keeps its two in `shared`.
- **The site shares a browser origin.** It is served from the account's GitHub Pages address with no custom domain, and a browser treats every Pages site of one account as one site. A session kept in the browser there can be read by a script on any of them.
- **The Free plan allows two projects, and pauses an idle one after about seven days** (Supabase billing and pausing guides). ADR-0014 decision 7 keeps the project on Free.
- **No league key exists** in `docs/data_model.yml`: one league and one sport are assumed. The owner wants one app for several Fantrax leagues and sports, football first and baseball second ([#658](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/658)).
  - *Amended 2026-11-26: the league key is decided (decision 2, the note of this date). The workbook now holds three leagues: football, baseball and basketball.*

## Decision

1. **Four standings, and a role switch** (questions 1 and 6).
   - A signed-in person is a **stranger** (no role: reads what is shared or public, writes nothing), an **owner** (a person the crosswalk links to a team, as in ADR-0025), a **commissioner**, or a **site admin**. One person may hold several.
   - The page opens on the lowest role the person holds, in the owner's order: owner, then commissioner, then site admin. Switching is a page setting. It narrows what the page shows and grants nothing.
   - *Amended 2026-11-26 by the owner ([#721](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/721)): the fourth standing is **app admin**, role word `app_admin`. The order is unchanged: owner, then commissioner, then app admin. An owner is still a person the crosswalk links to a team; the stored `owner` role of decision 2 does not change that yet.*
   - The live app gets the role switch and a read-only view-as. Act-as and phase mimic exist only on fake data (decision 7).

2. **Roles are recorded in `shared.app_role`** (question 6).
   - One row per person and role, for `commissioner` and `site_admin`. Owner stays derived from `shared.owner_crosswalk`.
   - It is loaded as the crosswalk is: a tracked script prints SQL to a path the owner names, and the owner runs it in the SQL editor (ADR-0025 decision 7). No agent writes it.
     - *Amended 2026-11-25 by the owner ([#662](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/662), his Decision and his choice by button in the planner's chat: roles and crosswalk): the scheduled run loads `shared.app_role` from the App roles tab and `shared.owner_crosswalk` from the owner tab of the Restricted team-manifest workbook. The owner no longer runs SQL by hand for either. Not yet built.*
       - **One locked function per table.** Each is `SECURITY DEFINER` in `shared`, `search_path` pinned empty, EXECUTE revoked from `PUBLIC` and granted to `etl_writer` only. `etl_writer` still holds no grant on either table, so the pipeline login can replace the rows and cannot read them.
       - **Replace-all, in one transaction.** A call takes the whole set and leaves the table equal to it, or changes nothing.
       - **What a function refuses.** An empty set, so a failed or empty sheet read cannot wipe access. A Discord id that is not digits only, 17 to 20 long. A role word other than `commissioner` or `site_admin`. A refusal changes nothing.
       - **Counts only.** A function returns row counts and nothing else. The run's notice says when a count changed, so a change the owner did not make is seen the same day. An id is never printed, logged, written to a file or put in a notice.
       - **A failed load holds nothing else** *(planner)*. It leaves both tables as they were, is named in the run's notice, and no data Chain is held for it.
       - **The sheet's editors are the root of trust,** as they already are for the team manifest. The tab is read through `etl_helpers.read_sheet_tab`, as the service account, in the runner's memory only.
       - **What this gives up.** A stolen pipeline secret could call a function and grant a role or a team; before this it could not. Every choice write is in the history table, and the notice reports each count change.
       - **What stays by hand.** `scripts/print_choice_deadline.py` (about twice a season; a pipeline login able to set deadlines is new power for little saving) and `scripts/load_contract_choices.py` (a once-a-season seed from a local workbook, which the choices page replaces). The two tracked loaders stay as a manual fallback.
       - **No agent runs a load against the live database.** The scheduled run does; the Never lines of `GOAL-RUN.md` do not change.
     - *Amended 2026-11-26 by the owner ([#721](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/721), three rounds of answers): three role words, a league on every row, and one team list for every league. Not yet built.*
       - **Three role words:** `owner`, `commissioner` and `app_admin`. A function refuses any other word, `site_admin` included.
       - **`owner` is stored and grants nothing yet.** It is loaded from the App roles tab like the other two. Who may write a team's choices still comes from `shared.owner_crosswalk` (ADR-0025). What an `owner` row gives is decided after the commissioner's action is built.
       - **Every row names a league.** An `owner` or `commissioner` row names one league by its key. An `app_admin` row names all leagues, stored as `*`. The table's check refuses any other pairing.
       - **The league key is the project's own** ([#658](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/658), question 2), with the Fantrax league id kept as a column. It is a short lowercase word that never changes once set. The owner chose sport words: `football`, `baseball` and `basketball`. A second league of one sport gets a different word when it comes. A small league table in `shared` holds the key, the sport and the Fantrax league id. The placeholder value on today's rows becomes `football` in the migration that adds the table.
       - **One team list in `shared`, for every league:** league key, team key, Fantrax team id, team name and division. A team key stays unique across leagues. The list holds no Discord id, so it is not owner PII, and the confinement of ADR-0015 decision 4 still counts three tables. `shared.owner_crosswalk` and the commissioner check of the planner's point below point at this list, no longer at football's pipeline table. Football's `dim_fantasy_teams` stays the pipeline's table and the published one; a test holds its rows equal to football's rows of the list.
       - **This widens a ruling of [#658](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/658).** Question 8 there: only people, roles and sign-in are shared across sports. The team list is one table more, because a role row and a crosswalk row must be able to name a team of any league. Each sport's data stays where that map put it.
       - **How the loaders read the workbook.** The App roles tab names a league by its Fantrax league id, or by one word that means all leagues. The loader turns both into league keys through the League Associations tab. A league's key is that tab's `Sport` value, trimmed and lowercased; the tab gains no column (the owner, the same day). The load is refused when two rows give the same key or a row gives none, and a second league of one sport is the day a key column is added. The team list is read from the team tab. How it is loaded (a locked function like the other two, or a plain write, since it holds no id) is the schema brief's to propose.
       - **How the league table and the team list are loaded** (the owner, 2026-11-26, [#675](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/675)): by a locked function each, `shared.load_leagues` and `shared.load_teams`, after the pattern of the two above. Each is `SECURITY DEFINER` in `shared` with `search_path` empty, EXECUTE revoked from `PUBLIC` and granted to `etl_writer` only. Each replaces every row in one transaction, returns counts only and refuses an empty set. They join the allowed definers, and the push gate exempts their bodies by name ([ADR-0018](0018-supabase-schema-and-rls.md) decision 12). `etl_writer` gains no grant on either table. In one scheduled run the four loads go in this order, in one transaction: the league table, the team list, the owner crosswalk, the role table. One refusal rolls back all four.
       - **What a function refuses now.** All that the 2026-11-25 note lists, and also: a league id the League Associations tab does not hold; a row whose team or league is not in the lists; an `app_admin` row that names one league; a row of another role that names all leagues.
       - **A row of the owner tab with no Discord id is skipped and counted.** A team with no owner, or an owner with no id yet, does not stop the load. The count is in the run's notice.
       - **The pipeline keeps football's rows** ([#724](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/724)). `01c` finds football by its Fantrax league id through the League Associations tab. An unknown division inside football still stops it, and its count is still the league's team count.
   - It is a third table of Discord ids in `shared`: row-level security on, no grant to any role, never exported, and its ids join `shared.pii_token_hashes()`.
   - A role is never read from the sign-in token or from user metadata.
   - *(planner)* **A policy asks about a team, never about a person alone.** The check is whether the caller may act as commissioner for this team, so that a league scope changes one function body and no policy. A commissioner's row records its league. The form of that column is the foundations brief's to propose, because the league key itself is #658's.
     - *Amended 2026-11-26: settled in the note above. The check is a `commissioner` row whose league is the team's league in the shared team list.*
     - *Amended 2026-11-29 by the owner's answer by button in the planner's chat ([#787](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/787#issuecomment-7259337514)): a policy asks about a team or a league, never about a person alone. A review-queue row has no team, so its check asks about a league: `shared.caller_is_league_commissioner(league_key)`, named in decision 10 point 1. The reason stands: a change of scope changes one function body and no policy.*

3. **Live view-as is masked** (question 2).
   - A site admin sees, for a team: how many identities the crosswalk links, how many of those have signed in, each choice window's state, and how many choice rows exist. Never a Discord id, and never another team's choice values before that row's deadline has passed or the team shares.
   - The site admin role carries no write. A site admin writes only through another role they hold.
   - No new read policy on `app.contract_choices` exists for it.
   - *Amended 2026-11-26: the role is app admin (`app_admin`). Nothing else in this decision changes.*
   - *Amended 2026-11-29 by the owner ([#412](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/412)): the app admin carries one write, a decision on a review-queue row. A commissioner of the football league writes it too and is the default resolver (ADR-0025 decisions 1 and 6, as amended). It is no write on a team's choices: the app admin still writes a choice only through another role they hold, and the masked view-as is unchanged. A review decision is not a commissioner action of decision 4. It touches no team's choices and takes no reason and no note; who decided and when is stored.*

4. **A commissioner action** (questions 3, 4 and 8).
   - A commissioner may enter or change a team's choices in the app while a window is `open` or `passed`. The owner's word: it must be clear when a commissioner did it, with a reason from a list and a dated note, one reason and note for all changes on that team.
   - **An action is one batch:** one team, one season, one reason, one note that may not be empty, who acted and when (set by the database). Each row it changes is an item of that action.
   - **Record-first.** No commissioner write exists outside an action. The team's owners can read the action at once.
   - **Own team refused.** The database refuses an action on a team the commissioner owns. Another commissioner does it. With a sole commissioner, that one case falls back to the owner's SQL-editor hand path, which the history (decision 5) records like any other write.
   - **Blind before a deadline.** A commissioner never holds SELECT, INSERT or UPDATE on another team's rows of `app.contract_choices`. The commissioner inserts the action and its items, which are their own rows. A trigger owned by the database applies each item to the choices table, with `origin` set to `commissioner` and `changed_by` set to the commissioner. Nothing is returned from the choices table, so the commissioner is never shown what was there. Once a deadline has passed the values are public to every signed-in user, as ADR-0025 already has it.
   - **No function is exposed.** The trigger function lives outside `app`, with `search_path` empty and EXECUTE revoked from `PUBLIC`. The owner chose one database function (question 8); the trigger function is that function, and the app cannot call it. This follows Supabase's guidance and keeps ADR-0025's rule that the Data API can call nothing.
   - **An owner may overwrite** a commissioner's entry while the window is open. The row returns to `origin` `app`.
   - *(planner)* **The reasons** are a small table, so a new reason is a new row: owner absent, owner request, commissioner ruling, data fix, other.
   - *(planner)* **Who reads an action.** Its reason, who acted and when: the team's owners and every commissioner at once, and every signed-in user once the deadline of a choice it touched has passed. Its items follow the choice they changed. Its note: the team's owners and the commissioners only, because a note may say something personal.
   - *Amended 2026-12-28 by the owner ([#1111](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1111#issuecomment-8160389175), by button in the planner's chat): **a commissioner sets the league's dates in GM Desk**, such as the start of the Rookie Draft. Not yet built; the page is [#1112](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1112).*
     - **A date is no action of this decision,** as a review decision is none (decision 3). It touches no team's choices, so it takes no reason and no note. "No commissioner write exists outside an action" holds for writes on a team's choices.
     - **The event comes from a fixed list,** so no typed text is stored or published: buy-in due, last day to join a Dispersal Draft, Dispersal Draft starts, trade deadline, Rookie Draft starts, cut day, Free Agent Auction starts, Free Agent Auction ends. A new event is a change of the list.
     - **A day and an optional time,** Eastern. One date holds for both conferences.
     - **Everyone sees a date after the next Daily Run,** from the published snapshot. No page reads it from the database for an owner or a visitor, and `anon` still holds no grant. A commissioner of the league reads the saves at once, in the form.
     - **A date that was published and then moved says so:** the earlier day, and when it was moved. The page and the snapshot say "a commissioner" and never which one.
     - *(planner)* **The rows are `app.league_date`:** one row per save, with who and when set by the database, and none changed or deleted. A save with no day takes the date back. Insert and read are for a commissioner of that league, by `shared.caller_is_league_commissioner(league_key)`. The app admin has neither: decision 3 gives that role one write, the review decision.
     - *(planner)* **A day that is over is closed** ([principle 3](../PRINCIPLES.md)). The database refuses a day before today and a change to an event whose saved day has passed, both by the Eastern day. **`ops.guard_league_date`**, the table's trigger function, holds this, after the pattern of `ops.guard_review_decision` (decision 10 point 1).
     - *(planner)* **A date locks and opens nothing.** `ops.choice_deadline` stays the one source of every phase (decision 6), so the keep deadline is not on the list, and the trade deadline on it is a notice.
     - The columns, grants, policies and tests are the build ticket's plan, read by the supabase-auditor.

5. **Every version of a choice row is kept** (question 3; the timing is the planner's).
   - `app.contract_choice_history` is append-only. A trigger writes one row for every insert and update of `app.contract_choices`, by any role and any route, the SQL editor included. No role is granted a write on it.
   - A history row is readable under the same rules as the choice it belongs to.
   - It lands before the page accepts its first write, because a history cannot be filled in afterwards.

6. **Four phases, from one table** (question 5).

   | State | Source | Owners | Commissioners |
   |---|---|---|---|
   | `none` | no row in `ops.choice_deadline` | no write | no write |
   | `open` | `deadline_at` is later than now | write their own team | write through an action |
   | `passed` | `deadline_at` is at or before now | locked; choices public | write through an action |
   | `final` | `final_at` is at or before now | locked | locked |

   - `ops.choice_deadline` gains `final_at`, required and later than `deadline_at`. The same script prints both instants, and the same guard refuses a change to one that has passed.
   - `shared.choice_window()` returns `final` as a fourth state. `ops.choice_deadline` stays the one source of every phase.
   - The rollover contract step ([#559](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/559)) reads only `final` choices. The published copy of ADR-0025 decision 3 is made once a deadline has passed and made again after a commissioner action; from `final` it no longer changes.

7. **The walk-through is a tracked table, proven twice** (question 7).
   - *(planner)* **One table of role, phase and action,** each cell saying shown or hidden, allowed or refused. It is the one source for the policy tests, the browser run and the owner's own checklist.
   - **At the database, on every PR:** the policy tests prove every cell. The policies are the boundary; the page only shows or hides.
   - **In a browser, for PRs that touch the page:** a scripted run on a throwaway Supabase stack inside the CI job, with made-up users and deadline rows set per phase. It saves a screenshot of every cell. Act-as and phase mimic live here and nowhere else. The same stack can run on the owner's PC.
   - **No impersonation code is in the page.** The test opens the browser already signed in as a made-up user.
   - **No second Supabase project.** The owner chose against a hosted staging copy.

8. **The page's address and session** (question 9).
   - The app is served from a domain of its own, so no other site shares its storage. *(planner)* The name is neutral to league and sport, with each league a path under one sign-in.
   - *Amended 2026-12-21 by the owner ([#791](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/791), by button in the planner's chat): the app is named **GM Desk**. Its domain takes that name once the owner buys one; the cost goes into the bylaws' app-costs section ([#864](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/864)). The trade tool becomes an open page of GM Desk, with no sign-in, after Mar 1, 2027 ([#869](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/869)).*
     - *Amended 2026-12-24 by the owner ([#869](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/869), by button in dff-app-manager's chat): GM Desk is the front page now, not after Mar 1, 2027. The main address opens it, and the trade tool is an open page in its menu, at `trade.html`. Only the folder move of #869 waits for that date.*
     - *Amended 2026-12-28 by the owner ([#1065](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1065#issuecomment-8150613719), his answers in the planner's chat; the drawing approved by button the same day, [issuecomment-8151264000](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1065#issuecomment-8151264000)): GM Desk is **one app with one look**, and this reverses "an open page, with no sign-in" for the trade tool. None of it is built by the PR that records it; each page has its own ticket and asks for his go.*
       - **The front page is the league overview, and anyone can read it** ([#999](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/999)): what is coming up, and one table of all the teams. Who signs in also sees his own teams, what he may do and what he has to do next. *(planner)* It stays the address the sign-in comes back to.
       - **The page of a team and Trade-Bud are for league members.** *(planner's reading, shown to the owner on the drawing)* A member is a signed-in person who owns a team or holds a role in the league, so a commissioner with no team is one too. This is a rule of the page and adds no grant, policy or function. The row rules stand: what ADR-0025 and decision 1 let any signed-in person read in the database, they still may; only the page is narrower.
       - **Until Trade-Bud's own ticket is built, `trade.html` stays open** to everyone, as the 2026-12-24 note has it.
       - **The sign-in hides a page, not its data files.** The site is static, and the files a page reads (`overview.json`, `contracts.json` and Trade-Bud's own) stay public at their address, as the snapshot is. The owner was told so of Trade-Bud's files before he chose. What is private stays in the database, behind row-level security. *(planner)* Nothing private may go into a published file because its page asks for a sign-in.
       - **Every page has one banner:** the league's logo, the tabs a person can use, who is signed in, and a sign-out that works there. *(planner)* It comes from one shared script and one shared style sheet, and a hidden tab is a courtesy and no guard.
       - *(planner)* **`trade.html` stops being free of dependencies when its own ticket is built** ([#1108](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1108)): it then loads that script, that style sheet and the one pinned library, as the other pages do. Until then ADR-0025's rule for it stands (decision 9 and the Q12 alternatives). The project rules' text changes in that ticket's PR.
   - Until that domain is live, the page keeps the session for the tab only.
   - *(planner)* The public page has one backend, fixed at build; no link or setting switches it. A content security policy pins the page's network calls to that backend and its scripts to the pinned build.
     - *Amended 2026-12-28 (planner, [#1065](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1065)): the policy also lets in what the site itself serves: its scripts, its style sheets, its images and its published data files. No other host is added. The one backend and the one pinned build stay the only outside addresses.*

9. **`locked_value` is not published** (ADR-0025 decision 10 point 1; the planner's ruling, [#548](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/548#issuecomment-7103631284)). The published after-deadline table has no `locked_value` column. The price is stored once, in `fact_salary_price_list`. The page shows each candidate's locked price from it, and the rollover step joins it on season and `scorer_id`.

10. **Not decided here.**
    1. **How the page learns a window's state and instants, and how view-as reaches the page.** The policies read them through functions the page cannot call. *(planner's lean)* A view in `app` that runs as the caller, over a `shared` function granted by name; no definer function in the exposed schema. Brief 4 and the view-as brief settle it.
       - *Settled 2026-11-24 by the planner's ruling, which the owner accepted by button ([#548](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/548#issuecomment-7132918295)); built by [#670](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/670). Recorded here 2026-11-26.*
         - **Each such read is a view in `app`** with `security_invoker` on, SELECT granted to `authenticated` only. A view reads one `shared` function granted to `authenticated` by name, or an `app` table, and never a table of `shared`, `ops` or `football`.
         - **The function is the gate, and it is a definer:** in `shared`, `search_path` empty, EXECUTE revoked from `PUBLIC`, after the pattern of ADR-0025 decision 6. It returns public facts, the caller's own rows, or nothing unless the caller holds the role the view is for. It never returns a Discord id. No function is created in `app`.
         - **`shared.choice_windows()` joins the allowed definers.** It returns each row of `ops.choice_deadline` with its state. Every signed-in user may read it, a stranger included: a deadline is a date the whole league is told, and it holds no id, team or choice.
         - **`app.my_teams`** reads `shared.caller_team_keys()`, which ADR-0025 decision 6 already allows.
         - **`app.my_roles`** reads **`shared.caller_roles()`**, which joins the allowed definers. *Named 2026-11-29 on the owner's answer by button in the planner's chat ([#786](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/786#issuecomment-7257127675)); built by [#801](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/801).*
           - The function returns the caller's own `commissioner` and `app_admin` rows of `shared.app_role` as two columns, `role` and `league_key`, and nothing else. A caller with neither role gets no row.
           - A stored `owner` row is left out: what that row gives is not decided, and the owner standing stays `app.my_teams` (decision 1).
           - The sign-in page (#786) and the review queue's read and page (#787, #788) read this view. The two yes-or-no checks, `shared.caller_is_commissioner_for(team_key)` and `shared.caller_is_app_admin()`, stay what the policies read.
         - **The review queue's read, its resolver check and its decision rows** (ADR-0025 decisions 1, 3 and 6, as amended for [#412](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/412)). *Named 2026-11-29 on the owner's answer by button in the planner's chat ([#787](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/787#issuecomment-7259337514)), from the plan the planner read there; built by #787.*
           - **`shared.caller_is_league_commissioner(league_key)`** joins the allowed definers. It answers yes or no: the caller holds a `commissioner` row of that league. A policy reads it where a row has no team (decision 2).
           - **Four read functions join the allowed definers:** `shared.review_open_fuzzy_matches()`, `shared.review_open_fantrax_crosswalk()`, `shared.review_open_dynasty_crosswalk()` and `shared.review_open_checks()`. Each returns the open rows of one `ops.review_*` table, and no row unless the caller is a commissioner of the football league or an app admin. A view of the same name in `app` reads each.
           - **The decision rows are `app.review_decision`:** one row per decision, with who and when set by the database, and none deleted. A decision is withdrawn by an update of one column.
           - **`ops.guard_review_decision`** is the table's trigger function, a definer in `ops` because the caller holds nothing on `ops`. It refuses a decision on a review row that does not exist or is not open, and a withdrawal once a run has applied the decision. No function is added to `app`.
           - The columns, grants, policies and tests are the build ticket's plan, read by the supabase-auditor (ADR-0025 decision 3, as amended).
         - A new function of this kind is named in this ADR, or in the one that asks for it, before it is built.
    2. **The `final` instant of the one deadline row that exists** (counted 2026-11-23: one row, already passed). The date is the owner's, as the deadline's was.
    3. **How long an open action accepts items.** The commissioner brief proposes it.
    4. **A commissioner status board** (per team, how many candidates have no choice yet; counts only). Proposed with the commissioner brief.
    5. **Whether an action's reason is published** with the choice. Today only `origin` is.
    6. **The domain's name,** and the league key (#658).
       - *Amended 2026-11-26: the league key is decided (decision 2). The domain's name stays open.*
       - *Amended 2026-12-21: the app's name is decided, GM Desk (decision 8); the domain follows it once bought.*

## Alternatives considered

- **A live site-admin role that acts as any user.** Rejected: one account could write every team's choices, and `changed_by` would stop proving who chose (principle 4).
- **Live view-as with full values,** logged or not. Rejected by the owner for the masked form: the app must not be a button for reading a rival's private choices, and exact rendering is the browser run's job.
- **A read-only commissioner, with every change by the owner's SQL-editor paste.** The planner's recommendation; the owner chose in-app writes before and after a deadline, for the absent owner and the mis-click.
- **A commissioner's own team allowed and flagged.** Rejected: a flag is the only check on changing one's own locked choice.
- **Reason and note attached on save, with no gate.** Rejected: looking would leave no trace.
- **Read and write through the action before a deadline.** The first answer to question 4; tightened by question 8, because an update through the Data API is also a read.
- **A function the page calls.** Rejected for a trigger behind ordinary inserts: Supabase's guidance is that no definer function sits in an exposed schema.
- **Three phases, with corrections never closing.** Rejected: a change after rollover would disagree with a contract already rolled.
- **`final` derived from the season's start date.** Rejected: the cutoff could not be set apart from the calendar.
- **A role column on the crosswalk.** Rejected: wrong grain. A role is per person and the crosswalk is per team and person.
- **A role claim on the Supabase user.** Rejected: outside the registry, the generator and the auditor, and stale until a token refreshes.
- **A hosted staging project.** First recommended by the planner, then rejected by the owner after a second pass: on Free it pauses when idle, its hand-set dashboard settings drift, and a paste can land in the wrong project.
- **A session kept on the shared address, or for the tab only with no domain.** Rejected for a domain of the app's own.
- **The price stamped on every published row.** Rejected: the same dollar figure in two tables.
- **The multi-league model first.** Rejected by the owner: football launches first, built ready for it.
- **A league date shown at once to who is signed in.** Rejected by the owner: the same page would show two different days for up to a day, by sign-in.
- **A date with the commissioner's own words, a month or a range.** Rejected by the owner: the text would be public with no one reading it first, and each page would have to sort months and ranges beside days.

## Consequences

- **This PR changes no behaviour.** The builds are briefs, in this order: the foundations (history, `final`, `origin` `commissioner`, the role table, the role, phase and action table and its tests); brief 4 of #548 (the owner's page); the after-deadline copy; the commissioner's action; the site admin's view-as; the browser run. Brief 4 lands outside 2026-12-03 to 2027-01-07. *Note, 2026-12-24: the owner lifted that date for the app's pages, so brief 4 merges when its checks pass and on his word; the window stays for a switch of the Fantrax data feed (#682 issuecomment-8034899717).*
- **The generator learns one thing.** Trigger functions are rendered without `SECURITY DEFINER` today. The history writer and the item applier need it, so the registry gains a flag for it, with the pinned `search_path` and the revoked EXECUTE it already applies.
- **`GOAL-RUN.md`'s check after a schema change gains lines** when the foundations brief lands: the new tables have row-level security on, `authenticated` holds only what this ADR and ADR-0025 list, and `shared.app_role` has no grant. The planner sends the manager the text when that brief opens. The supabase-auditor's basis gains this ADR, by the planner's own PR.
- **Owner PII grows by one table,** under the confinement of ADR-0015 decision 4.
- **A commissioner cannot see what an owner already entered** before a deadline, and overwrites it blind. The history keeps what was overwritten, and the owner can change it back while the window is open.
- **A sole commissioner cannot act on their own team in the app.** That case is the hand path.
- **The project's owner can still read everything** from the dashboard (ADR-0025, Consequences). Masking and the blind write bind the app's roles, not that account.
- **Moving to a custom domain moves the whole site,** trade-bud's page and the docs included. Links to the old address redirect, and the Supabase and Discord redirect addresses name the new one. The steps are the owner's hands, written with brief 4.
- **The browser run adds CI time** on page PRs only. Its first brief measures how long the stack takes to start before the run is made a required check.
- **Multi-league (#658) will add later migrations,** for example a league key on deadlines. The role check per team (decision 2) and the neutral names are what this ADR does now to keep that cheap.
- **The 2026-11-26 amendment is one schema piece** ([#675](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/675)): the league table, the team list, the rename, the `owner` role and the loaders' reading of the workbook. The rename reaches the role table's check, the load functions, the admin check function, the registry and their tests, in one migration. It lands before any page reads a role.
- **The owner fills nothing new by hand:** the league keys are read from the `Sport` column the League Associations tab already holds. Until the app keeps these lists itself, the workbook's editors stay the root of trust for all three leagues' access.
