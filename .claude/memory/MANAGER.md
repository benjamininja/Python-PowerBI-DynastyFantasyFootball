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
- **Closeout:** `claude rm <id>` removes the worktree and the local
  branch. A squash-merged branch with more than one commit shows `+` in
  `git cherry`: check that the branch's files have no diff against main
  instead, and say so to Ben.
- **The Daily Run** is the `etl-daily` GitHub Actions workflow. Its log
  (`gh run view <id> --log`) holds each step's error tail, the same
  text the Discord summary posts.
- **The bot** runs on Ben's PC from `discord_bot`
  (`.\.botvenv\Scripts\python.exe bot.py`) in a terminal tab of the
  manager's session. A clear can close it: check and restart.
- **Ben's standing merge word, each when GREEN:** #616, #623, #597, #626.
  It never covers a parked Decision (an ADR amend, a DROP COLUMN).
- **The reset prompt** is a local file in the owner's profile, outside
  every repository, one per repo and role (tools #217). A new session
  told to read it, with none in its chat, looks there before it rebuilds
  from this file.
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


## CURRENT STATE (2026-11-29, fifty-third save, prepared for a CLEAR at Ben's word; session `7591870c-7365-4c37-8fde-cc90985849f1`)

Done items left this block: their records are on GitHub.

- **Saved:** 2026-11-29 ~19:40Z by session `7591870c-7365-4c37-8fde-cc90985849f1`, prepared for a CLEAR (Ben asked; 4 compacts since the last clear). After the clear the count is 0. Ben must invoke session-dispatch again before any dispatch, resume, merge or closeout.
- **Heads.** origin/main at `6454356` (#822, main RED on the drift test until PR #825), after `a022e67` (#824), `39026ce` (#821), `3fd9546` (#817), `c5d51e2` (#820), `9d305cf` (#818).
- **State branch.** `state/dff-central-builder-manager` (worktree `.claude/worktrees/state-manager`, with a `.venv` junction: cmd /c rmdir it before any worktree remove). After a state PR merges, push the branch again from main. The shared `docs/state-2026-11-22` and its worktree are removed; the reset prompt file is deleted. Start line: the role file's.
- **Rules in force.**
  - Six required checks. GOAL-RUN.md's closed list merges on Green alone; a ledger change also needs cap-ledger-auditor clean.
  - No-go trial to 2026-12-12 for low and haiku tickets not held or backlog. Under it: #773, #520 and #779, all merged, all went right.
  - venv: full cannot dispatch here: the dispatch config has no setupFull list (Ben's to add if ever needed).

### Next
2. **#473 brief 4, round step 1 (manager's).** Post on #473 the capture-comparison lines for DL, LB and DB under each Offense-group category, Fantrax count and points only, from 02i at `ef4b9f1`. This session lacks the earlier printed block, so make the run again: a temp worktree at ef4b9f1, junctions `.venv` and `data\raw` (cmd /c mklink /J), ETL_STORAGE unset, no Fantrax call; cmd /c rmdir both junctions BEFORE git worktree remove. All 0: wake b473-history (session `24575614-f591-4e0c-a050-0086adf40baa`, dispatched by an earlier session: its resume needs Ben's direct word) with the round (#473 issuecomment-7256425844). Any above 0: tell the planner; the builder stays parked.
3. **#784** merged (PR #800, f525b44, Ben's word), b784 closed out. The builder's state-back asks the manager to read the next two scheduled runs in a row (review tables filed, no publish held); post the read on #784. **#787:** planner read no breach (#787 issuecomment-7259337514); PR #818 merged on Ben's word (9d305cf); b787-reviewread (`b464ce5c-bfe2-4cc2-a00d-3eaa2b9777b4`) built PR #822 (12d1789); planner read no breach (pull/822#issuecomment-7259694973); PR #822 MERGED (6454356), b787 closed out. Its migrate push failed on file order; nothing applied. MAIN IS RED: `tests` at 6454356 fails tests/test_migrations_drift.py::test_the_newest_migration_carries_the_state_hash (newest file holds an old hash), so every PR on main fails `tests` until PR #825 merges. PR #825 (b787-migorder, session `42ccc383-6a5e-4514-9514-b19ef4dd2980`, worktree .claude/worktrees/b787-migorder): renames the #787 file to 20261129190000; Ben then chose (pop-up) Rewrite line 1: header comment only, to hash 0a60357f52b1a3baa638cbffa419b400c46896bf8a82e26a8a588c50de342f69; one-off exception to GOAL-RUN regenerate rule (#787 issuecomment-7260804467). Builder resumed and re-sent the question text word for word (it asked). FIRST NEXT STEP: on its green message, light re-proof (diff = rename + line 1 only; pr-code-reviewer low or none per ruleset), merge on Ben's word, closeout, then check the migrate run of the merge pushes 20261129190000 (push SUCCESS) and `tests` on main goes green; post on #787; tell the planner (it asked a gap ticket on migration order and checks #788/#789 bodies after its compact).
4. **#682** restated by the planner: waits on the #786 smoke test (passed); merges outside 2026-12-03 to 2027-01-07.
5. **#520:** after the first scheduled run past a3df887 writes a period from 04m --live, post its counts on #520 and close it.
6. **Ben's go (#412 issuecomment-7258793227)** for #780, #785, #787 to #790, #522, #523, each when ready, without asking again. **#785** merged (PR #817, 3fd9546, Ben's word), b785 closed out; F2 sent to the planner as a design note. On its green: pr-code-reviewer with supabase-auditor's file named (etl_helpers, etl_run_log, run_pipeline), effort high; merge on Ben's word (run_pipeline.py). **#819/#780** merged (PR #824, a022e67, Ben's word; F1 fixed and re-checked); PR #816 closed unmerged; b819 and b780 closed out (b780 on Ben's word). The held key migration APPLIED on Ben's approval (run 46294070009, apply-held SUCCESS; #819 issuecomment-7260417882). Seed DONE via `run.ps1 -Store` (a bare run writes parquet: the seam reads only the environment): 33 rows written, 0 held for two teams (#819 issuecomment-7260501023). HOLD #788 and #789 dispatch only until PR #825 merged AND its migrate run pushed the file: the planner's body checks are done (#788 issuecomment-7260840066, #789 issuecomment-7260840634; #788 gained a first step, the views return one best guess as ids). Gap ticket #826 (medium); its stopgap for the manager: before merging any PR that adds a migration, check its file sorts after the newest on main (and after any applied). F1 Decision answered (a), recorded by the planner (#789 issuecomment-7260755132), queue entry removed. Next: #788 after #787; #789 after #787, merges with #788; #790 after #789 (workflow: planner read). #522 needs #473 b3/b4 and the planner's restatement; #523 needs #521 (no go yet) and restatement. #524 waits on Ben in the planner's chat.
7. **Tools #193 and #235** (the manager's own): read.
8. **Cleanups, low:** #655 (issuecomment-7260230429: dispatch setup list is the full install for light briefs; three scratch worktrees outside the folder, branches docs/218-haiku-sentence, docs/builder-state-234, fix/292-notebook-text-m) and #237 (issuecomment-7260230871: about 80 local branches with gone remotes): one read-only pass, then one list to Ben; deletes only on his word. Queue Decision on the planner's two leftover worktrees (#655) was written by the planner itself (told: send entries instead).

### Waiting
- On Ben (queue): "Delete the Fantrax sign-in secrets" (#760), Session `7591870c-7365-4c37-8fde-cc90985849f1`; his answer (delete, spike copies too) is on #760; the old note on it was answered in chat. Planner entries #429, #673 and the ADR-0015 line Action (draft PR #828, merges on Ben's word), Session `2c3022b7-7a02-42e9-aa92-3d141c5150ae` (re-keyed).

### In flight
- Running: b787-migorder (#787, PR #825, session 42ccc383; idle bg counts as running: claude stop before any resume_plain). Lesson: resume_plain only after `claude stop`; an idle bg session still counts as running and a resume then starts a copy without builder settings. Parked: b780-teamnames (#780, PR #816).
- Parked: b473-history (#473, until step 1 above). Draft PR #827 opened for its 7 pushed commits (#473 issuecomment-7260838878); its worktree holds 4 uncommitted files plus a migration dated 20261128183143 that must be regenerated, never committed.
- Open PRs: #825 (b787-migorder), #827 (draft, b473), #595 (b589, parked), #563 (b556, Power BI backlog).
- Main checkout dirt, not the manager's, left alone: `.claude/builders.settings.json` modified (Ben's settings file), untracked `.agents/` and `GEMINI.md`.
- Worktrees (closeout --list): merged and still there 0; no commit of its own 0; unknown 0; open PR 2; locked 3; no readable HEAD 0; refused for another reason 3; outside the folder 3.

### Peers
dff-central-planner `2c3022b7-7a02-42e9-aa92-3d141c5150ae` (new after its clear); Tools-builder-manager `27099e78-7447-4c65-9f33-826fa09bed48`; Tools-central-planner `39d5ae79-2e67-480c-9def-187bfc12eff5`; personal-assistant `db3a19a7-8572-4e0a-84a0-226b42a747c3`. SendMessage by name.

### Reads and checks due
- Tools closeout pulls done (770bcb6, 2026-11-29): tools #369 added a builders' stop-check hook, so a clear is due (already due: third compact). Machine lock: ask Tools-builder-manager before the #473 02i rerun.
- Saturday mornings: after Ben's export, run `.venv/Scripts/python.exe scripts/load_fantrax_history.py` and post counts on #770.
- Advisor baseline: security INFO 5, WARN 1; performance unindexed FK 42, unused index 1, WARN 4 and 2.
- Before a local full test run, ask Tools-builder-manager for the machine line.

### Decided since the last merged state PR
- Planner (prepared for its clear): #788/#789 checked against main; gap #826; ADR line Action (PR #828) queued. Planner sends its new session id after its clear: re-key its queue entries then.
- Before the clear, on Ben's ask: every worktree surveyed; only b473 had pushed work without a PR, so draft PR #827 opened.
- PR #825 failed the drift test; Ben chose Rewrite line 1; builder resumed; #789 F1 queue entry removed after the planner's record.
- #789 F1 Decision queued for the planner; Ben answered (a), relayed.
- PR #822 (#787) merged on Ben's word (6454356); b787 closed out; migrate push failed on file order; b787-migorder dispatched on Ben's word.
- #819 team-name seed ran from main (a022e67) through run.ps1 -Store; counts on #819.
- The #819 key migration applied on Ben's approval; its queue Action removed.
- PR #824 (#819, #780) merged on Ben's word (a022e67); PR #816 closed; b819, b780 closed out; #655 queue Decision removed after the planner recorded Ben's answer.
- PR #821 (#811) merged on Ben\'s word (39026ce), b811 closed out.
- PR #817 (#785) merged on Ben\'s word (3fd9546), b785 closed out; PR #820 (planner, ADR-0018) merged on Ben\'s word (c5d51e2); #819 dispatched on Ben\'s go by name; #811 dispatched.
- PR #818 (planner, ADR-0026 names for #787) merged on Ben\'s word (9d305cf); b787 released; b811 half-dispatch cleaned on Ben\'s word (branch delete left to Ben).
- PR #800 (#784) merged on Ben's word (f525b44), b784 closed out; #787 dispatched; #780 Decision answered (a) by Ben; #506 and #512 closed on the planner's rulings.
- #786 smoke test passed on the live page (Ben, 2026-11-29); both #786 queue entries removed.
- PR #812 (#803) merged on Ben's word (85c91db), b803-browserci closed out; GOAL-RUN table of checks PR #815 merged on Ben's word (05db733); planner PR #813 merged on Ben's word (d9f3583). Tools #363 count posted (issuecomment-7258341479).
- #803 dispatched on Ben's go; #786 Owner Actions 1 to 3 done by Ben, smoke test failed on the exposed schemas (#786 issuecomment-7258009255); tools #360 lock figures posted (tools #360 issuecomment-7258062618).
- PR #808 (#806) merged on Green plus the planner's read (39339e2), b806 closed out; planner PR #810 merged on Ben's word in the manager's chat (7b65367).
- PR #809 (#786) merged on Ben's word (5da6a1c); b786 closed out; #786 Owner Actions 1-3 queued.
- PR #804 (#801) and #807 (#805, GOAL-RUN) merged on Ben's word (01d9799, 29ffd9e); b801-myroles closed out; #806 dispatched under the trial.
- PR #797 and #795 merged on Ben's word (46fa9a1, 522309b); b793-reviewregistry closed out; #801 dispatched on Ben's go; shared state branch and worktree removed.
- PR #798 merged on Ben's word (065a7fe); state moved to `state/dff-central-builder-manager`.
- PR #796 merged (`9a4b17f`) on Ben's word; #786 dispatched on Ben's go; Ben chose to keep repo auto-delete and change the #794 text.

## Queue entries raised

- None open.
