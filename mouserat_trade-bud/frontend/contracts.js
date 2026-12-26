"use strict";

const BACKEND_URL = "https://vulbdywraotfodcmlawy.supabase.co";
const PUBLISHABLE_KEY = "sb_publishable_IehxEu_bTKdOzv0gNe9W9Q_yDcXAuSQ";
const STORAGE_KEY = "mouserat-app-auth";
const SHELL_URL = "app.html";
const CONTRACTS_URL = "data/contracts.json";
const FA_KIND = "fa_keep";
const MINE = "mine";
const MINOR_LIST = "minor-to-1st";
const NOT_AVAILABLE = "Not available";
const NOT_APPLICABLE = "—";
const DOLLARS = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 });
const CAP_ROWS = [
  { key: "original_cap", label: "Cap" },
  { key: "reinvestment_cap", label: "Reinvestment charge", hideWhenZero: true },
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
    text: "The cap left after the salaries counted, the dead money and any reinvestment charge, as the league's ledger figures it. This page does not work it out.",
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

const client = window.supabase && window.supabase.createClient(BACKEND_URL, PUBLISHABLE_KEY, {
  auth: {
    flowType: "pkce",
    storage: window.sessionStorage,
    storageKey: STORAGE_KEY,
    persistSession: true,
    autoRefreshToken: true,
    detectSessionInUrl: false,
  },
  db: { schema: "app" },
});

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
  seasonId: null,
  file: null,
  windows: new Map(),
  choices: new Map(),
  sharing: new Map(),
  mine: new Set(),
  view: MINE,
  expanded: new Set(),
};

const choiceKey = (teamKey, scorerId, kind) => `${teamKey}|${scorerId}|${kind}`;
const windowState = () => (state.windows.get(FA_KIND) || {}).state || "none";
const isClosedForGood = () => ["passed", "final"].includes(windowState());
const listOf = (rows) => (Array.isArray(rows) ? rows : []);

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
}

function priceSeason() {
  const start = state.file.price_season;
  if (!Number.isInteger(start)) {
    return "Next season";
  }
  return `${start}-${String((start + 1) % 100).padStart(2, "0")}`;
}

function choiceLine(team, player) {
  const own = state.mine.has(team.team_key);
  const saved = state.choices.get(choiceKey(team.team_key, player.scorer_id, FA_KIND));
  const words = Object.prototype.hasOwnProperty.call(CHOICE_WORDS, saved) ? CHOICE_WORDS[saved] : null;
  const line = node("div", null, "choice");
  line.appendChild(node("span", "Keep or let go:", "choice-title"));
  line.appendChild(document.createTextNode(" "));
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
  const place = (value) => (high === low ? 50 : Math.min(100, Math.max(0, ((value - low) / (high - low)) * 100)));
  const bar = node("div", null, "bar");
  bar.setAttribute("role", "img");
  bar.setAttribute("aria-label", `Lowest ${money(low)}, median ${money(median)}, highest ${money(high)}`);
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
  return row;
}

