"use strict";

const BACKEND_URL = "https://vulbdywraotfodcmlawy.supabase.co";
const PUBLISHABLE_KEY = "sb_publishable_IehxEu_bTKdOzv0gNe9W9Q_yDcXAuSQ";
const STORAGE_KEY = "mouserat-app-auth";
const SHELL_URL = "app.html";
const TEAM_CAP_URL = "data/team_cap.json";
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

function render(file, mine) {
  const owned = el("teams");
  owned.replaceChildren();
  for (const team of file.teams) {
    if (!mine.has(team.team_key)) {
      continue;
    }
    const panel = node("section", null, "panel");
    panel.dataset.team = team.team_key;
    panel.appendChild(node("h2", team.team_name || team.team_key));
    panel.appendChild(capTable(team));
    panel.appendChild(dayNote(team));
    panel.appendChild(deadMoneyLine(file.dead_money_as_of, "cap"));
    panel.appendChild(dropList(team, file.dead_money_as_of));
    owned.appendChild(panel);
  }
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
    const teams = await client.from("my_teams").select("team_key");
    if (teams.error) {
      show("read-error");
      return;
    }
    const mine = new Set((teams.data || []).map((t) => t.team_key));
    if (mine.size === 0) {
      show("no-team");
      return;
    }
    const file = await api(TEAM_CAP_URL);
    render(file, mine);
    show(el("teams").children.length === 0 ? "read-error" : "content");
  } catch (failure) {
    show("read-error");
  }
}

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
