# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-25, about 16:10 UTC, by session `619482f7-915d-458f-b91f-73f89aeedd0e`, **prepared for a clear**, at about 300,000 tokens. It has not compacted since its start. Ben typed `session-dispatch` in this chat on 2026-12-25. Current block: 73 lines, 11,402 bytes; the read list: 53,112 bytes. Worktrees of this lane: `a485-idp-ranks`, `a788-review` and the state worktree.

**To save room at the start:** read this block before the rest of the list, not beside it. For the read list's #164 and #166, three comments hold the resolutions: #164 issuecomment-6127439903 with its amendment 6129008243, and #166 issuecomment-6129005307. Of #166 read only that one: the whole thread is 36 KB. The plugin's `references/dispatch.md` (21 KB) is read only before a dispatch. In Git Bash set `MSYS_NO_PATHCONV=1` for every `git show <ref>:<path>`, or the call fails, and never for a call that hands a file's path to `gh` or `python`.

### Next (in order)

1. **`session-dispatch`**: Ben typed it in this chat on 2026-12-25. After a clear he types it again. Nothing is dispatched, merged, resumed or closed out before that. After a reset by dff-planner it carries over on the terms of the plugin's `references/reset.md`. A builder of an earlier session is closed out on his direct word (`GOAL-RUN.md`, Closing out another session's builder), so the merge question for a PR asks for its builder's closeout too.
2. **PR #982 (#485, DraftSharks IDP ranks in the bot, medium) at `983638f`:** CI green, one review pass at high done, held on F1, which the manager upheld (PR #982 issuecomment-8069926498): the LB board mixes in players whom DraftSharks ranks as DL. Ben decides it, as a Decision in his queue; dff-planner raised it, posts his answer on the PR and tells this session. The player card's part is ruled (PR #982 issuecomment-8070093993): it names DraftSharks' position beside the rank. Then: the answer and the ruling go to builder `a485-idp-ranks`, one fix with F4's test and an amendment line in ADR-0002, a fresh re-check, the re-proof, and Ben's word for the merge, since the PR then changes `docs/adr/`. The PR says `Refs`: the look in Discord waits for a host (#875).
3. **After the merge of PR #972:** `main`'s `tests` run on `70b1adb` was still going at this save; read it.
4. **#868, the Contracts page** (now high, heavy, two PRs): Ben's go is given (#868 issuecomment-8069683894), and the body was rewritten on 2026-12-25. It starts after the first daily run of #961 (PR #974, etl lane). A high ticket is scoped first (`GOAL-RUN.md`, Stages): the first dispatch is the scoping session. PR 1 on `main` by 2027-01-24; PR 2 waits until Ben has looked at the live page.
5. **#964**, the locked decisions on that page (medium, heavy): Ben's go is given (#964 issuecomment-8069684775). After #868's PR 1 and #559's PR 2; live by 2027-02-15.
6. **#975**, the same labels when a team is set back to the empty choice (low, heavy, no go needed): ready, its brief is on the ticket (#975 issuecomment-8070114675). The dry run would hold: `e959-two-seasons` and one more heavy builder are live. dff-etl-manager is asked for a line when the first is stopped; then the dry run again. **#966**, the bot's `/contract-moves` answers with its table only (low, no go needed): after #965, which is not this lane's. **#924** stays `held` for the overview page of #960.
7. **#788**, PR #901 at `eec3371`: code review closed (issuecomment-8005606926), security review with no high or medium finding (issuecomment-8033896415). It conflicts with `main`, and its builder's session has ended. It takes `main` in once, when #789 is near; then the export, a new security read and Green at the new head. It merges together with #789 (etl lane; its blocker #879 is merged; on Ben's go: #789 issuecomment-8035215140), on Ben's word. `a788-review` is closed out after it (PR #901 issuecomment-8005553481).
8. **#682** stays open for Ben's smoke test of a save on the choices page. That needs an open window, and the first is the re-sign window of season 2027-2028 (#913 issuecomment-8042820447). Until then the page is read only, and that is right.
9. **Waiting on the planner:** #663 is `held` for a design pass (#663 issuecomment-8004971749).
10. **Later:** #664 after #663, and #665 after #664; the folder move of #869 after 2027-03-01. With Ben first: #398 (after #407, still open), #875 (February). Power BI tickets are on Ben's hold (PR #563's comments, 2026-11-15).

### Waiting

- **On Ben:** the order of the bot's defensive boards (#485), dff-planner's entry in his queue. Nothing from this session.
- **On the planner:** Ben's answer on F1 of PR #982, which it relays, the overview page in the grill of #960, the design pass of #663, and the documents that still name the old address of the trade page (PR #957 issuecomment-8068463641).
- **On the etl lane:** the first daily run of #961, before #868; the stop of `e959-two-seasons`, before #975.
- **On builders:** none is working; `a485-idp-ranks` is idle and waits for Ben's answer on F1. No reviewer runs. No background command runs.

### In flight

