"use strict";

const CONTRACTS_URL = "data/contracts.json";
const OVERVIEW_URL = "data/overview.json";
const LOADING = "Loading…";
const NO_VALUE = "–";
const MINUS = "\u2212";
const STANDING_FAILED = "Where the team stands could not be read. Try again later.";
const VALUES_UNREADABLE = "The player values could not be read, so no rank is shown.";
// The two sentences of the front page's note line (app.js SET_NOTES, held equal by a test), then the one more.
const SET_NOTES = {
  contract: "Free agent pickups are left out of the ranks and the age.",
  all: "Free agent pickups count in the ranks and the age.",
};
const BALANCED_NOTE = "The values are those of Trade-Bud's balanced setting.";
const SET_WORDS = { contract: "contract players only", all: "all players" };
const SET_BUTTONS = [["contract", "Contract players only"], ["all", "All players"]];
const SVG_NS = "http://www.w3.org/2000/svg";
const RADAR = { width: 400, height: 350, cx: 200, cy: 180, radius: 125, labelAt: 1.13, floor: 0.06 };
const FA_KIND = "fa_keep";
const DUPLICATE_KEY = "23505";
const NOT_KNOWN = "Not known";
const WITH_KEPT = "with the kept players";
const NO_FREE_AGENTS_YET = "no free agents yet";
const DUE = "due";
const DUE_WORDS = "Due now on top, then due within 7 days, then the most games.";
const DUE_WORDS_BACK = "Not yet due first, then due within 7 days, then due now, the fewest games first.";
// Sec. 12 of the bylaws (the front page's app.js holds the same address: a test holds the two equal).
const BYLAWS_SEC_12 = "https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/blob/main/docs/league/BYLAWS-2026-27.md#sec-12--player-contracts--re-signs";
const FANTRAX_TEAM = "https://www.fantrax.com/fantasy/league";
const NOT_SAVED = "The choice was not saved. The window may be closed or the save was refused. Reload to see what is saved.";
const NEXT_SEASON_OWN = "Next season counts the contracts already set for it. The key figure for next season's cap room takes off the free agents you keep.";
const NEXT_SEASON_OTHER = "Next season counts the contracts already set for it, and no free agents yet.";
const NEXT_SEASON_PUBLISHED = "Next season counts the contracts already set for it. The key figure for next season's cap room takes off the free agents kept.";
const DECISION_WORDS = {
  kept: "Kept",
  let_go: "Let go",
  no_choice: "No choice made",
  not_applicable: "N/A: claimed after the deadline",
};
const KEPT_LABEL = "X";
const TO_DECIDE = "To decide";
const SAVED = "Saved.";
const MILLION = 1000000;
const LINEUP_ORDER = ["Starter", "Bench", "IR", "Minors"];
const OTHER = "Other";
const FIRST_MARK = "*";
const DUE_NOW = "Due now";
const NO_GAME_COUNT = "No game count yet";
const FANTRAX_PLAYER = "https://www.fantrax.com/player";
const SIDE_NAMES = { offense: "Offense", defense: "Defense" };
const DECISION_FILTERS = {
  all: { key: "all", name: "All" },
  to_decide: { key: "to_decide", name: "To decide" },
  kept: { key: "kept", name: "Kept" },
  let_go: { key: "let_go", name: "Let go" },
};
const CONTRACT_FILTERS = [
  { key: "all", name: "All" },
  { key: "free_agents", name: "Free agents" },
  { key: "contracts", name: "Contracts" },
  { key: "minors", name: "Minors" },
];
const NO_PLAYERS = "No players on this roster.";
const NO_PLAYERS_LEAGUE = "No players in the league.";
const NO_MATCH = "No player matches";
const FIRST_SORT = { player: "asc", position: "asc", age: "asc", lineup: "asc", contract: "asc", seasons: "desc", salary: "desc", team: "asc" };
const OFF_THE_ROSTER = ["let_go", "no_choice", "not_applicable"];
const DECISION_GROUPS = [
  ["kept", "kept"],
  ["let_go", "let go"],
  ["no_choice", "with no choice made"],
  ["not_applicable", "claimed after the deadline"],
  ["check", "to check by hand"],
  ["waiting", "being published"],
];
const NOT_ON_ROSTER = "Not on the roster";
const CHECK_BY_HAND = "Check by hand";
const NO_PRICE = "No price yet";
const FOLLOWS_TODAY = "Follows today's contract. It can change when the commissioners make the move.";
const PROVISIONAL = "It is provisional until the commissioners set the contracts.";
const FIRST_CONTRACT = "1st";
const SAVING = "Saving…";
const LEAGUE = "league";
const MINOR_LIST = "minor-to-1st";
const EXPIRING_LIST = "expiring";
const MINOR_CONTRACT = "Minor";
const NOTHING_ON_MINOR_LIST = "Nothing is due on the Minor to 1st list.";
const NOTHING_ON_EXPIRING_LIST = "Nothing is due on the Expiring list.";
const PRICE_ABOVE = "Above the highest salary now";
const PRICE_BELOW = "Below the lowest salary now";
const NOT_AVAILABLE = "Not available";
const NOT_APPLICABLE = "—";
const DOLLARS = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 });
const CAP_ROWS = [
  { key: "original_cap", label: "Cap" },
  { key: "reinvestment_cap", label: "Reinvestment", hideWhenZero: true },
  { key: "charged_salary", label: "Salaries counted" },
  { key: "dead_money", label: "Dead money" },
  { key: "cap_room", label: "Cap room" },
  { key: "ir_salary", label: "IR salary, not counted", thisSeasonOnly: true, notCounted: true },
  { key: "minors_salary", label: "Minors salary, not counted", thisSeasonOnly: true, notCounted: true },
];
const LIST_NAMES = { "minor-to-1st": "Minor to 1st", expiring: "Expiring" };
const CHOICE_WORDS = { keep: ["Keep", "Kept"], let_go: ["Let go", "Let go"] };
// What the columns mean: the texts of the figures and the table's columns (one closed section, as on the front page).
const TERMS = [
  ["Cap room", "The cap left after the salaries counted and the dead money, with any reinvestment the team bought added, as the league's ledger figures it. This page does not work it out."],
  ["Dead Money", "Cap still charged for players dropped earlier. Each charge is listed under Dead Money by drop."],
  ["Player", "Opens the row: the salary range at his position, the price if kept and the reason of a move. The name opens his full profile in Fantrax."],
  ["Lineup", "Where Fantrax has him on the roster: Starter, Bench, IR or Minors."],
  ["Contract", "The contract the player is on. Minor is the stage before 1st. FA is a free-agent pickup that is kept or let go. X and 6th can be tagged or expire at season's end; a Tag expires at season's end."],
  ["Seasons", "The seasons the contract runs, this one counted. A free agent counts 1 until he is kept, then 2 (this season and the next on an X contract), and shows a dash once he is let go. A choice that the reader may not see counts 1. A Minor shows 3*: his three seasons start when he moves to 1st."],
  ["Salary", "The salary now. Amounts are rounded to $0.1M; the cap table holds the exact figures."],
  ["Next season", "What the player is expected to hold next season. A free agent shows X and the price if kept, from the league's price list; once kept, X and the price; once let go, Not on the roster. After the deadline it is the published row: its label and salary, Not on the roster, Check by hand or No price yet. A move can change the label: the note Follows today's contract says so."],
  ["Decision", "A free agent pickup: Keep or Let go for an own team in an open window. The choice of another team stays private until the deadline, unless that team shares it. After the deadline: Kept (on an X contract next season), Let go or No choice made (returns to the free agent pool after this season), N/A: claimed after the deadline, Check by hand or Choices are being published. A Minor shows the NFL games he has played, then the move: the commissioners make it."],
  ["Salary range", "The lowest, median and highest salary at this position in the league now. The mark is the player's price: the salary now, or for a free agent the price if kept."],
  ["A game", "A regular-season game with a snap, counted from nflverse."],
];

const client = Desk.client;

const el = (id) => document.getElementById(id);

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

async function api(path) {
  const response = await fetch(path);
  if (!response.ok) {
    throw new Error("static file not read");
  }
  return response.json();
}

function show(id) {
  for (const section of ["loading", "read-error", "no-member"]) {
    el(section).hidden = section !== id;
  }
  el("content").hidden = id !== "content";
  el("head-extra").hidden = id !== "content";
  el("head-picker").hidden = id !== "content";
  if (id !== "content") {
    el("team-name").textContent = "Teams";
  }
}

function when(iso) {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) {
    return null;
  }
  return `${date.toLocaleString("en-US", { timeZone: "America/New_York", dateStyle: "medium", timeStyle: "short" })} ET`;
}

function dayOf(iso) {
  if (!iso) {
    return null;
  }
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) {
    return null;
  }
  return date.toLocaleString("en-US", { timeZone: "America/New_York", dateStyle: "medium" });
}

function money(value) {
  if (value === null || value === undefined) {
    return NOT_AVAILABLE;
  }
  return DOLLARS.format(value);
}

function rate(value) {
  if (value === null || value === undefined) {
    return "rate not available";
  }
  return `${new Intl.NumberFormat("en-US", { style: "percent", maximumFractionDigits: 1 }).format(value)} of salary`;
}

function seasonTitle(season) {
  return `${season.is_current_season ? "This season" : "Next season"} ${season.season_id}`;
}

function capTable(team) {
  const table = node("table");
  table.dataset.table = "cap";
  const head = node("tr");
  head.appendChild(node("th", ""));
  for (const season of team.seasons) {
    const cell = node("th", seasonTitle(season));
    cell.dataset.season = season.season_id;
    head.appendChild(cell);
  }
  table.appendChild(node("thead")).appendChild(head);
  const body = node("tbody");
  for (const spec of CAP_ROWS) {
    if (spec.hideWhenZero && team.seasons.every((season) => season[spec.key] === 0)) {
      continue;
    }
    const row = node("tr", null, spec.notCounted ? "not-counted" : "");
    row.dataset.row = spec.key;
    row.appendChild(node("td", spec.label));
    for (const season of team.seasons) {
      const cell = node("td", spec.thisSeasonOnly && !season.is_current_season ? NOT_APPLICABLE : money(season[spec.key]));
      cell.dataset.season = season.season_id;
      row.appendChild(cell);
    }
    body.appendChild(row);
  }
  table.appendChild(body);
  return table;
}

function dayNote(team) {
  const at = team.roster_captured_at ? when(team.roster_captured_at) : null;
  const text = at
    ? `Salaries from the roster read on ${at}. They cover both seasons.`
    : "The day of the roster read is not recorded for these salaries.";
  return node("p", text, "muted day");
}

const MONTHS = {
  "01": "Jan", "02": "Feb", "03": "Mar", "04": "Apr", "05": "May", "06": "Jun",
  "07": "Jul", "08": "Aug", "09": "Sep", "10": "Oct", "11": "Nov", "12": "Dec",
};
const DAY_PATTERN = /^(\d{4})-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$/;

