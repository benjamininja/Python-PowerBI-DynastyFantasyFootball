"use strict";

const OVERVIEW_URL = "data/overview.json";
const BYLAWS_FILE = "https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/blob/main/docs/league/BYLAWS-2026-27.md";
const BYLAWS = {
  4: { label: "Sec. 4", anchor: "sec-4--scoring--matchups" },
  12: { label: "Sec. 12", anchor: "sec-12--player-contracts--re-signs" },
  13: { label: "Sec. 13", anchor: "sec-13--postseason--lotto" },
};
const FANTRAX_URL = `https://www.fantrax.com/fantasy/league/${Desk.FANTRAX_LEAGUE_ID}/home`;
const CONTRACTS_PAGE = "contracts.html";
const EASTERN = "America/New_York";
const MAX_LINES = 6;
const LAST_DAYS_COUNTED = 20;
const NOT_AVAILABLE = "Not available";
const NO_VALUE = "–";
const LOADING = "Loading…";
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const MS_PER_DAY = 86400000;
const ALL_LEAGUES = "*";
const SET_NOTES = {
  contract: "Free agent pickups are left out of the ranks and the age.",
  all: "Free agent pickups count in the ranks and the age.",
};
const TERMS = [
  ["Cap room", "The cap left after the salaries counted and the Dead Money, with any Reinvestment Tier, as the league's ledger figures it."],
  ["League rank", "Teams are ranked at each position by the average value of the players counted, on a scale of 0 to 100. The values are those of Trade-Bud's balanced setting."],
  ["Age", "The average age of the players counted."],
  ["Activity", "Active, occasional or inactive, from three counts of this season that weigh the same: trade pieces, waiver moves and free agent moves. A claim and the drop made with it are two moves. Active is the top third of the league. Inactive is no move at all."],
  ["Pieces out / in", "Every player and every draft pick a team gave (out) or got (in) by trade this season."],
];
const FIXED_COLUMNS = [
  { key: "team", label: "Team", first: "asc" },
  { key: "cap", label: "Cap room", first: "desc" },
  { key: "age", label: "Age", first: "asc" },
  { key: "activity", label: "Activity", first: "desc" },
  { key: "pieces", label: "Pieces out / in", first: "desc" },
];
const ROLE_ORDER = ["owner", "commissioner", "app_admin"];

const el = (id) => document.getElementById(id);

const state = {
  read: { session: null, failed: false, teams: [], roles: [], callbackError: null },
  file: null,
  readDone: false,
  fileDone: false,
  conference: null,
  set: "contract",
  sort: { key: "team", dir: "asc" },
};

function node(tag, text, className) {
  const made = document.createElement(tag);
  if (text !== undefined && text !== null) {
    made.textContent = text;
  }
  if (className) {
    made.className = className;
  }
  return made;
}

function link(text, href, external) {
  const made = node("a", text);
  made.href = href;
  if (external) {
    made.rel = "noopener noreferrer";
  }
  return made;
}

async function readOverview() {
  try {
    const response = await fetch(OVERVIEW_URL);
    if (!response.ok) {
      return null;
    }
    const file = await response.json();
    if (!file || !Array.isArray(file.teams) || !Array.isArray(file.positions)) {
      return null;
    }
    return file;
  } catch (failure) {
    return null;
  }
}

function ordinal(number) {
  const tail = number % 100;
  if (tail >= 11 && tail <= 13) {
    return `${number}th`;
  }
  return `${number}${["th", "st", "nd", "rd"][number % 10] || "th"}`;
}

function money(value) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) {
    return NOT_AVAILABLE;
  }
  const millions = (Math.abs(Number(value)) / 1000000).toFixed(1);
  return `${Number(value) < 0 && Number(millions) !== 0 ? "-" : ""}$${millions}M`;
}

function plainDay(text) {
  const parts = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(text || ""));
  return parts ? { y: Number(parts[1]), m: Number(parts[2]), d: Number(parts[3]) } : null;
}

const EASTERN_DAY = new Intl.DateTimeFormat("en-US", { timeZone: EASTERN, year: "numeric", month: "numeric", day: "numeric" });

