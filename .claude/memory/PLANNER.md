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

**Saved:** 2026-12-21 16:10Z, END OF DAY, PREPARED FOR A CLEAR (Ben's ask; also due: tools PR #394, merged as `9033610`, changes `session-rules` and `session-dispatch`; both tools checkouts are at `9033610`); session ebb61d2c-269d-4690-a851-005ed04cb93f. At Ben's end-of-day ask the planner relayed the clear prep to tools-builder-manager, dugout-standard-app-manager and dugout-standard-docs-manager; dff-builder-manager was already prepared (state `7b45dfa`). Overnight: the 2026-12-21 scheduled `etl-daily` run had not started at 16:08Z; it is the first run after #866 (the manager's to read on #849 and #848). Lossless check at 16:15Z (Ben: everything must also be on GitHub): every dynasty branch and worktree is on the remote; the one local-only commit, `9187c5b` in the detached worktree trial-again, is PR #862's merged head (tell the manager: its worktree to close out). Ben's `~/.claude` is clean and in step with GitHub at `2de112d`: on Ben's word, Claude merged dotclaude PRs #16 (empty in the end, because another session's #18 had already committed the same line) and #17, synced the PC, and removed both worktrees. Two things remain. The git guard hook refused the deletes of the local branches `memory/vscode-open` and `config/settings-dispatch`, since it cannot see dotclaude's PRs from here; they stay, per preferences. And #17 left `assistant/drafts/dispatch-projects.json` as a copy identical to #18's root `dispatch-projects.json`. **Tomorrow (Ben's button, 2026-12-21):** a dotclaude PR that removes the drafts copy, keeping the root one; it merges on Ben's word, then sync `~/.claude`. Compacts since the last clear: 0. After the clear: send the manager and the Tools planner the new id. The role is **dff-planner**. **State branch: `state/dff-planner`** (worktree state-planner, draft PR #852). The old branch `state/dff-central-planner` stays until Ben's word. `main` stood at `dd52b39` (PR #866 merged). **Items R and "First now" are current. Items 0 to 10 are as saved on 2026-12-05 or 2026-11-29 and were not re-checked: read each against the record before acting.**

Standing facts for a new session: the planner writes nothing in the main checkout. A new worktree needs a light environment before its first commit, or the PII hook fails: `<main checkout>/.venv/Scripts/python.exe -m venv --without-pip .venv`. `scripts/check_pii.py` reads only files inside the repository, so ticket text written in a scratchpad is checked by eye. The git guard refuses a forced delete of a branch whose tip is no merged PR's head, and any shell command that only names that delete, so such text is edited with the file editor.

### Next (in order)

**Done on 2026-12-21** (session 458126e1): the manager has the new id for the four queue entries; `main`'s tests passed at `cc43ec2`; #520 is settled (the manager's counts, 2026-12-20; rightly closed); the trial runs again to 2027-01-18 on Ben's button (#746 issuecomment-7913127976). Session ebb61d2c: #866's F1 fix re-read, no breach (pull/866 issuecomment-7917819923); #791's done condition recorded (issuecomment-7917912636), and the manager is asked to close it; on Ben's button, the worktrees p791-gmdesk and data-use-costs and the four merged local `docs/` branches are removed; the manager and the Tools planner have the new id.