function deadMoneyLine(day, place) {
  const parts = typeof day === "string" ? DAY_PATTERN.exec(day) : null;
  const text = parts ? `${parts[3].replace(/^0/, "")} ${MONTHS[parts[2]]} ${parts[1]}` : "unknown";
  const line = node("p", `Dead Money as of ${text}`, "muted dead-money-day");
  line.dataset.place = place;
  return line;
}

function dropRow(drop) {
  const row = node("li", null, "drop");
  row.dataset.scorer = drop.scorer_id;
  const who = node("div", drop.name || "Unnamed player", "who");
  if (drop.position) {
    who.appendChild(node("span", ` ${drop.position}`, "muted"));
  }
  row.appendChild(who);
  const dropped = drop.drop_date ? `Dropped ${drop.drop_date}` : "Drop date not recorded";
  row.appendChild(node("div", `${dropped}. Contract ${drop.contract_id || "not recorded"}, salary ${money(drop.contract_value)}.`, "muted when-dropped"));
  if (drop.assumed) {
    row.appendChild(node("div", "Contract assumed: it was not read from a roster.", "assumed"));
  }
  const charges = node("ul");
  for (const charge of drop.charges) {
    const line = node("li", `${charge.season_id}: ${rate(charge.cap_hit_pct)}, ${money(charge.dead_money)}`, "charge");
    line.dataset.season = charge.season_id;
    charges.appendChild(line);
  }
  row.appendChild(charges);
  return row;
}

function dropList(team, day) {
  const wrap = node("div");
  wrap.appendChild(node("h3", "Dead money charges"));
  wrap.appendChild(deadMoneyLine(day, "charges"));
  if (team.drops.length === 0) {
    wrap.appendChild(node("p", "No dead money charges.", "muted none"));
    return wrap;
  }
  const list = node("ul");
  list.dataset.list = "drops";
  for (const drop of team.drops) {
    list.appendChild(dropRow(drop));
  }
  wrap.appendChild(list);
  return wrap;
}

const state = {
  userId: null,
  seasonId: null,
  file: null,
  league: [],
  windows: new Map(),
  choices: new Map(),
  sharing: new Map(),
  mine: new Set(),
  view: LEAGUE,
  open: new Set(),
  decision: "all",
  contract: "all",
  selected: new Set(),
  sort: { key: null, dir: "asc" },
  sortBefore: null,
  frozen: null,
  search: "",
  pinned: new Set(),
  listEpoch: 0,
  saving: new Set(),
  notes: new Map(),
  shareNotes: new Map(),
};

const choiceKey = (teamKey, scorerId, kind) => `${teamKey}|${scorerId}|${kind}`;
const windowState = () => (state.windows.get(FA_KIND) || {}).state || "none";
const isClosedForGood = () => ["passed", "final"].includes(windowState());
const anyOpen = () => Array.from(state.windows.values()).some((win) => win.state === "open");
const listOf = (rows) => (Array.isArray(rows) ? rows : []);

function say(status, text, kind) {
  status.textContent = text;
  status.className = kind ? `status ${kind}` : "status";
}

async function writeChoice(teamKey, candidate, choice) {
  const key = { season_id: state.seasonId, team_key: teamKey, scorer_id: candidate.scorer_id, choice_kind: candidate.choice_kind };
  const body = { choice, origin: "app", changed_by: state.userId };
  const table = client.from("contract_choices");
  let saved = state.choices.has(choiceKey(teamKey, candidate.scorer_id, candidate.choice_kind));
  if (!saved) {
    const made = await table.insert({ ...key, ...body }).select("choice");
    if (!made.error) {
      return made.data && made.data.length === 1;
    }
    if (made.error.code !== DUPLICATE_KEY) {
      return false;
    }
  }
  const changed = await table.update(body).match(key).select("choice");
  return !changed.error && Boolean(changed.data) && changed.data.length === 1;
}

async function writeShared(teamKey, shared) {
  const key = { season_id: state.seasonId, team_key: teamKey };
  const body = { shared, changed_by: state.userId };
  const table = client.from("team_choice_sharing");
  if (!state.sharing.has(teamKey)) {
    const made = await table.insert({ ...key, ...body }).select("shared");
    if (!made.error) {
      return made.data && made.data.length === 1;
    }
    if (made.error.code !== DUPLICATE_KEY) {
      return false;
    }
  }
  const changed = await table.update(body).match(key).select("shared");
  return !changed.error && Boolean(changed.data) && changed.data.length === 1;
}

function shareToggle(team) {
  const label = node("label", null, "share");
  const box = document.createElement("input");
  box.type = "checkbox";
  box.checked = state.sharing.get(team.team_key) === true;
  box.disabled = !anyOpen();
  label.appendChild(box);
  label.appendChild(node("span", " Share this team's choices with the league"));
  const status = node("span", null, "status");
  label.appendChild(status);
  box.addEventListener("change", async () => {
    const wanted = box.checked;
    box.disabled = true;
    say(status, "Saving…");
    let ok = false;
    try {
      ok = await writeShared(team.team_key, wanted);
    } catch (failure) {
      ok = false;
    }
    box.disabled = !anyOpen();
    if (ok) {
      state.sharing.set(team.team_key, wanted);
      say(status, wanted ? "Shared." : "Not shared.", "good");
    } else {
      box.checked = !wanted;
      say(status, "Not saved. The window may be closed or the save was refused.", "bad");
    }
  });
  return label;
}

function paintShare(label) {
  const teamKey = label.dataset.team;
  const note = state.shareNotes.get(teamKey);
  if (!note) {
    return;
  }
  const box = label.querySelector("input");
  const status = label.querySelector(".status");
  if (note.saving) {
    box.checked = note.wanted;
    box.disabled = true;
    say(status, SAVING);
    return;
  }
  box.checked = state.sharing.get(teamKey) === true;
  box.disabled = !anyOpen();
  say(status, note.text, note.kind);
}

function paintShares(teamKey) {
  for (const label of document.querySelectorAll("label.share")) {
    if (label.dataset.team === teamKey) {
      paintShare(label);
    }
  }
}

function shareSwitch(team) {
  const label = shareToggle(team);
  label.dataset.team = team.team_key;
  const box = label.querySelector("input");
  const status = label.querySelector(".status");
  paintShare(label);
  box.addEventListener("change", () => {
    state.shareNotes.set(team.team_key, { saving: true, wanted: box.checked, text: SAVING, kind: "" });
  });
  new MutationObserver(() => {
    const note = state.shareNotes.get(team.team_key);
    const kind = status.classList.contains("good") ? "good" : status.classList.contains("bad") ? "bad" : "";
    if (!note || !note.saving || kind === "") {
      return;
    }
    state.shareNotes.set(team.team_key, { saving: false, wanted: note.wanted, text: status.textContent, kind });
    paintShares(team.team_key);
  }).observe(status, { childList: true, characterData: true, attributes: true, subtree: true });
  return label;
}

function windowLine() {
  const win = state.windows.get(FA_KIND);
  const status = win ? win.state : "none";
  const wrap = el("window-line");
  wrap.replaceChildren();
  wrap.dataset.state = ["open", "passed", "final"].includes(status) ? status : "none";
  if (status === "open") {
    const at = win.deadline_at ? when(win.deadline_at) : null;
    wrap.appendChild(node("p", at ? `Open until ${at}.` : "Open.", "window-main"));
    wrap.appendChild(node("p", "A choice saves when you click it. It stays private until the deadline, unless you show it to the league.", "muted window-note"));
  } else if (status === "passed") {
    const at = dayOf(win.deadline_at);
    wrap.appendChild(node("p", at ? `Locked since ${at}.` : "Locked.", "window-main"));
    const last = dayOf(win.final_at);
    if (last) {
      wrap.appendChild(node("p", `Commissioners can still correct a mistake until ${last}.`, "muted window-note"));
    }
  } else if (status === "final") {
    const at = dayOf(win.final_at);
    wrap.appendChild(node("p", at ? `Final since ${at}.` : "Final.", "window-main"));
  } else {
    wrap.appendChild(node("p", "No deadline set yet.", "window-main"));
  }
  const from = rolloverDay();
  if (isClosedForGood() && from) {
    // Decisions are named only once one is published (#1102, point 2); before it only the labels are.
    const what = anyDecisionPublished() ? "Decisions and next season's labels are" : "Next season's labels are";
    wrap.appendChild(node("p", `${what} from the read of ${from}. A correction by the commissioners shows after the next daily run.`, "muted rollover-day"));
  }
}

function anyDecisionPublished() {
  return listOf(state.file.teams).some((team) => listOf(team.players).some((player) => knownDecision(publishedRow(player)) !== null));
}

function rolloverDay() {
  const day = state.file ? state.file.rollover_as_of : null;
  const parts = typeof day === "string" ? DAY_PATTERN.exec(day) : null;
  return parts ? `${parts[3].replace(/^0/, "")} ${MONTHS[parts[2]]} ${parts[1]}` : null;
}

function priceSeason() {
  const start = state.file.price_season;
  if (!Number.isInteger(start)) {
    return "Next season";
  }
  return `${start}-${String((start + 1) % 100).padStart(2, "0")}`;
}

function publishedRow(player) {
  const row = player.rollover;
  return isClosedForGood() && row && typeof row === "object" ? row : null;
}

function knownDecision(row) {
  return row && Object.prototype.hasOwnProperty.call(DECISION_WORDS, row.decision) ? row.decision : null;
}

function hasDecision(player) {
  return isFreeAgent(player) || knownDecision(publishedRow(player)) !== null;
}

function decisionGroup(team, player) {
  if (!hasDecision(player) || !isClosedForGood()) {
    return null;
  }
  const row = publishedRow(player);
  if (row) {
    return knownDecision(row) || "check";
  }
  const saved = state.choices.get(choiceKey(team.team_key, player.scorer_id, FA_KIND));
  if (saved === "keep") {
    return "kept";
  }
  return saved === "let_go" ? "let_go" : "waiting";
}

// The choice the reader may see: an own team's, a team's that shares, and after the deadline whatever the database gives.
function readableChoice(team, player) {
  const saved = state.choices.get(choiceKey(team.team_key, player.scorer_id, FA_KIND));
  const known = saved === "keep" || saved === "let_go" ? saved : null;
  if (isClosedForGood()) {
    return known;
  }
  return state.mine.has(team.team_key) || state.sharing.get(team.team_key) === true ? known : null;
}

// kept, let_go, no_choice, not_applicable, check or waiting for a copy that has a decision the reader may see; else null.
function decisionOf(team, player) {
  if (!hasDecision(player)) {
    return null;
  }
  if (isClosedForGood()) {
    return decisionGroup(team, player);
  }
  const saved = readableChoice(team, player);
  return saved === "keep" ? "kept" : saved === "let_go" ? "let_go" : null;
}

