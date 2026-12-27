-- registry_state sha256: 0b9f6a228e48a2fc7be65debd6937e1bedb44494de0347ed2ea5f7923e1bf8a1

CREATE TABLE football.fact_rollover_label (
    season_id text NOT NULL,
    team_key text NOT NULL,
    scorer_id text NOT NULL,
    gsis_id text,
    contract_now text NOT NULL,
    salary_now double precision,
    contract_was text,
    salary_was double precision,
    decision text,
    contract_next text,
    salary_next double precision,
    action text NOT NULL,
    CONSTRAINT fact_rollover_label_pkey PRIMARY KEY (season_id, team_key, scorer_id),
    CONSTRAINT fact_rollover_label_chk_d6e40ad5 CHECK (decision IN ('kept', 'let_go', 'no_choice', 'not_applicable'))
);

ALTER TABLE football.fact_rollover_label ADD CONSTRAINT fact_rollover_label_season_id_fkey FOREIGN KEY (season_id) REFERENCES football.dim_season (season_id) DEFERRABLE INITIALLY DEFERRED;

ALTER TABLE football.fact_rollover_label ADD CONSTRAINT fact_rollover_label_team_key_fkey FOREIGN KEY (team_key) REFERENCES football.dim_fantasy_teams (team_key) DEFERRABLE INITIALLY DEFERRED;

ALTER TABLE football.fact_rollover_label ADD CONSTRAINT fact_rollover_label_gsis_id_fkey FOREIGN KEY (gsis_id) REFERENCES football.dim_nfl_players (gsis_id) DEFERRABLE INITIALLY DEFERRED;

ALTER TABLE football.fact_rollover_label ADD CONSTRAINT fact_rollover_label_contract_now_fkey FOREIGN KEY (contract_now) REFERENCES football.dim_contract (contract_id) DEFERRABLE INITIALLY DEFERRED;

ALTER TABLE football.fact_rollover_label ADD CONSTRAINT fact_rollover_label_contract_was_fkey FOREIGN KEY (contract_was) REFERENCES football.dim_contract (contract_id) DEFERRABLE INITIALLY DEFERRED;

ALTER TABLE football.fact_rollover_label ADD CONSTRAINT fact_rollover_label_contract_next_fkey FOREIGN KEY (contract_next) REFERENCES football.dim_contract (contract_id) DEFERRABLE INITIALLY DEFERRED;

ALTER TABLE football.fact_rollover_label ENABLE ROW LEVEL SECURITY;

GRANT SELECT, INSERT, UPDATE, DELETE ON football.fact_rollover_label TO etl_writer;

GRANT SELECT ON football.fact_rollover_label TO etl_reader;

CREATE POLICY etl_writer_all ON football.fact_rollover_label FOR ALL TO etl_writer USING (true) WITH CHECK (true);

CREATE POLICY etl_reader_select ON football.fact_rollover_label FOR SELECT TO etl_reader USING (true);
