-- registry_state sha256: 49756912b92034872a203112c155c37f2b82f675a1ef144d0c32f42701897783

ALTER TABLE ops.dim_fantasy_team_alias DROP CONSTRAINT dim_fantasy_team_alias_pkey;

ALTER TABLE ops.dim_fantasy_team_alias ADD CONSTRAINT dim_fantasy_team_alias_pkey PRIMARY KEY (name_clean, fantrax_team_id);
