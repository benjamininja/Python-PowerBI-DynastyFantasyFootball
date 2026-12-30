-- registry_state sha256: 448e69819afea1a4be5fe8f88cc44c92510f57c36b8ec24fea3176b589bf412f

CREATE TABLE ops.fact_roster_capture (
    captured_at timestamptz NOT NULL,
    capture_date timestamp NOT NULL,
    season_id text NOT NULL,
    conference text NOT NULL,
    scorer_id text NOT NULL,
    team_key text,
    roster_slot text,
    salary double precision,
    contract_id text,
    pool_status text,
    pool_captured_at timestamptz NOT NULL,
    CONSTRAINT fact_roster_capture_pkey PRIMARY KEY (captured_at, conference, scorer_id)
);

ALTER TABLE ops.fact_roster_capture ADD CONSTRAINT fact_roster_capture_team_key_fkey FOREIGN KEY (team_key) REFERENCES football.dim_fantasy_teams (team_key) DEFERRABLE INITIALLY DEFERRED;

ALTER TABLE ops.fact_roster_capture ENABLE ROW LEVEL SECURITY;

GRANT SELECT, INSERT, UPDATE, DELETE ON ops.fact_roster_capture TO etl_writer;

GRANT SELECT ON ops.fact_roster_capture TO etl_reader;

CREATE POLICY etl_writer_all ON ops.fact_roster_capture FOR ALL TO etl_writer USING (true) WITH CHECK (true);

CREATE POLICY etl_reader_select ON ops.fact_roster_capture FOR SELECT TO etl_reader USING (true);
