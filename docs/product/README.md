# Product pages

Who GM Desk, the trade tool and the Discord bot are for, and what each role
needs, does today and may and may not do. Written by
[#1042](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1042),
so that a ticket about a page cites one place and does not work the same
question out again.

Three roles: **owner**, **commissioner** and **app admin**
([ADR-0026](../adr/0026-app-roles-commissioner-actions-and-phases.md),
decision 1). A visitor with no sign-in has no role and gets no persona.

These pages are read on GitHub. They are not part of the published site,
whose pages are under `docs/site/pages/`.

## The pages

| Page | What it holds | State | Ticket |
|---|---|---|---|
| [README.md](README.md) | This outline | In the PR of #1042 | [#1042](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1042) |
| [context.md](context.md) | What the three tools are, who uses them, their limits, and the league's principles they keep | In the PR of #1042 | [#1042](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1042) |
| [personas.md](personas.md) | One part per role: need, today, may, may not, open questions | In the PR of #1042 | [#1042](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1042) |
| Journeys | What each role does, step by step, in each tool | Planned, as a ticket of its own after #1042 | Not filed |
| Tests per journey | One check for each journey | Only if the journeys prove useful | Not filed |

The last two rows are from the text of #1042 ("Template").

## How a ticket cites a page

Name the file and the heading, and use a relative link, for example
`docs/product/personas.md`, "Commissioner, What they may not do".

## Rules for the text

- A persona is a role, never a person. No owner's name, team, Discord
  account or Supabase account appears on any of these pages.
- Each claim links the ADR, ticket or page that says it.
- What the record does not show is an open question. It is never guessed.
- Built is told apart from decided. A thing that is only decided, or only
  planned, says so.
- Where two records disagree on what a role needs or may do, the page names
  both and does not choose. The owner or the planner rules.
