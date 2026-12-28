-- registry_state sha256: 0b4dcd2f611b360dff92e0aaf618cedeb9a93176aaabe8f8101c9ae4df248627

CREATE TABLE football.fact_scored_player_season (
    gsis_id text NOT NULL,
    season integer NOT NULL,
    games integer NOT NULL,
    position text NOT NULL,
    position_source text NOT NULL,
    rules_season_id text NOT NULL,
    CONSTRAINT fact_scored_player_season_pkey PRIMARY KEY (gsis_id, season),
    CONSTRAINT fact_scored_player_season_chk_a2f1c4a9 CHECK (position_source IN ('fantrax', 'nflverse'))
);

CREATE TABLE football.fact_scored_season_stat (
    gsis_id text NOT NULL,
    season integer NOT NULL,
    category_id text NOT NULL,
    stat_count double precision NOT NULL,
    points double precision NOT NULL,
    CONSTRAINT fact_scored_season_stat_pkey PRIMARY KEY (gsis_id, season, category_id)
);

ALTER TABLE football.fact_scored_player_season ADD CONSTRAINT fact_scored_player_season_gsis_id_fkey FOREIGN KEY (gsis_id) REFERENCES football.dim_nfl_players (gsis_id) DEFERRABLE INITIALLY DEFERRED;

ALTER TABLE football.fact_scored_season_stat ADD CONSTRAINT fact_scored_season_stat_gsis_id_fkey FOREIGN KEY (gsis_id) REFERENCES football.dim_nfl_players (gsis_id) DEFERRABLE INITIALLY DEFERRED;

ALTER TABLE football.fact_scored_season_stat ADD CONSTRAINT fact_scored_season_stat_category_id_fkey FOREIGN KEY (category_id) REFERENCES football.dim_scoring_category (category_id) DEFERRABLE INITIALLY DEFERRED;

ALTER TABLE football.fact_scored_player_season ENABLE ROW LEVEL SECURITY;

ALTER TABLE football.fact_scored_season_stat ENABLE ROW LEVEL SECURITY;

GRANT SELECT, INSERT, UPDATE, DELETE ON football.fact_scored_player_season TO etl_writer;

GRANT SELECT ON football.fact_scored_player_season TO etl_reader;

CREATE POLICY etl_writer_all ON football.fact_scored_player_season FOR ALL TO etl_writer USING (true) WITH CHECK (true);

CREATE POLICY etl_reader_select ON football.fact_scored_player_season FOR SELECT TO etl_reader USING (true);

GRANT SELECT, INSERT, UPDATE, DELETE ON football.fact_scored_season_stat TO etl_writer;

GRANT SELECT ON football.fact_scored_season_stat TO etl_reader;

CREATE POLICY etl_writer_all ON football.fact_scored_season_stat FOR ALL TO etl_writer USING (true) WITH CHECK (true);

CREATE POLICY etl_reader_select ON football.fact_scored_season_stat FOR SELECT TO etl_reader USING (true);
