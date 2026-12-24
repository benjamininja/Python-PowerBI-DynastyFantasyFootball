# PLANNER — the planner's state

The planner (`.claude/agents/dff-planner.md`) writes this file and no
other in `.claude/memory/`. It has two blocks. **Current** is rewritten at
every save and holds what a new planner session needs to act. **Reference**
changes slowly. Nothing is stacked: history is in git, and the daily state
PR's diff shows what moved and what was decided. The rules are in the
`session-rules` skill, `GOAL-RUN.md` and the role file; this file is state.

Shape approved by Ben on 2026-11-14 (tools #161 issuecomment-6886175657;
design issuecomment-6886003169). The stacked items this file held until then
are in git: the last commit with them is `53104a9` on the state branch.

## Current

**Saved:** 2026-12-24, about 19:00Z, session d285b8b8-92cc-4acc-8717-f669d4d755d0. Not compacted; prepared for a clear at about 256,000 tokens, late, for Ben's answers to #924. Block: 122 lines, 18,337 bytes, against 300 and 18,000. Read list: about 33,000 bytes. `main` stood at `45ed2da`. State branch: `state/dff-planner` (worktree state-planner; write with `git -C`; no open state PR. GitHub deletes the branch when its PR merges: push it again).

Standing facts: the planner writes nothing in the main checkout except its own queue entries, with the queue's command line. A new worktree needs a light environment before its first commit, or the PII hook fails: `<main checkout>/.venv/Scripts/python.exe -m venv --without-pip .venv`. Ticket text written in a scratchpad is checked for personal details by eye.

### Next (in order)

**First turn:** as `session-rules` says. If the chat does not show that `/owner role planner` ran, end the turn with one line to Ben. Then work **one Next item per turn**, so that what Ben has queued can run in between.

