"use strict";

const BACKEND_URL = "https://vulbdywraotfodcmlawy.supabase.co";
const PUBLISHABLE_KEY = "sb_publishable_IehxEu_bTKdOzv0gNe9W9Q_yDcXAuSQ";
const PAGE_URL = "https://benjamininja.github.io/Python-PowerBI-DynastyFantasyFootball/app.html";
const STORAGE_KEY = "mouserat-app-auth";
const ROLE_ORDER = ["owner", "commissioner", "app_admin"];
const ALL_LEAGUES = "*";

const CALLBACK = (() => {
  const params = new URLSearchParams(window.location.search);
  const hash = new URLSearchParams(window.location.hash.replace(/^#/, ""));
  const pick = (name) => params.get(name) || hash.get(name);
  return {
    present: params.has("code") || Boolean(pick("error")) || Boolean(pick("error_code")),
    errorCode: pick("error_code") || pick("error"),
  };
})();

const client = window.supabase && window.supabase.createClient(BACKEND_URL, PUBLISHABLE_KEY, {
  auth: {
    flowType: "pkce",
    storage: window.sessionStorage,
    storageKey: STORAGE_KEY,
    persistSession: true,
    autoRefreshToken: true,
    detectSessionInUrl: true,
  },
  db: { schema: "app" },
});

const el = (id) => document.getElementById(id);

function show(id) {
  for (const section of ["loading", "signed-out", "signed-in"]) {
    el(section).hidden = section !== id;
  }
}

function roleLabel(row) {
  if (row.role === "owner") {
    return row.teams === 1 ? "Owner of 1 team" : `Owner of ${row.teams} teams`;
  }
  if (row.role === "commissioner") {
    return `Commissioner, ${row.league_key}`;
  }
  if (row.role === "app_admin") {
    return row.league_key === ALL_LEAGUES ? "App admin, all leagues" : `App admin, ${row.league_key}`;
  }
  return null;
}

function heldRoles(teams, roles) {
  const held = [];
  if (teams.length > 0) {
    held.push({ role: "owner", teams: teams.length });
  }
  for (const r of roles) {
    if (ROLE_ORDER.includes(r.role) && r.role !== "owner") {
      held.push({ role: r.role, league_key: String(r.league_key) });
    }
  }
  held.sort((a, b) => ROLE_ORDER.indexOf(a.role) - ROLE_ORDER.indexOf(b.role)
    || String(a.league_key || "").localeCompare(String(b.league_key || "")));
  return held;
}

function mayReview(roles) {
  return roles.some((r) => r.role === "app_admin" || (r.role === "commissioner" && String(r.league_key) === "football"));
}

async function renderSignedIn() {
  show("signed-in");
  const list = el("role-list");
  list.replaceChildren();
  el("roles").hidden = true;
  el("no-role").hidden = true;
  el("read-error").hidden = true;
  el("review-item").hidden = true;

  const [teams, roles] = await Promise.all([
    client.from("my_teams").select("team_key"),
    client.from("my_roles").select("role,league_key"),
  ]);
  if (teams.error || roles.error) {
    el("read-error").hidden = false;
    return;
  }
  el("review-item").hidden = !mayReview(roles.data || []);
  const held = heldRoles(teams.data || [], roles.data || []);
  if (held.length === 0) {
    el("no-role").hidden = false;
    return;
  }
  for (const row of held) {
    const item = document.createElement("li");
    item.textContent = roleLabel(row);
    list.appendChild(item);
  }
  el("roles").hidden = false;
}

function renderSignedOut(errorCode) {
  show("signed-out");
  const message = el("signin-error");
  if (errorCode === "provider_email_needs_verification") {
    message.textContent = "Discord has not verified your email. Follow the link in the verification email, then sign in again.";
    message.hidden = false;
  } else if (errorCode) {
    message.textContent = "The sign-in did not finish. Try again.";
    message.hidden = false;
  } else {
    message.hidden = true;
  }
}

async function start() {
  if (!client) {
    el("loading").querySelector("p").textContent = "The sign-in library did not load. Reload the page to try again.";
    return;
  }
  const { data, error } = await client.auth.getSession();
  if (CALLBACK.present) {
    window.history.replaceState(null, "", window.location.pathname);
  }
  const session = data && data.session;
  const callbackError = CALLBACK.errorCode || (CALLBACK.present && (error || !session) ? "exchange_failed" : null);
  if (session) {
    await renderSignedIn();
  } else {
    renderSignedOut(callbackError);
  }
  client.auth.onAuthStateChange((event) => {
    if (event === "SIGNED_OUT") {
      setTimeout(recheck, 0);
    }
  });
}

async function recheck() {
  const { data } = await client.auth.getSession();
  if (data && data.session) {
    await renderSignedIn();
  } else {
    renderSignedOut(null);
  }
}

window.addEventListener("pageshow", (event) => {
  if (event.persisted && client) {
    el("sign-in").disabled = false;
    el("sign-out").disabled = false;
    recheck();
  }
});

el("sign-in").addEventListener("click", async () => {
  el("sign-in").disabled = true;
  const { error } = await client.auth.signInWithOAuth({
    provider: "discord",
    options: { redirectTo: PAGE_URL },
  });
  if (error) {
    el("sign-in").disabled = false;
    renderSignedOut("start_failed");
  }
});

el("sign-out").addEventListener("click", async () => {
  el("sign-out").disabled = true;
  const { error } = await client.auth.signOut({ scope: "local" });
  if (error) {
    window.sessionStorage.removeItem(STORAGE_KEY);
  }
  el("sign-out").disabled = false;
  renderSignedOut(null);
});

start();
