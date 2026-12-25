"""Static checks of the trade page, trade.html (#908): every value is written as text,
and a content security policy names what the page may load.

The page stays one file. Its one inline script and one inline style are allowed by
their SHA-256 hash, so neither `unsafe-inline` nor a build step is needed. A change to
the script or the style needs its new hash in the policy; the failure says which value.
The browser run of the same page is test_trade_page_browser.py.
"""
import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

INDEX_PATH = Path(__file__).resolve().parent.parent / "mouserat_trade-bud" / "frontend" / "trade.html"
INDEX = INDEX_PATH.read_text(encoding="utf-8").replace("\r\n", "\n")
NODE = shutil.which("node")


def _csp():
    (content,) = re.findall(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', INDEX)
    return {d.split()[0]: d.split()[1:] for d in (p.strip() for p in content.split(";")) if d}


def _inline(tag):
    (body,) = re.findall(rf"<{tag}>(.*?)</{tag}>", INDEX, flags=re.S)
    return body


def _hash(body):
    return "'sha256-" + base64.b64encode(hashlib.sha256(body.encode("utf-8")).digest()).decode() + "'"


def test_the_policy_names_the_page_own_origin_only():
    csp = _csp()
    assert csp["default-src"] == ["'none'"]
    assert csp["connect-src"] == ["'self'"]
    assert csp["base-uri"] == ["'none'"] and csp["form-action"] == ["'none'"]
    assert set(csp) == {"default-src", "script-src", "style-src", "connect-src", "base-uri", "form-action"}


def test_the_policy_comes_before_the_first_script_and_style():
    assert INDEX.index("Content-Security-Policy") < min(INDEX.index("<style>"), INDEX.index("<script"))


def test_the_inline_script_and_style_are_allowed_by_their_hash_and_nothing_else():
    csp = _csp()
    assert csp["script-src"] == [_hash(_inline("script"))], f"script-src needs {_hash(_inline('script'))}"
    assert csp["style-src"] == [_hash(_inline("style"))], f"style-src needs {_hash(_inline('style'))}"
    assert "unsafe" not in " ".join(sum(csp.values(), []))


def test_the_page_has_one_inline_script_and_no_dependency():
    scripts = re.findall(r"<script\b([^>]*)>", INDEX)
    assert scripts == [""], "one inline script, no src"
    assert not re.search(r"<(link|iframe|img|object|embed|form)\b", INDEX)
    assert len(re.findall(r"<style\b", INDEX)) == 1


def test_no_inline_event_handler_and_no_style_attribute_is_written_anywhere():
    assert not re.search(r"\son[a-z]+\s*=\s*[\"'\\]", INDEX), "an inline event handler"
    assert not re.search(r"\sstyle\s*=\s*[\"'\\]", INDEX), "a style attribute"
    assert "javascript:" not in INDEX.lower()


def test_html_is_written_through_one_helper_only():
    script = _inline("script")
    assert script.count("innerHTML") == 1 and "el.innerHTML = markup.s" in script
    for needle in ("outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function",
                   "setAttribute("):
        assert needle not in script, needle
    assert not re.findall(r"(?<!\bh)`\s*<", script), "a markup template that does not go through h"


def test_the_page_keeps_its_one_network_function():
    script = _inline("script")
    assert len(re.findall(r"\bfetch\(", script)) == 1
    assert len(re.findall(r"\bfunction api\(", script)) == 1


@pytest.mark.skipif(NODE is None and not os.environ.get("CI"), reason="node not installed locally")
class TestTheHelper:
    @staticmethod
    def _run(expression):
        if NODE is None:
            pytest.fail("node is required in CI to execute the page helper", pytrace=False)
        script = _inline("script")
        start = script.index("const ESC")
        source = script[start:script.index("\n\n", script.index("const put"))]
        out = subprocess.run([NODE, "-e", source + f"\nconsole.log(JSON.stringify({expression}));"],
                             capture_output=True, text=True, check=True).stdout
        return json.loads(out)

    def test_a_value_is_written_as_text_in_content_and_in_an_attribute(self):
        got = self._run("""h`<a title="${'"><b>&\\'x'}">${'<i>&amp;</i>'}</a>`.s""")
        assert got == '<a title="&quot;&gt;&lt;b&gt;&amp;&#39;x">&lt;i&gt;&amp;amp;&lt;/i&gt;</a>'

    def test_a_built_fragment_and_an_array_of_them_go_in_as_they_are(self):
        got = self._run("""h`<ul>${['<', '&'].map(v => h`<li>${v}</li>`)}</ul>${h`<b>x</b>`}`.s""")
        assert got == "<ul><li>&lt;</li><li>&amp;</li></ul><b>x</b>"

    def test_a_missing_value_is_empty_and_a_number_is_its_digits(self):
        assert self._run("h`[${null}][${undefined}][${0}][${1.5}]`.s") == "[][][0][1.5]"