function easternDay(date) {
  const found = {};
  for (const part of EASTERN_DAY.formatToParts(date)) {
    found[part.type] = Number(part.value);
  }
  return { y: found.year, m: found.month, d: found.day };
}

const dayIndex = (day) => Math.round(Date.UTC(day.y, day.m - 1, day.d) / MS_PER_DAY);
const shortDay = (day) => `${MONTHS[day.m - 1]} ${day.d}`;
const longDay = (day) => `${MONTHS[day.m - 1]} ${day.d}, ${day.y}`;

function distance(days) {
  if (days <= 0) {
    return "today";
  }
  if (days === 1) {
    return "tomorrow";
  }
  if (days <= LAST_DAYS_COUNTED) {
    return `in ${days} days`;
  }
  return `in ${Math.round(days / 7)} weeks`;
}

function easternText(date, options) {
  return date.toLocaleString("en-US", { timeZone: EASTERN, ...options });
}

function instantText(iso) {
  const date = new Date(iso);
  if (!iso || Number.isNaN(date.getTime())) {
    return "unknown";
  }
  return `${easternText(date, { dateStyle: "medium", timeStyle: "short" })} ET`;
}

function dayText(text) {
  const day = plainDay(text);
  return day ? longDay(day) : "unknown";
}

function bylaws(section) {
  const entry = BYLAWS[section];
  return { text: `Bylaws ${entry.label}`, href: `${BYLAWS_FILE}#${entry.anchor}`, external: true };
}

function ownsTeam(read) {
  return read.teams.length > 0;
}

function isFootballCommissioner(read) {
  return Desk.mayReview(read.roles.filter((r) => r.role === "commissioner"));
}

function describe(entry, file, owns) {
  const fact = entry.fact;
  const links = [];
  let title = "";
  let mark = null;
  let sentence = null;
  let section = 13;
  if (fact.kind === "lineup") {
    section = fact.playoff ? 13 : 4;
    if (owns) {
      title = fact.last ? "Set your last lineup" : `Set your lineup for week ${fact.week}`;
      mark = "You";
      const weekday = easternText(entry.when, { weekday: "long" });
      const time = easternText(entry.when, { hour: "numeric", minute: "2-digit" });
      sentence = `Week ${fact.week} starts ${weekday} at ${time} ET.`;
      links.push({ text: "Open in Fantrax", href: FANTRAX_URL, external: true });
    } else {
      title = `Week ${fact.week} starts`;
      sentence = fact.last ? "The last lineups of the season: the MEGA Bowl and the Lotto Grand Finale." : null;
    }
  } else if (fact.kind === "results") {
    title = "The season's last results";
    sentence = "Champion, runner-up and the lotto balls are known. Every ball is in the draw for the draft order.";
  } else if (fact.kind === "choices_due") {
    section = 12;
    sentence = "Choices are private until then.";
    if (owns) {
      title = "Keep or let go your free agent pickups";
      mark = "You";
      links.push({ text: "Open Teams", href: CONTRACTS_PAGE, external: false });
    } else {
      title = "The keep choices close";
    }
  } else if (fact.kind === "choices_final") {
    section = 12;
    title = "Keep choices become final";
    sentence = "After that no choice changes.";
  } else {
    section = 12;
    title = `The ${file.next_season_id} season starts`;
    sentence = "Contracts move up a year, and kept pickups go on an X contract.";
  }
  links.push(bylaws(section));
  return { title, mark, sentence, links };
}

function movesLine(entry, owns) {
  const links = [];
  if (owns) {
    links.push({ text: "See the players", href: CONTRACTS_PAGE, external: false });
  }
  links.push({ text: "Open in Fantrax", href: FANTRAX_URL, external: true });
  const noun = entry.count === 1 ? "contract" : "contracts";
  const where = entry.move_to === "1st" ? "from Minor to 1st" : "back to Minor";
  return {
    day: "Now",
    distance: "due",
    title: `${entry.count} ${noun} to move ${where}`,
    mark: "Commissioners",
    sentence: "The commissioners make these moves in Fantrax.",
    links,
  };
}

