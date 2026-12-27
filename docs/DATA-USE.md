# How this project uses other sites' data

Last updated: 2026-12-20

Material changes are noted here, at the top. Every change to this page goes
through a pull request.

- 2026-12-20: The project is growing from one football league to three
  leagues. Fantrax now issues a key for its published interface and updated
  its terms on 2026-12-15. This page follows both. Section 1 now says how
  the project's costs are paid; no league money has been paid out for them.
- 2026-11-28: Until this day a scheduled script signed in to Fantrax as a
  commissioner, at most once a day. That has stopped.

## 1. Who we are

This page is signed by Benjamin Hanna, co-commissioner of the "Dead Money"
Fantasy Football league. The league is one private league of 28 teams. This
project, Mouserat, is its data pipeline, report, Discord bot and trade tool.

The project is growing to a baseball and a basketball league, also private
and also on Fantrax. A partner runs the baseball league's data work in a
separate repository. The reading promises below cover the football project.

The project supports leagues that are hosted on Fantrax. It hosts no leagues
itself, and it does not use Fantrax's data to copy, move or recreate a
league on another service. It adds what the league needs and Fantrax does
not offer, such as our contract and dead money rules.

Members pay dues, which pay for prizes and the league's site fees. Dues
left over after that go back to all teams equally. The project's running
costs are not paid from the dues or prizes held in the Fantrax Treasurer.
This season Benjamin Hanna pays them. After this season, members may give to
a separate fund for the project. Giving is voluntary, and the fund only pays
back actual costs. Nobody is paid, or given free or reduced dues, for their
work. So far, nothing has been paid out. The project sells nothing, shows no
ads and makes no profit.

## 2. Why we publish

Owners come first in this project ([docs/PRINCIPLES.md](PRINCIPLES.md)).
We publish the league's data so every member can see how their league is
run. That is the whole purpose.

## 3. How we read: five promises

1. Our scheduled readers send an identifying User-Agent that links to this
   page.
2. We honour robots.txt: the `User-agent: *` group, and any lines that name
   our agent.
3. We run at most one scheduled run a day per source. No scheduled run
   signs in to Fantrax: our scheduled reads of Fantrax use only its
   published `fxea` interface. Fantrax requires a key on each call; we never
   publish ours. These reads are limited to the league's settings, rosters,
   standings, matchup scores and draft picks, and the player ID list. We
   write nothing to Fantrax: decisions made in our app are saved in our own
   database. A commissioner downloads the league's transaction history by
   hand, with the site's own download button, about once a week.
4. A 403 is never retried. A 429 makes us back off.
5. We check each site's terms before we build a reader for it, and again
   each season.

## 4. What we publish and what we never publish

**Published:**
- the league's own data;
- numbers we compute ourselves;
- a source's data, only where its terms allow it, with credit.

**Never published:**
- owners' personal details;
- real-money amounts, apart from the buy-in, prizes and other prices written
  in the league's own [bylaws](league/BYLAWS-2026-27.md) (league salaries are
  game numbers and are published);
- raw captures of other sites' pages;
- source data that its terms do not allow us to publish.

Fantrax's ADP left our published files on 2026-12-27. Older copies stay in
the repository's history.

## 5. Credit

Every place that shows a source's data credits that source by name, and by
link where the site's terms allow it.

Credit that a source's licence requires on this page itself:

- **nflverse** data is used under CC BY 4.0. Credit nflverse as the data
  source: <https://nflverse.com>.

## 6. Takedowns

If a site asks us to stop, then within 72 hours:

- the reader stops;
- that source's rows leave the next published snapshot;
- the source's terms record in [SOURCES.md](SOURCES.md) notes the request.

On request, we also scrub the source's files from the repository's history.

## 7. About AI

The scheduled readers are ordinary scripts. They send their own User-Agent.
AI agents (Claude) help write the code and run one-off checks. Those checks
stop at any robots.txt line that names them.

## 8. Contact

Write to benjamin.hanna77@gmail.com for data-use questions and takedown requests.

## 9. Each source in detail

[SOURCES.md](SOURCES.md) lists every source: what we read, how often, under
which terms, and any permission we have asked for or been given.
