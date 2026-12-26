-- registry_state sha256: 59d6603447d3d6cc84872a2b123f6d64341ce15910e8740f3354ff12c199b8b4

CREATE TABLE football.dim_choice_window (
    season_id text NOT NULL,
    choice_kind text NOT NULL,
    deadline_at timestamptz NOT NULL,
    final_at timestamptz NOT NULL,
    CONSTRAINT dim_choice_window_pkey PRIMARY KEY (season_id, choice_kind),
    CONSTRAINT dim_choice_window_chk_56c5e027 CHECK (choice_kind IN ('resign', 'fa_keep')),
    CONSTRAINT dim_choice_window_chk_396ca595 CHECK (final_at > deadline_at)
);

CREATE TABLE football.fact_contract_choices (
    season_id text NOT NULL,
    team_key text NOT NULL,
    scorer_id text NOT NULL,
    choice_kind text NOT NULL,
    choice text NOT NULL,
    origin text NOT NULL,
    changed_at timestamptz NOT NULL,
    CONSTRAINT fact_contract_choices_pkey PRIMARY KEY (season_id, team_key, scorer_id, choice_kind),
    CONSTRAINT fact_contract_choices_chk_56c5e027 CHECK (choice_kind IN ('resign', 'fa_keep')),
    CONSTRAINT fact_contract_choices_chk_1db856f6 CHECK (origin IN ('loader', 'app', 'commissioner')),
    CONSTRAINT fact_contract_choices_chk_5976629a CHECK ((choice_kind = 'resign' AND choice IN ('resign', 'decline')) OR (choice_kind = 'fa_keep' AND choice IN ('keep', 'let_go')))
);

ALTER TABLE football.dim_choice_window ADD CONSTRAINT dim_choice_window_season_id_fkey FOREIGN KEY (season_id) REFERENCES football.dim_season (season_id) DEFERRABLE INITIALLY DEFERRED;

ALTER TABLE football.fact_contract_choices ADD CONSTRAINT fact_contract_choices_season_id_fkey FOREIGN KEY (season_id) REFERENCES football.dim_season (season_id) DEFERRABLE INITIALLY DEFERRED;

ALTER TABLE football.fact_contract_choices ADD CONSTRAINT fact_contract_choices_team_key_fkey FOREIGN KEY (team_key) REFERENCES football.dim_fantasy_teams (team_key) DEFERRABLE INITIALLY DEFERRED;

ALTER TABLE football.dim_choice_window ENABLE ROW LEVEL SECURITY;

ALTER TABLE football.fact_contract_choices ENABLE ROW LEVEL SECURITY;

GRANT SELECT, INSERT, UPDATE, DELETE ON football.dim_choice_window TO etl_writer;

GRANT SELECT ON football.dim_choice_window TO etl_reader;

CREATE POLICY etl_writer_all ON football.dim_choice_window FOR ALL TO etl_writer USING (true) WITH CHECK (true);

CREATE POLICY etl_reader_select ON football.dim_choice_window FOR SELECT TO etl_reader USING (true);

GRANT SELECT, INSERT, UPDATE, DELETE ON football.fact_contract_choices TO etl_writer;

GRANT SELECT ON football.fact_contract_choices TO etl_reader;

CREATE POLICY etl_writer_all ON football.fact_contract_choices FOR ALL TO etl_writer USING (true) WITH CHECK (true);

CREATE POLICY etl_reader_select ON football.fact_contract_choices FOR SELECT TO etl_reader USING (true);
