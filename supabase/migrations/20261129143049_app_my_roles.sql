-- registry_state sha256: c8ee050a3e1789c49b2854b1c9f2d45abd814621d12071e7295f5fd1cdae0fd1

CREATE FUNCTION shared.caller_roles() RETURNS TABLE (role text, league_key text)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''
AS $fn$
    SELECT r.role, r.league_key
    FROM shared.app_role r
    JOIN auth.identities i ON i.provider = 'discord' AND i.provider_id = r.discord_user_id
    WHERE r.role IN ('commissioner', 'app_admin') AND i.user_id = auth.uid()
$fn$;

REVOKE EXECUTE ON FUNCTION shared.caller_roles() FROM PUBLIC;

GRANT USAGE ON SCHEMA shared TO authenticated;

GRANT EXECUTE ON FUNCTION shared.caller_roles() TO authenticated;

GRANT USAGE ON SCHEMA app TO authenticated;

REVOKE ALL ON SCHEMA app FROM anon;

REVOKE ALL ON ALL TABLES IN SCHEMA app FROM anon;

ALTER DEFAULT PRIVILEGES IN SCHEMA app REVOKE ALL ON TABLES FROM anon;

CREATE VIEW app.my_roles WITH (security_invoker = true) AS
    SELECT r.role, r.league_key
    FROM shared.caller_roles() AS r(role, league_key);

REVOKE ALL ON app.my_roles FROM PUBLIC, anon, authenticated;

GRANT SELECT ON app.my_roles TO authenticated;
