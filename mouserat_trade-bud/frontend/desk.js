"use strict";

(function () {
  const BACKEND_URL = "https://vulbdywraotfodcmlawy.supabase.co";
  const PUBLISHABLE_KEY = "sb_publishable_IehxEu_bTKdOzv0gNe9W9Q_yDcXAuSQ";
  const PAGE_URL = "https://benjamininja.github.io/Python-PowerBI-DynastyFantasyFootball/app.html";
  const STORAGE_KEY = "mouserat-app-auth";
  const SHELL_URL = "app.html";
  const LOGO_URL = "logo.webp";
  const LOGO_ALT = "Mr. PigSkin's DEAD MONEY";
  const PORTAL_URL = "https://dynastydickz.pages.dev/";
  const FOOTBALL = "football";
  const ALL_LEAGUES = "*";
  // The football league's Fantrax id: the one copy on the site (a test holds it equal to LeagueConfig's).
  const FANTRAX_LEAGUE_ID = "v744203wmmvjqzv6";
  const UNCHECKED = "Your sign-in could not be checked. Reload the page.";
  const TABS = [
    { page: "app.html", name: "Overview", line: "The league at a glance", open: () => true },
    { page: "contracts.html", name: "Teams", line: "Rosters and contracts", open: (read) => isMember(read) },
    { page: "trade.html", name: "Trade-Bud", line: "What a trade changes", open: () => true },
    { page: "review.html", name: "Review queue", line: "Player matches to settle", open: (read) => mayReview(read.roles) },
  ];

  const head = document.getElementById("desk-head");
  const withCallback = head.dataset.callback === "yes";
  const currentPage = head.dataset.page;

  const CALLBACK = (() => {
    const params = new URLSearchParams(window.location.search);
    const hash = new URLSearchParams(window.location.hash.replace(/^#/, ""));
    const pick = (name) => params.get(name) || hash.get(name);
    return {
      present: withCallback && (params.has("code") || Boolean(pick("error")) || Boolean(pick("error_code"))),
      errorCode: withCallback ? (pick("error_code") || pick("error")) : null,
    };
  })();

  const client = window.supabase && window.supabase.createClient(BACKEND_URL, PUBLISHABLE_KEY, {
    auth: {
      flowType: "pkce",
      storage: window.sessionStorage,
      storageKey: STORAGE_KEY,
      persistSession: true,
      autoRefreshToken: true,
      detectSessionInUrl: withCallback,
    },
    db: { schema: "app" },
  });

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

  function mayReview(roles) {
    return roles.some((r) => r.role === "app_admin" || (r.role === "commissioner" && String(r.league_key) === FOOTBALL));
  }

  // A league member (ADR-0026, decision 8): a person who owns a team, or holds a role whose league is the football
  // league or every league. The one place the rule is written: the tab, the front page's links and the Teams page.
  function isMember(read) {
    return read.teams.length > 0 || read.roles.some((r) => String(r.league_key) === FOOTBALL || String(r.league_key) === ALL_LEAGUES);
  }

  const NO_CONFERENCE = "\uffff";
  const nameOf = (team) => team.team_name || String(team.team_key);

  function byLeagueOrder(a, b) {
    return (a.conference || NO_CONFERENCE).localeCompare(b.conference || NO_CONFERENCE)
      || nameOf(a).localeCompare(nameOf(b))
      || String(a.team_key).localeCompare(String(b.team_key));
  }

  function whoText(read) {
    if (read.failed) {
      return "Signed in";
    }
    const held = [];
    if (read.teams.length > 0) {
      held.push("owner");
    }
    if (read.roles.some((r) => r.role === "commissioner")) {
      held.push("commissioner");
    }
    if (read.roles.some((r) => r.role === "app_admin")) {
      held.push("app admin");
    }
    if (held.length === 0) {
      return "Signed in as a guest";
    }
    const article = held[0] === "commissioner" ? "a" : "an";
    const joined = held.length === 1 ? held[0] : `${held.slice(0, -1).join(", ")} and ${held[held.length - 1]}`;
    return `Signed in as ${article} ${joined}`;
  }

  const frame = node("span", null, "desk-logo");
  const logo = document.createElement("img");
  logo.src = LOGO_URL;
  logo.alt = LOGO_ALT;
  frame.appendChild(logo);
  const brand = node("div", null, "desk-brand");
  brand.appendChild(frame);
  brand.appendChild(node("span", "GM Desk", "desk-title"));
  const side = node("div", null, "desk-side");
  const bar = node("div", null, "desk-bar");
  bar.appendChild(brand);
  bar.appendChild(side);
  const tabs = node("nav", null, "desk-tabs");
  tabs.setAttribute("aria-label", "Pages");
  const portal = node("a", null, "desk-portal");
  portal.href = PORTAL_URL;
  const arrow = node("span", "\u2190", "desk-portal-arrow");
  arrow.setAttribute("aria-hidden", "true");
  portal.appendChild(arrow);
  portal.appendChild(node("span", "All leagues"));
  const inner = node("div", null, "desk-inner");
  inner.appendChild(portal);
  inner.appendChild(bar);
  inner.appendChild(tabs);
  head.className = "desk";
  head.replaceChildren(inner);

  function drawTabs(read) {
    tabs.replaceChildren();
    for (const tab of TABS) {
      if (!tab.open(read)) {
        continue;
      }
      const link = node("a", null, "desk-tab");
      link.href = tab.page;
      if (tab.page === currentPage) {
        link.setAttribute("aria-current", "page");
      }
      link.appendChild(node("span", tab.name, "desk-tab-name"));
      link.appendChild(node("span", tab.line, "desk-tab-line"));
      tabs.appendChild(link);
    }
  }

  function drawSide(read) {
    side.replaceChildren();
    if (!client || read === null) {
      return;
    }
    if (!read.session && read.sessionFailed) {
      const unchecked = node("span", UNCHECKED, "desk-who");
      unchecked.id = "unchecked";
      const leave = node("button", "Sign out");
      leave.type = "button";
      leave.id = "sign-out";
      leave.addEventListener("click", () => signOut(leave));
      side.appendChild(unchecked);
      side.appendChild(leave);
      return;
    }
    if (!read.session) {
      const button = node("button", "Sign in with Discord", "primary");
      button.type = "button";
      button.id = "sign-in";
      button.addEventListener("click", () => signIn(button));
      side.appendChild(button);
      return;
    }
    const who = node("span", whoText(read), "desk-who");
    who.id = "who";
    const out = node("button", "Sign out");
    out.type = "button";
    out.id = "sign-out";
    out.addEventListener("click", () => signOut(out));
    side.appendChild(who);
    side.appendChild(out);
  }

  async function signIn(button) {
    button.disabled = true;
    const { error } = await client.auth.signInWithOAuth({
      provider: "discord",
      options: { redirectTo: PAGE_URL },
    });
    if (error) {
      button.disabled = false;
      document.dispatchEvent(new CustomEvent("desk:signin-failed"));
    }
  }

  async function signOut(button) {
    button.disabled = true;
    let failed = false;
    try {
      const { error } = await client.auth.signOut({ scope: "local" });
      failed = Boolean(error);
    } catch (failure) {
      failed = true;
    }
    if (failed) {
      window.sessionStorage.removeItem(STORAGE_KEY);
    }
    window.location.replace(SHELL_URL);
  }

  let callbackPending = CALLBACK.present;

  async function read() {
    const made = { session: null, failed: false, sessionFailed: false, teams: [], roles: [], callbackError: null };
    drawSide(null);
    drawTabs(made);
    if (!client) {
      return made;
    }
    let data = null;
    let error = null;
    try {
      ({ data, error } = await client.auth.getSession());
    } catch (failure) {
      error = failure;
    }
    made.sessionFailed = Boolean(error) && window.sessionStorage.getItem(STORAGE_KEY) !== null;
    made.session = (data && data.session) || null;
    if (callbackPending) {
      window.history.replaceState(null, "", window.location.pathname);
      made.callbackError = CALLBACK.errorCode || (error || !made.session ? "exchange_failed" : null);
      callbackPending = false;
    }
    if (made.session) {
      try {
        const [teams, roles] = await Promise.all([
          client.from("my_teams").select("team_key"),
          client.from("my_roles").select("role,league_key"),
        ]);
        made.failed = Boolean(teams.error || roles.error);
        made.teams = (!teams.error && teams.data) || [];
        made.roles = (!roles.error && roles.data) || [];
      } catch (failure) {
        made.failed = true;
      }
    }
    if (made.failed) {
      made.teams = [];
      made.roles = [];
    }
    drawSide(made);
    drawTabs(made);
    return made;
  }

  window.addEventListener("pageshow", (event) => {
    if (event.persisted) {
      for (const button of side.querySelectorAll("button")) {
        button.disabled = false;
      }
    }
  });

  drawTabs({ teams: [], roles: [] });

  window.Desk = { client, read, mayReview, isMember, byLeagueOrder, SHELL_URL, FANTRAX_LEAGUE_ID };
})();