// The Decision cell of a copy with a decision: the choice buttons of an own team in an open window, else the words.
function choicePart(team, player, wrap) {
  const row = publishedRow(player);
  if (row) {
    const decision = knownDecision(row);
    const action = typeof row.action === "string" ? row.action.trim() : "";
    const shown = node("span", decision ? DECISION_WORDS[decision] : action || CHECK_BY_HAND, "choice-shown");
    shown.dataset.decision = decision || "check";
    wrap.appendChild(shown);
    return;
  }
  const saved = state.choices.get(choiceKey(team.team_key, player.scorer_id, FA_KIND));
  const words = Object.prototype.hasOwnProperty.call(CHOICE_WORDS, saved) ? CHOICE_WORDS[saved] : null;
  const own = state.mine.has(team.team_key);
  const actions = choiceActions(team, player);
  if (actions) {
    wrap.appendChild(actions);
    return;
  }
  let text;
  let shown = "choice-shown";
  if (isClosedForGood()) {
    text = words ? words[1] : "Choices are being published";
  } else if (own) {
    text = words ? `Your choice: ${words[0]}` : "No choice saved yet";
  } else if (state.sharing.get(team.team_key) === true) {
    text = words ? words[0] : "No choice saved yet";
  } else {
    text = "Private until the deadline";
    shown = "choice-shown private";
  }
  wrap.appendChild(node("span", text, shown));
}

function salaryBar(player, marker) {
  const ranges = state.file.salary_range;
  const known = ranges && typeof player.position === "string" && Object.prototype.hasOwnProperty.call(ranges, player.position);
  const range = known ? ranges[player.position] : null;
  const values = range ? [range.low, range.median, range.high] : [];
  const row = node("div", null, "row range");
  const title = node("span", "Salary range at this position", "range-title");
  row.appendChild(title);
  if (!range || !values.every(Number.isFinite)) {
    row.appendChild(node("p", "No salary range for this position.", "muted no-range"));
    return row;
  }
  const [low, median, high] = values;
  const place = (value) => {
    if (value > high) {
      return 100;
    }
    if (value < low) {
      return 0;
    }
    return high === low ? 50 : ((value - low) / (high - low)) * 100;
  };
  let outside = null;
  if (Number.isFinite(marker)) {
    if (marker > high) {
      outside = PRICE_ABOVE;
    } else if (marker < low) {
      outside = PRICE_BELOW;
    }
  }
  const bar = node("div", null, "bar");
  bar.setAttribute("role", "img");
  bar.setAttribute("aria-label", `Lowest ${money(low)}, median ${money(median)}, highest ${money(high)}${outside ? `. ${outside}` : ""}`);
  bar.appendChild(node("div", null, "bar-track"));
  const tick = node("span", null, "tick");
  tick.style.left = `${place(median)}%`;
  bar.appendChild(tick);
  if (Number.isFinite(marker)) {
    const mark = node("span", null, "mark");
    mark.style.left = `${place(marker)}%`;
    mark.dataset.pct = place(marker).toFixed(1);
    bar.appendChild(mark);
  }
  row.appendChild(bar);
  const scale = node("div", null, "bar-scale");
  scale.appendChild(node("span", `Lowest ${money(low)}`, "scale-low"));
  scale.appendChild(node("span", `Median ${money(median)}`, "scale-median"));
  scale.appendChild(node("span", `Highest ${money(high)}`, "scale-high"));
  row.appendChild(scale);
  if (outside) {
    row.appendChild(node("p", outside, "muted range-note"));
  }
  return row;
}

const faKey = (team, player) => choiceKey(team.team_key, player.scorer_id, FA_KIND);

function undecided(team, player) {
  return isFreeAgent(player) && state.mine.has(team.team_key) && !state.choices.has(faKey(team, player));
}

function nextSeason(team) {
  return listOf(team.seasons).find((season) => !season.is_current_season) || null;
}

function keptCopies(team) {
  if (!state.mine.has(team.team_key)) {
    return [];
  }
  return listOf(team.players).filter((player) => isFreeAgent(player) && savedChoice(team, player) === "keep");
}

function publishedRoom(team) {
  const figure = team.next_cap_room_after_kept;
  if (!isClosedForGood() || !figure || typeof figure !== "object") {
    return null;
  }
  const unpriced = listOf(figure.unpriced).map((name) => name || "Unnamed player");
  return { unpriced, value: unpriced.length === 0 && Number.isFinite(figure.value) ? figure.value : null };
}

function nextRoom(team) {
  const published = publishedRoom(team);
  if (published) {
    return published;
  }
  const next = nextSeason(team);
  const kept = keptCopies(team);
  const unpriced = kept.filter((player) => !Number.isFinite(player.price)).map((player) => player.name || "Unnamed player");
  if (unpriced.length > 0) {
    return { unpriced, value: null };
  }
  if (!next || !Number.isFinite(next.cap_room)) {
    return { unpriced, value: null };
  }
  return { unpriced, value: kept.reduce((room, player) => room - player.price, next.cap_room) };
}

// The key figure of next season's cap room: the figure of nextRoom, and the one line under it. An own team's, or any
// team's once decisions are published, takes off the kept players; another team's has no free agents yet.
function nextRoomFigure(team) {
  const room = nextRoom(team);
  const kept = state.mine.has(team.team_key) || publishedRoom(team) !== null;
  if (room.unpriced.length > 0) {
    return { value: NOT_KNOWN, note: `No price yet for ${room.unpriced.join(", ")}.` };
  }
  const note = kept ? WITH_KEPT : NO_FREE_AGENTS_YET;
  return { value: room.value === null ? NOT_AVAILABLE : mil(room.value), note };
}

function choiceButtons(key) {
  return Array.from(document.querySelectorAll("button[data-choice]")).filter((button) => button.dataset.key === key);
}

function choiceStatuses(key) {
  return Array.from(document.querySelectorAll(".choice-status")).filter((status) => status.dataset.key === key);
}

async function saveChoice(team, player, value) {
  const key = faKey(team, player);
  if (state.saving.has(key)) {
    return;
  }
  const pinning = activeDecision() !== DECISION_FILTERS.all.key;
  const epoch = state.listEpoch;
  state.saving.add(key);
  state.notes.set(key, { text: SAVING, kind: "" });
  for (const button of choiceButtons(key)) {
    button.disabled = true;
  }
  for (const status of choiceStatuses(key)) {
    say(status, SAVING);
    status.classList.add("choice-status");
  }
  let ok = false;
  try {
    ok = await writeChoice(team.team_key, player, value);
  } catch (failure) {
    ok = false;
  }
  state.saving.delete(key);
  let note;
  if (ok) {
    state.choices.set(key, value);
    if (pinning && epoch === state.listEpoch) {
      state.pinned.add(key);
    }
    note = { text: "Saved.", kind: "good" };
  } else {
    note = { text: NOT_SAVED, kind: "bad" };
  }
  state.notes.set(key, { text: "", kind: "" });
  repaintChoices();
  const active = document.activeElement;
  if (!active || active === document.body) {
    const again = choiceButtons(key).find((button) => button.dataset.choice === value);
    if (again) {
      again.focus();
    }
  }
  state.notes.set(key, note);
  for (const status of choiceStatuses(key)) {
    say(status, note.text, note.kind);
    status.classList.add("choice-status");
  }
}

function choiceActions(team, player) {
  if (!state.mine.has(team.team_key) || !isFreeAgent(player) || windowState() !== "open") {
    return null;
  }
  const key = faKey(team, player);
  const saved = state.choices.get(key);
  const wrap = node("div", null, "choice-actions");
  for (const [value, label] of [["keep", "Keep"], ["let_go", "Let go"]]) {
    const button = node("button", label);
    button.type = "button";
    button.dataset.choice = value;
    button.dataset.key = key;
    button.dataset.team = team.team_key;
    button.dataset.scorer = player.scorer_id;
    button.setAttribute("aria-pressed", String(saved === value));
    button.disabled = state.saving.has(key);
    button.addEventListener("click", () => saveChoice(team, player, value));
    wrap.appendChild(button);
  }
  const note = state.notes.get(key);
  const status = node("span", note ? note.text : saved ? SAVED : TO_DECIDE, note && note.kind ? `status choice-status ${note.kind}` : "status choice-status");
  status.dataset.key = key;
  status.setAttribute("role", "status");
  wrap.appendChild(status);
  return wrap;
}

function mil(value) {
  return Number.isFinite(value) ? `${value < 0 ? "-" : ""}$${(Math.abs(value) / MILLION).toFixed(1)}M` : NOT_AVAILABLE;
}

function nextSeasonValue(row) {
  const decision = knownDecision(row);
  if (row.contract_next) {
    let price = NOT_AVAILABLE;
    if (Number.isFinite(row.salary_next)) {
      price = mil(row.salary_next);
    } else if (decision === "kept") {
      price = NO_PRICE;
    }
    return `${row.contract_next}, ${price}`;
  }
  return OFF_THE_ROSTER.includes(decision) ? NOT_ON_ROSTER : CHECK_BY_HAND;
}

function moveChangesLabel(player, row) {
  if (!row.contract_next) {
    return false;
  }
  return listOf(player.moves).some((move) => move.list_name === MINOR_LIST && (
    (move.move_to === FIRST_CONTRACT && row.contract_next === MINOR_CONTRACT) ||
    (move.move_to === MINOR_CONTRACT && row.contract_next !== MINOR_CONTRACT)));
}

// The Next season cell: what the copy is expected to hold, or null (an empty cell).
function nextSeasonBlock(team, player) {
  const row = player.rollover && typeof player.rollover === "object" ? player.rollover : null;
  let text = null;
  let published = null;
  if (isFreeAgent(player)) {
    published = publishedRow(player);
    if (published) {
      text = nextSeasonValue(published);
    } else if (windowState() === "open") {
      const saved = readableChoice(team, player);
      if (saved === "let_go") {
        text = NOT_ON_ROSTER;
      } else if (!Number.isFinite(player.price)) {
        text = NO_PRICE;
      } else {
        text = saved === "keep" ? `${KEPT_LABEL}, ${mil(player.price)}` : `${KEPT_LABEL}, ${mil(player.price)} if kept`;
      }
    }
  } else if (row && (isClosedForGood() || knownDecision(row) === null)) {
    published = row;
    text = nextSeasonValue(row);
  }
  if (text === null) {
    return null;
  }
  const wrap = node("div", null, "next-season-line");
  wrap.appendChild(node("span", text, "next-value"));
  if (published && moveChangesLabel(player, published)) {
    wrap.appendChild(node("div", FOLLOWS_TODAY, "follows-today muted"));
  }
  return wrap;
}

function hasPublished(teams) {
  return isClosedForGood() && teams.some((team) => listOf(team.players).some((player) => publishedRow(player) !== null));
}

function provisionalNote(teams) {
  return windowState() === "passed" && hasPublished(teams) ? node("p", PROVISIONAL, "muted provisional") : null;
}

function isFreeAgent(player) {
  return player.choice_kind === FA_KIND;
}

function savedChoice(team, player) {
  return state.choices.get(choiceKey(team.team_key, player.scorer_id, FA_KIND));
}

function hasMove(player, list) {
  return listOf(player.moves).some((move) => move.list_name === list);
}