function datedLines(file, now) {
  const today = dayIndex(easternDay(new Date(now)));
  const kept = [];
  for (const fact of file.coming_up || []) {
    const plain = plainDay(fact.at);
    if (plain) {
      const index = dayIndex(plain);
      if (index >= today) {
        kept.push({ fact, plain: true, index, ms: 0, day: plain, when: null });
      }
      continue;
    }
    const when = new Date(fact.at);
    if (Number.isNaN(when.getTime()) || when.getTime() <= now) {
      continue;
    }
    const day = easternDay(when);
    kept.push({ fact, plain: false, index: dayIndex(day), ms: when.getTime(), day, when });
  }
  kept.sort((a, b) => a.index - b.index || Number(a.plain) - Number(b.plain) || a.ms - b.ms);
  let lineupShown = false;
  const lines = [];
  for (const entry of kept) {
    if (entry.fact.kind === "lineup") {
      if (lineupShown) {
        continue;
      }
      lineupShown = true;
    }
    const said = describe(entry, file, ownsTeam(state.read));
    lines.push({ day: shortDay(entry.day), distance: distance(entry.index - today), ...said });
  }
  return lines;
}

function comingLines(file, now) {
  const lines = [];
  if (isFootballCommissioner(state.read)) {
    for (const entry of file.moves_due || []) {
      if (entry.list_name === "minor-to-1st" && (entry.move_to === "1st" || entry.move_to === "Minor") && entry.count > 0) {
        lines.push(movesLine(entry, ownsTeam(state.read)));
      }
    }
  }
  return lines.concat(datedLines(file, now)).slice(0, MAX_LINES);
}

function lineNode(line) {
  const item = node("li");
  const when = node("div", null, "when");
  when.appendChild(node("span", line.day, "day"));
  when.appendChild(node("span", line.distance, "muted distance"));
  const what = node("div", null, "what");
  const title = node("p", line.title, "title");
  if (line.mark) {
    title.appendChild(node("span", line.mark, "mark"));
  }
  what.appendChild(title);
  if (line.sentence) {
    what.appendChild(node("p", line.sentence, "muted sentence"));
  }
  const links = node("p", null, "links");
  for (const entry of line.links) {
    links.appendChild(link(entry.text, entry.href, entry.external));
  }
  what.appendChild(links);
  item.appendChild(when);
  item.appendChild(what);
  return item;
}

function paintComing() {
  if (!state.fileDone) {
    return;
  }
  const list = el("coming-list");
  list.replaceChildren();
  el("coming-loading").hidden = true;
  el("overview-error").hidden = state.file !== null;
  el("coming-empty").hidden = true;
  list.hidden = true;
  if (state.file === null) {
    return;
  }
  const lines = comingLines(state.file, Date.now());
  if (lines.length === 0) {
    el("coming-empty").hidden = false;
    return;
  }
  for (const line of lines) {
    list.appendChild(lineNode(line));
  }
  list.hidden = false;
}

function teamName(team) {
  return team.team_name || team.team_key;
}

// The own teams in the league order: each joined to its entry of the overview file for the conference and the
// name. Where the file could not be read there is neither, and they stand by team_key.
function ownTeamsInOrder(own) {
  const file = state.file;
  if (file === null) {
    return [...own].sort((a, b) => String(a.team_key).localeCompare(String(b.team_key)));
  }
  const joined = own.map((team) => ({ ...team, ...(file.teams.find((t) => t.team_key === team.team_key) || {}) }));
  return joined.sort(Desk.byLeagueOrder);
}

function blockOf(team) {
  return team.sets[state.set];
}

function extremes(file, team) {
  const ranked = [];
  for (const position of file.positions) {
    const cell = blockOf(team).positions[position.position];
    if (cell && cell.has_values && cell.rank !== null) {
      ranked.push({ position: position.position, rank: cell.rank });
    }
  }
  if (ranked.length < 2) {
    return null;
  }
  let highest = ranked[0];
  let lowest = ranked[0];
  for (const item of ranked) {
    if (item.rank < highest.rank) {
      highest = item;
    }
    if (item.rank > lowest.rank) {
      lowest = item;
    }
  }
  return `Highest ${highest.position} (${ordinal(highest.rank)}), lowest ${lowest.position} (${ordinal(lowest.rank)})`;
}

