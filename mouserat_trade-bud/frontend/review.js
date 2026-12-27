"use strict";

const BACKEND_URL = "https://vulbdywraotfodcmlawy.supabase.co";
const PUBLISHABLE_KEY = "sb_publishable_IehxEu_bTKdOzv0gNe9W9Q_yDcXAuSQ";
const STORAGE_KEY = "mouserat-app-auth";
const SHELL_URL = "app.html";
const LOOKUP_URL = "data/review.json";
const DUPLICATE_KEY = "23505";
const FOOTBALL = "football";
const SEARCH_MIN = 2;
const SEARCH_MAX = 20;
const REFUSED = "Not saved. The row may have changed or the save was refused. Reload to see what is saved.";
const NOT_PUBLISHED = "details not published";
const DECISION_COLUMNS = "decision_id,review_table,row_key,row_created_at,decision,chosen_gsis_id,chosen_player_key,decided_by,decided_at";
const WORDS = {
  same_player: "Same player",
  another_candidate: "Another player",
  new_player: "New player",
  not_sure: "Not sure",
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

const READS = {
  review_fuzzy_matches: () => client.from("review_open_fuzzy_matches")
    .select("new_name,new_position,new_school,best_match_name,best_match_key,fuzzy_score,source,created_at"),
  review_fantrax_crosswalk: () => client.from("review_open_fantrax_crosswalk")
    .select("scorer_id,player_name,position_raw,nfl_team,gsis_id,player_key,match_score,created_at"),
  review_dynasty_crosswalk: () => client.from("review_open_dynasty_crosswalk")
    .select("source,source_uid,source_player_name,source_position,source_team,gsis_id,player_key,match_score,created_at"),
};

const QUEUES = [
  {
    table: "review_fuzzy_matches",
    title: "New rookie names",
    note: "Applies at the next daily run.",
    keys: ["new_name", "source"],
    lists: ["prospects"],
    fresh: (r) => ({ name: r.new_name, fields: [r.new_position, r.new_school] }),
    guess: (r) => ({ gsis: null, key: r.best_match_key || null, name: r.best_match_name || null }),
    score: (r) => r.fuzzy_score,
  },
  {
    table: "review_fantrax_crosswalk",
    title: "Fantrax players",
    note: "Stored at the next daily run. It is used once the Fantrax matching runs again.",
    keys: ["scorer_id"],
    lists: ["players", "prospects"],
    fresh: (r) => ({ name: r.player_name, fields: [r.position_raw, r.nfl_team] }),
    guess: (r) => ({ gsis: r.gsis_id || null, key: r.player_key || null, name: null }),
    score: (r) => (r.gsis_id ? r.match_score : null),
  },
  {
    table: "review_dynasty_crosswalk",
    title: "Dynasty ranking players",
    note: "Stored at the next daily run. The rankings show it after the next weekly update.",
    keys: ["source_uid"],
    lists: ["players", "prospects"],
    fresh: (r) => ({ name: r.source_player_name, fields: [r.source_position, r.source_team] }),
    guess: (r) => ({ gsis: r.gsis_id || null, key: r.player_key || null, name: null }),
    score: (r) => (r.gsis_id ? r.match_score : null),
  },
];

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
  for (const section of ["loading", "read-error", "not-yours"]) {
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

const state = {
  userId: null,
  isAdmin: false,
  players: new Map(),
  prospects: new Map(),
  decisions: new Map(),
  rows: new Map(),
};

function canonical(stamp) {
  return String(stamp)
    .replace(/Z$/, "+00:00")
    .replace(/(\.\d*?)0+(?=[+-]\d\d:\d\d$)/, "$1")
    .replace(/\.(?=[+-]\d\d:\d\d$)/, "");
}

function keyObject(queue, source) {
  const key = {};
  for (const column of queue.keys) {
    key[column] = String(source[column]);
  }
  return key;
}

function joinKey(table, key, created) {
  return JSON.stringify([table, ...Object.keys(key).sort().map((column) => key[column]), canonical(created)]);
}

function rowJoinKey(queue, row) {
  return joinKey(queue.table, keyObject(queue, row), row.created_at);
}

function decisionJoinKey(decision) {
  return joinKey(decision.review_table, decision.row_key || {}, decision.row_created_at);
}

function fieldText(fields) {
  return fields.filter((f) => f !== null && f !== undefined && f !== "").join(" · ");
}

function known(found) {
  return fieldText([found.name, found.position, found.team, found.school, found.draft_year]);
}

function guessText(queue, row) {
  const guess = queue.guess(row);
  if (!guess.gsis && !guess.key) {
    return { text: "No guess", has: false };
  }
  const found = (guess.gsis && state.players.get(guess.gsis)) || (guess.key && state.prospects.get(guess.key)) || null;
  if (found) {
    return { text: known(found), has: true };
  }
  const label = guess.name || guess.gsis || guess.key;
  return { text: `${label} (${NOT_PUBLISHED})`, has: true };
}

function say(status, text, kind) {
  status.textContent = text;
  status.className = kind ? `status ${kind}` : "status";
}

async function writeDecision(queue, row, decision, chosen) {
  const body = {
    review_table: queue.table,
    row_key: keyObject(queue, row),
    row_created_at: row.created_at,
    decision: decision,
    chosen_gsis_id: chosen.gsis || null,
    chosen_player_key: chosen.key || null,
  };
  const made = await client.from("review_decision").insert(body).select(DECISION_COLUMNS);
  if (made.error) {
    return { ok: false, duplicate: made.error.code === DUPLICATE_KEY };
  }
  if (!made.data || made.data.length !== 1) {
    return { ok: false, duplicate: false };
  }
  return { ok: true, saved: made.data[0] };
}

async function writeWithdrawal(decision) {
  const changed = await client.from("review_decision").update({ withdrawn: true }).eq("decision_id", decision.decision_id).select("decision_id");
  return !changed.error && Boolean(changed.data) && changed.data.length === 1;
}

function plain(text) {
  return String(text || "").toLowerCase().replace(/[.'’]/g, "").replace(/\s+/g, " ").trim();
}

function searchResults(queue, text) {
  const wanted = plain(text);
  if (wanted.length < SEARCH_MIN) {
    return { found: [], capped: false };
  }
  const found = [];
  const lists = [
    ["prospects", state.prospects, "key", (r) => r.player_key],
    ["players", state.players, "gsis", (r) => r.gsis_id],
  ];
  for (const [name, map, field, idOf] of lists) {
    if (!queue.lists.includes(name)) {
      continue;
    }
    for (const entry of map.values()) {
      if (found.length > SEARCH_MAX) {
        break;
      }
      if (plain(entry.name).includes(wanted)) {
        found.push({ field, id: idOf(entry), text: known(entry) });
      }
    }
  }
  return { found: found.slice(0, SEARCH_MAX), capped: found.length > SEARCH_MAX };
}

function rebuild(queue, row, item) {
  const fresh = rowNode(queue, row);
  item.replaceWith(fresh);
  refreshCounts();
  return fresh;
}

function decidedLine(queue, decision) {
  const by = decision.decided_by === state.userId ? "by you" : "by another resolver";
  const at = when(decision.decided_at);
  const unsure = decision.decision === "not_sure";
  const head = unsure ? "Marked not sure" : `Decided: ${WORDS[decision.decision]}`;
  const where = [at ? `on ${at}` : null, by].filter(Boolean).join(", ");
  return `${head}, ${where}. ${unsure ? "The row stays open for the app admin." : queue.note}`;
}

function undoButton(queue, row, item, decision, status) {
  const button = node("button", "Undo");
  button.type = "button";
  button.dataset.action = "undo";
  button.addEventListener("click", async () => {
    button.disabled = true;
    say(status, "Saving…");
    let ok = false;
    try {
      ok = await writeWithdrawal(decision);
    } catch (failure) {
      ok = false;
    }
    if (ok) {
      state.decisions.delete(rowJoinKey(queue, row));
      rebuild(queue, row, item);
    } else {
      button.disabled = false;
      say(status, REFUSED, "bad");
    }
  });
  return button;
}

function searchBlock(queue, row, item, status, controls) {
  const block = node("div", null, "search");
  const input = document.createElement("input");
  input.type = "search";
  input.setAttribute("aria-label", "Search players by name");
  input.placeholder = "Search by name";
  const results = node("ul");
  const none = node("p", null, "muted");
  none.hidden = true;
  const unsure = node("button", WORDS.not_sure);
  unsure.type = "button";
  unsure.dataset.decision = "not_sure";
  unsure.hidden = true;
  unsure.addEventListener("click", () => decide(queue, row, item, status, controls, "not_sure", {}));
  input.addEventListener("input", () => {
    results.replaceChildren();
    const { found, capped } = searchResults(queue, input.value);
    const asked = plain(input.value).length >= SEARCH_MIN;
    const empty = asked && found.length === 0;
    none.hidden = !(empty || capped);
    unsure.hidden = !empty;
    none.textContent = empty
      ? "No player found by that name. Not sure leaves the row for the app admin."
      : `Showing the first ${SEARCH_MAX}. Type more of the name to narrow it.`;
    for (const hit of found) {
      const choice = node("li");
      const pick = node("button", hit.text);
      pick.type = "button";
      pick.dataset.pick = hit.id;
      pick.addEventListener("click", () => decide(queue, row, item, status, controls, "another_candidate", { gsis: hit.field === "gsis" ? hit.id : null, key: hit.field === "key" ? hit.id : null }));
      choice.appendChild(pick);
      results.appendChild(choice);
    }
  });
  block.appendChild(input);
  block.appendChild(results);
  block.appendChild(none);
  block.appendChild(unsure);
  return block;
}

async function decide(queue, row, item, status, controls, decision, chosen) {
  controls.forEach((b) => { b.disabled = true; });
  say(status, "Saving…");
  let done = { ok: false, duplicate: false };
  try {
    done = await writeDecision(queue, row, decision, chosen);
  } catch (failure) {
    done = { ok: false, duplicate: false };
  }
  if (done.ok) {
    state.decisions.set(rowJoinKey(queue, row), done.saved);
    rebuild(queue, row, item);
  } else {
    controls.forEach((b) => { b.disabled = false; });
    say(status, done.duplicate ? "Not saved. The row already has a decision. Reload to see it." : REFUSED, "bad");
  }
}

function rowNode(queue, row) {
  const keyObj = keyObject(queue, row);
  const item = node("li", null, "item");
  item.dataset.queue = queue.table;
  item.dataset.key = Object.keys(keyObj).map((column) => keyObj[column]).join("|");

  const fresh = queue.fresh(row);
  const newSide = node("span", null, "side");
  newSide.appendChild(node("span", "New name", "label"));
  newSide.appendChild(node("span", fieldText([fresh.name, ...fresh.fields]) || "Unnamed", "new"));
  item.appendChild(newSide);

  const guess = guessText(queue, row);
  const guessSide = node("span", null, "side");
  guessSide.appendChild(node("span", "Best candidate", "label"));
  guessSide.appendChild(node("span", guess.text, "guess"));
  item.appendChild(guessSide);
  const score = queue.score(row);
  item.appendChild(node("span", score === null || score === undefined ? "No score" : `Score ${score}`, "score"));

  const status = node("span", null, "status");
  const decision = state.decisions.get(rowJoinKey(queue, row));
  if (decision) {
    item.dataset.decided = decision.decision;
    item.appendChild(node("span", decidedLine(queue, decision), decision.decision === "not_sure" ? "decided unsure" : "decided"));
    if (decision.decided_by === state.userId || state.isAdmin) {
      const actions = node("div", null, "actions");
      actions.appendChild(undoButton(queue, row, item, decision, status));
      item.appendChild(actions);
    }
    item.appendChild(status);
    return item;
  }

  item.dataset.decided = "";
  const actions = node("div", null, "actions");
  const controls = [];
  const search = searchBlock(queue, row, item, status, controls);
  search.hidden = true;
  const buttons = [
    ["same_player", WORDS.same_player, () => decide(queue, row, item, status, controls, "same_player", {}), !guess.has],
    ["another_candidate", "Pick another", () => { search.hidden = !search.hidden; }, false],
    ["new_player", WORDS.new_player, () => decide(queue, row, item, status, controls, "new_player", {}), false],
    ["not_sure", WORDS.not_sure, () => decide(queue, row, item, status, controls, "not_sure", {}), false],
  ];
  for (const [value, label, onClick, off] of buttons) {
    const button = node("button", label);
    button.type = "button";
    button.dataset.decision = value;
    button.disabled = off;
    button.addEventListener("click", onClick);
    if (value !== "another_candidate" && !off) {
      controls.push(button);
    }
    actions.appendChild(button);
  }
  item.appendChild(actions);
  item.appendChild(search);
  item.appendChild(status);
  return item;
}

function refreshCounts() {
  const counts = el("counts");
  counts.replaceChildren();
  for (const queue of QUEUES) {
    const rows = state.rows.get(queue.table) || [];
    const decided = rows.filter((r) => state.decisions.has(rowJoinKey(queue, r))).length;
    const line = node("li", `${queue.title}: ${rows.length} open, ${decided} decided`);
    line.dataset.queue = queue.table;
    counts.appendChild(line);
  }
  const findings = state.rows.get("findings") || [];
  const line = node("li", `Review findings: ${findings.length} open`);
  line.dataset.queue = "findings";
  counts.appendChild(line);
}

function render() {
  const queues = el("queues");
  queues.replaceChildren();
  for (const queue of QUEUES) {
    const panel = node("section", null, "panel");
    panel.dataset.queue = queue.table;
    panel.appendChild(node("h2", queue.title));
    const rows = state.rows.get(queue.table) || [];
    if (rows.length === 0) {
      panel.appendChild(node("p", "Nothing waits here.", "muted"));
    } else {
      const list = node("ul");
      for (const row of rows) {
        list.appendChild(rowNode(queue, row));
      }
      panel.appendChild(list);
    }
    queues.appendChild(panel);
  }
  const findings = el("findings");
  findings.replaceChildren();
  const found = state.rows.get("findings") || [];
  if (found.length === 0) {
    findings.appendChild(node("li", "No findings are open.", "muted"));
  }
  for (const finding of found) {
    const first = when(finding.created_at);
    const last = when(finding.last_seen_at);
    const line = node("li", `${finding.check_name}: ${finding.table_name}. First seen ${first || "unknown"}, last seen ${last || "unknown"}.`);
    line.className = "item";
    findings.appendChild(line);
  }
  refreshCounts();
}

function isResolver(roles) {
  return roles.some((r) => r.role === "app_admin" || (r.role === "commissioner" && r.league_key === FOOTBALL));
}

async function load() {
  show("loading");
  const { data } = await client.auth.getSession();
  const session = data && data.session;
  if (!session) {
    window.location.replace(SHELL_URL);
    return;
  }
  state.userId = session.user.id;
  try {
    const roles = await client.from("my_roles").select("role,league_key");
    if (roles.error) {
      show("read-error");
      return;
    }
    const mine = roles.data || [];
    if (!isResolver(mine)) {
      show("not-yours");
      return;
    }
    state.isAdmin = mine.some((r) => r.role === "app_admin");
    const [fuzzy, fantrax, dynasty, checks, decisions, lookup] = await Promise.all([
      READS.review_fuzzy_matches(),
      READS.review_fantrax_crosswalk(),
      READS.review_dynasty_crosswalk(),
      client.from("review_open_checks").select("check_name,table_name,created_at,last_seen_at"),
      client.from("review_decision").select(DECISION_COLUMNS).eq("withdrawn", false),
      api(LOOKUP_URL),
    ]);
    if ([fuzzy, fantrax, dynasty, checks, decisions].some((read) => read.error)) {
      show("read-error");
      return;
    }
    state.players = new Map((lookup.players || []).map((p) => [p.gsis_id, p]));
    state.prospects = new Map((lookup.prospects || []).map((p) => [p.player_key, p]));
    state.rows = new Map([
      ["review_fuzzy_matches", fuzzy.data || []],
      ["review_fantrax_crosswalk", fantrax.data || []],
      ["review_dynasty_crosswalk", dynasty.data || []],
      ["findings", checks.data || []],
    ]);
    state.decisions = new Map((decisions.data || []).map((d) => [decisionJoinKey(d), d]));
    render();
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
