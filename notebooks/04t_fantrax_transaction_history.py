# %% [markdown]
# # 04t_fantrax_transaction_history  (retired)
#
# **Retired 2026-12-26 (#857).** This script signed in to Fantrax through a
# browser and saved the trade and claim/drop history as
# `data/raw/fantrax_txn_history_{season}.json`. Nothing signs in to Fantrax
# since 2026-11-28 (#760), so the capture is removed. `02d` still reads the
# saved files and the hand-loaded history (`scripts/load_fantrax_history.py`).
#
# The file stays only because `scripts/run_pipeline.py` still names it in its
# retired steps; it is deleted with them.

# %%
if __name__ == "__main__":
    raise SystemExit("04t_fantrax_transaction_history.py is retired (#857): it signed in to "
                     "Fantrax, and nothing does since 2026-11-28 (#760).")