function roleLabel(row) {
  if (row.role === "commissioner") {
    return `Commissioner, ${row.league_key}`;
  }
  if (row.role === "app_admin") {
    return row.league_key === ALL_LEAGUES ? "App admin, all leagues" : `App admin, ${row.league_key}`;
  }
  return null;
}

function show(id) {
  for (const section of ["loading", "signed-out", "signed-in"]) {
    el(section).hidden = section !== id;
  }
}

function renderSignedOut(errorCode) {
  show("signed-out");
  const message = el("signin-error");
  if (errorCode === "provider_email_needs_verification") {
    message.textContent = "Discord has not verified your email. Verify it in Discord's settings, then sign in again.";
    message.hidden = false;
  } else if (errorCode) {
    message.textContent = "The sign-in did not finish. Try again. If you opened this page inside Discord, open it in your phone's browser and sign in there. Also check that your Discord account has a verified email.";
    message.hidden = false;
  } else {
    message.hidden = true;
  }
}

function sentencesFor(read) {
  const held = [];
  if (ownsTeam(read)) {
    held.push("As an owner: read every team, use Trade-Bud, and keep or let go your own pickups while that window is open.");
  }
  if (isFootballCommissioner(read)) {
    held.push("As a commissioner: settle the review queue.");
  }
  if (read.roles.some((r) => r.role === "app_admin")) {
    held.push("As an app admin: settle the review queue.");
  }
  return held;
}

function otherRoles(read) {
  const rows = read.roles.filter((r) => ROLE_ORDER.includes(r.role) && r.role !== "owner"
    && !Desk.mayReview([r])).map((r) => roleLabel({ role: r.role, league_key: String(r.league_key) }));
  return rows.sort();
}

function teamItem(team) {
  const item = node("li");
  item.dataset.team = team.team_key;
  const name = state.file && state.file.teams.find((t) => t.team_key === team.team_key);
  item.appendChild(link(name ? teamName(name) : team.team_key, `${CONTRACTS_PAGE}#${encodeURIComponent(team.team_key)}`, false));
  item.appendChild(node("span", `Cap room ${name ? money(name.cap_room) : NOT_AVAILABLE}`, "team-room"));
  const line = name && extremes(state.file, name);
  if (line) {
    item.appendChild(node("p", line, "muted team-line"));
  }
  return item;
}

function paintReader() {
  if (!state.readDone) {
    return;
  }
  const read = state.read;
  if (!read.session) {
    renderSignedOut(read.callbackError);
    return;
  }
  show("signed-in");
  const body = el("reader-body");
  body.replaceChildren();
  if (read.failed) {
    const failed = node("p", "Your roles could not be read. Try again later.", "error");
    failed.id = "read-error";
    body.appendChild(failed);
    return;
  }
  const can = sentencesFor(read);
  if (ownsTeam(read)) {
    body.appendChild(node("h2", "Your teams"));
    const list = node("ul");
    list.id = "teams-list";
    if (state.fileDone) {
      for (const team of ownTeamsInOrder(read.teams)) {
        list.appendChild(teamItem(team));
      }
    } else {
      list.appendChild(node("li", LOADING));
    }
    body.appendChild(list);
  }
  if (can.length > 0) {
    body.appendChild(node("h2", "What you can do"));
    const list = node("ul");
    list.id = "can-do";
    for (const sentence of can) {
      list.appendChild(node("li", sentence));
    }
    body.appendChild(list);
  } else if (!ownsTeam(read)) {
    body.appendChild(node("h2", "You have no team here"));
    body.appendChild(node("p", "You are signed in, but your Discord account has no team and no role in this league. You can read the overview. Do you own a team? Ask a commissioner to link this Discord account to it. Check that you used the Discord account you gave the commissioner."));
  }
  const others = otherRoles(read);
  if (others.length > 0) {
    const list = node("ul", null, "muted");
    list.id = "other-roles";
    for (const label of others) {
      list.appendChild(node("li", label));
    }
    body.appendChild(list);
  }
}

