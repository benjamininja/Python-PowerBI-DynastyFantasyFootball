-- registry_state sha256: a2f9d229bbf0a702114c3be34f3ebd39d59a00543bfe839f5d8cd40a99b7853d

CREATE FUNCTION shared.review_refused() RETURNS TABLE (decision_id text, code text)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''
AS $fn$
    SELECT split_part(r.resolution, ':', 2), split_part(r.resolution, ':', 3)
    FROM ops.review_fuzzy_matches r
    WHERE r.resolved_at IS NULL AND starts_with(r.resolution, 'refused:') AND ((SELECT shared.caller_is_app_admin()) OR (SELECT shared.caller_is_league_commissioner('football')))
    UNION ALL
    SELECT split_part(r.resolution, ':', 2), split_part(r.resolution, ':', 3)
    FROM ops.review_fantrax_crosswalk r
    WHERE r.resolved_at IS NULL AND starts_with(r.resolution, 'refused:') AND ((SELECT shared.caller_is_app_admin()) OR (SELECT shared.caller_is_league_commissioner('football')))
    UNION ALL
    SELECT split_part(r.resolution, ':', 2), split_part(r.resolution, ':', 3)
    FROM ops.review_dynasty_crosswalk r
    WHERE r.resolved_at IS NULL AND starts_with(r.resolution, 'refused:') AND ((SELECT shared.caller_is_app_admin()) OR (SELECT shared.caller_is_league_commissioner('football')))
$fn$;

REVOKE EXECUTE ON FUNCTION shared.review_refused() FROM PUBLIC;

GRANT USAGE ON SCHEMA shared TO authenticated;

GRANT EXECUTE ON FUNCTION shared.review_refused() TO authenticated;

GRANT USAGE ON SCHEMA app TO authenticated;

REVOKE ALL ON SCHEMA app FROM anon;

REVOKE ALL ON ALL TABLES IN SCHEMA app FROM anon;

ALTER DEFAULT PRIVILEGES IN SCHEMA app REVOKE ALL ON TABLES FROM anon;

CREATE VIEW app.review_refused WITH (security_invoker = true) AS
    SELECT r.decision_id, r.code
    FROM shared.review_refused() AS r(decision_id, code);

REVOKE ALL ON app.review_refused FROM PUBLIC, anon, authenticated;

GRANT SELECT ON app.review_refused TO authenticated;
