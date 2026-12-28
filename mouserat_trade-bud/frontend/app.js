"use strict";

const ROLE_ORDER = ["owner", "commissioner", "app_admin"];
const ALL_LEAGUES = "*";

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

function renderSignedIn(read) {
  show("signed-in");
  const list = el("role-list");
  list.replaceChildren();
  el("roles").hidden = true;
  el("no-role").hidden = true;
  el("read-error").hidden = true;
  if (read.failed) {
    el("read-error").hidden = false;
    return;
  }
  const held = heldRoles(read.teams, read.roles);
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

async function load() {
  const read = await Desk.read();
  if (read.session) {
    renderSignedIn(read);
  } else {
    renderSignedOut(read.callbackError);
  }
}

document.addEventListener("desk:signin-failed", () => renderSignedOut("start_failed"));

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
}