function sortValue(team, key) {
  const block = blockOf(team);
  if (key === "cap") {
    return team.cap_room;
  }
  if (key === "age") {
    return block.age;
  }
  if (key === "activity") {
    return team.activity_score;
  }
  if (key === "pieces") {
    return team.pieces_out === null || team.pieces_in === null ? null : team.pieces_out - team.pieces_in;
  }
  const cell = block.positions[key.slice(4)];
  return cell && cell.has_values ? cell.rank : null;
}

function isMissing(value) {
  return value === null || value === undefined || (typeof value === "number" && Number.isNaN(value));
}

function sortedTeams(teams) {
  const { key, dir } = state.sort;
  const sign = dir === "asc" ? 1 : -1;
  return [...teams].sort((a, b) => {
    if (key === "team") {
      return sign * Desk.byLeagueOrder(a, b);
    }
    const left = sortValue(a, key);
    const right = sortValue(b, key);
    if (isMissing(left) && isMissing(right)) {
      return Desk.byLeagueOrder(a, b);
    }
    if (isMissing(left)) {
      return 1;
    }
    if (isMissing(right)) {
      return -1;
    }
    const order = typeof left === "string" ? left.localeCompare(right) : left - right;
    return order !== 0 ? sign * order : Desk.byLeagueOrder(a, b);
  });
}

function columns(file) {
  return FIXED_COLUMNS.concat(file.positions.map((p) => ({
    key: `pos:${p.position}`, label: p.position, first: "asc", side: p.side, position: p.position,
  })));
}

function paintHeadings() {
  for (const th of el("league-table").querySelectorAll("th")) {
    const active = th.dataset.key === state.sort.key;
    th.setAttribute("aria-sort", active ? (state.sort.dir === "asc" ? "ascending" : "descending") : "none");
    th.querySelector(".arrow").textContent = active ? (state.sort.dir === "asc" ? "▲" : "▼") : "";
  }
}

function buildHeadings(file) {
  const row = node("tr");
  for (const column of columns(file)) {
    const th = node("th", null, column.key === "team" ? "team" : "");
    th.scope = "col";
    th.dataset.key = column.key;
    const button = node("button", column.label);
    button.type = "button";
    button.appendChild(node("span", "", "arrow"));
    button.querySelector(".arrow").setAttribute("aria-hidden", "true");
    button.addEventListener("click", () => {
      if (state.sort.key === column.key) {
        state.sort = { key: column.key, dir: state.sort.dir === "asc" ? "desc" : "asc" };
      } else {
        state.sort = { key: column.key, dir: column.first };
      }
      paintHeadings();
      paintRows();
    });
    th.appendChild(button);
    row.appendChild(th);
  }
  el("league-table").tHead.replaceChildren(row);
  paintHeadings();
}

function cell(text, className) {
  return node("td", text, className);
}

function rowFor(file, team) {
  const block = blockOf(team);
  const mine = state.read.teams.some((t) => t.team_key === team.team_key);
  const row = node("tr");
  row.dataset.team = team.team_key;
  const first = node("td", null, "team");
  const nameLine = node("div", null, "team-name");
  if (Desk.isMember(state.read)) {
    nameLine.appendChild(link(teamName(team), `${CONTRACTS_PAGE}#${encodeURIComponent(team.team_key)}`, false));
  } else {
    nameLine.appendChild(node("span", teamName(team)));
  }
  if (mine) {
    nameLine.appendChild(node("span", " (yours)", "yours"));
  }
  first.appendChild(nameLine);
  const line = extremes(file, team);
  if (line) {
    first.appendChild(node("div", line, "muted extremes"));
  }
  row.appendChild(first);
  row.appendChild(cell(money(team.cap_room), "cap"));
  row.appendChild(cell(isMissing(block.age) ? NOT_AVAILABLE : Number(block.age).toFixed(1), "age"));
  row.appendChild(cell(team.activity ? team.activity[0].toUpperCase() + team.activity.slice(1) : NOT_AVAILABLE, "activity"));
  row.appendChild(cell(isMissing(team.pieces_out) || isMissing(team.pieces_in) ? NOT_AVAILABLE : `${team.pieces_out} / ${team.pieces_in}`, "pieces"));
  for (const position of file.positions) {
    const found = block.positions[position.position];
    const has = Boolean(found && found.has_values && found.rank !== null);
    const classes = ["rank", position.side];
    if (has && found.top_third) {
      classes.push("top");
    }
    const td = cell(has ? String(found.rank) : NO_VALUE, classes.join(" "));
    td.dataset.position = position.position;
    row.appendChild(td);
  }
  return row;
}

