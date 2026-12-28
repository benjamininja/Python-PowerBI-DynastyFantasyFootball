# %% [markdown]
# # 04w_fantrax_draft_results  (retired)
#
# **Retired 2026-12-26 (#857).** This script signed in to Fantrax through a
# browser and saved the startup-draft board (`getDraftResults`) as
# `data/raw/fantrax_draftresults_{season}_{divisionId}.json`. The startup draft
# is complete and nothing signs in to Fantrax since 2026-11-28 (#760), so the
# capture is removed. `02d` still reads the saved files.
#
# The file stays only because `scripts/run_pipeline.py` still names it in
# `LOGIN_SCRIPTS`; it is deleted with that list.

# %%
if __name__ == "__main__":
    raise SystemExit("04w_fantrax_draft_results.py is retired (#857): it signed in to "
                     "Fantrax, and nothing does since 2026-11-28 (#760).")