**First now:**
   1. **#849 / PR #866** (b849-fxkey): Ben chose (a), the allowlist, in the planner's chat (#849 issuecomment-7916710871), relayed to the manager. The planner's read of PR #866 at `1caa128` (pull/866 issuecomment-7917479524): **plan breach F1 only**: the allowlist regex takes any uppercase word; the fix (allowed names from the one league list, failing cases `..._PASSWORD`, `..._TOTP`) goes on the same branch, which also settles F2. F3 (.env not read on a by-hand run) is a line on #859 (issuecomment-7917581589). The fix is at `3e487ea`; the planner's re-read found no breach, with one advisory that does not block: the case-insensitive scan fails safe on a lower-case `fantrax_*` word (pull/866 issuecomment-7917819923). **Merged** on Ben's word as `dd52b39` (the manager's report; the builder is closed out). #849 stays open until the first scheduled run shows that Fantrax accepts the key; the manager posts the counts on #849 and #848. #853 is merged (PR #863, `5ac464d`).
   2. **#848:** `01e` passed in run 50648148257, but `02j` (nflverse) needs `04p` (fantrax_core), so nflverse holds until #849 merges. The coupling is not decided (#848 issuecomment-7913128590). Raise it by button if fantrax_core holds nflverse again; advice: move `02j` into fantrax_core. #859 waits on #848.
   3. **PR #865** (draft; worktree p673-contributors, branch `docs/contributors`; Refs #673, body restated): the public `CONTRIBUTORS.md` from grill rounds 1 to 3 (#673 comments of 2026-12-21). Ben sends it to SpunkyLlama as the example; SpunkyLlama posts `I accept the terms in CONTRIBUTORS.md.` from his login; then Ben's merge word at its head (rule text). Check the author of any acceptance comment. After the merge: mark it ready, close #673 when the partner's two repositories carry the pointer lines; #678 waits for the merge and `fantasy-baseball-etl`'s `LICENSE` line. CI was running at 15:00Z.
   4. **#429:** Ben's two transaction-history exports are **whole** (corrected, #429 issuecomment-7915855595: 455 claim/drop rows to week 15, 196 trade rows). They still carry the `.crdownload` suffix: Ben renames them to the loader's pattern and puts them in the raw folder, then the shadow load runs (#761) before any `--write`. Whether a hand-loaded ledger publishes while 02d is retired is still to be read (fact_roster_transactions is in fantrax_core; last published 2026-12-01). The support ticket has no reply. All three key forms are sent (#429 issuecomment-7914238181).
   5. **#864** (owner-led, Contracts and rollover): the 2027-28 bylaws; buy-in = payouts $1,550 + site fee $125 = $1,675 (about $59.82 a team), tier money into the pool, app-costs section, this season's leftover ($117 plus tier money) credited off 2027-28 buy-ins or added to prizes, open into the offseason. Nothing to do until Ben takes it up. The 2026-27 bylaws text stands (#429 issuecomment-7914532637).
   6. **PR #862** (the manager's GOAL-RUN.md trial dates) is merged at `bc3e95c`; PR #861 (Ben's dispatch.json) is merged: `venv: full` briefs can dispatch now, so item 10's `setupFull` note is done.
   7. **GM Desk (#791, grill done and confirmed 2026-12-21; design whole at #791 issuecomment-7917403864):** scope = the league's own rules; pages in order #682, #788, #867 (team cap), #868 (commissioners' lists, rollover checklist), #869 (own folder and trade tool as an open page, after Mar 1). New order posted on #682 and #788; map #658 points to #791. **PR #870 is merged** (`d3d8b04`; worktree and branch removed). #791's done condition is recorded (issuecomment-7917912636); the manager closed it. Ben set the repository description by hand; Claude read it back (#791 issuecomment-7918302678). Item done.
   8. **Tools asks answered:** the planner's review view is on tools #376 (issuecomment-7916023749); the pane faults are tools #392 and the Bring to chat change (tools #111). Write queue Options with semicolons until #392 lands.

R. **The reset (plan approved by Ben, 2026-12-20).**
   - **Roles:** renamed everywhere live (PR #847, `cc43ec2`). dff-builder-manager is running.
   - **Daily run:** red since 2026-12-01. #848: its fix is merged (PR #856, `916f4f8`); it closes when a scheduled run after the merge passes the `nflverse` Chain, and the manager posts the counts there. #849 (send the Fantrax key) is still held; it waits for the football key. The way to send the key is known (#849).
   - **Fantrax keys (#849, #429):** one single-league key for each of three leagues. Ben sends every form himself. Football and basketball are sent (2026-12-20; #429 issuecomment-7889443916); baseball goes after the partner says their internal-route job is paused. When the football key arrives, Ben stores it himself as the secret `FANTRAX_API_KEY_FOOTBALL` of the GitHub environment `etl`, then #849 can dispatch on his go; the basketball key goes to the partner through a password manager; a key never goes in chat.
   - **Transaction history (#429):** the request went to Fantrax as a support ticket on 2026-12-20 and replaces the letter. #429 stays open for the reply.
   - **Public pages:** they agree with the requests (PRs #854, #855, #858, #860). Search the whole public repository and the website before saying so again.
   - **Bylaws:** the wording on site fees and project costs is with Ben for the commissioners' own document. When he says it is in, update the public copy by PR; its header says a new edition is a new file.
   - **Small builds, for the manager on Ben's go:** #859 (low; after #848 closes), #857 (medium; removes the sign-in code nothing runs), #853 (low; source credits). #851 (Python 3.15) after the daily run is green.
   - **Lost with the old PC:** `data/raw/`, the old queue file, b473-history's uncommitted files (its pushed commits are in draft PR #827). #473's comparison of captures must be re-scoped: item 2 below assumes raw files that are gone.
   - **With the partner:** on 2026-12-19 the partner recorded one repository and one database for every league (SpunkyLlama/fantasy-baseball-etl#65); #658 here says two of each. Prepare that question for Ben before any baseball or basketball build. Their #66 is probably the key refusal too.
   - **Clean up:** done on 2026-12-21, on Ben's button. Left: the detached worktree trial-again (whose it is was not read).

0. **A second contributor merges without Ben (Ben's ask, 2026-12-05; record #673 issuecomment-7439408210).** Merged: PR #835 as `fad53b2`, on Ben's word: `CONTRIBUTING.md` holds "Contributors other than the owner" and the "Contributor agreement" (Claude's proposed text), `CLAUDE.md` marks the owner-only lines, `LICENSE` points at the agreement. Its worktree and branch are removed; the worktree's empty folder (`p673-contrib`) is left on Ben's PC because Windows held it open; it holds nothing.
   - **Open, Ben's hand:** the invite. At 14:31Z the only collaborator on this repository was Ben, and the contributor's login still read `read`. The page is this repository's Settings, Collaborators (it must say Public repository; Ben first opened another, private repository's page). A personal repository has no role to choose: a collaborator gets write. **Next action:** on Ben's ask only, read `gh api repos/<repo>/collaborators` and say whether a second login is there.
   - **Facts found:** the ruleset on `main` asks 0 approvals and six checks, has no bypass list and no CODEOWNERS; the limit on what a contributor merges alone (migrations, `.github/`, `data/*.parquet`, the rule files, `.claude/`) is a written rule only, by Ben's button. **Not read:** who reviews the `migrate-held` environment, and the Actions setting for a fork's PR (the token is refused).
   - **Not yet agreed:** the agreement's text, until Ben and the contributor have both read it; the contributor accepts by the line in their first PR's body. #673's signing (below) stays open.

1. **The review queue builds (grill #412, record #412 issuecomment-7256115656).** Merged: builds 1 to 4 and the sign-in wording (#793, #784, #786, #785, #811, and #787 by PR #822 as `6454356`).
   - **Build 4's migration is pushed:** the rename merged as `226119b`, its migrate run succeeded and `main`'s tests passed there. Nothing of the planner's holds #788 or #789; the dispatch is the manager's, on Ben's go (#789 issuecomment-7261058090). Both bodies still carry the not-live line from before the push; the comment says it is lifted.
   - **#826 is filed** (medium, milestone Fixes and gaps): two migration PRs open at once can merge in the order that breaks the push. Advice there: the manager reads the order check at the merge as a stopgap (rule text, Ben's word), and a build for a check that goes stale by itself. Nothing owed until it dispatches; then the read of its PR (a workflow file).
   - **#788 (the page) is checked against `main`** (issuecomment-7260840066). One gap is now its first step: build 4's views return one best guess as ids, so the plan says where candidate details and a second candidate come from, how Pick another names a player, and what by whom shows. A new view or column parks.
   - **#789 (the apply steps) is checked and restated** (issuecomment-7260840634). Ben chose by button that a changed guess opens a new review row (#789 issuecomment-7260755132; the pane carried the same answer). Its body also holds the lock before the read (`FOR UPDATE`) and the generator's refusal of a column change. Its PR merges with #788's page, not before.
   - **The ADR-0015 line for that choice is merged** (PR #828, `140fd83`, on Ben's button in the planner's chat); its worktree and branch are removed.
   - Then #790, the scheduled check: **owed** the read of its PR (a workflow file). **#823** (medium, backlog): a week's digest can be lost; advice is one brief after #790. #791 is the owner-led grill on the app's direction: hold it when Ben asks. Ben's go (the manager's report, 2026-11-29) covers #787 to #790, #522 and #523, in the planner's order. **For later briefs:** `venv: full` cannot dispatch until Ben adds a full setup list to the dispatch config.
2. **#473 brief 4: Ben chose the fix in `04p`** (#473 issuecomment-7256425844). Its first step is the manager's: post the capture lines for DL, LB and DB under the Offense-group categories; any that pays more than 0 parks. Then the build in `04p` and `02i`, the manager's one run, and the figures. **Owed after the run:** the planner's read; the new figures to Ben, laid out in chat: whether the bar (#473 issuecomment-7243906914) tightens. The PR changes a published table and merges on Ben's word after the planner's read. b473-history's worktree held five uncommitted files at 18:52Z, one an untracked migration; that is the builder's work in flight, and the manager is told. Before #522 and #523 dispatch: both lack `Profile:` and `venv:` lines, so restate each; #522's brief says a team figure stands as stored and a per-player figure is never a sum over teams; #523 also waits on #521.
3. **#520 `--live`:** PR #782 is merged. #520 closes when the first scheduled `etl-daily` run after it has written a period from the new step and the manager has posted its counts; the planner reads them. The last scheduled run seen was 2026-11-28 18:55Z. Period 11 on stays `closing` until per-player points are back, and the Close check's 0.01 against #522's threshold is a decision for Ben before #522's live switch (#522 issuecomment-7256287413). Target before 2026-12-03; if it slips, ask Ben by button about switching in the playoffs.
4. **The hand load.** #819 and #780 are closed (PR #824, `a022e67`); its held migration is applied. **Owed:** read the seed's counts when the manager has posted them on #819; if the count of two-team names is above 0, the store for a per-row answer gets its ticket. #781 (low, backlog, after #749). Then frame the leave-shadow decision for Ben once the ledger's gone 13 are 0 or explained (#770 issuecomment-7243792330), with the cap-ledger-auditor reading the ledger side before any real write, and with it whether the first real write may happen during the playoffs.
5. **Waiting on a go:** #524 (nflverse after Fantrax's last list; medium, Profile none, `venv: light`, cap-ledger-auditor at re-proof) waits for Ben's go to the manager. **#665:** check its body once more at #682's, #663's and #664's merges; answer its plan's question 4 (whether `requirements.txt`, `tests/conftest.py` or `pyproject.toml` joins the paths filter); read its PR (a workflow file) and propose the `app-browser` row's new cells there; then the required-check question to Ben by button. By 2026-12-12 the go-word trial's count from the manager on #746 and Ben's button (stands, runs again or ends).
6. **Owed to Ben by button, not ready yet:** the waiting-approval pattern for the other hand-run workflows is parked with #746 (#746 issuecomment-7244391153); the draft advisory's new day waits for the build of tools #295, and the Tools planner says when its PR merges (#564 issuecomment-7239843007). **A new detail of an open gap goes in the tools repository's second draft advisory, never the first, which is full** (tools #379; #564 issuecomment-7260528321).
7. **The app chain:** check each body once more against `main` before its dispatch (#682, read again if #788 merges first; then #676, #663, #664, #665). #663 and #664 each add a row to the role table: an action a role holds past a stranger is named in `ROLE_OWN_ACTIONS`, and #663 rewords the comment above it (#806). The after-deadline copy brief has no ticket (#548 issuecomment-7104493151): file it when it is next. #682 and the copy land outside 2026-12-03 to 2027-01-07.
8. **Tools reads, when the Tools manager asks:** tools PR #352 is read at `3e11979`, nothing blocks (tools PR #352 issuecomment-7260919003); it merged as `f21d444`, and the dynasty manager is told to bring the header of dynasty's queue file to the new template text (the Session line is required). The tools checkouts were pulled to `0f12748` on 2026-11-29 with a change to the session-dispatch text, which makes a clear due; Ben's clear covers it. Still to come: tools #111, tools #351's build, the Windows check's workflow PR (tools #187). **Tools #376 (two review passes):** dynasty's input is posted (issuecomment-7260586988); come back only if the Tools planner's analysis or rule text comes for a read.
9. **Parked or held, no action until lifted:** the cut of 2026-11-27 (#746 issuecomment-7219555230): #620, #749, #746; #655's lighter setup (cause found: the dispatch file's `setup` list is still the full install; #655 issuecomment-7260230429); the stock of local branches is on #237; Power BI in backlog (#563, #567, #624, #556, #211, #399, #511, #512); #592 held; #462, #463 (before 2027-05-01), #491 until #454's B5 merges; #683, #687, #604, #590 on Ben's go to the manager; **#814** (board 2's set-up) until tools #366 merges: then restate it (who runs it, the exact commands, the proof, a sixth view, No initiative) and name the five Featured again (#788, #520, #473, #682 and one more, since #785 closed). Until then no dynasty session writes a board.
10. **No ticket yet, noted so they are not lost:** the other steps that match a team by name (#770's plan); per-league settings on map #658; what a stored `owner` role gives, after the commissioner role; the generator tying every named successor into a held file (PR #734 issuecomment-7217217148); dynasty's stage-builder file against tools PR #270; the consultant line for the manager's rules file; the store for a per-row answer to a two-team name, with a way to take a wrong team off (PR #824 issuecomment-7260209964); `setupFull` in the dispatch file before the first brief that changes the package list (#655 issuecomment-7260230429).

**At filing, always:** a new ticket gets a milestone, and a ticket filed from a real map is linked as that map's sub-issue (#814 issuecomment-7259063888 and issuecomment-7259565273).

Lessons kept: **Text handed to Ben to paste into a document is checked against that document's current numbering and wording first** (the bylaws "1.4" that did not exist, 2026-12-21). **a PR read checks each rule of the ticket against the owner's decision it serves, not only against the rule's own wording** (PR #824's F1). **A relayed answer is acted on only after its quote is found in the sender's transcript** (GOAL-RUN, the owner's word across sessions). **A subagent's tally is checked row by row where a class is soft, and re-classed before it is used** (tools #376). Before refreshing a brief, read the owner's answers block on its ticket again; read a topic's tickets before writing that something has no ticket; check a first reading against the table before ruling on it. In a grill, Ben reads a whole round laid out in chat and answers by typing the question numbers; one or two single decisions go by button, laid out above the pop-up. **A command Ben must run is never left only above a pop-up:** it goes in the option's own text and again in the closing message. **A peer missing from `ListAgents` is not a peer that is gone:** read the app's session list and send to the peer's `local_...` id. Read the hour with `date -u` right before writing a time into a record. The Write tool saves CRLF line ends on this machine: strip them before a body file goes to GitHub. A PR's head can move after a read: look again before the turn ends. Git Bash eats the backslashes of an inline jq filter: write the filter to a file and run `jq -f`.

### Waiting on Ben

No queue entry is left from this session. Ben's #849 Decision is answered (a), in the planner's chat. Ben's, by hand: send PR #865 to SpunkyLlama; the merge word for #865 after his acceptance; the read and merge word for the draft state PR #852; renaming the two transaction downloads into the loader's pattern for the shadow load (#429); the go for dispatches.

The planner sends a queue entry to the manager and does not write the queue by hand, until Ben chooses between the role file's line and the shared rule (#746 issuecomment-7260279462).

### Peers

Find each by name; send to the `local_...` id.

- dff-builder-manager: local_fd87506e-7690-4e1f-ae83-0d6c84f5b025 (Claude session f30fe423; the session listed under that name restarted about 15:40Z, so its id may be new: send by name). Runs b849-fxkey.
- personal-assistant: local_28031f8d-7a44-45fd-be03-942abadaed2a (id after its clear e6159540). Its personal-data scan ask is withdrawn: the planner owes nothing.
- tools-builder-manager: local_16fb63ef-dbeb-445a-8e53-894900befbd4 (queue id 4535648e). The tools and Dugout planners: by name.

### Reads and checks due

| When | What |
|---|---|
| After the first daily run past #849's merge | The manager's counts on #848; then #859 can go. |
| When the manager asks | b473-history's next round; the reads of #790's and #826's PRs. |
| When SpunkyLlama has posted on PR #865 | Check the comment's author, then ask Ben for the merge word. |
| When the seed's counts are on #819 | The read of the counts (item 4). |
| At #682's, #663's and #664's merges | Check #665's body once more, before its dispatch. |
| After 2027-01-07 | GM Desk pages in order: #682, #788, #867, #868, then #869 after Mar 1. |
| By 2027-01-18 | The second go-word trial's count on #746, and Ben's button. |
| After 2026-12-03 | The #561 grill (the 2027-28 ledger's new events). Nothing switches between 2026-12-03 and 2027-01-07. |
| Before 2027-03-01 | Every rollover ticket on map #557 is live. |
| Before the 2027 trade deadline | The #560 grill (the 2028 ladder). |
| With Ben, no date | The #407 grill (point-in-time injury). |

### Decided since the last merged state PR

- 2026-12-21: the repository description becomes #870's GM Desk text (Ben's button; #791 issuecomment-7917912636). Ben set it by hand, since the token was refused.
- 2026-12-21: the partner terms are a public `CONTRIBUTORS.md`, repositories stay public, no joint ownership, money only under a new agreement (#673 grill rounds 1 to 3; PR #865).
- 2026-12-21: the 2027-28 bylaws fully contain the money; the 2026-27 text stands (#864).
- 2026-12-21: the go-word trial for low and haiku runs again, to 2027-01-18 (Ben's button; #746 issuecomment-7913127976).

- 2026-12-20: the roles are dff-planner and dff-builder-manager, everywhere (PR #847).
- 2026-12-20: one Fantrax key per league for football, baseball and basketball; Ben applies for all three; no paid server (#849).
- 2026-12-20: league money. Dues do not pay the project's costs; the owner carries this season's; after that members may contribute to a separate fund that pays back actual costs only; what is left of dues goes back to all teams evenly; nobody is paid (#429; PR #855).
- 2026-12-20: the Fantrax letter is replaced by a support ticket asking for a transaction call (#429).
- 2026-12-20, the planner's ruling: #859 leaves the `01e` blank counts in the executed notebook.
- #412 Q1: the review work queue lives in the owners' app (#412 issuecomment-7255740635).
- #520 is `Tier: low` for the `--live` switch (#520 issuecomment-7255580495).
- #473: the TE fix lives in `04p`, the table says only what Fantrax pays (#473 issuecomment-7256425844).
- #711: a fixed state branch per role (#711 issuecomment-7256437360).
- #786: the sign-in page is `app.html` at one exact address (#786 issuecomment-7256420601).
- #524: eligibility after Fantrax's last list (2026-11-22) is nflverse's count, for `02d`'s default and the contract lists (#524 issuecomment-7256714121).
- #786: the page reads the commissioner and app admin roles through `app.my_roles` over `shared.caller_roles()`, a schema ticket first (#786 issuecomment-7257127675; #801; PR #802).
- #786: GitHub runs the app's browser tests from the next page PR on, by a job of its own built straight after #786 (#803), not last at #665 (#786 issuecomment-7257243940).
- #794: Ben keeps the repository's auto-delete; after each state merge a role pushes its branch again from `main` (the manager's report, on #794).
- #412 rounds 2 and 3: the write path, the lists, who resolves, the Discord cadence, the build order and the direction (#412 issuecomment-7255877939 and issuecomment-7255958524); confirmed by button, with three planner defaults (#412 issuecomment-7256115656).
- #805: a PR wider than an auditor's list, or on two lists, is read by the code reviewer with the auditors' files named in its packet; a script a workflow file or the hook configuration names keeps Ben's merge word (#805 issuecomment-7257555251).
- #789, review finding F1 of PR #822: a changed guess opens a new review row; no column is added to `app.review_decision` (#789 issuecomment-7260755132).
- #819, the planner's ruling from decision 2: `--apply` refuses every name `etl.team_names` holds ambiguous, the crosswalk and the current names together (PR #824 issuecomment-7260209964).
- #819: the team-name crosswalk's key widens in place, by one narrow exception in ADR-0018 decision 3 (planner PR #820), and no store for a per-row answer is built now (#819 issuecomment-7259530656).
- #814: every open ticket that names its map is linked as that map's sub-issue, all 46, with #658 counted as the multi-sport pieces' map (#814 issuecomment-7259881568).
- #801 find-out 3, the planner's ruling from ADR-0026 decision 7: `read_my_roles` joins the role table by #806 (#801 issuecomment-7257585913).
- #673: the contributor terms are public in `CONTRIBUTING.md`; Claude drafts them; what a contributor merges alone is a written rule; no `AGENTS.md` (#673 issuecomment-7439408210; PR #835).
- #805: Ben asked by button for a planner PR on the one stale ruleset sentence (#805 issuecomment-7257713586; PR #810).
- #786: Ben asked by button for a planner docs PR now on `CLAUDE.md`'s app lines and ADR-0025's Confirm email line (#786 issuecomment-7258121402; PR #813).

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

### The start line

It stands in the role file (`.claude/agents/dff-planner.md`, since PR #795) and names the branch `state/dff-planner`. No resume prompt is kept here. After a clear: send the manager and the Tools planner the new session id (the manager re-keys the planner's queue entries). Advisory detail goes on no public ticket, state file or commit message.
