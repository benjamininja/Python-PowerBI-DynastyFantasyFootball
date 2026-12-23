# MANAGER — the builder manager's state

The dynasty builder manager's working copy of its state. It links to
the record on GitHub and does not replace it. **Only the newest state is
kept here.** Every earlier block is in this file's git history:
`git log -p -- .claude/memory/MANAGER.md` (trimmed 2026-11-22 on the
owner's button; the last long version is at commit `995f0cf`).

Read order at a start: the role file's list, then this file, then the
main checkout's `NEEDS-OWNER.md` (the one copy the owner's pane reads).

## Standing facts

- **Paths.** Repo root `C:\source\Github\Python-PowerBI-DynastyFantasyFootball`
  (since the tools #235 move; any OneDrive path is stale). Tools repo
  `C:\source\Github\skills-plugins-hooks-agents`. The dispatch script is
  in the session-dispatch plugin's `scripts/` folder.
- **session-dispatch** must be typed by Ben in each session before any
  dispatch, merge, resume or closeout.
- **Merge (since PRs #694 and #703):** one read of
  `gh pr view <n> --json mergeStateStatus,statusCheckRollup`. Every check
  SUCCESS with no conflict is Green. Post a short Green note on the PR,
  merge squash pinned with `--match-head-commit`, then `git pull
  --ff-only` and read CI on main's new commit. `scripts/reproof.py` is
  only for chasing a failure CI shows; its review-finding lines hold row
  keys, so post counts only.
- **Dispatch from PowerShell without `2>&1`:** Windows PowerShell 5.1
  turns git's stderr into a stopping error, and the script fails after
  making the worktree. A re-run reuses the worktree.
- **Closeout:** the plugin's `scripts/closeout.py`, a dry run and then
  `--apply`, removes the worktree and the branch. `claude rm <id>` comes
  only after it printed `removed`.
- **The Daily Run** is the `etl-daily` GitHub Actions workflow. Its log
  (`gh run view <id> --log`) holds each step's error tail, the same
  text the Discord summary posts.
- **The bot** is in planned downtime (#875): it is not restarted after a
  clear.
- **A commit message or PR text never says `fix #N` or `close #N` for a
  ticket that stays open,** not even after `does not`: GitHub closes it
  at the merge (#848, 2026-12-20).
- **The queue is edited with the owner-queue command line** (add, remove,
  prune), never by hand for a whole entry. A pane Note is recorded on the
  entry's ticket word for word before the entry is removed.
- **A pane Note is not approval,** even when its words approve. Bring it
  to Ben by button in chat, then act. A tick is not approval of a merge
  either: an entry that asks for a merge is a Decision, so the pane
  writes an Answer, and it never offers the tick as a way to approve.
- **An owner's settings edit** is made by Ben in the main checkout. On
  his word the manager copies the file unchanged to a branch and a PR.
  After that PR merges, restore the main checkout's copy and pull at
  once: git refuses a pull over the same edit left uncommitted.

## Current

**Saved:** 2026-12-23, session `82eb99ed-e641-40be-b013-27ab831e1784`. Prepared for a clear at the context limit; no compact since the last clear. Current block: 110 lines, 15370 bytes. Read list: about 200,600 bytes, not re-measured (item 12). To write here, a session started in the main checkout first enters this worktree with `EnterWorktree` (a hook refuses it otherwise; Ben, by button, 2026-12-23) and leaves it with keep. After a clear Ben types `session-dispatch` again before any dispatch, merge, resume or closeout.

### Next (in order)

1. **After the clear Ben types `session-dispatch` again** before any dispatch, merge, resume or closeout. A message to a builder from the new session, and its closeout, need Ben's direct word again.
2. **PR #888** (#876, medium) at `59653ef`: Green on one read, F1 and F2 closed (PR #888 issuecomment-7998572703). **Next: the planner's read of `3f1c3f7..59653ef`**, which it does first after its own clear, posted on the PR: does the one-sentence ADR-0008 amendment stay, and does the digest of a raising run fit #876. With no breach, read Green and `main` again, post the Green note, then ask Ben by button for the merge and the closeout of `b876-notify` in one question (a workflow runs `scripts/run_pipeline.py` and the PR amends two ADRs). Name advisories A1 to A3 beside it. After its closeout run the branch sweep: its dry run names `worktree-b876-notify` and `worktree-b568-snapshot`.
3. **`main` at `385f7ca`** (PR #889's merge): `migrate` and `pii-scan` green, `tests` still running at the save. Read it before any merge; red means a revert PR and an Action for Ben. The first Daily Run after it files about 28 new `minor_contract` findings (99 to 126), as expected.
4. **#682's PR #887** at `2f7faa9`: reviewed twice, no blocking, five advisory (PR #887 issuecomment-7996060247); insert or update by key stands. F1 (two unnamed players) and F5 (the retry has no test) are advised before owners use the page. It goes to the app manager once that session runs; until then it is held here. Merge from 2027-01-08 (ADR-0026), on Ben's word, after `export_static.py --out _site` and the security review at the merging head.
5. **Lanes** (#884): the order of all work and each lane's first list are in #884 issuecomment-7998651855. The planner starts the etl and app managers after its own clear and says when they run. PR #888 stays here to its end. This manager keeps `lane:general` and `lane:docs`; it starts no `lane:etl` or `lane:app` ticket while those starts are imminent. Ben's word is needed to remove the merged worktrees `m884-goal-run` (this role's) and `p884-lanes` (the planner's own to clean).
6. **Small follow-ups for the planner:** the project memory still names DLF as a `03x` input (F1 of PR #893, issuecomment-7997049812). #568's allow rule for Ben's settings file is on #568 issuecomment-7996478874: Ben's own edit, not asked yet. The branch sweep waits: its dry run names `worktree-b876-notify`, whose builder is running.
7. **#851:** read the first scheduled `etl-daily` run on 3.15 (none had started by 15:36 UTC on 2026-12-23), post it on #851, close.
8. **The bot host's** Python and lock stay parked with #875 (owner-led); the token check of its first start is there too.
9. **Migrations:** until #826 is built, check that a migration sorts after the newest on `main` before its PR merges. #788, #789, #790, #867, #868 and #869 are the other lanes' (item 5).
10. **#522, #523** wait for the planner's restatement (no `Profile:` or `venv:` line); #523 also waits for #521. **#473 brief 4** waits for the planner's re-scope: the raw captures are gone. Its pushed commits are in draft PR #827.
11. **A state PR** from `state/dff-builder-manager`: none was ever opened, so Decided goes back to 2026-12-20. Open it at the next check-in with Ben and ask his merge word; Decided is emptied after it (the planner's ruling, #884 issuecomment-7998652745, finding 3). `scripts/run_pipeline.py` has one builder at a time: after PR #888 comes #413, then #879 (#413 issuecomment-7998652743). #93 brief 4 waits until February with #875.
12. **The read list is over its budget** (tools #390): `RESUME.md` is 149,131 bytes of history from October, `GOAL-RUN.md` about 32,000 against 20,000. Read only the head of `RESUME.md` at a start. **#633**, which removes it, is answered and held only until PR #887 merges. The planner's own PR takes `RESUME.md` and the #164 and #166 resolutions off the start read list (#884 issuecomment-7998652745).

### Waiting

- **On Ben:** nothing. The queue file has no entry.
- **On the planner:** the read of PR #888's last change (item 2).
- **On a builder:** nothing.
- Two lines on VS Code in Ben's private `preferences.md` were offered for a commit and not answered; do not press.

### In flight

- Builders, both dispatched by earlier sessions on 2026-12-23; a message or a closeout from another session needs Ben's direct word.
  - `b876-notify` (#876, medium), session `8d37fa3b-a4c3-4d73-a000-a009ac12bbfb`, base `435ad2f`; it has reported Green and waits.
  - `b682-choices` (#682, medium), session `d4165d17-4594-4017-97ce-ebf3d92a1e7a`, base `bcd8569`.
- Open PRs: #888 (`59653ef`, item 2); #887 (`2f7faa9`, item 4); #865 (draft, planner, #673); #827 (draft, #473, parked); #563 (#556, Power BI backlog).
- The manager's own worktree `m884-goal-run` (branch `docs/lanes-goal-run`, PR #890, merged), with a light `.venv`.
- Background tasks: none.

### The ground, read 2026-12-23

- `main` is at `385f7ca` (item 3); the main checkout is level with it and clean. The go-word trial is in force to 2027-01-18 (low and haiku, not held).
- `etl-daily` is green on 2026-12-21 and 2026-12-22, all three Chains. From `026f4a1` the workflows run on Python 3.15 and install from the lock. `02j` still needs `04p`, so a `fantrax_core` failure can hold `nflverse` again (#848).
- The main checkout's `.venv` is Python 3.15.3. In a light environment a notebook runs with `-m nbconvert`, not `-m jupyter nbconvert`.
- The Discord bot is in planned downtime; its host is chosen in February 2027 (#875).

### Peers

dff-planner (`local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`), tools-builder-manager (`28056c53-3643-4be2-8673-5809a4bad9ae`), tools-owner-queue-manager (`db1990f3-e59e-4b90-bdef-d5f634443d29`), tools-planner, dugout-standard-builder-manager, dugout-standard-planner, personal-assistant, recovery-and-research. Message them by name.

### Reads and checks due

- The first scheduled `etl-daily` run at or after `026f4a1` (#851), and the first at or after `6e69f87`: its `keepalive` job reads success in `gh run view <id> --json jobs`, posted on #93. A refusal of `GITHUB_TOKEN` parks. A red `keepalive` alone turns the run red though the data landed.
- The no-go dispatches of the second trial, for the planner's count on #746 by 2027-01-18: #859, merged with no finding, nothing wrong; #604, PR #881, merged with no finding, nothing wrong; #878, PR #883, merged with two advisories, nothing wrong; #408, PR #892, merged with no finding, nothing wrong; #589 (PR #893), #637 (PR #891) and #568 (PR #894), merged with no blocking finding, nothing wrong.
- The Saturday load of Ben's export, counts on #770 (carried, not re-checked).
- Advisor baseline (2026-11-29): security INFO 5, WARN 1; performance unindexed FK 42, unused index 1, WARN 4 and 2.
- count of worktrees, 2026-12-23: merged and still there 2; no commit of its own 0; unknown 0; open PR 2; locked 1; no readable HEAD 0; refused for another reason 2; outside the folder 0. count of loose branches: merged 2, the rest 0.
- The session-dispatch plugin's 0.9.0 (benjamininja/skills-plugins-hooks-agents#406) warns a role session at 215,000 and 250,000 tokens; builders started after its pull load it, the six running ones do not (told by tools-builder-manager, not checked).
- A script that imports a notebook module runs from the worktree it tests: the bootstrap puts the current folder's `notebooks/` first, so from the main checkout it loads the wrong modules.
- Before a local full test run: ask tools-builder-manager for the machine line.
- While a reviewer runs, the manager stays in its folder: moving into a worktree refuses the reviewers' shell (PR #889 issuecomment-7996059441).

### Decided since the last merged state PR

- 2026-12-23: PR #889 merged at `b8a02dd` on Ben's word, by button, as `385f7ca` (#524 closed), and `b524-minors` closed out on the same word (PR #889 issuecomment-7998541460).
- 2026-12-23: PR #888's F1 and F2 are closed after the re-check (PR #888 issuecomment-7998572703).
- 2026-12-23: merged on Ben's word: PR #890 as `07d9b49`, #886 as `ef58c55`, #891 as `187d42c` (#637), #893 as `626dc86` (#589, PR #595 closed), #894 as `34b1424` (#568); `b637-docs`, `b589-dlfin` and `b568-snapshot` closed out.
- 2026-12-23: Ben, by button: message both builders (PR #888 issuecomment-7997864792); merge PR #890 then #886 (PR #890 issuecomment-7997864840); merge PR #891, #893, #894 and close out their builders (PR #891 issuecomment-7997864804).
- 2026-12-23: PR #889's P1 is upheld as blocking, a change of the manager's own earlier reading (PR #889 issuecomment-7997120176).
- 2026-12-23: PR #888's F1 and F2 are upheld as blocking: they break #876's decision, though the ruleset's list does not name a missed post (PR #888 issuecomment-7997094935).
- 2026-12-23: N1 on PR #889 is upheld as blocking; a replay stands in for the shadow rebuild, with its limits named (the manager's rulings, PR #889 issuecomment-7996758596).
- 2026-12-23: PR #892 merged at `0b8658b` on Ben's word, as `44d87f0` (#408 closed), and `b408-adrline` closed out (PR #892 issuecomment-7996536629).
- 2026-12-23: this session may message the builders of #876 and #524 (Ben, by button, #876 issuecomment-7996335386).
- 2026-12-23: PR #887's insert or update by key stands in place of an upsert (the manager's ruling, PR #887 issuecomment-7996060247).
- 2026-12-23: the planner ruled #876's run before to be the latest `daily` run (PR #888 issuecomment-7995861427).
- 2026-12-23: PR #885 merged at `6b1be57` on Ben's word, as `6e69f87` (#93 brief 3), and `b93-keepalive` closed out on his word (PR #885 issuecomment-7995518475).
- 2026-12-23: PR #883 merged at `43d31a7` on Ben's word, as `bcd8569` (#878 closed), and `b878-lockfit` closed out on his word (PR #883 issuecomment-7994885603).
- 2026-12-23: #93 brief 3 and #524 dispatched on Ben's go, by button (#93 issuecomment-7994885500, #524 issuecomment-7994885515); #876 and #682 on the goes given earlier the same day.
- 2026-12-23: PR #880 merged at `aab2046` on Ben's word, as `435ad2f` (#823 closed), with the rare second digest accepted (by button, PR #880 issuecomment-7994497339); `b823-digest` closed out. #876 may start after it (by button, #876 issuecomment-7994498240).
- 2026-12-23: PR #881 merged as `2c0fd0e` (#604 closed) and PR #882 as `d90d154`, on Ben's word; `b604-bot-offline` and `m851-setupfull` closed out; #878 dispatched with no go, the second trial's third (#746).
- 2026-12-23: PR #881 and PR #882 may merge at `4987eb5` and `5fce308`; `b604-bot-offline` and `b823-digest` may be closed out, each after its own merge (Ben, by button, PR #881 issuecomment-7994073557).
- 2026-12-23: #682 may be built early, after PR #881 and #878; its merge still waits for 2027-01-07 (Ben, by button, #682 issuecomment-7994075137).
- 2026-12-23: Ben changed `setupFull` in `.claude/dispatch.json` by hand and said it is saved; PR #882 carries it.
- 2026-12-23: PR #874 merged at `6d7e9ee` on Ben's word, as `026f4a1`, and `b851-py315` closed out; #604 dispatched with no go, the second trial's second (#746).
- 2026-12-23: `b851-py315` may be closed out after the merge, confirmed in the closing session (Ben, by button, PR #874 issuecomment-7993540475).
- 2026-12-23: PR #874 may merge at `6d7e9ee` (Ben, by button, PR #874 issuecomment-7993312041).
- 2026-12-23: #823 dispatched on Ben's go, by button (#823 issuecomment-7993138080); #655 and #853 closed on the planner's reads.
- 2026-12-23: the branch sweep (`closeout.py --branches --apply`) runs at each closeout with no further word (Ben, by pane; #237, the comment of this day).
- 2026-12-23: the `01a` line of #851 is Ben's own hand (by button, #851 issuecomment-7992755725); #823 may be dispatched (by button, #823 issuecomment-7992754696).
- 2026-12-23: PR #873 merged at `860d0f5` on Ben's word, as `207ec3a` (#859 closed), and `b859-gaps` closed out on his word (PR #873 issuecomment-7992550272).
- 2026-12-23: #851's lock tool is uv, the manager runs it (Ben, by button, #851 issuecomment-7992138657).
- 2026-12-23: #851 dispatched on Ben's go (#851 issuecomment-7991565123); #859 with no go, the second trial's first (#746).
- 2026-12-23: #849 and #848 closed on Ben's word (#849 issuecomment-7991470497, #848 issuecomment-7991472116).
- 2026-12-21: PR #866 merged on Ben's word (by button) at `3e487ea`, as `dd52b39` (#849); the planner's F1 breach fixed first. #791 closed on the planner's done read; the repo description is Ben's by hand.
- 2026-12-21: PR #870 merged on Ben's word (by button) at `9386c4d`, as `d3d8b04` (#791). PR #866 (#849) green at `1caa128`, reviewed (no blocking, three advisories, issuecomment-7917161541); waits for the planner's read and its ruling on F1, then Ben's word.
- 2026-12-21: #849 guard tests become an allowlist, Ben's option (a) by button (#849 issuecomment-7916827970).
- 2026-12-21: PR #863 merged on Ben's word (by button) at `eadd175`, as `5ac464d` (#853).
- 2026-12-21: PR #862 merged on Ben's word at `9187c5b`, as `bc3e95c`: the go-word trial runs again to 2027-01-18 (#746 issuecomment-7913540208). #859 does not qualify (blocked by #848).
- 2026-12-21: #849's guard-test question queued for Ben as a Decision; #853's file list sent to the planner.
- 2026-12-21: the agreement queue entry is removed with no replacement (#673, grill rounds 1 to 3).
- 2026-12-21: the bylaws queue entry is removed; #864 (owner-led, 2027-28 bylaws) replaces it. Ben's Note recorded first, on his word (#429 issuecomment-7914563757).
- 2026-12-21: #849 dispatched on Ben's go (by button), medium.
- 2026-12-21: #853 dispatched on Ben's go (by button), low, before the trial was needed.
- 2026-12-21: PR #861 merged on Ben's word at `5e37971`, as `dd08000`.
- 2026-12-21: eight stale remote branches deleted on Ben's word (#237 issuecomment-7913197823).
- 2026-12-21: #848's fix held; the `nflverse` Chain is held by `02j`'s need on `04p` (#848 issuecomment-7912269697).
- 2026-12-20: #848 rewrites the published player file once, by the one-time script on the ticket (Ben, #848 issuecomment-7888697131).
- 2026-12-20: PR #856 merged on Ben's word at `205fa66`, as `916f4f8`.
- 2026-12-20: PR #847, the role rename, merged by the planner on Ben's word, as `cc43ec2`.
- 2026-12-20: PR #854 merged (`b640c12`), closing #850.
- 2026-12-20: Ben marked the old Fantrax sign-in secrets as deleted (#760 issuecomment-7888763634); not checked by an agent, which may not read the secrets list.
- 2026-12-20: the queue file is rebuilt. #429, #673 and #760 were each read first.
- 2026-12-20: #520's counts are posted (issuecomment-7889553378): `04m --live` wrote period 11, then 12.
- 2026-12-20: Ben sent the football and basketball key requests and the transaction-history request (#429 issuecomment-7889443916, issuecomment-7889182450).