function moveRow(move) {
  const row = node("li", null, "move");
  row.dataset.list = move.list_name;
  row.appendChild(node("span", `${LIST_NAMES[move.list_name] || move.list_name}:`, "list-name"));
  if (move.move_to) {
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

function card(team, player) {
  const fa = player.choice_kind === FA_KIND;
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
  const due = node("div", null, "due");
  if (fa) {
    due.appendChild(choiceLine(team, player));
  }
  const moves = listOf(player.moves);
  if (moves.length > 0) {
    const list = node("ul", null, "moves");
    for (const move of moves) {
      list.appendChild(moveRow(move));
    }
    due.appendChild(list);
  } else if (!fa) {
    due.appendChild(node("p", "Nothing is due.", "muted nothing"));
  }
  li.appendChild(due);
  return li;
}

function cardsSection(team, title) {
  const section = node("section", null, "team-cards");
  section.dataset.team = team.team_key;
  section.appendChild(node("h2", title));
  const players = listOf(team.players);
  const due = players.filter((player) => player.due);
  const expanded = state.expanded.has(team.team_key);
  if (due.length === 0) {
    section.appendChild(node("p", "Nothing is due for this team.", "muted none-due"));
  }
  const shown = expanded ? players : due;
  if (shown.length > 0) {
    const list = node("ul", null, "cards");
    list.dataset.list = expanded ? "roster" : "due";
    for (const player of shown) {
      list.appendChild(card(team, player));
    }
    section.appendChild(list);
  }
  const rest = players.length - due.length;
  if (rest > 0) {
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

function choicesLeftText(team) {
  const copies = listOf(team.players).filter((player) => player.choice_kind === FA_KIND);
  if (copies.length === 0) {
    return "No free agents to decide on.";
  }
  const saved = copies.filter((player) => state.choices.has(choiceKey(team.team_key, player.scorer_id, FA_KIND))).length;
  if (windowState() === "open") {
    return `${copies.length - saved} of ${copies.length} ${copies.length === 1 ? "choice" : "choices"} left to make.`;
  }
  return `${saved} of ${copies.length} ${copies.length === 1 ? "choice" : "choices"} saved.`;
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
  block.appendChild(node("p", choicesLeftText(team), "choices-left"));
  const see = node("button", "See");
  see.type = "button";
  see.dataset.see = team.team_key;
  see.setAttribute("aria-label", `See ${team.team_name || team.team_key}`);
  see.addEventListener("click", () => {
    state.view = team.team_key;
    el("picker").value = team.team_key;
    paint();
  });
  block.appendChild(see);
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
  wrap.appendChild(node("p", "Next season counts the contracts already set for it. A free agent counts there only once kept.", "muted next-season"));
  return wrap;
}

function render() {
  windowLine();
  const overview = el("overview");
  const cards = el("cards");
  const dead = el("dead-money");
  overview.replaceChildren();
  cards.replaceChildren();
  dead.replaceChildren();
  const teams = listOf(state.file.teams);
  if (state.view === MINE) {
    overview.appendChild(node("h2", "My teams"));
    const blocks = node("div", null, "blocks");
    for (const team of teams.filter((t) => state.mine.has(t.team_key))) {
      blocks.appendChild(overviewBlock(team));
      cards.appendChild(cardsSection(team, team.team_name || team.team_key));
    }
    overview.appendChild(blocks);
    return;
  }
  const team = teams.find((t) => t.team_key === state.view);
  if (!team) {
    throw new Error("team not in the file");
  }
  overview.appendChild(teamOverview(team));
  cards.appendChild(cardsSection(team, "Players"));
  const drops = listOf(team.drops);
  const details = node("details", null, "panel");
  details.dataset.team = team.team_key;
  details.appendChild(node("summary", `Dead money by drop (${drops.length})`));
  details.appendChild(dropList({ ...team, drops }, state.file.dead_money_as_of));
  dead.appendChild(details);
}

function paint() {
  try {
    render();
  } catch (failure) {
    show("read-error");
  }
}

function fillPicker(teams) {
  const picker = el("picker");
  picker.replaceChildren();
  const mine = node("option", "My teams");
  mine.value = MINE;
  picker.appendChild(mine);
  const named = (team) => team.team_name || team.team_key;
  const sorted = [...teams].sort((a, b) => {
    const left = a.conference || "\uffff";
    const right = b.conference || "\uffff";
    return left.localeCompare(right) || named(a).localeCompare(named(b));
  });
  let group = null;
  let groupName = null;
  for (const team of sorted) {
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
  picker.value = MINE;
}

async function load() {
  show("loading");
  try {
    const { data, error } = await client.auth.getSession();
    if (error) {
      show("read-error");
      return;
    }
    const session = data && data.session;
    if (!session) {
      window.location.replace(SHELL_URL);
      return;
    }
    const [teams, windows, file] = await Promise.all([
      client.from("my_teams").select("team_key"),
      client.from("choice_windows").select("season_id,choice_kind,state,deadline_at,final_at"),
      api(CONTRACTS_URL),
    ]);
    if (teams.error || windows.error || !file || !Array.isArray(file.teams) || typeof file.season_id !== "string") {
      show("read-error");
      return;
    }
    state.file = file;
    state.seasonId = file.season_id;
    state.windows = new Map((windows.data || []).filter((w) => w.season_id === state.seasonId).map((w) => [w.choice_kind, w]));
    state.mine = new Set((teams.data || []).map((t) => t.team_key));
    if (state.mine.size === 0) {
      el("who").hidden = false;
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
    state.expanded = new Set();
    fillPicker(file.teams);
    el("who").hidden = false;
    render();
    show("content");
  } catch (failure) {
    show("read-error");
  }
}

el("picker").addEventListener("change", () => {
  state.view = el("picker").value;
  paint();
});

window.addEventListener("pageshow", (event) => {
  if (event.persisted && client) {
    load();
  }
});

if (client) {
  load();
} else {
  el("loading").querySelector("p").textContent = "The sign-in library did not load. Reload the page to try again.";
}
