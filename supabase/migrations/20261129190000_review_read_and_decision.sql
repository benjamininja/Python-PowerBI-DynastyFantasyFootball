-- registry_state sha256: 0a60357f52b1a3baa638cbffa419b400c46896bf8a82e26a8a588c50de342f69

CREATE TABLE app.review_decision (
    decision_id uuid NOT NULL DEFAULT gen_random_uuid(),
    review_table text NOT NULL,
    row_key jsonb NOT NULL,
    row_created_at timestamptz NOT NULL,
    decision text NOT NULL,
    chosen_gsis_id text,
    chosen_player_key text,
    decided_by uuid NOT NULL DEFAULT auth.uid(),
    decided_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    withdrawn boolean NOT NULL DEFAULT false,
    withdrawn_by uuid,
    withdrawn_at timestamptz,
    CONSTRAINT review_decision_pkey PRIMARY KEY (decision_id),
    CONSTRAINT review_decision_chk_572a216c CHECK (review_table IN ('review_fuzzy_matches', 'review_fantrax_crosswalk', 'review_dynasty_crosswalk')),
    CONSTRAINT review_decision_chk_9cb2e8c1 CHECK (decision IN ('same_player', 'another_candidate', 'new_player', 'not_sure')),
    CONSTRAINT review_decision_chk_5aa51c90 CHECK ((decision = 'another_candidate') = (chosen_gsis_id IS NOT NULL OR chosen_player_key IS NOT NULL)),
    CONSTRAINT review_decision_chk_e0c3f5dd CHECK (jsonb_typeof(row_key) = 'object'),
    CONSTRAINT review_decision_chk_3cde2f16 CHECK (withdrawn = (withdrawn_at IS NOT NULL))
);

ALTER TABLE app.review_decision ENABLE ROW LEVEL SECURITY;

CREATE FUNCTION shared.caller_is_league_commissioner(p_league_key text) RETURNS boolean
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''
AS $fn$
    SELECT EXISTS (
        SELECT 1
        FROM shared.app_role r
        JOIN auth.identities i ON i.provider = 'discord' AND i.provider_id = r.discord_user_id
        WHERE r.role = 'commissioner' AND r.league_key = p_league_key AND i.user_id = auth.uid()
    )
$fn$;

REVOKE EXECUTE ON FUNCTION shared.caller_is_league_commissioner(text) FROM PUBLIC;

GRANT USAGE ON SCHEMA shared TO authenticated;

GRANT EXECUTE ON FUNCTION shared.caller_is_league_commissioner(text) TO authenticated;

CREATE FUNCTION shared.review_open_fuzzy_matches() RETURNS TABLE (new_name text, new_name_clean text, new_position text, new_school text, best_match_name text, best_match_key text, fuzzy_score integer, action text, source text, created_at timestamptz)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''
AS $fn$
    SELECT r.new_name, r.new_name_clean, r.new_position, r.new_school, r.best_match_name, r.best_match_key, r.fuzzy_score, r.action, r.source, r.created_at
    FROM ops.review_fuzzy_matches r
    WHERE r.resolved_at IS NULL AND ((SELECT shared.caller_is_app_admin()) OR (SELECT shared.caller_is_league_commissioner('football')))
$fn$;

REVOKE EXECUTE ON FUNCTION shared.review_open_fuzzy_matches() FROM PUBLIC;

GRANT EXECUTE ON FUNCTION shared.review_open_fuzzy_matches() TO authenticated;

CREATE FUNCTION shared.review_open_fantrax_crosswalk() RETURNS TABLE (scorer_id text, player_name text, position_raw text, nfl_team text, is_rookie boolean, gsis_id text, player_key text, match_method text, match_score integer, resolved_date date, action text, created_at timestamptz)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''
AS $fn$
    SELECT r.scorer_id, r.player_name, r.position_raw, r.nfl_team, r.is_rookie, r.gsis_id, r.player_key, r.match_method, r.match_score, r.resolved_date, r.action, r.created_at
    FROM ops.review_fantrax_crosswalk r
    WHERE r.resolved_at IS NULL AND ((SELECT shared.caller_is_app_admin()) OR (SELECT shared.caller_is_league_commissioner('football')))
$fn$;

REVOKE EXECUTE ON FUNCTION shared.review_open_fantrax_crosswalk() FROM PUBLIC;

GRANT EXECUTE ON FUNCTION shared.review_open_fantrax_crosswalk() TO authenticated;

CREATE FUNCTION shared.review_open_dynasty_crosswalk() RETURNS TABLE (source text, source_player_id text, source_player_name text, source_position text, source_team text, gsis_id text, player_key text, match_method text, match_score integer, resolved_date date, source_uid text, action text, created_at timestamptz)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''
AS $fn$
    SELECT r.source, r.source_player_id, r.source_player_name, r.source_position, r.source_team, r.gsis_id, r.player_key, r.match_method, r.match_score, r.resolved_date, r.source_uid, r.action, r.created_at
    FROM ops.review_dynasty_crosswalk r
    WHERE r.resolved_at IS NULL AND ((SELECT shared.caller_is_app_admin()) OR (SELECT shared.caller_is_league_commissioner('football')))
