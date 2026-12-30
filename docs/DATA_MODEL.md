# Data Model — logical graph

> Generated from `docs/data_model.yml` (SSOT) — do not hand-edit the region
> below. Edit the yaml and run `python scripts/check_data_model.py --render`.
>
> Node shapes: `[dim]` = direct-join dimension, `[(fact)]` = fact table,
> `{{resolver}}` = a bridge/crosswalk table (dashed `-.via <name>.->` edges
> route through it instead of joining the target directly).

<!-- BEGIN GENERATED data-model-graph — regen: python scripts/check_data_model.py --render -->
```mermaid
graph LR
    dim_nfl_players[dim_nfl_players]
    dim_gsis_link{{dim_gsis_link}}
    dim_rookie_prospect[dim_rookie_prospect]
    dim_position[dim_position]
    dim_school[dim_school]
    dim_contract[dim_contract]
    dim_fantasy_teams[dim_fantasy_teams]
    dim_nfl_teams[dim_nfl_teams]
    dim_dynasty_metric[dim_dynasty_metric]
    dim_pick_value_curve[dim_pick_value_curve]
    fact_salary_price_list[(fact_salary_price_list)]
    dim_position_ceiling[dim_position_ceiling]
    fact_draft_pick[(fact_draft_pick)]
    fact_draft_pick_future[(fact_draft_pick_future)]
    dim_season[dim_season]
    dim_division[dim_division]
    dim_scoring_period[dim_scoring_period]
    dim_fantrax_scoring_rule[dim_fantrax_scoring_rule]
    dim_scoring_category[dim_scoring_category]
    dim_fantrax_crosswalk{{dim_fantrax_crosswalk}}
    dim_dynasty_crosswalk{{dim_dynasty_crosswalk}}
    dim_player_alias{{dim_player_alias}}
    dim_roster_asset{{dim_roster_asset}}
    dim_fantrax_crosswalk_override{{dim_fantrax_crosswalk_override}}
    dim_fantasy_team_alias{{dim_fantasy_team_alias}}
    fact_startup_draft_slot[(fact_startup_draft_slot)]
    fact_roster_capture[(fact_roster_capture)]
    dim_startup_draft_scorer[dim_startup_draft_scorer]
    review_fantrax_crosswalk[(review_fantrax_crosswalk)]
    review_dynasty_crosswalk[(review_dynasty_crosswalk)]
    review_fuzzy_matches[(review_fuzzy_matches)]
    review_check[(review_check)]
    fact_nfl_combine_pro_day_metrics[(fact_nfl_combine_pro_day_metrics)]
    fact_fantasy_teams[(fact_fantasy_teams)]
    fact_team_cap[(fact_team_cap)]
    fact_roster_transactions[(fact_roster_transactions)]
    fact_dead_money[(fact_dead_money)]
    fact_trade_log[(fact_trade_log)]
    fact_roster_state[(fact_roster_state)]
    fact_period_scoring[(fact_period_scoring)]
    fact_matchup[(fact_matchup)]
    fact_preseason_salary[(fact_preseason_salary)]
    fact_minor_eligibility[(fact_minor_eligibility)]
    fact_nfl_minor_eligibility[(fact_nfl_minor_eligibility)]
    fact_contract_move[(fact_contract_move)]
    fact_nfl_snap_counts[(fact_nfl_snap_counts)]
    fact_nfl_injuries[(fact_nfl_injuries)]
    fact_scored_player_season[(fact_scored_player_season)]
    fact_scored_season_stat[(fact_scored_season_stat)]
    fact_rookie_rankings[(fact_rookie_rankings)]
    fact_fantrax_adp[(fact_fantrax_adp)]
    fact_dynasty_ranking_metrics[(fact_dynasty_ranking_metrics)]
    fact_contract_choices[(fact_contract_choices)]
    dim_choice_window[dim_choice_window]
    fact_rollover_label[(fact_rollover_label)]
    dim_nfl_players --> dim_nfl_teams
    dim_gsis_link --> dim_nfl_players
    dim_rookie_prospect --> dim_school
    dim_rookie_prospect --> dim_position
    dim_fantasy_teams --> dim_division
    fact_salary_price_list -.via dim_fantrax_crosswalk.-> dim_nfl_players
    fact_draft_pick --> dim_season
    fact_draft_pick --> dim_fantasy_teams
    fact_draft_pick_future --> dim_season
    fact_draft_pick_future --> dim_fantasy_teams
    dim_division --> dim_season
    dim_scoring_period --> dim_season
    dim_fantrax_scoring_rule --> dim_season
    dim_fantrax_crosswalk --> dim_nfl_players
    dim_fantrax_crosswalk --> dim_rookie_prospect
    dim_dynasty_crosswalk --> dim_nfl_players
    dim_dynasty_crosswalk --> dim_rookie_prospect
    dim_player_alias --> dim_rookie_prospect
    dim_roster_asset --> dim_fantrax_crosswalk
    dim_roster_asset --> dim_nfl_players
    dim_roster_asset --> dim_rookie_prospect
    dim_roster_asset --> fact_draft_pick
    dim_roster_asset --> fact_draft_pick_future
    fact_nfl_combine_pro_day_metrics --> dim_nfl_players
    fact_nfl_combine_pro_day_metrics --> dim_rookie_prospect
    fact_fantasy_teams --> dim_fantasy_teams
    fact_fantasy_teams --> dim_nfl_players
    fact_fantasy_teams -.via dim_fantrax_crosswalk.-> dim_nfl_players
    fact_fantasy_teams --> dim_rookie_prospect
    fact_fantasy_teams --> dim_contract
    fact_team_cap --> dim_fantasy_teams
    fact_team_cap --> dim_season
    fact_roster_transactions --> dim_fantasy_teams
    fact_roster_transactions --> dim_roster_asset
    fact_roster_transactions --> dim_season
    fact_roster_transactions --> dim_scoring_period
    fact_roster_transactions --> dim_contract
    fact_roster_transactions --> dim_nfl_players
    fact_roster_transactions -.via dim_fantrax_crosswalk.-> dim_nfl_players
    fact_dead_money --> fact_roster_transactions
    fact_dead_money --> dim_fantasy_teams
    fact_dead_money --> dim_season
    fact_dead_money --> dim_contract
    fact_dead_money --> dim_nfl_players
    fact_dead_money -.via dim_fantrax_crosswalk.-> dim_nfl_players
    fact_trade_log --> dim_roster_asset
    fact_trade_log --> dim_fantasy_teams
    fact_trade_log --> dim_fantrax_crosswalk
    fact_trade_log --> dim_nfl_players
    fact_roster_state --> dim_season
    fact_roster_state --> dim_scoring_period
    fact_roster_state --> dim_fantasy_teams
    fact_roster_state --> dim_contract
    fact_roster_state -.via dim_fantrax_crosswalk.-> dim_nfl_players
    fact_roster_state -.via dim_fantrax_crosswalk.-> dim_rookie_prospect
    fact_period_scoring --> dim_season
    fact_period_scoring --> dim_scoring_period
    fact_period_scoring --> dim_fantasy_teams
    fact_period_scoring --> fact_roster_state
    fact_period_scoring -.via dim_fantrax_crosswalk.-> dim_nfl_players
    fact_period_scoring -.via dim_fantrax_crosswalk.-> dim_rookie_prospect
    fact_matchup --> dim_season
    fact_matchup --> dim_scoring_period
    fact_matchup --> dim_fantasy_teams
    fact_preseason_salary --> dim_season
    fact_preseason_salary --> dim_fantasy_teams
    fact_preseason_salary --> dim_contract
    fact_preseason_salary -.via dim_fantrax_crosswalk.-> dim_nfl_players
    fact_preseason_salary -.via dim_fantrax_crosswalk.-> dim_rookie_prospect
    fact_minor_eligibility -.via dim_fantrax_crosswalk.-> dim_nfl_players
    fact_nfl_minor_eligibility --> dim_nfl_players
    fact_contract_move --> dim_fantasy_teams
    fact_contract_move --> dim_nfl_players
    fact_nfl_snap_counts --> dim_nfl_players
    fact_nfl_injuries --> dim_nfl_players
    fact_scored_player_season --> dim_nfl_players
    fact_scored_season_stat --> dim_nfl_players
    fact_scored_season_stat --> dim_scoring_category
    fact_rookie_rankings --> dim_rookie_prospect
    fact_rookie_rankings --> dim_nfl_players
    fact_fantrax_adp --> dim_fantrax_crosswalk
    fact_fantrax_adp -.via dim_fantrax_crosswalk.-> dim_nfl_players
    fact_fantrax_adp -.via dim_fantrax_crosswalk.-> dim_rookie_prospect
    fact_dynasty_ranking_metrics --> dim_nfl_players
    fact_dynasty_ranking_metrics -.via dim_dynasty_crosswalk.-> dim_rookie_prospect
    fact_dynasty_ranking_metrics --> dim_dynasty_metric
    fact_contract_choices --> dim_season
    fact_contract_choices --> dim_fantasy_teams
    dim_choice_window --> dim_season
    fact_rollover_label --> dim_season
    fact_rollover_label --> dim_fantasy_teams
    fact_rollover_label --> dim_nfl_players
    fact_rollover_label --> dim_contract

    classDef resolver fill:#3b2f4f,stroke:#a78bfa,stroke-width:2px;
    classDef fact fill:#1e3a5f,stroke:#60a5fa,stroke-width:1px;
    classDef dim fill:#1f2937,stroke:#9ca3af,stroke-width:1px;
    class dim_nfl_players dim;
    class dim_gsis_link resolver;
    class dim_rookie_prospect dim;
    class dim_position dim;
    class dim_school dim;
    class dim_contract dim;
    class dim_fantasy_teams dim;
    class dim_nfl_teams dim;
    class dim_dynasty_metric dim;
    class dim_pick_value_curve dim;
    class fact_salary_price_list fact;
    class dim_position_ceiling dim;
    class fact_draft_pick fact;
    class fact_draft_pick_future fact;
    class dim_season dim;
    class dim_division dim;
    class dim_scoring_period dim;
    class dim_fantrax_scoring_rule dim;
    class dim_scoring_category dim;
    class dim_fantrax_crosswalk resolver;
    class dim_dynasty_crosswalk resolver;
    class dim_player_alias resolver;
    class dim_roster_asset resolver;
    class dim_fantrax_crosswalk_override resolver;
    class dim_fantasy_team_alias resolver;
    class fact_startup_draft_slot fact;
    class fact_roster_capture fact;
    class dim_startup_draft_scorer dim;
    class review_fantrax_crosswalk fact;
    class review_dynasty_crosswalk fact;
    class review_fuzzy_matches fact;
    class review_check fact;
    class fact_nfl_combine_pro_day_metrics fact;
    class fact_fantasy_teams fact;
    class fact_team_cap fact;
    class fact_roster_transactions fact;
    class fact_dead_money fact;
    class fact_trade_log fact;
    class fact_roster_state fact;
    class fact_period_scoring fact;
    class fact_matchup fact;
    class fact_preseason_salary fact;
    class fact_minor_eligibility fact;
    class fact_nfl_minor_eligibility fact;
    class fact_contract_move fact;
    class fact_nfl_snap_counts fact;
    class fact_nfl_injuries fact;
    class fact_scored_player_season fact;
    class fact_scored_season_stat fact;
    class fact_rookie_rankings fact;
    class fact_fantrax_adp fact;
    class fact_dynasty_ranking_metrics fact;
    class fact_contract_choices fact;
    class dim_choice_window dim;
    class fact_rollover_label fact;
```
<!-- END GENERATED data-model-graph -->

## Full prose detail

See [data-model.md](reference/data-model.md) for grain,
column-level notes, and pipeline history — this file is the graph shape only.
