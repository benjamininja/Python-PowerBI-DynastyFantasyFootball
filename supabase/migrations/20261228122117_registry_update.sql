-- registry_state sha256: f9edf4fee202f9b4e790bf3021ee48f672c031b1a988b34a954e4d97bb7da34a

DO $$
DECLARE
    n bigint;
BEGIN
    SELECT count(*) INTO n FROM ops.change_poll_state;
    IF n > 0 THEN
        RAISE EXCEPTION 'ops.change_poll_state holds % row(s): not dropped (#551)', n;
    END IF;
END
$$;

DROP TABLE ops.change_poll_state;