function paintRows() {
  const file = state.file;
  const shown = file.teams.filter((t) => state.conference === null || t.conference_name === state.conference);
  el("league-table").tBodies[0].replaceChildren(...sortedTeams(shown).map((team) => rowFor(file, team)));
}

function pressed(button, on) {
  button.setAttribute("aria-pressed", on ? "true" : "false");
}

function paintControls() {
  for (const button of el("conference-buttons").querySelectorAll("button")) {
    pressed(button, (button.dataset.conference || null) === state.conference);
  }
  pressed(el("set-contract"), state.set === "contract");
  pressed(el("set-all"), state.set === "all");
  el("set-note").textContent = SET_NOTES[state.set];
}

function buildConferenceButtons(file) {
  const names = [...new Set(file.teams.map((t) => t.conference_name).filter((n) => n))].sort();
  const group = el("conference-buttons");
  group.replaceChildren();
  for (const name of [null, ...names]) {
    const button = node("button", name === null ? "All teams" : name);
    button.type = "button";
    if (name !== null) {
      button.dataset.conference = name;
    }
    button.addEventListener("click", () => {
      state.conference = name;
      paintControls();
      paintRows();
    });
    group.appendChild(button);
  }
}

function buildTerms(file) {
  const terms = el("terms");
  terms.replaceChildren();
  for (const [name, text] of TERMS) {
    terms.appendChild(node("dt", name));
    terms.appendChild(node("dd", text));
  }
  const week = plainDay(file.values_week);
  el("dates-line").textContent = `Rosters: ${instantText(file.roster_captured_at)}. `
    + `Dead Money, activity and pieces: ${dayText(file.dead_money_as_of)}. `
    + `Player values: ${week ? `the week to ${longDay(week)}` : "unknown"}.`;
}

function setPlayers(chosen) {
  state.set = chosen;
  paintControls();
  paintRows();
  if (state.read.session) {
    paintReader();
  }
}

function buildLeague() {
  const file = state.file;
  el("league").hidden = file === null;
  if (file === null) {
    return;
  }
  el("rank-line").textContent = `League rank at each position, ${ordinal(1)} to ${ordinal(file.n_teams)}, by average player value. Shaded: the top third.`;
  buildConferenceButtons(file);
  buildHeadings(file);
  buildTerms(file);
  paintControls();
  paintRows();
}

function fileArrived(file) {
  state.file = file;
  state.fileDone = true;
  paintComing();
  buildLeague();
  paintReader();
}

function rolesArrived(read) {
  state.read = read;
  state.readDone = true;
  paintReader();
  paintComing();
  if (state.file !== null) {
    paintRows();
  }
}

async function load() {
  await Promise.all([readOverview().then(fileArrived), Desk.read().then(rolesArrived)]);
}

document.addEventListener("desk:signin-failed", () => {
  state.read.callbackError = "start_failed";
  paintReader();
});

el("set-contract").addEventListener("click", () => setPlayers("contract"));
el("set-all").addEventListener("click", () => setPlayers("all"));

window.addEventListener("pageshow", (event) => {
  if (event.persisted && Desk.client) {
    load();
  }
});

if (Desk.client) {
  load().then(() => {
    Desk.client.auth.onAuthStateChange((event) => {
      if (event === "SIGNED_OUT") {
        setTimeout(load, 0);
      }
    });
  });
} else {
  el("loading").querySelector("p").textContent = "The sign-in library did not load. Reload the page to try again.";
  readOverview().then((file) => {
    state.file = file;
    state.fileDone = true;
    paintComing();
    buildLeague();
  });
}
