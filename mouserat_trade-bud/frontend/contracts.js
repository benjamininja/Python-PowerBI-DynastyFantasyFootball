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
const NEXT_ROOM = "Next season's cap room with the kept players";
const NOT_SAVED = "The choice was not saved. The window may be closed or the save was refused. Reload to see what is saved.";
const NEXT_SEASON_OWN = "Next season counts the contracts already set for it. The line below takes off the free agents you keep.";
const NEXT_SEASON_OTHER = "Next season counts the contracts already set for it, and no free agents yet.";
const NEXT_SEASON_PUBLISHED = "Next season counts the contracts already set for it. The line below takes off the free agents kept.";
const POOL = "Returns to the free agent pool after this season.";
const DECISION_WORDS = {
  kept: ["Kept.", "On an X contract next season."],
  let_go: ["Let go.", POOL],
  no_choice: ["No choice made.", POOL],
  not_applicable: ["N/A: claimed after the deadline.", POOL],
};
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
const MINE = "mine";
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
const HELP = {
  cap_room: {
    name: "cap room",
    text: "The cap left after the salaries counted and the dead money, with any reinvestment the team bought added, as the league's ledger figures it. This page does not work it out.",
  },
  dead_money: {
    name: "dead money",
    text: "Cap still charged for players dropped earlier. Each charge is listed under Dead money by drop on a team's own view.",
  },
  label: {
    name: "the label",
    text: "The contract the player is on. Minor is the stage before 1st. FA is a free-agent pickup that is kept or let go. X and 6th can be tagged or expire at season's end; a Tag expires at season's end.",
  },
  price: {
    name: "the price",
    text: "What the player would cost next season if kept, from the league's price list. A free agent counts in next season only once kept.",
  },
  bar: {
    name: "the salary bar",
    text: "The lowest, median and highest salary at this position in the league now. The mark is this card's price: the salary now, or for a free agent the price if kept.",
  },
};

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
  for (const section of ["loading", "read-error", "no-team"]) {
    el(section).hidden = section !== id;
  }
  el("content").hidden = id !== "content";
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
  view: MINE,
  expanded: new Set(),
  filter: "all",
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

let helpCount = 0;

function help(topic) {
  const wrap = node("span", null, "helper");
  helpCount += 1;
  const id = `help-${helpCount}`;
  const button = node("button", "?", "help");
  button.type = "button";
  button.dataset.help = topic;
  button.setAttribute("aria-label", `About ${HELP[topic].name}`);
  button.setAttribute("aria-expanded", "false");
  button.setAttribute("aria-controls", id);
  const text = node("span", HELP[topic].text, "help-text");
  text.id = id;
  text.hidden = true;
  button.addEventListener("click", () => {
    const opening = button.getAttribute("aria-expanded") !== "true";
    button.setAttribute("aria-expanded", String(opening));
    text.hidden = !opening;
  });
  wrap.appendChild(button);
  wrap.appendChild(text);
  return wrap;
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
    wrap.appendChild(node("p", `Decisions and next season's labels are from the read of ${from}. A correction by the commissioners shows after the next daily run.`, "muted rollover-day"));
  }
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

function publishedChoiceLine(line, row) {
  const decision = knownDecision(row);
  const said = decision ? DECISION_WORDS[decision] : null;
  const action = typeof row.action === "string" ? row.action.trim() : "";
  const shown = node("span", said ? said[0] : action || CHECK_BY_HAND, "choice-shown");
  shown.dataset.decision = decision || "check";
  line.appendChild(shown);
  if (said) {
    line.appendChild(node("span", said[1], "choice-after"));
  }
  return line;
}