// The three rows of filters. Each test is the player's own; the three rows hold at once.
const DECISION_TESTS = {
  all: () => true,
  to_decide: (team, player) => undecided(team, player),
  kept: (team, player) => decisionOf(team, player) === "kept",
  let_go: (team, player) => decisionOf(team, player) === "let_go",
};
const CONTRACT_TESTS = {
  all: () => true,
  free_agents: (team, player) => isFreeAgent(player),
  contracts: (team, player) => hasMove(player, EXPIRING_LIST),
  minors: (team, player) => player.contract_id === MINOR_CONTRACT || hasMove(player, MINOR_LIST),
};

function viewTeams() {
  const teams = state.league;
  if (state.view === LEAGUE) {
    return teams;
  }
  return teams.filter((team) => team.team_key === state.view);
}

// The Decision row: none with no window; To decide for an own team in an open window; Kept and Let go after the
// deadline, or in an open window for a team whose choices the reader may see.
function availableDecisions() {
  if (!["open", "passed", "final"].includes(windowState())) {
    return [];
  }
  const teams = viewTeams();
  const list = [DECISION_FILTERS.all];
  if (windowState() !== "open") {
    list.push(DECISION_FILTERS.kept, DECISION_FILTERS.let_go);
    return list;
  }
  if (teams.some((team) => state.mine.has(team.team_key))) {
    list.push(DECISION_FILTERS.to_decide);
  }
  if (teams.some((team) => state.mine.has(team.team_key) || state.sharing.get(team.team_key) === true)) {
    list.push(DECISION_FILTERS.kept, DECISION_FILTERS.let_go);
  }
  return list;
}

function activeDecision() {
  return availableDecisions().some((spec) => spec.key === state.decision) ? state.decision : DECISION_FILTERS.all.key;
}

function hasExpiringRow() {
  return listOf(state.file.teams).some((team) => listOf(team.players).some((player) => hasMove(player, EXPIRING_LIST)));
}

function availableContracts() {
  return CONTRACT_FILTERS.filter((spec) => spec.key !== "contracts" || hasExpiringRow());
}

function activeContract() {
  return availableContracts().some((spec) => spec.key === state.contract) ? state.contract : "all";
}

// The file's positions with their side, in the file's order; where the file has none, those the players hold.
function positionList() {
  if (positionCache.file === state.file) {
    return positionCache.list;
  }
  positionCache.file = state.file;
  positionCache.list = readPositions();
  return positionCache.list;
}

const positionCache = { file: null, list: [] };

function readPositions() {
  const listed = Array.isArray(state.file.positions) ? state.file.positions.filter((p) => p && typeof p.position === "string") : [];
  if (listed.length > 0) {
    return listed.map((p) => ({ position: p.position, side: p.side === "offense" || p.side === "defense" ? p.side : null }));
  }
  const seen = [];
  for (const team of listOf(state.file.teams)) {
    for (const player of listOf(team.players)) {
      if (typeof player.position === "string" && !seen.includes(player.position)) {
        seen.push(player.position);
      }
    }
  }
  return seen.map((position) => ({ position, side: null }));
}

// The buttons of the Position row: All, then each side with its positions, then any position with no side.
function positionSpecs() {
  const list = positionList();
  const specs = [{ key: "all", name: "All", positions: [], side: null }];
  for (const side of Object.keys(SIDE_NAMES)) {
    const mine = list.filter((p) => p.side === side).map((p) => p.position);
    if (mine.length > 0) {
      specs.push({ key: side, name: SIDE_NAMES[side], positions: mine, side: null, isSide: true });
      mine.forEach((position) => specs.push({ key: position, name: position, positions: [position], side }));
    }
  }
  list.filter((p) => p.side === null).forEach((p) => specs.push({ key: p.position, name: p.position, positions: [p.position], side: null }));
  return specs;
}

// What a press on a Position button does to the pressed set: a side and its positions release each other, the
// last missing position of a side turns the positions into the side, and both sides are All.
function pressPosition(pressed, spec, specs) {
  if (spec.key === "all") {
    return new Set();
  }
  const next = new Set(pressed);
  if (next.has(spec.key)) {
    next.delete(spec.key);
    return next;
  }
  if (spec.isSide) {
    spec.positions.forEach((position) => next.delete(position));
    next.add(spec.key);
  } else {
    if (spec.side) {
      next.delete(spec.side);
    }
    next.add(spec.key);
    const side = spec.side ? specs.find((s) => s.key === spec.side) : null;
    if (side && side.positions.every((position) => next.has(position))) {
      side.positions.forEach((position) => next.delete(position));
      next.add(side.key);
    }
  }
  return next.has("offense") && next.has("defense") ? new Set() : next;
}

// The positions the pressed buttons cover, or null where none is pressed (All).
function coveredPositions(pressed, specs) {
  if (pressed.size === 0) {
    return null;
  }
  const covered = new Set();
  for (const spec of specs) {
    if (spec.key !== "all" && pressed.has(spec.key)) {
      spec.positions.forEach((position) => covered.add(position));
    }
  }
  return covered;
}

function searchTerm() {
  return state.search.trim().toLocaleLowerCase();
}

function nameMatches(player) {
  const term = searchTerm();
  return term === "" || (player.name || "").toLocaleLowerCase().includes(term);
}

const rowKey = (team, player) => `${team.team_key}|${player.scorer_id}`;

// The three rows at once: `f` is {decision, contract, covered}. A row saved under a decision filter stays (pinned),
// and counts only under the Decision button it was saved under: every other Decision button counts what it would show.
function passes(team, player, f, withSearch) {
  const decision = DECISION_TESTS[f.decision](team, player)
    || (f.decision !== "all" && f.decision === f.pinnedUnder && f.pinsOn && state.pinned.has(faKey(team, player)));
  if (!decision || !CONTRACT_TESTS[f.contract](team, player)) {
    return false;
  }
  if (f.covered !== null && !f.covered.has(player.position)) {
    return false;
  }
  return !withSearch || nameMatches(player);
}

function currentFilters() {
  const decision = activeDecision();
  return { decision, pinnedUnder: decision, pinsOn: true, contract: activeContract(), covered: coveredPositions(state.selected, positionSpecs()) };
}

// What a button would show with the other two rows as they stand.
function countOf(row, spec) {
  const f = currentFilters();
  // A pinned row counts only under a button that is pressed (F1 and F8 of the review of PR #1184): a press clears
  // the pins, so what an unpressed button would show holds none.
  if (row === "decision") {
    f.decision = spec.key;
  } else if (row === "contract") {
    f.pinsOn = spec.key === f.contract;
    f.contract = spec.key;
  } else {
    f.pinsOn = spec.key === "all" ? state.selected.size === 0 : state.selected.has(spec.key);
    f.covered = spec.key === "all" ? null : new Set(spec.positions);
  }
  return viewTeams().reduce((sum, team) => sum + listOf(team.players).filter((player) => passes(team, player, f, false)).length, 0);
}

function allRows() {
  const rows = [];
  for (const team of viewTeams()) {
    listOf(team.players).forEach((player, index) => rows.push({ team, player, index, key: rowKey(team, player) }));
  }
  return rows;
}

// ---- The table's sorts: the one place the page orders players. The first order is the file's.
const fileOrder = (a, b) => Desk.byLeagueOrder(a.team, b.team) || a.index - b.index;

function lineupOf(player) {
  if (typeof player.roster_slot !== "string" || player.roster_slot.trim() === "") {
    return null;
  }
  return LINEUP_ORDER.includes(player.roster_slot) ? player.roster_slot : OTHER;
}

function seasonsOf(team, player) {
  const base = Number.isFinite(player.seasons) ? player.seasons : null;
  if (player.contract_id === MINOR_CONTRACT) {
    const games = player.minor_games && Number.isFinite(player.minor_games.played) ? player.minor_games.played : -1;
    return base === null ? { text: NO_VALUE, value: null } : { text: `${base}${FIRST_MARK}`, value: base + 1 + (games + 1) / 1000 };
  }
  let seasons = base;
  if (isFreeAgent(player)) {
    const decision = decisionOf(team, player);
    if (decision === "kept") {
      seasons = Number.isFinite(player.seasons_if_kept) ? player.seasons_if_kept : null;
    } else if (["let_go", "no_choice", "not_applicable"].includes(decision)) {
      seasons = null;
    }
  }
  return seasons === null ? { text: NO_VALUE, value: null } : { text: String(seasons), value: seasons };
}

function dueRank(row) {
  const move = listOf(row.player.moves).find((m) => m.list_name === MINOR_LIST);
  if (!move) {
    return 2;
  }
  return move.status === DUE_NOW ? 0 : 1;
}

function sortValue(row, key) {
  const player = row.player;
  if (key === "player") {
    return player.name ? player.name.toLowerCase() : null;
  }
  if (key === "position") {
    const at = positionList().findIndex((p) => p.position === player.position);
    return at < 0 ? null : at;
  }
  if (key === "age") {
    return Number.isInteger(player.age) ? player.age : null;
  }
  if (key === "lineup") {
    const slot = lineupOf(player);
    return slot === null ? null : LINEUP_ORDER.indexOf(slot) < 0 ? LINEUP_ORDER.length : LINEUP_ORDER.indexOf(slot);
  }
  if (key === "contract") {
    return player.contract_id ? player.contract_id.toLowerCase() : null;
  }
  if (key === "seasons") {
    return seasonsOf(row.team, player).value;
  }
  return Number.isFinite(player.salary) ? player.salary : null;
}

function compareRows(a, b, key, sign) {
  if (key === DUE) {
    // Descending is the order the Minors button gives (due now on top); ascending turns it round.
    const games = (row) => (row.player.minor_games && Number.isFinite(row.player.minor_games.played) ? row.player.minor_games.played : -1);
    return -sign * (dueRank(a) - dueRank(b) || games(b) - games(a) || fileOrder(a, b));
  }
  if (key === "team") {
    return sign * Desk.byLeagueOrder(a.team, b.team) || fileOrder(a, b);
  }
  if (key !== null) {
    const left = sortValue(a, key);
    const right = sortValue(b, key);
    if (left === null || right === null) {
      return left === right ? fileOrder(a, b) : left === null ? 1 : -1;
    }
    const order = left < right ? -1 : left > right ? 1 : 0;
    if (order !== 0) {
      return sign * order;
    }
  }
  return fileOrder(a, b);
}

// A saved choice changes a row's Seasons and Next season; the order the reader last asked for is kept until he
// sorts, filters, searches or changes the view (state.frozen).
function sortRows(rows) {
  const { key, dir } = state.sort;
  const sign = dir === "asc" ? 1 : -1;
  const frozen = state.frozen;
  return [...rows].sort((a, b) => {
    if (frozen && frozen.has(a.key) && frozen.has(b.key)) {
      return frozen.get(a.key) - frozen.get(b.key);
    }
    return compareRows(a, b, key, sign);
  });
}

function plainDay(day) {
  const parts = DAY_PATTERN.exec(day);
  return `${MONTHS[parts[2]]} ${parts[3].replace(/^0/, "")}, ${parts[1]}`;
}