- `a485-idp-ranks` (#485, medium), session `b3ed25c0-d6a8-45fa-87e0-3459083b14e9`, branch `worktree-a485-idp-ranks`: PR #982 at `983638f`, held on F1.
- `a788-review` (#788, medium), session `8cdec6e4-7b2c-46b0-842c-9f6af14be0f6`, branch `worktree-a788-review` at `eec3371`, pushed; its session has ended. State-back on #788.
- PR #563 (#556, Power BI): backlog, on Ben's hold; left as it is.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-builder-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`: the owner's queue, the pull of the main checkout, the branch sweep, `lane:general` and `lane:docs`. A queue entry goes to it ready to paste, with this session's id on the `Session:` line.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- Before each merge: the `tests` run on `main`'s newest commit has finished green. Read it in a call of its own, then merge in the next call, pinned with `--match-head-commit` and **without `--delete-branch`**: that one removes the worktree past closeout's checks (tools #389 issuecomment-8035645691).
- After each merge: the Pages deploy takes about a minute; `data/meta.json` on the site names the commit it was built from. A browser may hold an older copy of a page, so reload it.
- Closeout: `git fetch origin`, stop the builder's idle session by its short id, the dry run, the apply, then `claude rm` for its session record.
- Before each dispatch: the ticket's text and comments again, then the dry run, which prints the memory (the floor is 7,168 MB) and any heavy hold. The heavy slot is one for the whole PC, and a mark holds it only while its builder's session is live. The override is Ben's word, per dispatch.
- Each builder is told to open its PR without `--draft`: its settings have no `gh pr ready`.
- `scripts/check_pii.py` takes only files inside the repository. For a comment's text in the scratchpad, a small script there loads it and runs its `_scan_text` on the file.
- A job's log: `gh run view --job <job id> --log` into a file, then a search of that file. It is empty until the whole run has ended.
- This file: enter its worktree first, since a hook refuses a write from outside. Write the text to the scratchpad, copy it in, and push in a call of its own. The push guard reads the whole command text, search patterns too, so any command that holds a push beside `main` is refused. From inside this worktree a `git` call on another worktree is refused as well.
- The builders' list: `claude agents --json` read with `jq` in Git Bash. PowerShell 5.1 shows it blank.
- The export at re-proof: the PC's `.venv` holds no `fastapi`. The `docs-build` job runs the same export at the PR's head.
- The look of a page at re-proof: the Browser pane opens the builder's own page by its `file://` address; only its data is missing.
- The `security-review` skill reads the checkout it runs in, so from `main` it shows an empty diff: give its reviewer the PR's two commits by name.
- While a reviewer subagent runs, this session does not switch worktrees: it breaks the reviewer's shell. So it cannot save either: near the size limit it starts no review.
- A reviewer packet says that the ticket's link is for the record only and is not opened; the three of 2026-12-25 kept to it.
- **Ben's browser tabs** (his words in this chat, 2026-12-25): he has the trade page and GM Desk open in the in-app browser, GM Desk signed in, and neither needs a relaunch. A live check uses those two tabs, reloads them only to see a new version, and never signs out. Both were read and touched that day.
- Closeout right after `claude stop` can be refused because the process is still ending. Look at the process id it names; once that is gone, run the same line again.
- No-go dispatches in this lane: #279 (2026-12-23, PR #898), #917, #921, #932 and #936 (2026-12-24), #925 (PR #943) and #935 (PR #951), both merged 2026-12-25; none marked wrong. #945 (PR #949) and #942 (PR #950), merged 2026-12-25, none marked wrong. #955 (PR #973), merged 2026-12-25, not marked wrong; #946 (PR #972), merged 2026-12-25, not marked wrong. The trial ends on 2027-01-18; the planner counts it on #746.

### Decided since the last merged state PR

- Ben, 2026-12-24, by button in this chat: PRs #887, #905, #911, #920, #923, #930, #931, #934, #937 and #940 merge, each with its builder closed out. All done; the word stands on each PR.
- Ben, 2026-12-25, by button in this chat: PR #943 merges and its builder is closed out (PR #943 issuecomment-8066828171). Done.
- Ben, 2026-12-25, by button in this chat: PRs #949 and #950 merge and their builders are closed out (done); #924 is held for #960.
- Ben, 2026-12-25, by button in this chat: PR #957 merges and its builder is closed out (PR #957 issuecomment-8068921199). Done; the front page is live and #944 is closed (#944 issuecomment-8068984914).
- Ben, 2026-12-25, by button in this chat: PR #973 merges and its builder is closed out (PR #973 issuecomment-8069255476); done, as `49ba070`. The same word for PR #972 (issuecomment-8069327220); done, as `70b1adb`, and #946 is closed.
- PR #951 merged on Green alone, 2026-12-25, as `37112b6` (PR #951 issuecomment-8067300613); its builder is closed out.
- Ben, 2026-12-24, by button in this chat: #925's builder starts past the heavy hold (#925 issuecomment-8043696713); a full link stands beside everything named to him (dotclaude PR 23, merged).
- Ben, 2026-12-24, by button in this chat: the trade page gets a link to GM Desk now (#869 issuecomment-8039790234); GM Desk becomes the front page now, and only the folder move waits for March 1 (#869 issuecomment-8042829588); the team page's sentence says "Salaries" (#927 issuecomment-8042832310).
- Ben, 2026-12-24, by button in the planner's chat: the January 8 date is lifted for the GM Desk pages (#682 issuecomment-8034899717).
- Ben, 2026-12-25, in the planner's chat: the trade page is named "GM Desk: Trade-Bud" (#944 issuecomment-8066708740); the go for #485 (#485 issuecomment-8066776413); three answers on the commissioners' page (#868 issuecomment-8066928749).
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- GM Desk's five pages and their order are Ben's (#791, the design as confirmed).
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
