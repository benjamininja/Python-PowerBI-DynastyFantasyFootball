"""The four signed-in people of the app page's tests (#786).

READS is what the page's two reads (app.my_teams and app.my_roles) give each
of them. The pg test in test_migrations_apply.py proves the throwaway database
gives exactly these rows; the browser test answers the page with them and
checks SHOWN, what the page then shows. All ids and teams are made up.
migrate.yml's validate job runs on tests/test_migrations_*.py, not on this file:
a change here goes with a change to that test, or #803 adds this file to the list.
"""

READS = {
    "commissioner": {"my_teams": [], "my_roles": [{"role": "commissioner", "league_key": "football"}]},
    "app_admin": {"my_teams": [], "my_roles": [{"role": "app_admin", "league_key": "*"}]},
    "owner": {"my_teams": [{"team_key": "T"}], "my_roles": []},
    "no_role": {"my_teams": [], "my_roles": []},
}

SHOWN = {
    "commissioner": ["Commissioner, football"],
    "app_admin": ["App admin, all leagues"],
    "owner": ["Owner of 1 team"],
    "no_role": [],
}

IN_THE_ROLES_WORLD = {
    "commissioner": "commissioner",
    "app_admin": "app_admin",
    "owner": "owner_of_team",
    "no_role": "stranger",
}