function beforeExpiring() {
  const opens = state.file.expiring_opens_on;
  if (typeof opens !== "string" || !DAY_PATTERN.test(opens)) {
    return false;
  }
  const today = {};
  const clock = new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", year: "numeric", month: "2-digit", day: "2-digit" });
  for (const part of clock.formatToParts(new Date())) {
    today[part.type] = part.value;
  }
  return `${today.year}-${today.month}-${today.day}` < opens;
}

function gamesLimit() {
  for (const team of listOf(state.file.teams)) {
    for (const player of listOf(team.players)) {
      if (player.minor_games && Number.isFinite(player.minor_games.limit)) {
        return player.minor_games.limit;
      }
    }
  }
  return null;
}

function minorGamesText(player) {
  const games = player.minor_games;
  if (!games || !Number.isFinite(games.played)) {
    return NO_GAME_COUNT;
  }
  if (!Number.isFinite(games.limit) || games.played > games.limit || !Number.isFinite(games.left)) {
    return `${games.played} games`;
  }
  return `${games.played} of ${games.limit} games, ${games.left} left`;
}

function minorMoveText(move, player) {
  if (move.move_to === MINOR_CONTRACT) {
    return "Moves back to Minor: the commissioners do it.";
  }
  if (move.status === DUE_NOW) {
    return "Moves to 1st: the commissioners do it.";
  }
  const limit = player.minor_games && Number.isFinite(player.minor_games.limit) ? player.minor_games.limit : null;
  return limit === null ? "Moves to 1st when the commissioners make the move." : `Moves to 1st once past game ${limit}.`;
}

// The Decision cell, the first that fits: a choice, a minor-to-1st row, an Expiring row, any other Minor, or empty.
function decisionCell(team, player) {
  const wrap = node("div", null, "decision");
  if (hasDecision(player)) {
    choicePart(team, player, wrap);
    return wrap;
  }
  const moves = listOf(player.moves);
  const toFirst = moves.find((move) => move.list_name === MINOR_LIST);
  const expiring = moves.find((move) => move.list_name === EXPIRING_LIST);
  if (toFirst) {
    wrap.appendChild(node("span", minorGamesText(player), "games"));
    wrap.appendChild(node("span", minorMoveText(toFirst, player), "move-status"));
  } else if (expiring) {
    wrap.appendChild(node("span", LIST_NAMES[EXPIRING_LIST], "list-name"));
    if (expiring.move_to) {
      wrap.appendChild(node("span", expiring.move_to, "move-to"));
    }
    if (expiring.status) {
      wrap.appendChild(node("span", expiring.status, "move-status"));
    }
  } else if (player.contract_id === MINOR_CONTRACT) {
    wrap.appendChild(node("span", minorGamesText(player), "games"));
  }
  return wrap;
}

// The opened row: the salary range at his position, the price if kept of a pickup, the reason of a move, and for
// any other Minor when his three seasons start.
function detailBody(team, player) {
  const body = node("div", null, "detail-body");
  const fa = isFreeAgent(player);
  body.appendChild(salaryBar(player, fa ? player.price : player.salary));
  if (fa) {
    body.appendChild(node("p", `${priceSeason()} price if kept: ${Number.isFinite(player.price) ? mil(player.price) : NO_PRICE}`, "row price-text"));
  }
  const moves = listOf(player.moves);
  for (const move of moves) {
    if (move.reason) {
      const back = move.list_name === MINOR_LIST && move.move_to === MINOR_CONTRACT;
      body.appendChild(node("p", `${back ? "Back to Minor" : LIST_NAMES[move.list_name] || move.list_name}: ${move.reason}`, "row move-reason"));
    }
  }
  if (player.contract_id === MINOR_CONTRACT && !moves.some((move) => move.list_name === MINOR_LIST)) {
    const limit = player.minor_games && Number.isFinite(player.minor_games.limit) ? player.minor_games.limit : null;
    body.appendChild(node("p", `His three seasons start when he moves to 1st, once he is past ${limit === null ? "the limit of" : limit} NFL games.`, "row minor-start muted"));
  }
  return body;
}

// The name as a link to the player's full profile in Fantrax: the name in small letters with a hyphen for each run of
// other signs, then the team that holds him. No link where a part is missing.
function nameNode(team, player) {
  const name = player.name ? String(player.name) : "Unnamed player";
  const slug = name.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
  if (!player.name || !player.scorer_id || !team.fantrax_team_id || slug === "") {
    return node("span", name, "name");
  }
  const link = node("a", name, "name");
  link.href = `${FANTRAX_PLAYER}/${encodeURIComponent(player.scorer_id)}/${Desk.FANTRAX_LEAGUE_ID}/${slug}/${encodeURIComponent(team.fantrax_team_id)}`;
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  return link;
}

let detailCount = 0;

function rosterRow(row, league, span) {
  const { team, player } = row;
  const tr = node("tr", null, "player-row");
  tr.dataset.team = team.team_key;
  tr.dataset.scorer = player.scorer_id;
  const cell = (key, className) => {
    const td = node("td", null, className);
    td.dataset.cell = key;
    tr.appendChild(td);
    return td;
  };
  detailCount += 1;
  const detail = node("tr", null, "player-detail");
  detail.id = `detail-${detailCount}`;
  detail.dataset.scorer = player.scorer_id;
  detail.hidden = !state.open.has(row.key);
  const detailCell = node("td");
  detailCell.colSpan = span;
  detail.appendChild(detailCell);
  if (!detail.hidden) {
    detailCell.appendChild(detailBody(team, player));
  }
  if (league) {
    cell("team").textContent = team.team_name || team.team_key;
  }
  const who = cell("player", "player");
  const opened = state.open.has(row.key);
  const opener = node("button", opened ? "\u25be" : "\u25b8", "open-row");
  opener.type = "button";
  opener.setAttribute("aria-expanded", String(opened));
  opener.setAttribute("aria-controls", detail.id);
  opener.setAttribute("aria-label", `Details of ${player.name || "Unnamed player"}`);
  opener.addEventListener("click", () => {
    const opening = !state.open.has(row.key);
    if (opening) {
      state.open.add(row.key);
      detailCell.replaceChildren(detailBody(team, player));
    } else {
      state.open.delete(row.key);
    }
    opener.setAttribute("aria-expanded", String(opening));
    opener.textContent = opening ? "\u25be" : "\u25b8";
    detail.hidden = !opening;
  });
  const line = node("div", null, "who");
  line.appendChild(opener);
  const names = node("div", null, "names");
  names.appendChild(nameNode(team, player));
  if (player.nfl_team) {
    names.appendChild(node("small", player.nfl_team, "muted nfl"));
  }
  line.appendChild(names);
  who.appendChild(line);
  const side = (positionList().find((p) => p.position === player.position) || {}).side;
  const where = cell("position");
  if (player.position) {
    where.appendChild(node("span", null, side ? `dot ${side}` : "dot"));
    where.appendChild(document.createTextNode(player.position));
  }
  cell("age").textContent = Number.isInteger(player.age) ? String(player.age) : "";
  cell("lineup").textContent = lineupOf(player) || "";
  cell("contract").textContent = player.contract_id || "";
  cell("seasons").textContent = seasonsOf(team, player).text;
  cell("salary", "num").textContent = Number.isFinite(player.salary) ? mil(player.salary) : "";
  const next = nextSeasonBlock(team, player);
  if (next) {
    cell("next").appendChild(next);
  } else {
    cell("next");
  }
  cell("decision").appendChild(decisionCell(team, player));
  return [tr, detail];
}

function headCell(column, scope) {
  const th = node("th", null, column.key === "player" ? "col-player" : column.key === "team" ? "col-team" : column.key === "salary" ? "num" : "");
  th.scope = "col";
  th.dataset.key = column.key;
  if (!column.sort) {
    th.textContent = column.label;
    return th;
  }
  // The Minors order is a Seasons order: the Seasons head shows it, and a click on it turns it round.
  const active = state.sort.key === column.key || (column.key === "seasons" && state.sort.key === DUE);
  const ascending = state.sort.dir === "asc";
  th.setAttribute("aria-sort", active ? (ascending ? "ascending" : "descending") : "none");
  const button = node("button", column.label);
  button.type = "button";
  const arrow = node("span", active ? (ascending ? "\u25b2" : "\u25bc") : "", "arrow");
  arrow.setAttribute("aria-hidden", "true");
  button.appendChild(arrow);
  button.addEventListener("click", () => {
    state.sort = active
      ? { key: state.sort.key, dir: ascending ? "desc" : "asc" }
      : { key: column.key, dir: FIRST_SORT[column.key] };
    state.sortBefore = null;
    state.frozen = null;
    repaintCards();
    const where = scope === null ? "" : `section[data-team="${scope}"] `;
    const again = el("cards").querySelector(`${where}th[data-key="${column.key}"] button`);
    if (again) {
      again.focus();
    }
  });
  th.appendChild(button);
  return th;
}

function columnsFor(league) {
  const sorted = (key, label) => ({ key, label, sort: true });
  return [
    ...(league ? [sorted("team", "Team")] : []),
    sorted("player", "Player"), sorted("position", "Position"), sorted("age", "Age"), sorted("lineup", "Lineup"),
    sorted("contract", "Contract"), sorted("seasons", "Seasons"), sorted("salary", "Salary"),
    { key: "next", label: priceSeason(), sort: false }, { key: "decision", label: "Decision", sort: false },
  ];
}

function rosterTable(rows, league, scope) {
  const frame = node("div", null, "table-frame roster-frame");
  frame.setAttribute("role", "region");
  frame.setAttribute("aria-label", league ? "Every player of the league" : "Players of the team");
  frame.tabIndex = 0;
  const table = node("table", null, "roster");
  const columns = columnsFor(league);
  const head = node("tr");
  for (const column of columns) {
    head.appendChild(headCell(column, scope));
  }
  table.appendChild(node("thead")).appendChild(head);
  const body = node("tbody");
  for (const row of rows) {
    for (const made of rosterRow(row, league, columns.length)) {
      body.appendChild(made);
    }
  }
  table.appendChild(body);
  frame.appendChild(table);
  return frame;
}

function seasonsNote() {
  const limit = gamesLimit();
  return node("p", `Seasons counts this one. ${FIRST_MARK} A Minor's three seasons start when he moves to 1st, once he is past ${limit === null ? "the limit of" : limit} NFL games.`, "muted seasons-note");
}

function cardsSection(team, title, rows) {
  const section = node("section", null, "team-cards");
  section.dataset.team = team.team_key;
  section.appendChild(node("h2", title));
  const provisional = provisionalNote([team]);
  if (provisional) {
    section.appendChild(provisional);
  }
  if (listOf(team.players).length === 0) {
    section.appendChild(node("p", NO_PLAYERS, "muted none-due"));
  } else if (rows.length === 0) {
    section.appendChild(node("p", `${NO_MATCH}.`, "muted no-hit"));
  } else {
    section.appendChild(rosterTable(rows, false, team.team_key));
    section.appendChild(seasonsNote());
  }
  return section;
}

