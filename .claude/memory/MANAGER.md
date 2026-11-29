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


## CURRENT STATE (2026-11-29, fifty-first save, after Ben's fourth compact: a CLEAR is due at the next boundary; session `7591870c-7365-4c37-8fde-cc90985849f1`)

Done items left this block: their records are on GitHub.

- **Saved:** 2026-11-29 ~19:15Z by session `7591870c-7365-4c37-8fde-cc90985849f1`. Compacts since the last clear: 4 (Ben chose a fourth); the next boundary MUST be a clear. session-dispatch stays armed through a compact; after a clear Ben invokes it again.
- **Boundary due.** Tools PRs #326 (owner-queue mod), #338 (session-dispatch 0.7.1) and #341 (session-rules) changed since this session started: by session-rules the next boundary should be a clear. Ben chose a compact again; the clear is due at the next boundary after this one. Tools PR #211 (git-guardrails hook, e9270b6) also moved a hook. Tools #348 (owner-queue mod, 7bbe295) also changed.
- **Heads.** origin/main at `a022e67` (#824), after `39026ce` (#821), `3fd9546` (#817), `c5d51e2` (#820, planner ADR-0018 key widening), `9d305cf` (#818), `f525b44` (#800), `05db733` (#815), `85c91db` (#812), `d9f3583` (#813), `7b65367` (#810), `39339e2` (#808), `5da6a1c` (#809), `29ffd9e` (#807), `01d9799` (#804), `7003d2a` (#802), `e268aa3` (#799), `522309b` (#795), `46fa9a1` (#797), `065a7fe` (#798), `9a4b17f` (#796), `a3df887` (#782), `0cd55ad` (#783), `75c8fad` (#792), `aa9c37d` (#634).
- **State branch.** `state/dff-central-builder-manager` (worktree `.claude/worktrees/state-manager`, with a `.venv` junction: cmd /c rmdir it before any worktree remove). After a state PR merges, push the branch again from main. The shared `docs/state-2026-11-22` and its worktree are removed; the reset prompt file is deleted. Start line: the role file's.
- **Rules in force.**
  - Six required checks. GOAL-RUN.md's closed list merges on Green alone; a ledger change also needs cap-ledger-auditor clean.
  - No-go trial to 2026-12-12 for low and haiku tickets not held or backlog. Under it: #773, #520 and #779, all merged, all went right.
  - venv: full cannot dispatch here: the dispatch config has no setupFull list (Ben's to add if ever needed).

### Next
1. **#786** live proof done: smoke test passed after the exposed-schema save (#786 issuecomment-7258588348); planner told #682 is unblocked.
2. **#473 brief 4, round step 1 (manager's).** Post on #473 the capture-comparison lines for DL, LB and DB under each Offense-group category, Fantrax count and points only, from 02i at `ef4b9f1`. This session lacks the earlier printed block, so make the run again: a temp worktree at ef4b9f1, junctions `.venv` and `data\raw` (cmd /c mklink /J), ETL_STORAGE unset, no Fantrax call; cmd /c rmdir both junctions BEFORE git worktree remove. All 0: wake b473-history (session `24575614-f591-4e0c-a050-0086adf40baa`, dispatched by an earlier session: its resume needs Ben's direct word) with the round (#473 issuecomment-7256425844). Any above 0: tell the planner; the builder stays parked.
3. **#784** merged (PR #800, f525b44, Ben's word), b784 closed out. The builder's state-back asks the manager to read the next two scheduled runs in a row (review tables filed, no publish held); post the read on #784. **#787:** planner read no breach (#787 issuecomment-7259337514); PR #818 merged on Ben's word (9d305cf); b787-reviewread (`b464ce5c-bfe2-4cc2-a00d-3eaa2b9777b4`) built PR #822 (12d1789); planner read no breach (pull/822#issuecomment-7259694973); PR #822 MERGED on Ben's word (6454356), b787 closed out, F1-F3 advisories sent to the planner for #789 (pull/822#issuecomment-7260576599). Its migrate run FAILED at push (run 46296090418): file 20261129172939 sorts before #819's applied 20261129173943; nothing applied (#787 issuecomment-7260646773). On Ben's word b787-migorder dispatched at low (session `42ccc383-6a5e-4514-9514-b19ef4dd2980`) to git mv it to 20261129190000. On its green: light re-proof (rename only), merge on Ben's word, then check the migrate run of the merge pushes it; tell the planner (gap ticket asked: CI cannot see migration order vs the real project).
4. **#811** merged (PR #821, 39026ce, Ben's word), b811 closed out. **#682** restated by the planner: waits on the #786 smoke test passing; merges outside 2026-12-03 to 2027-01-07.
5. **#520:** after the first scheduled run past a3df887 writes a period from 04m --live, post its counts on #520 and close it.
6. **Ben's go (#412 issuecomment-7258793227)** for #780, #785, #787 to #790, #522, #523, each when ready, without asking again. **#785** merged (PR #817, 3fd9546, Ben's word), b785 closed out; F2 sent to the planner as a design note. On its green: pr-code-reviewer with supabase-auditor's file named (etl_helpers, etl_run_log, run_pipeline), effort high; merge on Ben's word (run_pipeline.py). **#819/#780** merged (PR #824, a022e67, Ben's word; F1 fixed and re-checked); PR #816 closed unmerged; b819 and b780 closed out (b780 on Ben's word). The held key migration APPLIED on Ben's approval (run 46294070009, apply-held SUCCESS; #819 issuecomment-7260417882). Seed DONE via `run.ps1 -Store` (a bare run writes parquet: the seam reads only the environment): 33 rows written, 0 held for two teams (#819 issuecomment-7260501023). HOLD #788 and #789 dispatch: planner's F1 Decision (#789 issuecomment-7260627546) queued; Ben answered (a) New row in chat, relayed word for word to the planner; remove the queue entry once the planner records it on #789. Next: #788 after #787; #789 after #787, merges with #788; #790 after #789 (workflow: planner read). #522 needs #473 b3/b4 and the planner's restatement; #523 needs #521 (no go yet) and restatement. #524 waits on Ben in the planner's chat.
7. **Tools #193 and #235** (the manager's own): read.
8. **Cleanups, low:** #655 (issuecomment-7260230429: dispatch setup list is the full install for light briefs; three scratch worktrees outside the folder, branches docs/218-haiku-sentence, docs/builder-state-234, fix/292-notebook-text-m) and #237 (issuecomment-7260230871: about 80 local branches with gone remotes): one read-only pass, then one list to Ben; deletes only on his word. Queue Decision on the planner's two leftover worktrees (#655) was written by the planner itself (told: send entries instead).

### Waiting
- On Ben (queue): "Delete the Fantrax sign-in secrets" (#760), Session `7591870c-7365-4c37-8fde-cc90985849f1`; his answer (delete, spike copies too) is on #760; the old note on it was answered in chat. Planner entries #429 and #673, Session `2c3022b7-7a02-42e9-aa92-3d141c5150ae` (re-keyed).

### In flight
- Running: b787-migorder (#787 migration rename, session 42ccc383). Lesson: resume_plain only after `claude stop`; an idle bg session still counts as running and a resume then starts a copy without builder settings. Parked: b780-teamnames (#780, PR #816).
- Parked: b473-history (#473, until step 1 above).
- Open PRs: #595 (b589, parked), #563 (b556, Power BI backlog).
- Worktrees (closeout --list): merged and still there 0; no commit of its own 0; unknown 0; open PR 2; locked 3; no readable HEAD 0; refused for another reason 3; outside the folder 3.

### Peers
dff-central-planner `2c3022b7-7a02-42e9-aa92-3d141c5150ae` (new after its clear); Tools-builder-manager `27099e78-7447-4c65-9f33-826fa09bed48`; Tools-central-planner `39d5ae79-2e67-480c-9def-187bfc12eff5`; personal-assistant `db3a19a7-8572-4e0a-84a0-226b42a747c3`. SendMessage by name.

### Reads and checks due
- Tools closeout pulls done (770bcb6, 2026-11-29): tools #369 added a builders' stop-check hook, so a clear is due (already due: third compact). Machine lock: ask Tools-builder-manager before the #473 02i rerun.
- Saturday mornings: after Ben's export, run `.venv/Scripts/python.exe scripts/load_fantrax_history.py` and post counts on #770.
- Advisor baseline: security INFO 5, WARN 1; performance unindexed FK 42, unused index 1, WARN 4 and 2.
- Before a local full test run, ask Tools-builder-manager for the machine line.

### Decided since the last merged state PR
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