**The reset of the managers** is in `session-rules`, "The reset", and its `references/reset.md`, read before a reset. Clear a manager's chat only on Ben's ask: he gave it for all three for 2026-12-24 (#884 issuecomment-8042498649); after that day this role's start line must ask (item 3). Read each manager's size at your own turns (the last `usage` in its transcript); past 215,000 tokens, ask it to prepare. Right before a clear read its chat once more: Ben often resets one himself, and then it is left alone. **Every hand-over ends with the lines Ben types,** a manager's too. In the morning: the queue, the open PRs, `main`'s last run, one short list to Ben.

**Keep the context low** (Ben, 2026-12-23; tools #405 issuecomment-7999612026). A start holds about 110,000 tokens before its state is read, so **one ticket fits between two clears;** a manager's request is answered in place of the item, not beside it. At the start read no manager's state, and of the issue list only what moved since Saved: `gh issue list --state open --search "updated:>=<Saved, in UTC>"`. A long read goes to a subagent that returns about 2,000 characters (tools #404, rules 5, 7 and 8). So does a tier's.

When Ben types the start line, that is his go for this list.

**First of all: GM Desk's launch** (Ben, 2026-12-24: tell him when all the new features are published). What each piece waits for: #913 issuecomment-8041021408, corrected in issuecomment-8042820447. In order: (1) #936, the link from the trade page: PR #940 is Green. dff-app-manager holds its merge question, prepared at `85f06f8`: in the first turn reset it, unless it is at work again. Merged on Ben's word and seen on the live page? Then **tell Ben in chat, with the address.** Nothing else holds its two pages: **no re-sign deadline is needed,** since no `2nd` contract exists this season. (2) #868's questions (0b). (3) Item 3.

**Second: one read for dff-etl-manager,** "no breach" or "plan breach", posted on the PR: PR #928 now: F11 and F12 are closed, and N1 is new and asks the planner for its form (PR #928 issuecomment-8043054856). dff-etl-manager waits for it, prepared at `9c48c56`: reset it first. Then the read, on two choices #879 does not make (its issuecomment-8038436873 and issuecomment-8040060109); Ben's merge word waits for it. PR #938 is read (its issuecomment-8043276371); again only if asked after the fix.

0. **First: the planning Ben asked for** (2026-12-24, 13:20Z). The look-back and its checklist: #913. With Ben, one at a time:
   a. **The owners' figures: daily again** since PR #929 (`8cfd1a9`). Check after the next daily run (about 18Z) that rosters and cap are of the day (#926) and that the dynasty ranks published (#413); dff-etl-manager posts both. #927's last half, PR #934, is merged (`45ed2da`).
   b. #918: one view of what is in work, held and why, and whether the ETL works.
   c. #663's split (Next 2), the app lane's next real work; then work for the docs and general lanes, which have none.
   d. Every other date and hold on the board: what breaks if it goes now? With no answer, it goes. PR #938 says it waits for 2027-01-08 (ADR-0024), but its output is the same today (traced, not run): ask Ben.
   e. One comment on #908, keep or delete (issuecomment-8034135934): the reason is in the private record, never on GitHub in public.
   f. Persona and journey pages for dynasty: #913 issuecomment-8039394141.
   g. **The backlog, one pass with Ben** (his word: curated, not a pile): bring all 21 tickets once, with advice per item (#918 issuecomment-8043277091).
0b. **Next, for Ben by button, one at a time:** which clean-up rule stands, `GOAL-RUN.md`'s "One merge word" (advice) or the role file's approval per item (#237 issuecomment-8036801807; his word of 2026-12-24 covered three items only); then #868's questions 2, 4 and 5 (issuecomment-8036522528; question 1 is `02k`, which stays retired). The planner rules the other five. No build of #868 before that. Then #590's six questions (issuecomment-8038420201); the first rules every personal-use source.
1. **The splits, one per session,** by Ben's five lane rules (#884 issuecomment-8005577923; live in `GOAL-RUN.md`): #663 (item 2), then #664, #677 (one view, then the page), #592, #523, and #473 briefs 11 to 13 (three app tickets, after brief 7's rows exist). Then name the readers in #394, #395, #559 and #566 (#393's: issuecomment-8040013456); #393 and #395 lack `Profile:`, `venv:` and `Heavy:` lines.
2. **#663 is held: two jobs, and faults in the design** (issuecomment-8004971749). Ben's yes to the split came with item 1. **Next action:** a design pass on the database half (`lane:etl`, high: it amends ADR-0026), then the page half (`lane:app`, medium). For Ben, one at a time: who may read an item of an action, and whether the after-deadline copy (no ticket yet, #548 issuecomment-7104493151) comes first, as ADR-0026 has it. His go is asked again for the new briefs.
3. **Right after the launch, to Ben by button: the plan for one PR on both role files** (reason 4 of #913 issuecomment-8041021408). `dff-builder-manager.md`: `RESUME.md`, #164 and #166 leave the start reads (#884 issuecomment-7998652745; lines 38 and 77 also name `RESUME.md`), since a start alone fills a manager to the limit (#633 issuecomment-8039200677). `dff-planner.md`: the start line asks for the resets (tools #404 issuecomment-8039307973). After his yes: one document review, then his merge word.
4. **File two tickets, tier one.**
   a. **Reinvestment:** bylaws 11.2 adds a bought tier to the cap, the code subtracts it. Evidence and places: #864 issuecomment-7997771324. No team bought one, so no figure is wrong. Advice: medium, `lane:etl`, milestone Fixes and gaps, a dated note in ADR-0016, `cap-ledger-auditor`.
   b. **The age of each published table:** medium, `lane:etl`, a Review check with a limit in days per table in `docs/data_model.yml`, named in the weekly digest.
   c. **#935**, filed by dff-builder-manager: advice low, `lane:app`, milestone Fixes and gaps; it lacks its header lines, files and proof.
   d. **Two app tickets, first of this item,** both decided by Ben in dff-app-manager's chat (its report; read each comment first): GM Desk is the front page now, after #936 and #925, and only #869's folder move waits for March 1 (#869 issuecomment-8042829588); the team page says Salaries, not Figures (#927 issuecomment-8042832310).
5. **#551 and #93 brief 5: a ledger that needs no hand load.** #551 (high) builds the moves from public snapshots. Ben's go of 2026-11-14 is for one scoping session, after the Change Poll (#93 brief 5). The Change Poll is not built, and #551's premise, the `04t` pull with a sign-in, ended with #760. Read both again and bring Ben the choice: hand loads, or this.
6. **#559 and #553 to Ben for a go.** Neither has a `venv:` line, and their `Profile:` stands in the last line. Check both against `main`, put the header lines in form, then ask. They follow #558's briefs and must be live by 2027-03-01. A rollover also needs a hand load after March 1 (#557 issuecomment-7997688675).
7. **Read these again and give each a place or a hold:** #111, #428, #552, #719, #720. Then #749's and #521 to #523's lines on the freeze: ADR-0024 and #429 Q8 bar a switch, not a build.
8. **#429, the hand load.** The two downloads of 2026-12-21 are found on Ben's PC: search the folder that holds the repositories for `Fantrax-Transaction-History-*.crdownload`. They need the loader's names (`Fantrax-Transaction-History-<view>-20261221_0707.csv`) and a raw folder in the main checkout, which has none. Then the shadow load runs (#761); it writes nothing to the store, so it waits on nothing. **No `--write` before #879** (issuecomment-7993304306); the first real write is Ben's decision.
9. **PR #889** (merged): read ADR-0019's last paragraph on `main`.
10. **#633 part 2, the planner's PR** (part 1, PR #933, is merged): the other six notes move to `docs/reference/` and the links follow (issuecomment-8039051542). dff-etl-manager gives the turn for `docs/data_model.yml`, and Ben's word merges it. #895 follows.
11. **PR #865** (draft, branch `docs/contributors`, Refs #673): Ben sends it to SpunkyLlama, who posts `I accept the terms in CONTRIBUTORS.md.` from his login; check that comment's author, then ask for Ben's merge word at its head. After the merge: #673 closes when the partner's two repositories carry the pointer lines; #678 waits for the merge and `fantasy-baseball-etl`'s `LICENSE` line.
14. **The coupling of `02j` (nflverse) to `04p` (fantrax_core)** is undecided (#848 issuecomment-7913128590). Raise it by button if fantrax_core holds nflverse again; advice: move `02j` into fantrax_core.

**Items 15 to 19 were last checked on 2026-11-29 or 2026-12-05, unless a line says otherwise. Read each again before acting.**

15. **The review queue builds** (#412 issuecomment-7256115656): #788 (PR #901 is open), then #789 (its PR merges with #788's page, not before; restated in issuecomment-7260840634), then #790, whose PR the planner reads (a workflow file).
16. **#473 brief 4:** the fix goes in `04p` (issuecomment-7256425844), which #558 brief 4 also changes. First the manager posts the capture lines for DL, LB and DB; any that pays above 0 parks. The comparison of captures must be re-scoped, since the raw files were lost with the old PC; b473-history's pushed commits are in draft PR #827. After the run: the planner's read, then the figures to Ben, laid out in chat, on whether the bar tightens (issuecomment-7243906914). **#522 and #523** need `Profile:` and `venv:` lines of their own before a dispatch; both wait on brief 4, and #523 also on #521. #523 needs a date: before the 2027 rookies can be rostered (its issuecomment-8037794818). The Close check's 0.01 against #522's threshold is Ben's, before #522's switch (#522 issuecomment-7256287413).
17. **After #879:** the leave-shadow decision for Ben comes once the ledger's gone 13 are 0 or explained (#770 issuecomment-7243792330), the cap-ledger-auditor reading first. The seed held 0 two-team names (#819 issuecomment-7260501023), so no store for a per-row answer is needed now. #781 (backlog) after #749.
18. **The app chain** (GM Desk, design at #791 issuecomment-7917403864): PR #887's smoke test of a save needs an open window; the first is the re-sign window of season 2027-2028 (#913 issuecomment-8042820447). #664 has #663's guard-test problem too (#663 issuecomment-8004971749). At #665: its body again, its plan's question 4, its PR, then the required-check question to Ben.
19. **Not ready for Ben yet:** the waiting-approval pattern for hand-run workflows (#746 issuecomment-7244391153); the draft advisory's new day, after tools #295 (#564 issuecomment-7239843007). A new detail of an open gap goes in the tools repository's second draft advisory, never the first, which is full (#564 issuecomment-7260528321).

**At filing, always:** a brief names its `Heavy:` line; a new ticket gets a milestone, and one filed from a map is linked as that map's sub-issue (#814 issuecomment-7259063888).

### Lane board

Read 2026-12-24, 19:00Z. Memory: one floor of 7 GB for every builder start (Ben, tools #380 issuecomment-8035825502). The order inside each lane, and why, is at #884 issuecomment-7998651855.

| Lane | In flight | Ready | Waiting, and on what |
|---|---|---|---|
| etl | #879 (PR #928, in review), #558 brief 2 (PR #938: F1 and F2 to fix) | #857 (Ben's go), #909 | One builder at a time on `run_pipeline.py`: #879, then #789 (Ben's go; issuecomment-8035215140), then #558 brief 5; #683. #909, then #484; #558 brief 3 (after #879); Next 5 to 7; #790 (after #789); #590 (Ben's answers); #392 to #395 (after #391); #396 (February); #403 (July). Held: #906 (after #392), #462 to #464, #478, #491 (#454's B5). Backlog: by label, and #592 |
| app | #936 (first; PR #940), #932 (PR #937), #868 (a find-out only: the planner rules on its plan before any code). Built, and no date holds it: PR #901 with #789 | #925 (low, after #936: same file), #924 (medium, Ben's go, after #925: issuecomment-8043234242) | #663 (held, Next 2), then #664, then #665; #485 (after #413); #869 (after March 1); #398 (the #407 grill); #875 (February). Backlog: by label, #676 and PR #563 |
| docs | none | #633 part 2 (Next 10) | #864 (Ben takes it up); #151 (map) |
| general | none | none | Next 3; #814 (tools #366: restate it, name its five Featured again; until then no dynasty session writes a board); #746; #681, #895 (backlog); #673 (the partner); #564, #452, #237, #162 (standing) |

### Waiting

**On Ben.** `session-dispatch` in each manager's chat after a reset. By hand: the league notice about the bot's downtime, PR #865 to SpunkyLlama, the two downloads (Next 8). His word to delete dotclaude's branches `memory/vscode-open` and `config/settings-dispatch`.

**On others.** dff-app-manager: one line when #936 is live. dff-builder-manager is prepared at `466bf16` and has no work: not reset. dff-builder-manager: findings 3 and 4 (#884 issuecomment-7998652745). dff-etl-manager never read the stop text: send it again (#884 issuecomment-8039429074).

### Peers

Find each by name; send to the `local_...` id.

- dff-builder-manager: local_fd87506e-7690-4e1f-ae83-0d6c84f5b025 (general and docs).
- dff-etl-manager: local_8fe6efef-9e47-4026-9cf5-86c94975fbf0.
- dff-app-manager: local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc.
- tools-planner: local_067af4c2-4976-499b-9490-ff0135bdfd03.
- tools-builder-manager: local_16fb63ef-dbeb-445a-8e53-894900befbd4 (queue id b9a77eb4-ecbe-41e7-9ea3-012fecf64347).
- tools-owner-queue-manager: local_cebbdac0-e37f-4974-91ef-046c7178ad30 (queue id b0feea44-6a3a-4055-bb5d-e15bdb9ae48d).
- dugout-standard-planner: local_c7832ab2-0100-4f84-8ce1-b1984368d05a.
- personal-assistant: local_28031f8d-7a44-45fd-be03-942abadaed2a.

### Reads and checks due

| When | What |
|---|---|
| At the next clear | tools #351 is live (tools PR #429, mod 0.14.0), but only in a new session. Until a start shows that the start line claimed the role, Ben types `/owner role planner` first. |
| When tools #401's PR merges | Dynasty's lane text moves onto the shared text (#884). |
| When the manager or the Tools manager asks | The PR of #790; tools #187's workflow PR. |
| January 2027, after the regular season | Does DraftSharks still serve the rest-of-season and redraft boards? If one is gone: #413 issuecomment-8004970911. |
| By 2027-01-18 | The second go-word trial's count on #746, and Ben's button. |
| By 2027-01-31 | #558 brief 5 is on `main`: Fantrax can renew the league on any day in February. |
| February 2027 | #875, the bot's host, by button; #396; #93's dead-man's switch. |
| Before 2027-03-01 | Every rollover ticket on map #557 is live. |
| Before the 2027 trade deadline | The #560 grill (the 2028 ladder). |
| August 2027 | #941: build it, or close it unbuilt. |
| Once the 2027-28 trade deadline is set | The two dates of the first re-sign window, from Ben by button; then the command of `scripts/print_choice_deadline.py`, in full. |
| With Ben, no date | The #561 grill (the 2027-28 ledger's new events; #393 and #932 need its draft date: issuecomment-8040013249); the #407 grill (point-in-time injury); #864 (bylaws and money). Before any baseball or basketball build, with #678: one repository and database for every league, as the partner's record wants (SpunkyLlama/fantasy-baseball-etl#65), or two of each, as Ben answered on #658. |

### Decided since the last merged state PR

Since PR #852 (2026-12-23). Of that day, unless dated.

Ben's:

- 2026-12-24: rosters and cap run daily again before a hand load works (#926); the worktree of `docs/lanes` and the two old state branches are deleted (#237 issuecomment-8037528762).
- 2026-12-24: no January 8 date for the GM Desk pages (#682 issuecomment-8034899717).
- 2026-12-24: Ben resets the planners, and each session resets those under it (tools #427 issuecomment-8033305564); every hand-over ends with the lines he types (tools #404 issuecomment-8039155310).
- 2026-12-24: the trade page gets a link to GM Desk now (#869 issuecomment-8039790234; #936), and he is told when all is published (#913 issuecomment-8041021408).
- 2026-12-24: #924's six answers and the go (its issuecomment-8042948336, issuecomment-8043107444, issuecomment-8043234242); the backlog is curated (#918 issuecomment-8043277091); after March 1 the last 2026-27 list decides on a `Minor` until a new one exists (PR #938 issuecomment-8043276371).
- One go for #879, #413, #867 and #788 (#884 issuecomment-7997219948); one for #558 briefs 2 to 5 (issuecomment-7997771251).

The planner's:

- 2026-12-24: #936 goes before #925, and an app ticket is done when the live page shows it (#913 issuecomment-8041021408). #932 matches a drafted season on the division's name. #393 takes a slot's first owner from Fantrax, not from round 1 (issuecomment-8040013456); #395 the division ids (issuecomment-8040013213).
- 2026-12-24: the launch needs no re-sign deadline (#913 issuecomment-8042820447); a profile's trade line is ranked on pieces like the other two (#924 issuecomment-8043107444).
- 2026-12-24: #633 ruled twice (issuecomment-8037796254, issuecomment-8039051542); F1 and F3 of PR #929 need no ticket. #906 to low, held until #392 has split `01a` (issuecomment-8033351496). PR #902: a slug's owner is matched on the stored `gsis_id` (issuecomment-8034326496). #909 to low, after PR #902 and before #484. The Tools manager's pull notices go to dff-builder-manager alone (#884 issuecomment-8034008525).

## Reference

### What the planner answers for (owner, 2026-10-12)

The maps and their tickets, tiers, milestones and the Project; the role files' text; README, CONTRIBUTING and the repository's public face. The owner-queue mod is the Tools planner's since 2026-11-24 (Ben's button; tools #137 issuecomment-7132677793), replacing the lane ruling of 2026-11-09. Where the maps and `GOAL-RUN.md`'s stage table disagree, the maps win and the planner tells the manager.

### Maps

| Map | What | Status, 2026-11-14 |
|---|---|---|
| #69 | Supabase storage foundation (Stage C) | Cutover complete 2026-11-08; open tickets remain |
| #70 | In-season Fantrax flows (Stage D) | #130 closed; #93 keeps brief 5; #116, #412, #551 open |
| #66, #71 | Waiver signal; nflverse stats | Closed 2026-10-12 |
| #151 | Metadata and principles | Tickets closed; fog items unticketed |
| #162 | Session roles and plugin | Open |
| #375 | ETL flow, cadence, domains | The live working map (milestone 6) |
| #557 | Season rollover 2027 | #548, #554, #558, #559, #553, #566; grills #560, #561 |

### Milestones, Project, labels

Milestones: 1 Stage A: Ledger and cap; 2 Stage B: Seam; 3 Stage C: Postgres; 4 Stage D: Schedule; 5 Tooling and upkeep; 6 Domains and step registry. Project 2, "Dynasty FF: plan", adds tickets by itself and has no field of its own. Labels: `tier:low`, `tier:medium`, `tier:high`, `owner-led`, `backlog`, and the `wayfinder:*` set.

### Standing rulings stated to the planner (owner; the rule sources hold the rest)

- **A hold says what breaks without it** (Ben, 2026-12-24: "I don't see why we would hold ourselves back"). A date, a freeze or a "waits for" names the harm in words he can check; one that can't is not written. A question to him never carries a hold as if it were fixed.
- **State PRs:** one a day (2026-10-31), a fresh branch per batch (2026-11-14). Claude merges on Ben's word, head-pinned, with every check passing.
- **Never carry a prose Waiting-on-Ben list** (2026-11-14): each item is a queue entry or a pop-up as soon as it is ready, with the context to agree. An item blocked by something else says what blocks it.
- **A parked question stays parked** until Ben raises it.
- **A relayed button answer** is recorded on its ticket with the question, the exact words and the time.
- **A queue entry never carries an `Answer:` line**; a pane Note is never approval.
- **Closing a ticket is the manager's**; the two-key merge and the scoping session for a high ticket are in the rule sources.
- **Sources:** Reddit is human-only; KeepTradeCut, FantasyPros and PFF are rejected; `robots.txt` is read first; no amounts in public records; a takedown is answered in 72 hours; `fxpa` keeps running for 30 days from the letter's sending.

### Conventions

- The state worktree is the one on the current `docs/state-*` branch (`git worktree list`). Before reading and before every push: `git pull --rebase origin <branch>`. Commit with an explicit `git add` of this file; push with `git push origin HEAD:<branch>`; never force.
- A planner PR's worktree may need a `.venv` junction for the commit hooks; remove the junction before the worktree. A merged PR's local branch whose tip is behind the merged head (a second session pushed to it) is refused a delete by the hook. Leave it until tools #215's hook change lands; the closeout line is the Tools planner's to word (its advice: an object-only fetch of the PR's head, then the delete). In a planner PR's worktree, pull the branch before the merge whenever another session has pushed to it.
- Supabase is looked at only through the `supabase-dynasty` connector, read-only.
- To search for text that looks like a git command, use the search tool, not a shell grep: the git guardrail hook reads the pattern as the command.
- Push as a plain command of its own that names the branch, never a bare push inside a chained command: the guardrail hook then reads the main checkout's branch and refuses. The same hook refuses any shell command whose text holds a push line, so such text is written with the Edit or Write tool.
- Before ruling on an order of tickets, trace every blocker end to end. Before calling a ticket unblocked, read its acceptance, its merged PRs and its comments. A change asked for on a PR is checked on `main` after the merge. A rule is never cited for more than its text says.
- Before queuing a Decision for Ben, check whether an ADR already gives it to the planner, and rule what has no owner-visible stake. A question to Ben says first what an owner would see change (2026-11-23: the `locked_value` question cost him two rounds). On a safety or design question, make the broad second pass (likelihood by impact, best practice, the vendor's own guidance) before the first recommendation.
- Before removing a worktree: list junctions and links inside it and remove the link, never its target; then remove and confirm (#655). A planner PR's worktree uses a throwaway venv with a `.pth` file, never a junction.
- Time stamps come from `date -u`. Check the GitHub rate limit before a burst of calls; every session shares it.
- An issue body is edited as bytes, LF only, through a body file. A page drawn by JavaScript is read in the built-in browser. An Action for a GitHub login refresh says to run it in a real terminal.
- **Advisory detail never goes on a public ticket, a state file or a commit message** while the advisory is a draft: an unfixed gap, the command forms that use it, a trial of it. The detail goes into the draft advisory; the public record is a pointer. Before posting anything from #564's security side, ask: does this name something no rule refuses today?
- A Bash permission rule that ends in `:*` reads the colon as part of the wildcard, not as a colon (the Claude Code permission docs).
- Every push to the state branch queues a full set of checks twice (once for the push, once for the PR), and `storage-pg` takes 12 to 15 minutes. Three quick state pushes on 2026-11-15 backed the queue up for every open PR. Collect state edits and push once per seam.
- A message queued to a peer shortly before its clear can be lost. After a peer says it has cleared, check the record (the queue file, the ticket) for anything sent to its old session and send it again.
- No reset prompt file is kept (the owner, 2026-11-28; session-rules 0.7.0, step 5 of the prep): a prep pushes this file, then gives the owner what he types, each in its own code block.
- The draft advisory's text is limited to 65,535 characters (62,515 on 2026-11-15) and both planners write to it. Read it again right before every save, check that the other planner's text is unchanged byte for byte, and keep a new section short.
- A check command written for Ben is run against the real files before it is sent. In PowerShell, a `$( )` inside a double-quoted string does not parse when a quoted value in it holds an unbalanced parenthesis: compute such a value into a variable first.
- In Git Bash, set `MSYS_NO_PATHCONV=1` before a `git show <ref>:<path>`, or the argument is rewritten into a Windows path.
- Dates: trade deadline 2026-11-16; re-sign deadline 2026-11-19, 23:59:59 Eastern; Close Days are Fridays; 2027-28 starts Mar 1.

### Lessons kept

- Text handed to Ben to paste into a document is checked against that document's current numbering and wording first.
- A PR read checks each rule of the ticket against the owner's decision it serves, not only against the rule's own wording (PR #824's F1).
- A relayed answer is acted on only after its quote is found in the sender's transcript, or Ben is asked again by button.
- A subagent's tally is checked row by row where a class is soft (tools #376).
- Before refreshing a brief, read the owner's answers on its ticket again; read a topic's tickets before writing that something has no ticket.
- In a grill, Ben reads a whole round laid out in chat and answers by question number; one or two single decisions go by button, laid out above the pop-up.
- A command Ben must run goes in the option's own text and again in the closing message, never only above a pop-up.
- A peer missing from `ListAgents` is not gone: read the app's session list and send to its `local_...` id.
- The Write tool saves CRLF here: strip it before a body file goes to GitHub. Git Bash eats the backslashes of an inline jq filter: use a file and `jq -f`.
- A PR's head can move after a read: look again before the turn ends.
- The run tests of `scripts/run_pipeline.py` need a git repository: in a plain copy 39 of them fail as held, because the gsis put-back reads git's `HEAD`. Run `git init` and commit in the copy first.
- The git guard refuses a forced delete of a branch whose tip is no merged PR's head, and any shell command that only names that delete.

### The start line

It stands in the role file (`.claude/agents/dff-planner.md`, since PR #795) and names the branch `state/dff-planner`. No resume prompt is kept here. After a clear: send the manager and the Tools planner the new session id (the manager re-keys the planner's queue entries). Advisory detail goes on no public ticket, state file or commit message.