$fn$;

REVOKE EXECUTE ON FUNCTION shared.review_open_dynasty_crosswalk() FROM PUBLIC;

GRANT EXECUTE ON FUNCTION shared.review_open_dynasty_crosswalk() TO authenticated;

CREATE FUNCTION shared.review_open_checks() RETURNS TABLE (check_name text, table_name text, row_key jsonb, detail jsonb, run_id text, created_at timestamptz, last_seen_at timestamptz, pending boolean)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''
AS $fn$
    SELECT r.check_name, r.table_name, r.row_key, r.detail, r.run_id, r.created_at, r.last_seen_at, r.pending
    FROM ops.review_check r
    WHERE r.resolved_at IS NULL AND ((SELECT shared.caller_is_app_admin()) OR (SELECT shared.caller_is_league_commissioner('football')))
$fn$;

REVOKE EXECUTE ON FUNCTION shared.review_open_checks() FROM PUBLIC;

GRANT EXECUTE ON FUNCTION shared.review_open_checks() TO authenticated;

GRANT USAGE ON SCHEMA app TO etl_writer;

GRANT SELECT ON app.review_decision TO etl_writer;

GRANT USAGE ON SCHEMA app TO authenticated;

REVOKE ALL ON SCHEMA app FROM anon;

REVOKE ALL ON ALL TABLES IN SCHEMA app FROM anon;

ALTER DEFAULT PRIVILEGES IN SCHEMA app REVOKE ALL ON TABLES FROM anon;

GRANT SELECT ON app.review_decision TO authenticated;

GRANT INSERT (review_table, row_key, row_created_at, decision, chosen_gsis_id, chosen_player_key) ON app.review_decision TO authenticated;

GRANT UPDATE (withdrawn) ON app.review_decision TO authenticated;

CREATE POLICY etl_writer_select ON app.review_decision FOR SELECT TO etl_writer USING (true);

CREATE POLICY resolver_select ON app.review_decision FOR SELECT TO authenticated USING ((SELECT shared.caller_is_app_admin()) OR (SELECT shared.caller_is_league_commissioner('football')));

CREATE POLICY resolver_insert ON app.review_decision FOR INSERT TO authenticated WITH CHECK (((SELECT shared.caller_is_app_admin()) OR (SELECT shared.caller_is_league_commissioner('football'))) AND decided_by = (SELECT auth.uid()) AND NOT withdrawn);

CREATE POLICY resolver_withdraw ON app.review_decision FOR UPDATE TO authenticated USING (((SELECT shared.caller_is_app_admin()) OR (SELECT shared.caller_is_league_commissioner('football'))) AND NOT withdrawn AND (decided_by = (SELECT auth.uid()) OR (SELECT shared.caller_is_app_admin()))) WITH CHECK (((SELECT shared.caller_is_app_admin()) OR (SELECT shared.caller_is_league_commissioner('football'))) AND withdrawn);

CREATE VIEW app.review_open_checks WITH (security_invoker = true) AS
    SELECT r.check_name, r.table_name, r.row_key, r.detail, r.run_id, r.created_at, r.last_seen_at, r.pending
    FROM shared.review_open_checks() AS r(check_name, table_name, row_key, detail, run_id, created_at, last_seen_at, pending);

REVOKE ALL ON app.review_open_checks FROM PUBLIC, anon, authenticated;

GRANT SELECT ON app.review_open_checks TO authenticated;

CREATE VIEW app.review_open_dynasty_crosswalk WITH (security_invoker = true) AS
    SELECT r.source, r.source_player_id, r.source_player_name, r.source_position, r.source_team, r.gsis_id, r.player_key, r.match_method, r.match_score, r.resolved_date, r.source_uid, r.action, r.created_at
    FROM shared.review_open_dynasty_crosswalk() AS r(source, source_player_id, source_player_name, source_position, source_team, gsis_id, player_key, match_method, match_score, resolved_date, source_uid, action, created_at);

REVOKE ALL ON app.review_open_dynasty_crosswalk FROM PUBLIC, anon, authenticated;

GRANT SELECT ON app.review_open_dynasty_crosswalk TO authenticated;

CREATE VIEW app.review_open_fantrax_crosswalk WITH (security_invoker = true) AS
    SELECT r.scorer_id, r.player_name, r.position_raw, r.nfl_team, r.is_rookie, r.gsis_id, r.player_key, r.match_method, r.match_score, r.resolved_date, r.action, r.created_at
    FROM shared.review_open_fantrax_crosswalk() AS r(scorer_id, player_name, position_raw, nfl_team, is_rookie, gsis_id, player_key, match_method, match_score, resolved_date, action, created_at);

