"""Static checks of the signed-in shell page, app.html and app.js (#786; ADR-0025 decision 9, ADR-0026 decision 8)."""
import re
from pathlib import Path

FRONTEND = Path(__file__).resolve().parent.parent / "mouserat_trade-bud" / "frontend"
HTML = (FRONTEND / "app.html").read_text(encoding="utf-8")
JS = (FRONTEND / "app.js").read_text(encoding="utf-8")
INDEX = (FRONTEND / "index.html").read_text(encoding="utf-8")

BACKEND = "https://vulbdywraotfodcmlawy.supabase.co"
CDN_BUILD = "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.4/dist/umd/supabase.js"
PAGE_URL = "https://benjamininja.github.io/Python-PowerBI-DynastyFantasyFootball/app.html"


def _csp():
    (content,) = re.findall(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', HTML)
    return {d.split()[0]: d.split()[1:] for d in (p.strip() for p in content.split(";")) if d}


def _const(name):
    (value,) = re.findall(rf'^const {name} = "([^"]*)";$', JS, flags=re.M)
    return value


def test_the_policy_pins_every_network_call_to_the_one_backend():
    csp = _csp()
    assert csp["default-src"] == ["'none'"]
    assert csp["connect-src"] == [BACKEND]
    assert _const("BACKEND_URL") == BACKEND
    assert csp["base-uri"] == ["'none'"] and csp["form-action"] == ["'none'"]


def test_scripts_are_the_page_own_file_and_the_one_pinned_build_with_its_hash():
    assert _csp()["script-src"] == ["'self'", CDN_BUILD]
    scripts = re.findall(r"<script\b([^>]*)>(.*?)</script>", HTML, flags=re.S)
    assert all(body.strip() == "" for _, body in scripts), "no inline script"
    sources = [re.search(r'src="([^"]+)"', attrs).group(1) for attrs, _ in scripts]
    assert sources == [CDN_BUILD, "app.js"]
    cdn_attrs = scripts[0][0]
    assert re.search(r'integrity="sha(256|384|512)-[A-Za-z0-9+/]+={0,2}"', cdn_attrs)
    assert 'crossorigin="anonymous"' in cdn_attrs


def test_the_session_is_kept_for_the_tab_only():
    assert "storage: window.sessionStorage" in JS
    assert "persistSession: true" in JS and 'flowType: "pkce"' in JS
    assert "localStorage" not in JS and "document.cookie" not in JS
    assert _const("STORAGE_KEY")


def test_sign_in_is_discord_only_and_comes_back_to_the_one_ruled_address():
    assert _const("PAGE_URL") == PAGE_URL
    assert re.findall(r'provider: "([a-z]+)"', JS) == ["discord"]
    assert "redirectTo: PAGE_URL" in JS


def test_the_page_holds_only_the_publishable_key_and_reads_only_app():
    assert _const("PUBLISHABLE_KEY").startswith("sb_publishable_")
    assert "sb_secret_" not in JS and "service_role" not in JS
    assert 'db: { schema: "app" }' in JS
    assert sorted(set(re.findall(r'client\.from\("([a-z_]+)"\)', JS))) == ["my_roles", "my_teams"]
    assert ".rpc(" not in JS and ".schema(" not in JS


def test_no_discord_id_or_profile_is_read_and_nothing_is_logged():
    for needle in ("user_metadata", "identities", "provider_id", "getUser", "console."):
        assert needle not in JS, needle


def test_every_value_is_written_as_text_never_as_markup():
    for needle in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function"):
        assert needle not in JS, needle
    assert "textContent" in JS


def test_the_trade_bud_page_keeps_no_dependency_and_its_one_api_function():
    assert "<script src=" not in INDEX
    assert "supabase" not in INDEX.lower()
    assert len(re.findall(r"\bfunction api\(", INDEX)) + len(re.findall(r"\bconst api\s*=", INDEX)) == 1


def test_the_export_publishes_the_page_beside_index():
    export = (FRONTEND.parent / "export_static.py").read_text(encoding="utf-8")
    assert '("index.html", "app.html", "app.js")' in export