function currentSeason(team) {
  return listOf(team.seasons).find((season) => season.is_current_season) || null;
}

function decisionsText(team, copies) {
  const counts = new Map(DECISION_GROUPS.map(([key]) => [key, 0]));
  for (const player of copies) {
    const group = decisionGroup(team, player);
    counts.set(group, counts.get(group) + 1);
  }
  const parts = DECISION_GROUPS.filter(([key]) => counts.get(key) > 0).map(([key, words]) => `${counts.get(key)} ${words}`);
  return `${parts.join(", ")}.`;
}

function choicesLeftText(team) {
  const copies = listOf(team.players).filter((player) => hasDecision(player));
  if (copies.length === 0) {
    return "No free agents to decide on.";
  }
  if (hasPublished([team])) {
    return decisionsText(team, copies);
  }
  const saved = copies.filter((player) => state.choices.has(choiceKey(team.team_key, player.scorer_id, FA_KIND))).length;
  if (windowState() === "open") {
    return `${copies.length - saved} of ${copies.length} ${copies.length === 1 ? "choice" : "choices"} left to make.`;
  }
  return `${saved} of ${copies.length} ${copies.length === 1 ? "choice" : "choices"} saved.`;
}

function choicesLeft(team) {
  return listOf(team.players).filter((player) => undecided(team, player)).length;
}

const teamOf = (key) => state.league.find((team) => team.team_key === key) || null;
const nameOf = (team) => team.team_name || team.team_key;

// The overview file's entry for a team: undefined while the file is on its way, null where it could not be read.
function overviewEntry(teamKey) {
  if (standing.file === undefined) {
    return undefined;
  }
  return standing.file === null ? null : standing.file.teams.find((t) => t.team_key === teamKey) || null;
}

// The conference by its name from overview.json, else by its letter from contracts.json.
function conferenceText(team) {
  const entry = overviewEntry(team.team_key);
  const name = entry && typeof entry.conference_name === "string" && entry.conference_name.trim() !== "" ? entry.conference_name : null;
  if (name) {
    return `${name} conference`;
  }
  return team.conference ? `Conference ${team.conference}` : null;
}

function fantraxTeamLink(team) {
  if (!team.fantrax_team_id) {
    return null;
  }
  const link = node("a", "Open this team in Fantrax", "fantrax-team");
  link.href = `${FANTRAX_TEAM}/${Desk.FANTRAX_LEAGUE_ID}/team/roster;teamId=${encodeURIComponent(team.fantrax_team_id)}`;
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  return link;
}

function choicesThereText(team) {
  const left = choicesLeft(team);
  return `${left} ${left === 1 ? "choice" : "choices"} left to make there`;
}

// An owner of more than one team, on one of them: a line to his other teams, and in an open window with choices
// left there, how many.
function otherTeamsLine(team) {
  const line = el("other-team");
  line.replaceChildren();
  const others = state.league.filter((t) => t.team_key !== team.team_key && state.mine.has(t.team_key));
  line.hidden = !state.mine.has(team.team_key) || others.length === 0;
  if (line.hidden) {
    return;
  }
  line.appendChild(document.createTextNode(others.length === 1 ? "Your other team: " : "Your other teams: "));
  others.forEach((other, index) => {
    const link = node("a", nameOf(other), "other-team-link");
    link.href = `#${encodeURIComponent(other.team_key)}`;
    link.dataset.team = other.team_key;
    link.addEventListener("click", (event) => {
      event.preventDefault();
      setView(other.team_key);
      el("team-name").focus();
    });
    if (index > 0) {
      line.appendChild(document.createTextNode(", "));
    }
    line.appendChild(link);
    if (windowState() === "open" && choicesLeft(other) > 0) {
      line.appendChild(document.createTextNode(`: ${choicesThereText(other)}`));
    }
  });
}

function drawHead() {
  const team = teamOf(state.view);
  el("team-name").textContent = team ? nameOf(team) : "Whole league";
  const line = el("head-line");
  line.replaceChildren();
  if (!team) {
    line.appendChild(document.createTextNode("One row per player of every team."));
    el("other-team").hidden = true;
    return;
  }
  const conference = conferenceText(team);
  if (conference) {
    line.appendChild(node("span", conference, "conference"));
  }
  const link = fantraxTeamLink(team);
  if (link) {
    if (conference) {
      line.appendChild(document.createTextNode(" · "));
    }
    line.appendChild(link);
  }
  otherTeamsLine(team);
}

function figureRow(key, label, value, note) {
  const row = node("div");
  row.dataset.figure = key;
  row.appendChild(node("dt", label));
  row.appendChild(node("dd", value, "value"));
  if (note) {
    row.appendChild(node("dd", note, "note"));
  }
  return row;
}

function playersFigure(team) {
  const total = listOf(team.players).length;
  const pickups = listOf(team.players).filter((player) => isFreeAgent(player)).length;
  if (pickups === 0) {
    return String(total);
  }
  return `${total}, ${pickups} of them ${pickups === 1 ? "a pickup" : "pickups"}`;
}

function activityFigure(team) {
  const entry = overviewEntry(team.team_key);
  if (entry === undefined) {
    return LOADING;
  }
  return entry && typeof entry.activity === "string" && entry.activity !== "" ? entry.activity[0].toUpperCase() + entry.activity.slice(1) : NOT_AVAILABLE;
}

// The five key figures of one team, one panel. Nothing is worked out here: the cap figures, the kept prices' subtraction
// of nextRoom and the activity are the files'.
function drawFigures(team) {
  const list = el("figures");
  list.replaceChildren();
  const current = currentSeason(team);
  const next = nextRoomFigure(team);
  list.appendChild(figureRow("cap_room", "Cap room this season", current ? mil(current.cap_room) : NOT_AVAILABLE));
  list.appendChild(figureRow("cap_room_next", "Cap room next season", next.value, next.note));
  list.appendChild(figureRow("dead_money", "Dead Money", current ? mil(current.dead_money) : NOT_AVAILABLE));
  list.appendChild(figureRow("players", "Players", playersFigure(team)));
  list.appendChild(figureRow("activity", "Activity", activityFigure(team)));
}

// The closed section Cap, line by line: today's cap table, the time of the roster read, the sentence on next season
// and the day of the Dead Money.
function drawCapSection(team) {
  const wrap = el("cap-body");
  wrap.replaceChildren();
  if (listOf(team.seasons).length === 0) {
    wrap.appendChild(node("p", "The cap figures are not available for this team.", "muted no-cap"));
  } else {
    wrap.appendChild(capTable(team));
  }
  wrap.appendChild(dayNote(team));
  wrap.appendChild(deadMoneyLine(state.file.dead_money_as_of, "cap"));
  const published = publishedRoom(team) !== null;
  const own = state.mine.has(team.team_key);
  wrap.appendChild(node("p", published ? NEXT_SEASON_PUBLISHED : own ? NEXT_SEASON_OWN : NEXT_SEASON_OTHER, "muted next-season"));
}

// The closed section Dead Money by drop, with its count.
function drawDropsSection(team) {
  const drops = listOf(team.drops);
  el("drops-summary").textContent = `Dead Money by drop (${drops.length})`;
  const wrap = el("drops-body");
  wrap.replaceChildren();
  wrap.dataset.team = team.team_key;
  wrap.appendChild(dropList({ ...team, drops }, state.file.dead_money_as_of));
}

// The roster panel begins with the window's line (windowLine), the link to Sec. 12, then the line on choices of the
// reader's own team and the share switch.
function drawRosterHead(team) {
  const bylaws = el("bylaws-line");
  bylaws.replaceChildren();
  const link = node("a", "Bylaws Sec. 12", "bylaws");
  link.href = BYLAWS_SEC_12;
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  bylaws.appendChild(link);
  const choices = el("choices-line");
  const share = el("share-slot");
  share.replaceChildren();
  const own = Boolean(team) && state.mine.has(team.team_key);
  choices.hidden = !own;
  choices.textContent = own ? choicesLeftText(team) : "";
  if (own) {
    share.appendChild(shareSwitch(team));
  }
}

function leagueTable(rows) {
  const wrap = node("section", null, "league-wrap");
  if (rows.length === 0) {
    wrap.appendChild(allRows().length === 0 ? node("p", NO_PLAYERS_LEAGUE, "muted none-due") : node("p", `${NO_MATCH}.`, "muted no-hit"));
    return wrap;
  }
  const provisional = provisionalNote(viewTeams());
  if (provisional) {
    wrap.appendChild(provisional);
  }
  wrap.appendChild(rosterTable(rows, true, null));
  wrap.appendChild(seasonsNote());
  return wrap;
}

function paintCount(shown, total) {
  let text = `${shown} of ${total} ${total === 1 ? "player" : "players"}`;
  if (total === 0) {
    text = state.view === LEAGUE ? NO_PLAYERS_LEAGUE : NO_PLAYERS;
  } else if (shown === 0) {
    text = NO_MATCH;
  }
  if (state.sort.key === DUE && total > 0) {
    text = `${text}. ${state.sort.dir === "desc" ? DUE_WORDS : DUE_WORDS_BACK}`;
  }
  el("shown-count").textContent = text;
}

function renderCards() {
  const cards = el("cards");
  cards.replaceChildren();
  const rows = allRows();
  const f = currentFilters();
  const shown = sortRows(rows.filter((row) => passes(row.team, row.player, f, true)));
  if (state.frozen === null) {
    state.frozen = new Map(shown.map((row, at) => [row.key, at]));
  }
  if (state.view === LEAGUE) {
    cards.appendChild(leagueTable(shown));
  } else {
    for (const team of viewTeams()) {
      cards.appendChild(cardsSection(team, "Players", shown.filter((row) => row.team === team)));
    }
  }
  paintCount(shown.length, rows.length);
}

function filtersChanged(row, key) {
  state.pinned.clear();
  state.listEpoch += 1;
  state.frozen = null;
  renderFilterButtons();
  repaintCards();
  const again = el("filter-buttons").querySelector(`[data-row="${row}"] button[data-filter="${key}"]`);
  if (again) {
    again.focus();
  }
}