REVOKE ALL ON app.review_open_fantrax_crosswalk FROM PUBLIC, anon, authenticated;

GRANT SELECT ON app.review_open_fantrax_crosswalk TO authenticated;

CREATE VIEW app.review_open_fuzzy_matches WITH (security_invoker = true) AS
    SELECT r.new_name, r.new_name_clean, r.new_position, r.new_school, r.best_match_name, r.best_match_key, r.fuzzy_score, r.action, r.source, r.created_at
    FROM shared.review_open_fuzzy_matches() AS r(new_name, new_name_clean, new_position, new_school, best_match_name, best_match_key, fuzzy_score, action, source, created_at);

REVOKE ALL ON app.review_open_fuzzy_matches FROM PUBLIC, anon, authenticated;

GRANT SELECT ON app.review_open_fuzzy_matches TO authenticated;

CREATE FUNCTION ops.guard_review_decision() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path = ''
AS $fn$
DECLARE
    v_keys text[];
    v_open boolean;
BEGIN
    IF TG_OP = 'UPDATE' THEN
        IF OLD.withdrawn THEN
            RAISE EXCEPTION 'a withdrawn decision stays withdrawn';
        END IF;
        IF NOT NEW.withdrawn OR (NEW.decision_id, NEW.review_table, NEW.row_key, NEW.row_created_at, NEW.decision, NEW.chosen_gsis_id, NEW.chosen_player_key, NEW.decided_by, NEW.decided_at) IS DISTINCT FROM (OLD.decision_id, OLD.review_table, OLD.row_key, OLD.row_created_at, OLD.decision, OLD.chosen_gsis_id, OLD.chosen_player_key, OLD.decided_by, OLD.decided_at) THEN
            RAISE EXCEPTION 'a decision changes only by its withdrawal';
        END IF;
    END IF;
    IF TG_OP = 'INSERT' THEN
        v_keys := CASE NEW.review_table
            WHEN 'review_fuzzy_matches' THEN ARRAY['new_name', 'source']
            WHEN 'review_fantrax_crosswalk' THEN ARRAY['scorer_id']
            WHEN 'review_dynasty_crosswalk' THEN ARRAY['source_uid']
        END;
        IF v_keys IS NULL OR jsonb_typeof(NEW.row_key) IS DISTINCT FROM 'object' THEN
            RAISE EXCEPTION 'a decision names a review table that takes decisions, and its row as a JSON object';
        END IF;
        IF ARRAY(SELECT k FROM jsonb_object_keys(NEW.row_key) AS k ORDER BY k COLLATE "C") IS DISTINCT FROM v_keys
                OR EXISTS (SELECT 1 FROM jsonb_each(NEW.row_key) AS e WHERE jsonb_typeof(e.value) <> 'string') THEN
            RAISE EXCEPTION 'a decision names its row by the key columns of its table, each a JSON string';
        END IF;
    END IF;
    v_open := CASE NEW.review_table
        WHEN 'review_fuzzy_matches' THEN (SELECT r.resolved_at IS NULL FROM ops.review_fuzzy_matches r
            WHERE r.new_name = NEW.row_key ->> 'new_name' AND r.source = NEW.row_key ->> 'source' AND r.created_at = NEW.row_created_at FOR SHARE)
        WHEN 'review_fantrax_crosswalk' THEN (SELECT r.resolved_at IS NULL FROM ops.review_fantrax_crosswalk r
            WHERE r.scorer_id = NEW.row_key ->> 'scorer_id' AND r.created_at = NEW.row_created_at FOR SHARE)
        WHEN 'review_dynasty_crosswalk' THEN (SELECT r.resolved_at IS NULL FROM ops.review_dynasty_crosswalk r
            WHERE r.source_uid = NEW.row_key ->> 'source_uid' AND r.created_at = NEW.row_created_at FOR SHARE)
    END;
    IF v_open IS NULL THEN
        RAISE EXCEPTION 'no review row has this key';
    END IF;
    IF NOT v_open THEN
        RAISE EXCEPTION 'the review row is resolved: a run has applied or cleared it';
    END IF;
    IF TG_OP = 'UPDATE' THEN
        NEW.withdrawn_by := auth.uid();
        NEW.withdrawn_at := clock_timestamp();
    END IF;
    RETURN NEW;
END
$fn$;

REVOKE EXECUTE ON FUNCTION ops.guard_review_decision() FROM PUBLIC;

CREATE TRIGGER review_decision_guard BEFORE INSERT OR UPDATE ON app.review_decision FOR EACH ROW EXECUTE FUNCTION ops.guard_review_decision();

CREATE UNIQUE INDEX review_decision_one_live_idx ON app.review_decision (review_table, row_key, row_created_at) WHERE NOT withdrawn;