function choiceLine(team, player) {
  const own = state.mine.has(team.team_key);
  const saved = state.choices.get(choiceKey(team.team_key, player.scorer_id, FA_KIND));
  const words = Object.prototype.hasOwnProperty.call(CHOICE_WORDS, saved) ? CHOICE_WORDS[saved] : null;
  const line = node("div", null, "choice");
  line.appendChild(node("span", "Keep or let go:", "choice-title"));
  line.appendChild(document.createTextNode(" "));
  const row = publishedRow(player);
  if (row) {
    return publishedChoiceLine(line, row);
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
  line.appendChild(node("span", text, shown));
  return line;
}

function salaryBar(player, marker) {
  const ranges = state.file.salary_range;
  const known = ranges && typeof player.position === "string" && Object.prototype.hasOwnProperty.call(ranges, player.position);
  const range = known ? ranges[player.position] : null;
  const values = range ? [range.low, range.median, range.high] : [];
  const row = node("div", null, "row range");
  const title = node("span", "Salary range at this position", "range-title");
  row.appendChild(title);
  row.appendChild(help("bar"));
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

function moveRow(move) {
  const row = node("li", null, "move");
  row.dataset.list = move.list_name;
  const back = move.list_name === MINOR_LIST && move.move_to === MINOR_CONTRACT;
  row.appendChild(node("span", back ? "Back to Minor" : `${LIST_NAMES[move.list_name] || move.list_name}:`, "list-name"));
  if (move.move_to && !back) {
    row.appendChild(node("span", move.move_to, "move-to"));
  }
  if (move.reason) {
    row.appendChild(node("span", move.reason, "reason"));
  }
  if (move.status) {
    row.appendChild(node("span", move.status, "move-status"));
  }
  if (move.list_name === MINOR_LIST) {
    row.appendChild(node("div", "The commissioners make this move. The owner has nothing to do.", "commissioners"));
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

function nextRoomText(team) {
  const room = nextRoom(team);
  if (room.unpriced.length > 0) {
    return `${NEXT_ROOM}: not known. No price yet for ${room.unpriced.join(", ")}.`;
  }
  if (room.value === null) {
    return `${NEXT_ROOM}: ${NOT_AVAILABLE}.`;
  }
  return `${NEXT_ROOM}: ${money(room.value)}.`;
}

function nextRoomLine(team, tag, className) {
  const line = node(tag, nextRoomText(team), className ? `${className} next-room` : "next-room");
  line.dataset.team = team.team_key;
  return line;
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
  const pinning = activeFilter().key === FILTERS.to_decide.key;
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
  const status = node("span", note ? note.text : null, note && note.kind ? `status choice-status ${note.kind}` : "status choice-status");
  status.dataset.key = key;
  status.setAttribute("role", "status");
  wrap.appendChild(status);
  return wrap;
}

function dueBlock(team, player) {
  const due = node("div", null, "due");
  if (hasDecision(player)) {
    due.appendChild(choiceLine(team, player));
    const actions = choiceActions(team, player);
    if (actions) {
      due.appendChild(actions);
    }
    if (state.mine.has(team.team_key) && state.choices.has(faKey(team, player))) {
      due.appendChild(nextRoomLine(team, "div"));
    }
  }
  const moves = listOf(player.moves);
  if (moves.length > 0) {
    const list = node("ul", null, "moves");
    for (const move of moves) {
      list.appendChild(moveRow(move));
    }
    due.appendChild(list);
  } else if (!hasDecision(player)) {
    due.appendChild(node("p", "Nothing is due.", "muted nothing"));
  }
  return due;
}

function nextSeasonValue(row) {
  const decision = knownDecision(row);
  if (row.contract_next) {
    let price = NOT_AVAILABLE;
    if (Number.isFinite(row.salary_next)) {
      price = money(row.salary_next);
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

function nextSeasonBlock(player, titled) {
  const row = publishedRow(player);
  if (!row) {
    return null;
  }
  const wrap = node("div", null, "next-season-line");
  if (titled) {
    wrap.appendChild(node("span", Number.isInteger(state.file.price_season) ? `Next season ${priceSeason()}:` : "Next season:", "next-title"));
    wrap.appendChild(document.createTextNode(" "));
  }
  wrap.appendChild(node("span", nextSeasonValue(row), "next-value"));
  if (moveChangesLabel(player, row)) {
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

function card(team, player) {
  const fa = isFreeAgent(player);
  const li = node("li", null, player.due ? "card" : "card not-due");
  li.dataset.scorer = player.scorer_id;
  const head = node("div", null, "card-head");
  head.appendChild(node("span", player.name || "Unnamed player", "name"));
  if (player.position) {
    head.appendChild(node("span", player.position, "muted pos"));
  }
  if (player.nfl_team) {
    head.appendChild(node("span", player.nfl_team, "muted nfl"));
  }
  if (Number.isInteger(player.age)) {
    head.appendChild(node("span", `Age ${player.age}`, "muted age"));
  }
  const label = node("span", null, "label-wrap");
  label.appendChild(node("span", player.contract_id || "No label", "label"));
  label.appendChild(help("label"));
  head.appendChild(label);
  li.appendChild(head);
  li.appendChild(node("div", `Salary now: ${money(player.salary)}`, "row salary"));
  if (fa) {
    const price = node("div", null, "row price");
    price.appendChild(node("span", `${priceSeason()} price if kept: ${player.price === null || player.price === undefined ? "No price yet" : money(player.price)}`, "price-text"));
    price.appendChild(help("price"));
    li.appendChild(price);
  }
  li.appendChild(salaryBar(player, fa ? player.price : player.salary));
  const next = nextSeasonBlock(player, true);
  if (next) {
    li.appendChild(next);
  }
  li.appendChild(dueBlock(team, player));
  return li;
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

const FILTERS = {
  all: { key: "all", name: "All", test: () => true },
  to_decide: { key: "to_decide", name: "To decide", test: (team, player) => undecided(team, player) || state.pinned.has(faKey(team, player)) },
  kept: { key: "kept", name: "Kept", test: (team, player) => decisionGroup(team, player) === "kept" },
  let_go: { key: "let_go", name: "Let go", test: (team, player) => decisionGroup(team, player) === "let_go" },
  minor_to_1st: { key: "minor_to_1st", name: "Minor to 1st", test: (team, player) => hasMove(player, MINOR_LIST) },
  free_agents: { key: "free_agents", name: "Free agents", test: (team, player) => isFreeAgent(player) },
  all_minor: { key: "all_minor", name: "All Minor", test: (team, player) => player.contract_id === MINOR_CONTRACT },
  expiring: { key: "expiring", name: "Expiring", test: (team, player) => hasMove(player, EXPIRING_LIST) },
};

function viewTeams() {
  const teams = state.league;
  if (state.view === LEAGUE) {
    return teams;
  }
  if (state.view === MINE) {
    return teams.filter((team) => state.mine.has(team.team_key));
  }
  return teams.filter((team) => team.team_key === state.view);
}

function availableFilters() {
  const list = [FILTERS.all];
  if (isClosedForGood()) {
    list.push(FILTERS.kept, FILTERS.let_go);
  } else if (viewTeams().some((team) => state.mine.has(team.team_key))) {
    list.push(FILTERS.to_decide);
  }
  list.push(FILTERS.minor_to_1st, FILTERS.free_agents, FILTERS.all_minor, FILTERS.expiring);
  return list;
}

function activeFilter() {
  const chosen = Object.prototype.hasOwnProperty.call(FILTERS, state.filter) ? FILTERS[state.filter] : FILTERS.all;
  return availableFilters().includes(chosen) ? chosen : FILTERS.all;
}

function baseCards(team) {
  const players = listOf(team.players);
  if (state.view === LEAGUE || state.expanded.has(team.team_key)) {
    return players;
  }
  return players.filter((player) => player.due);
}

function searchTerm() {
  return state.search.trim().toLocaleLowerCase();
}

function nameMatches(player) {
  const term = searchTerm();
  return term === "" || (player.name || "").toLocaleLowerCase().includes(term);
}

function isPlain() {
  return activeFilter().key === "all" && searchTerm() === "";
}

function shownCards(team) {
  if (isPlain()) {
    return baseCards(team);
  }
  const filter = activeFilter();
  return listOf(team.players).filter((player) => filter.test(team, player) && nameMatches(player));
}

function countOf(spec) {
  return viewTeams().reduce((sum, team) => {
    const pool = spec.key === "all" ? baseCards(team) : listOf(team.players);
    return sum + pool.filter((player) => spec.test(team, player)).length;
  }, 0);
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

function noHitText() {
  const filter = activeFilter();
  const term = state.search.trim();
  if (filter.key === "expiring" && beforeExpiring()) {
    return `The Expiring list opens on ${plainDay(state.file.expiring_opens_on)}.`;
  }
  if (term === "" && filter.key === "minor_to_1st") {
    return NOTHING_ON_MINOR_LIST;
  }
  if (term === "" && filter.key === "expiring") {
    return NOTHING_ON_EXPIRING_LIST;
  }
  const parts = [];
  if (filter.key !== "all") {
    parts.push(`the filter ${filter.name}`);
  }
  if (term !== "") {
    parts.push(`the search "${term}"`);
  }
  return `No player matches ${parts.join(" and ")}.`;
}

function cardsSection(team, title) {
  const section = node("section", null, "team-cards");
  section.dataset.team = team.team_key;
  section.appendChild(node("h2", title));
  const provisional = provisionalNote([team]);
  if (provisional) {
    section.appendChild(provisional);
  }
  const players = listOf(team.players);
  const due = players.filter((player) => player.due);
  const expanded = state.expanded.has(team.team_key);
  const shown = shownCards(team);
  if (isPlain() && due.length === 0) {
    section.appendChild(node("p", "Nothing is due for this team.", "muted none-due"));
  } else if (shown.length === 0) {
    section.appendChild(node("p", noHitText(), "muted no-hit"));
  }
  if (shown.length > 0) {
    const list = node("ul", null, "cards");
    list.dataset.list = expanded || !isPlain() ? "roster" : "due";
    for (const player of shown) {
      list.appendChild(card(team, player));
    }
    section.appendChild(list);
  }
  const rest = players.length - due.length;
  if (rest > 0 && isPlain()) {
    const button = node("button", expanded ? "Show only what is due" : `Show the rest of the roster (${rest})`, "show-rest");
    button.type = "button";
    button.setAttribute("aria-expanded", String(expanded));
    button.addEventListener("click", () => {
      if (state.expanded.has(team.team_key)) {
        state.expanded.delete(team.team_key);
      } else {
        state.expanded.add(team.team_key);
      }
      const next = cardsSection(team, title);
      section.replaceWith(next);
      renderFilterButtons();
      const again = next.querySelector("button.show-rest");
      if (again) {
        again.focus();
      }
    });
    section.appendChild(button);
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

function figure(list, key, label, value, topic) {
  const row = node("div");
  row.dataset.figure = key;
  const term = node("dt", label);
  if (topic) {
    term.appendChild(help(topic));
  }
  row.appendChild(term);
  row.appendChild(node("dd", money(value)));
  list.appendChild(row);
}

function overviewBlock(team) {
  const block = node("div", null, "block");
  block.dataset.team = team.team_key;
  block.appendChild(node("h3", team.team_name || team.team_key));
  const current = currentSeason(team);
  block.appendChild(node("p", current ? seasonTitle(current) : "This season: not available", "muted season"));
  const list = node("dl");
  figure(list, "cap_room", "Cap room", current ? current.cap_room : null, "cap_room");
  figure(list, "charged_salary", "Salaries counted", current ? current.charged_salary : null, null);
  figure(list, "dead_money", "Dead money", current ? current.dead_money : null, "dead_money");
  block.appendChild(list);
  block.appendChild(nextRoomLine(team, "p", "muted"));
  block.appendChild(node("p", choicesLeftText(team), "choices-left"));
  const see = node("button", "See");
  see.type = "button";
  see.dataset.see = team.team_key;
  see.setAttribute("aria-label", `See ${team.team_name || team.team_key}`);
  see.addEventListener("click", () => setView(team.team_key));
  block.appendChild(see);
  if (windowState() === "open" && choicesLeft(team) > 0) {
    const choose = node("button", "Choose now");
    choose.type = "button";
    choose.dataset.choose = team.team_key;
    choose.setAttribute("aria-label", `Choose now for ${team.team_name || team.team_key}`);
    choose.addEventListener("click", () => setView(team.team_key, FILTERS.to_decide.key));
    block.appendChild(choose);
  }
  block.appendChild(shareSwitch(team));
  return block;
}

function teamOverview(team) {
  const wrap = node("div", null, "team-overview");
  wrap.dataset.team = team.team_key;
  wrap.appendChild(node("h2", team.team_name || team.team_key));
  if (listOf(team.seasons).length === 0) {
    wrap.appendChild(node("p", "The cap figures are not available for this team.", "muted no-cap"));
  } else {
    const table = capTable(team);
    for (const [row, topic] of [["cap_room", "cap_room"], ["dead_money", "dead_money"]]) {
      const cell = table.querySelector(`tr[data-row="${row}"] td`);
      if (cell) {
        cell.appendChild(help(topic));
      }
    }
    wrap.appendChild(table);
  }
  wrap.appendChild(dayNote(team));
  wrap.appendChild(deadMoneyLine(state.file.dead_money_as_of, "cap"));
  const published = publishedRoom(team) !== null;
  const own = state.mine.has(team.team_key);
  wrap.appendChild(node("p", published ? NEXT_SEASON_PUBLISHED : own ? NEXT_SEASON_OWN : NEXT_SEASON_OTHER, "muted next-season"));
  if (own || published) {
    wrap.appendChild(nextRoomLine(team, "p"));
  }
  if (own) {
    wrap.appendChild(shareSwitch(team));
  }
  return wrap;
}

function leagueColumns() {
  return [
    { cell: "team", label: "Team" },
    { cell: "player", label: "Player" },
    { cell: "position", label: "Position" },
    { cell: "salary", label: "Salary now" },
    { cell: "price", label: `${priceSeason()} price` },
    { cell: "next", label: "Next season" },
    { cell: "due", label: "Due or decided" },
  ].filter((column) => column.cell !== "next" || hasPublished(listOf(state.file.teams)));
}

function leagueRow(team, player) {
  const fa = isFreeAgent(player);
  const row = node("tr", null, "league-row");
  row.dataset.team = team.team_key;
  row.dataset.scorer = player.scorer_id;
  const values = {
    team: team.team_name || team.team_key,
    player: player.name || "Unnamed player",
    position: player.position || NOT_APPLICABLE,
    salary: money(player.salary),
    price: fa ? (player.price === null || player.price === undefined ? "No price yet" : money(player.price)) : NOT_APPLICABLE,
  };
  for (const column of leagueColumns()) {
    const cell = node("td", column.cell === "due" || column.cell === "next" ? null : values[column.cell]);
    cell.dataset.cell = column.cell;
    cell.dataset.label = column.label;
    if (column.cell === "due") {
      cell.appendChild(dueBlock(team, player));
    }
    if (column.cell === "next") {
      const next = nextSeasonBlock(player, false);
      if (next) {
        cell.appendChild(next);
      } else {
        cell.textContent = NOT_APPLICABLE;
      }
    }
    row.appendChild(cell);
  }
  return row;
}

function leagueTable() {
  const wrap = node("section", null, "league-wrap");
  const rows = [];
  for (const team of viewTeams()) {
    for (const player of shownCards(team)) {
      rows.push(leagueRow(team, player));
    }
  }
  if (rows.length === 0) {
    wrap.appendChild(isPlain() ? node("p", "Nothing is due in the league.", "muted none-due") : node("p", noHitText(), "muted no-hit"));
    return wrap;
  }
  const provisional = provisionalNote(viewTeams());
  if (provisional) {
    wrap.appendChild(provisional);
  }
  const table = node("table", null, "league");
  const head = node("tr");
  for (const column of leagueColumns()) {
    head.appendChild(node("th", column.label));
  }
  table.appendChild(node("thead")).appendChild(head);
  const body = node("tbody");
  for (const row of rows) {
    body.appendChild(row);
  }
  table.appendChild(body);
  wrap.appendChild(table);
  return wrap;
}

function renderCards() {
  const cards = el("cards");
  cards.replaceChildren();
  if (state.view === LEAGUE) {
    cards.appendChild(leagueTable());
    return;
  }
  for (const team of viewTeams()) {
    cards.appendChild(cardsSection(team, state.view === MINE ? team.team_name || team.team_key : "Players"));
  }
}

function renderFilterButtons() {
  const bar = el("filter-buttons");
  const current = activeFilter();
  state.filter = current.key;
  bar.replaceChildren();
  for (const spec of availableFilters()) {
    const button = node("button", null, "filter");
    button.type = "button";
    button.dataset.filter = spec.key;
    button.setAttribute("aria-pressed", String(spec.key === current.key));
    button.appendChild(document.createTextNode(`${spec.name} `));
    button.appendChild(node("span", String(countOf(spec)), "count"));
    button.addEventListener("click", () => {
      state.pinned.clear();
      state.listEpoch += 1;
      state.filter = spec.key;
      renderFilterButtons();
      repaintCards();
      const again = bar.querySelector(`button[data-filter="${spec.key}"]`);
      if (again) {
        again.focus();
      }
    });
    bar.appendChild(button);
  }
}

function renderOverview() {
  const overview = el("overview");
  overview.replaceChildren();
  if (state.view === MINE) {
    overview.appendChild(node("h2", "My teams"));
    const blocks = node("div", null, "blocks");
    for (const team of viewTeams()) {
      blocks.appendChild(overviewBlock(team));
    }
    overview.appendChild(blocks);
    return;
  }
  if (state.view === LEAGUE) {
    const title = node("h2", "Whole league");
    title.dataset.view = LEAGUE;
    overview.appendChild(title);
    overview.appendChild(node("p", "One row per player of every team.", "muted"));
    return;
  }
  const team = viewTeams()[0];
  if (!team) {
    throw new Error("team not in the file");
  }
  overview.appendChild(teamOverview(team));
}

function renderDead() {
  const dead = el("dead-money");
  dead.replaceChildren();
  if (state.view === MINE || state.view === LEAGUE) {
    return;
  }
  const team = viewTeams()[0];
  const drops = listOf(team.drops);
  const details = node("details", null, "panel");
  details.dataset.team = team.team_key;
  details.appendChild(node("summary", `Dead money by drop (${drops.length})`));
  details.appendChild(dropList({ ...team, drops }, state.file.dead_money_as_of));
  dead.appendChild(details);
}

function render() {
  windowLine();
  renderOverview();
  renderFilterButtons();
  renderCards();
  renderStanding();
  renderDead();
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
    renderOverview();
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
  state.filter = filter;
  state.search = "";
  const box = el("search");
  if (box) {
    box.value = "";
  }
  el("picker").value = view;
  paint();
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
  const mine = node("option", "My teams");
  mine.value = MINE;
  picker.appendChild(mine);
  const named = (team) => team.team_name || team.team_key;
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
  picker.value = MINE;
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
      lines.push(`No ${who} is valued at ${p.position}, so the team ranks last there.`);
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

function renderStanding() {
  const panel = el("standing");
  panel.replaceChildren();
  const single = state.view !== MINE && state.view !== LEAGUE;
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
    if (state.mine.size === 0) {
      show("no-team");
      return;
    }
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
    if (!file.teams.some((team) => state.mine.has(team.team_key))) {
      show("read-error");
      return;
    }
    state.view = MINE;
    state.filter = "all";
    state.search = "";
    state.expanded = new Set();
    state.pinned = new Set();
    state.saving = new Set();
    state.notes = new Map();
    state.shareNotes = new Map();
    fillPicker(file.teams);
    const named = decodeHash(window.location.hash);
    if (named !== null && file.teams.some((team) => team.team_key === named)) {
      state.view = named;
      el("picker").value = named;
    }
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