function renderFilterButtons() {
  const bar = el("filter-buttons");
  state.decision = activeDecision();
  state.contract = activeContract();
  bar.replaceChildren();
  const decisions = availableDecisions();
  const rows = [
    {
      name: "Decision", key: "decision", specs: decisions.length > 1 ? decisions : [],
      pressed: (spec) => spec.key === state.decision,
      press: (spec) => { state.decision = spec.key; },
    },
    {
      name: "Contract", key: "contract", specs: availableContracts(),
      pressed: (spec) => spec.key === state.contract,
      press: (spec) => {
        const before = state.contract;
        state.contract = spec.key;
        if (spec.key === "minors" && before !== "minors") {
          state.sortBefore = state.sort.key === DUE ? state.sortBefore : state.sort;
          state.sort = { key: DUE, dir: "desc" };
        } else if (before === "minors" && spec.key !== "minors") {
          // Leaving Minors puts back the order that stood before it, unless the reader has sorted in between.
          if (state.sort.key === DUE && state.sortBefore) {
            state.sort = state.sortBefore;
          }
          state.sortBefore = null;
        }
      },
    },
    {
      name: "Position", key: "position", specs: positionSpecs(),
      pressed: (spec) => (spec.key === "all" ? state.selected.size === 0 : state.selected.has(spec.key)),
      press: (spec) => { state.selected = pressPosition(state.selected, spec, positionSpecs()); },
    },
  ];
  for (const row of rows) {
    if (row.specs.length === 0) {
      continue;
    }
    const group = node("div", null, "filter-row");
    group.dataset.row = row.key;
    group.setAttribute("role", "group");
    group.setAttribute("aria-label", row.name);
    group.appendChild(node("span", row.name, "filter-name"));
    for (const spec of row.specs) {
      const button = node("button", null, "filter");
      button.type = "button";
      button.dataset.filter = spec.key;
      button.setAttribute("aria-pressed", String(row.pressed(spec)));
      button.appendChild(document.createTextNode(`${spec.name} `));
      button.appendChild(node("span", String(countOf(row.key, spec)), "count"));
      button.addEventListener("click", () => {
        row.press(spec);
        filtersChanged(row.key, spec.key);
      });
      group.appendChild(button);
    }
    bar.appendChild(group);
  }
}

function renderTerms() {
  const terms = el("terms");
  terms.replaceChildren();
  for (const [name, text] of TERMS) {
    terms.appendChild(node("dt", name));
    terms.appendChild(node("dd", text));
  }
  const day = state.file.minor_games_as_of;
  const parts = typeof day === "string" ? DAY_PATTERN.exec(day) : null;
  const lines = [];
  if (parts) {
    lines.push(`Games are counted to ${plainDay(day)}.`);
  }
  if (!hasExpiringRow() && beforeExpiring()) {
    lines.push(`The Contracts button appears once a player is on the Expiring list. The list opens on ${plainDay(state.file.expiring_opens_on)}.`);
  }
  el("dates-line").textContent = lines.join(" ");
}

// The head, the key figures, the two closed sections and the roster panel's head: everything above the filters. The
// closed sections are in the page from the start, so their open or shut state survives a repaint.
function renderTeamTop() {
  const league = state.view === LEAGUE;
  const team = league ? null : teamOf(state.view);
  if (!league && !team) {
    throw new Error("team not in the file");
  }
  el("key-figures").hidden = league;
  el("cap-line").hidden = league;
  el("drops-line").hidden = league;
  drawHead();
  windowLine();
  drawRosterHead(team);
  if (team) {
    drawFigures(team);
    drawCapSection(team);
    drawDropsSection(team);
  }
}

function render() {
  renderTeamTop();
  renderFilterButtons();
  renderCards();
  renderTerms();
  renderStanding();
}

function paint() {
  try {
    render();
  } catch (failure) {
    show("read-error");
  }
}

function repaintChoices() {
  try {
    renderTeamTop();
    renderFilterButtons();
    renderCards();
  } catch (failure) {
    show("read-error");
  }
}

function repaintCards() {
  try {
    renderCards();
  } catch (failure) {
    show("read-error");
  }
}

function setView(view, filter = "all") {
  state.pinned.clear();
  state.listEpoch += 1;
  state.view = view;
  state.decision = filter;
  state.contract = "all";
  state.selected = new Set();
  state.sort = { key: null, dir: "asc" };
  state.sortBefore = null;
  state.frozen = null;
  state.search = "";
  const box = el("search");
  if (box) {
    box.value = "";
  }
  el("picker").value = view;
  followAddress(view);
  paint();
}

// The address follows the list by replaceState, so a visit adds no history entry and Back leads to the page before.
function followAddress(view) {
  const hash = `#${encodeURIComponent(view)}`;
  if (window.location.hash !== hash) {
    window.history.replaceState(null, "", hash);
  }
}

// Where a person lands: the team the address names, else the first own team in the league order, else Whole league.
function landingKey(hash) {
  const named = decodeHash(hash);
  if (named === LEAGUE) {
    return LEAGUE;
  }
  if (named !== null && state.league.some((team) => team.team_key === named)) {
    return named;
  }
  const own = state.league.find((team) => state.mine.has(team.team_key));
  return own ? own.team_key : LEAGUE;
}

function ensureSearch() {
  if (el("search")) {
    return;
  }
  const label = node("label", "Search by name");
  label.htmlFor = "search";
  const input = node("input");
  input.type = "search";
  input.id = "search";
  input.autocomplete = "off";
  input.maxLength = 60;
  input.addEventListener("input", () => {
    state.pinned.clear();
    state.listEpoch += 1;
    state.frozen = null;
    state.search = input.value;
    renderFilterButtons();
    repaintCards();
  });
  el("search-wrap").appendChild(label);
  el("search-wrap").appendChild(input);
}

function fillPicker(teams) {
  const picker = el("picker");
  picker.replaceChildren();
  const named = (team) => (state.mine.has(team.team_key) ? `${nameOf(team)} (yours)` : nameOf(team));
  state.league = [...teams].sort(Desk.byLeagueOrder);
  let group = null;
  let groupName = null;
  for (const team of state.league) {
    const conference = team.conference || "Other";
    if (conference !== groupName) {
      group = document.createElement("optgroup");
      group.label = conference;
      picker.appendChild(group);
      groupName = conference;
    }
    const option = node("option", named(team));
    option.value = team.team_key;
    group.appendChild(option);
  }
  const everyone = node("option", "Whole league");
  everyone.value = LEAGUE;
  picker.appendChild(everyone);
}

