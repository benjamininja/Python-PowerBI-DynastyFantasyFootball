"use strict";

const BACKEND_URL = "https://vulbdywraotfodcmlawy.supabase.co";
const PUBLISHABLE_KEY = "sb_publishable_IehxEu_bTKdOzv0gNe9W9Q_yDcXAuSQ";
const STORAGE_KEY = "mouserat-app-auth";
const SHELL_URL = "app.html";
const CANDIDATES_URL = "data/choices.json";
const DUPLICATE_KEY = "23505";
const KINDS = ["resign", "fa_keep"];
const KIND_INFO = {
  resign: { title: "Year-2 players", window: "Re-sign window", options: [["resign", "Re-sign"], ["decline", "Decline"]] },
  fa_keep: { title: "FA pickups", window: "FA keep window", options: [["keep", "Keep"], ["let_go", "Let go"]] },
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

function priceText(price) {
  if (price === null || price === undefined) {
    return "No price yet";
  }
  return `$${Math.round(price).toLocaleString("en-US")}`;
}

function windowText(win) {
  const state = win ? win.state : "none";
  if (state === "open") {
    const at = when(win.deadline_at);
    return at ? `Open until ${at}.` : "Open.";
  }
  if (state === "passed") {
    const at = when(win.deadline_at);
    return at ? `Closed on ${at}. Choices are read only.` : "Closed. Choices are read only.";
  }
  if (state === "final") {
    return "Final. Choices are read only.";
  }
  return "No deadline set yet. Choices are read only.";
}

const state = {
  userId: null,
  seasonId: null,
  windows: new Map(),
  choices: new Map(),
  sharing: new Map(),
};

const choiceKey = (teamKey, scorerId, kind) => `${teamKey}|${scorerId}|${kind}`;
const isOpen = (kind) => (state.windows.get(kind) || {}).state === "open";
const isClosedForGood = (kind) => ["passed", "final"].includes((state.windows.get(kind) || {}).state);
const anyOpen = () => KINDS.some(isOpen);

function say(status, text, kind) {
  status.textContent = text;
  status.className = kind ? `status ${kind}` : "status";
}

const REFUSED = "Not saved. The window may be closed or the save was refused. Reload to see what is saved.";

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

function markPressed(row, choice) {
  for (const button of row.querySelectorAll("button")) {
    button.setAttribute("aria-pressed", String(button.dataset.choice === choice));
  }
}

function candidateRow(teamKey, candidate, editable) {
  const kind = candidate.choice_kind;
  const row = node("li", null, "candidate");
  row.dataset.scorer = candidate.scorer_id;
  row.dataset.kind = kind;
  const who = node("span", candidate.name || "Unnamed player", "who");
  if (candidate.position) {
    who.appendChild(node("span", ` ${candidate.position}`, "muted"));
  }
  row.appendChild(who);
  row.appendChild(node("span", priceText(candidate.price), "price"));
  const saved = state.choices.get(choiceKey(teamKey, candidate.scorer_id, kind));
  const status = node("span", null, "status");
  if (editable) {
    for (const [value, label] of KIND_INFO[kind].options) {
      const button = node("button", label);
      button.type = "button";
      button.dataset.choice = value;
      button.disabled = !isOpen(kind);
      button.addEventListener("click", async () => {
        const buttons = row.querySelectorAll("button");
        buttons.forEach((b) => { b.disabled = true; });
        say(status, "Saving…");
        let ok = false;
        try {
          ok = await writeChoice(teamKey, candidate, value);
        } catch (failure) {
          ok = false;
        }
        buttons.forEach((b) => { b.disabled = !isOpen(kind); });
        if (ok) {
          state.choices.set(choiceKey(teamKey, candidate.scorer_id, kind), value);
          markPressed(row, value);
          say(status, "Saved.", "good");
        } else {
          say(status, REFUSED, "bad");
        }
      });
      row.appendChild(button);
    }
    markPressed(row, saved);
    if (saved === undefined) {
      say(status, "No choice saved yet.");
    }
  } else {
    const visible = state.sharing.get(teamKey) === true || isClosedForGood(kind);
    const labels = Object.fromEntries(KIND_INFO[kind].options);
    row.appendChild(node("span", !visible ? "Private" : (saved ? labels[saved] : "No choice"), "choice-shown"));
  }
  row.appendChild(status);
  return row;
}

function candidateLists(team, editable) {
  const wrap = node("div");
  for (const kind of KINDS) {
    const rows = team.candidates.filter((c) => c.choice_kind === kind);
    wrap.appendChild(node("h3", `${KIND_INFO[kind].title}: ${windowText(state.windows.get(kind))}`));
    if (rows.length === 0) {
      wrap.appendChild(node("p", "None.", "muted"));
      continue;
    }
    const list = node("ul");
    list.dataset.kind = kind;
    for (const candidate of rows) {
      list.appendChild(candidateRow(team.team_key, candidate, editable));
    }
    wrap.appendChild(list);
  }
  return wrap;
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

function render(candidates, mine) {
  const windows = el("window-list");
  windows.replaceChildren();
  for (const kind of KINDS) {
    windows.appendChild(node("li", `${KIND_INFO[kind].window}: ${windowText(state.windows.get(kind))}`));
  }
  const owned = el("teams");
  owned.replaceChildren();
  const others = el("others");
  others.replaceChildren();
  for (const team of candidates.teams) {
    const heading = team.team_name || team.team_key;
    if (mine.has(team.team_key)) {
      const panel = node("section", null, "panel");
      panel.dataset.team = team.team_key;
      panel.appendChild(node("h2", heading));
      panel.appendChild(candidateLists(team, true));
      panel.appendChild(shareToggle(team));
      owned.appendChild(panel);
    } else if (state.sharing.get(team.team_key) === true || KINDS.some(isClosedForGood)) {
      const panel = node("section", null, "panel");
      panel.dataset.team = team.team_key;
      panel.appendChild(node("h2", heading));
      panel.appendChild(candidateLists(team, false));
      others.appendChild(panel);
    }
  }
  el("others-section").hidden = others.children.length === 0;
}

async function load() {
  show("loading");
  let candidates;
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
    state.userId = session.user.id;
    const [teams, windows, file] = await Promise.all([
      client.from("my_teams").select("team_key"),
      client.from("choice_windows").select("season_id,choice_kind,state,deadline_at,final_at"),
      api(CANDIDATES_URL),
    ]);
    if (teams.error || windows.error) {
      show("read-error");
      return;
    }
    candidates = file;
    state.seasonId = candidates.season_id;
    state.windows = new Map((windows.data || []).filter((w) => w.season_id === state.seasonId).map((w) => [w.choice_kind, w]));
    const mine = new Set((teams.data || []).map((t) => t.team_key));
    if (mine.size === 0) {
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
    render(candidates, mine);
    show("content");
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