function decodeHash(hash) {
  try {
    const text = decodeURIComponent(String(hash).replace(/^#/, ""));
    return text === "" ? null : text;
  } catch (failure) {
    return null;
  }
}

// Where the team stands: the panel of one team's view. It reads data/overview.json, the file of the front page,
// and works out nothing but the radar's points; every rank, distance and count is the file's.
const standing = { file: undefined, set: "contract", compare: null, team: null };

function ordinal(number) {
  const tail = number % 100;
  if (tail >= 11 && tail <= 13) {
    return `${number}th`;
  }
  return `${number}${["th", "st", "nd", "rd"][number % 10] || "th"}`;
}

function svgNode(tag, attributes, text) {
  const made = document.createElementNS(SVG_NS, tag);
  for (const [name, value] of Object.entries(attributes || {})) {
    made.setAttribute(name, String(value));
  }
  if (text !== undefined) {
    made.textContent = text;
  }
  return made;
}

function usableOverview(file) {
  return Boolean(file) && Array.isArray(file.teams) && Array.isArray(file.positions) && file.positions.length > 0;
}

// The team's block of the chosen set, or null where the file holds none for it.
function standingBlock(teamKey) {
  const entry = standing.file.teams.find((t) => t.team_key === teamKey);
  const block = entry && entry.sets && entry.sets[standing.set];
  return block && block.positions && typeof block.positions === "object" ? block : null;
}

function teamsInStanding() {
  return Number.isFinite(standing.file.n_teams) && standing.file.n_teams > 1 ? standing.file.n_teams : standing.file.teams.length;
}

function rankFraction(rank, teams) {
  if (teams < 2) {
    return 1;
  }
  return Math.min(1, Math.max(RADAR.floor, RADAR.floor + (1 - RADAR.floor) * (teams - rank) / (teams - 1)));
}

function radarXY(index, count, fraction) {
  const angle = -Math.PI / 2 + (2 * Math.PI * index) / count;
  return [RADAR.cx + RADAR.radius * fraction * Math.cos(angle), RADAR.cy + RADAR.radius * fraction * Math.sin(angle)];
}

function standingPoints(block, teams) {
  const count = standing.file.positions.length;
  return standing.file.positions.map((p, index) => {
    const cell = block.positions[p.position];
    const has = Boolean(cell && cell.has_values && Number.isFinite(cell.rank));
    return {
      position: p.position, side: p.side, index, cell, has,
      rank: has ? cell.rank : null,
      xy: has ? radarXY(index, count, rankFraction(cell.rank, teams)) : null,
    };
  });
}

const pathOf = (points) => points.map(([x, y], i) => `${i === 0 ? "M" : "L"}${x.toFixed(1)} ${y.toFixed(1)}`).join(" ");
const middleOf = (a, b) => (a && b ? [(a.xy[0] + b.xy[0]) / 2, (a.xy[1] + b.xy[1]) / 2] : null);

function addHalves(svg, points) {
  const present = points.filter((p) => p.xy);
  const offense = present.filter((p) => p.side === "offense");
  const defense = present.filter((p) => p.side === "defense");
  const start = middleOf(defense[defense.length - 1], offense[0]);
  const end = middleOf(offense[offense.length - 1], defense[0]);
  const halves = [["offense", offense, start, end], ["defense", defense, end, start]];
  for (const [side, list, from, to] of halves) {
    const edge = [from, ...list.map((p) => p.xy), to].filter(Boolean);
    if (list.length >= 2) {
      svg.appendChild(svgNode("path", { class: `radar-fill ${side}`, d: `${pathOf([[RADAR.cx, RADAR.cy], ...edge])} Z` }));
      svg.appendChild(svgNode("path", { class: `radar-line ${side}`, d: pathOf(edge) }));
    }
  }
  for (const p of present) {
    svg.appendChild(svgNode("circle", { class: `radar-dot ${p.side}`, cx: p.xy[0].toFixed(1), cy: p.xy[1].toFixed(1), r: 3.5 }));
  }
}

function addCompared(svg, points) {
  const present = points.filter((p) => p.xy).map((p) => p.xy);
  if (present.length >= 2) {
    svg.appendChild(svgNode("path", { class: "radar-other", d: present.length > 2 ? `${pathOf(present)} Z` : pathOf(present) }));
  }
  for (const [x, y] of present) {
    svg.appendChild(svgNode("circle", { class: "radar-other-dot", cx: x.toFixed(1), cy: y.toFixed(1), r: 3 }));
  }
}

function inWords(name, points, teams) {
  const parts = points.map((p) => (p.has ? `${p.position} ${ordinal(p.rank)} of ${teams}` : `${p.position} no values`));
  return `${name}: ${parts.join(", ")}.`;
}

function radarFor(points, other, label, teams) {
  const svg = svgNode("svg", {
    class: "radar", viewBox: `0 0 ${RADAR.width} ${RADAR.height}`, role: "img", "aria-label": label,
  });
  svg.appendChild(svgNode("circle", { class: "radar-edge", cx: RADAR.cx, cy: RADAR.cy, r: RADAR.radius }));
  svg.appendChild(svgNode("circle", {
    class: "radar-middle", cx: RADAR.cx, cy: RADAR.cy, r: (RADAR.radius * rankFraction((teams + 1) / 2, teams)).toFixed(1),
  }));
  for (const p of points) {
    const [x, y] = radarXY(p.index, points.length, 1);
    svg.appendChild(svgNode("line", { class: "radar-axis", x1: RADAR.cx, y1: RADAR.cy, x2: x.toFixed(1), y2: y.toFixed(1) }));
  }
  addHalves(svg, points);
  if (other) {
    addCompared(svg, other);
  }
  for (const p of points) {
    const [x, y] = radarXY(p.index, points.length, RADAR.labelAt);
    const anchor = x > RADAR.cx + 10 ? "start" : x < RADAR.cx - 10 ? "end" : "middle";
    svg.appendChild(svgNode("text", {
      x: x.toFixed(1), y: (y + 5).toFixed(1), "text-anchor": anchor,
    }, `${p.position} ${p.has ? p.rank : NO_VALUE}`));
  }
  return svg;
}

function fromMiddle(value) {
  if (value === null || value === undefined || !Number.isFinite(Number(value))) {
    return NO_VALUE;
  }
  const rounded = Math.round(Math.abs(Number(value)) * 10) / 10;
  if (rounded === 0) {
    return "0.0";
  }
  return `${Number(value) < 0 ? MINUS : "+"}${rounded.toFixed(1)}`;
}

function standingTable(points) {
  const table = node("table", null, "standing-table");
  const head = node("tr");
  for (const name of ["Position", "League rank", "From middle", "Players"]) {
    const th = node("th", name);
    th.scope = "col";
    head.appendChild(th);
  }
  table.appendChild(node("thead")).appendChild(head);
  const body = node("tbody");
  for (const p of points) {
    const row = node("tr");
    row.dataset.position = p.position;
    const count = p.cell && Number.isFinite(p.cell.count) ? String(p.cell.count) : NO_VALUE;
    row.appendChild(node("td", p.position));
    row.appendChild(node("td", p.has ? String(p.rank) : NO_VALUE));
    row.appendChild(node("td", p.has ? fromMiddle(p.cell.from_middle) : NO_VALUE));
    row.appendChild(node("td", count));
    body.appendChild(row);
  }
  table.appendChild(body);
  const frame = node("div", null, "table-frame");
  frame.appendChild(table);
  return frame;
}

function standingLines(points) {
  const lines = [];
  if (points.every((p) => !p.has)) {
    return [VALUES_UNREADABLE];
  }
  const who = standing.set === "contract" ? "contract player" : "player";
  for (const p of points) {
    if (!p.cell || !p.cell.has_values) {
      lines.push(`No player values for ${p.position} this week.`);
    } else if (p.cell.valued_count === 0) {
      lines.push(`No ${who} is valued at ${p.position}, so the team ranks last or shares the last place there.`);
    }
  }
  return lines;
}

function nameInStanding(teamKey) {
  const team = state.league.find((t) => t.team_key === teamKey);
  return (team && team.team_name) || teamKey;
}

// The age, the radar, its table and the lines. The two controls are not drawn again, so the focus stays on them.
function paintStanding() {
  const body = el("standing-body");
  body.replaceChildren();
  const block = standingBlock(standing.team);
  const teams = teamsInStanding();
  for (const [key, button] of Object.entries({ contract: el("standing-contract"), all: el("standing-all") })) {
    button.setAttribute("aria-pressed", key === standing.set ? "true" : "false");
  }
  el("standing-note").textContent = `${SET_NOTES[standing.set]} ${BALANCED_NOTE}`;
  const age = block.age === null || block.age === undefined || !Number.isFinite(Number(block.age)) ? NOT_AVAILABLE : Number(block.age).toFixed(1);
  el("standing-age").replaceChildren(document.createTextNode("Average age:"), node("strong", age));
  const points = standingPoints(block, teams);
  const lines = standingLines(points);
  const grid = node("div", null, "standing-grid");
  if (points.some((p) => p.has)) {
    const otherBlock = standing.compare === null ? null : standingBlock(standing.compare);
    const other = otherBlock ? standingPoints(otherBlock, teams) : null;
    let label = `League ranks of ${nameInStanding(standing.team)}, ${SET_WORDS[standing.set]}. ${inWords(nameInStanding(standing.team), points, teams)}`;
    if (other) {
      label += ` ${inWords(nameInStanding(standing.compare), other, teams)}`;
    }
    const figure = node("div");
    figure.appendChild(radarFor(points, other, label, teams));
    const legend = `Outer edge: 1st of ${teams}. Dashed ring: the middle of the league.${other ? " White line: the team compared." : ""}`;
    figure.appendChild(node("p", legend, "muted"));
    grid.appendChild(figure);
  }
  grid.appendChild(standingTable(points));
  body.appendChild(grid);
  const notes = node("div", null, "standing-lines");
  for (const text of lines) {
    notes.appendChild(node("p", text, "muted"));
  }
  body.appendChild(notes);
}

function standingControls() {
  const controls = node("div", null, "standing-controls");
  const group = node("div", null, "group");
  group.setAttribute("role", "group");
  group.setAttribute("aria-label", "Players counted");
  for (const [key, text] of SET_BUTTONS) {
    const button = node("button", text);
    button.type = "button";
    button.id = `standing-${key}`;
    button.addEventListener("click", () => {
      standing.set = key;
      standing.compare = standing.compare !== null && standingBlock(standing.compare) ? standing.compare : null;
      syncCompare();
      paintStanding();
    });
    group.appendChild(button);
  }
  controls.appendChild(group);
  const label = node("label", "Compare with");
  label.htmlFor = "standing-compare";
  const list = node("select");
  list.id = "standing-compare";
  list.addEventListener("change", () => {
    standing.compare = list.value === "" ? null : list.value;
    paintStanding();
  });
  controls.appendChild(label);
  controls.appendChild(list);
  return controls;
}

// Compare with holds Nobody and the other teams of the league that have ranks in the chosen set, in the league order.
function syncCompare() {
  const list = el("standing-compare");
  list.replaceChildren();
  const nobody = node("option", "Nobody");
  nobody.value = "";
  list.appendChild(nobody);
  for (const team of state.league) {
    if (team.team_key !== standing.team && standingBlock(team.team_key)) {
      const option = node("option", team.team_name || team.team_key);
      option.value = team.team_key;
      list.appendChild(option);
    }
  }
  list.value = standing.compare === null ? "" : standing.compare;
}

// A file that does not draw shows the panel's own line, whichever team is picked, never the page's read error (F2).
function renderStanding() {
  try {
    drawStanding();
  } catch (failure) {
    const panel = el("standing");
    panel.replaceChildren(node("h2", "Where the team stands"), node("p", STANDING_FAILED, "error"));
    panel.hidden = state.view === LEAGUE;
  }
}

function drawStanding() {
  const panel = el("standing");
  panel.replaceChildren();
  const single = state.view !== LEAGUE;
  panel.hidden = !single;
  if (!single) {
    standing.team = null;
    return;
  }
  if (standing.team !== state.view) {
    standing.team = state.view;
    standing.compare = null;
  }
  panel.appendChild(node("h2", "Where the team stands"));
  if (standing.file === undefined) {
    panel.appendChild(node("p", LOADING, "muted"));
    return;
  }
  if (standing.file === null || !standingBlock(standing.team)) {
    panel.appendChild(node("p", STANDING_FAILED, "error"));
    return;
  }
  panel.appendChild(standingControls());
  const age = node("p", null, "standing-age");
  age.id = "standing-age";
  panel.appendChild(age);
  const note = node("p", null, "muted");
  note.id = "standing-note";
  panel.appendChild(note);
  const body = node("div");
  body.id = "standing-body";
  panel.appendChild(body);
  syncCompare();
  paintStanding();
}

async function loadStanding() {
  standing.file = undefined;
  try {
    const file = await api(OVERVIEW_URL);
    standing.file = usableOverview(file) ? file : null;
  } catch (failure) {
    standing.file = null;
  }
  // The conference name and Activity of the head come from the same file: repaint those two.
  const team = teamOf(state.view);
  if (team) {
    drawHead();
    drawFigures(team);
  }
  try {
    renderStanding();
  } catch (failure) {
    standing.file = null;
    renderStanding();
  }
}

async function load() {
  show("loading");
  try {
    const desk = await Desk.read();
    if (desk.sessionFailed) {
      show("read-error");
      return;
    }
    if (!desk.session) {
      window.location.replace(Desk.SHELL_URL);
      return;
    }
    if (desk.failed) {
      show("read-error");
      return;
    }
    if (!Desk.isMember(desk)) {
      show("no-member");
      return;
    }
    state.userId = desk.session.user.id;
    const [windows, file] = await Promise.all([
      client.from("choice_windows").select("season_id,choice_kind,state,deadline_at,final_at"),
      api(CONTRACTS_URL),
    ]);
    if (windows.error || !file || !Array.isArray(file.teams) || typeof file.season_id !== "string") {
      show("read-error");
      return;
    }
    state.file = file;
    state.seasonId = file.season_id;
    state.windows = new Map((windows.data || []).filter((w) => w.season_id === state.seasonId).map((w) => [w.choice_kind, w]));
    state.mine = new Set(desk.teams.map((t) => t.team_key));
    const [choices, sharing] = await Promise.all([
      client.from("contract_choices").select("season_id,team_key,scorer_id,choice_kind,choice").eq("season_id", state.seasonId),
      client.from("team_choice_sharing").select("season_id,team_key,shared").eq("season_id", state.seasonId),
    ]);
    if (choices.error || sharing.error) {
      show("read-error");
      return;
    }
    state.choices = new Map((choices.data || []).map((c) => [choiceKey(c.team_key, c.scorer_id, c.choice_kind), c.choice]));
    state.sharing = new Map((sharing.data || []).map((s) => [s.team_key, s.shared]));
    if (state.mine.size > 0 && !file.teams.some((team) => state.mine.has(team.team_key))) {
      show("read-error");
      return;
    }
    state.decision = "all";
    state.contract = "all";
    state.selected = new Set();
    state.sort = { key: null, dir: "asc" };
    state.frozen = null;
    state.search = "";
    state.open = new Set();
    state.pinned = new Set();
    state.saving = new Set();
    state.notes = new Map();
    state.shareNotes = new Map();
    state.sortBefore = null;
    fillPicker(file.teams);
    state.view = landingKey(window.location.hash);
    el("picker").value = state.view;
    followAddress(state.view);
    ensureSearch();
    el("search").value = "";
    loadStanding();
    render();
    show("content");
  } catch (failure) {
    show("read-error");
  }
}

el("picker").addEventListener("change", () => setView(el("picker").value));

// An address edited by hand opens the team it names; an unknown name lands as if none stood there.
window.addEventListener("hashchange", () => {
  if (state.file === null || el("content").hidden) {
    return;
  }
  const key = landingKey(window.location.hash);
  if (key === state.view) {
    followAddress(key);
    return;
  }
  setView(key);
});

window.addEventListener("pageshow", (event) => {
  if (event.persisted && client) {
    load();
  }
});

if (client) {
  load();
} else {
  show("loading");
  el("loading").querySelector("p").textContent = "The sign-in library did not load. Reload the page to try again.";
}
