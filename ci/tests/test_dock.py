"""`ci/dock.py` makes the standard window: one palette, one host, and an
arrangement that names only panels the page has.

No test here opens a browser, so what the dock does under a hand is not
established by this file (`docs/ref/ci/dock.md`, *What a person can do*).
"""

from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import dock  # noqa: E402
import palette  # noqa: E402

PANELS = [dock.Panel("one", "One", "<p>1</p>"), dock.Panel("two", "Two <&>", "<p>2</p>")]
SIDE_BY_SIDE = dock.row(dock.stack("one", size="60%"), dock.stack("two"))
OURS = sorted(p for p in CI_DIR.joinpath("assets").rglob("*.css") if p.name != "golden-layout.css")


class Tags(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.found = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.found.append((tag, dict(attrs)))


def tags(text, name):
    return [attrs for tag, attrs in Tags(text).found if tag == name]


@pytest.mark.parametrize("sheet", OURS, ids=lambda p: p.name)
def test_a_stylesheet_names_tokens_and_no_colour(sheet):
    """Black in a shadow is the one exception, a shadow having no hue.
    Mutation: write a tab's colour as #999 and this fails."""
    text = re.sub(r"/\*.*?\*/", "", sheet.read_text(encoding="utf-8"), flags=re.S)
    text = re.sub(r"rgb\(0 0 0 / [.\d]+\)", "", text)
    assert not re.findall(r"#[0-9a-fA-F]{3,8}\b(?=[^{]*[;}])|\b(?:rgba?|hsla?)\(", text)
    defined = set(palette.variables(palette.DARK))
    assert set(re.findall(r"var\((--[\w-]+)\)", text)) <= defined


def test_both_schemes_carry_every_token_and_dark_is_the_default():
    """Mutation: swap DARK and LIGHT in `tokens` and this fails."""
    text = dock.tokens()
    bare, light = (text[text.index(s):].split("}")[0] for s in (":root{", ":root[data-scheme"))
    for block, scheme in ((bare, palette.DARK), (light, palette.LIGHT)):
        for name, value in palette.variables(scheme).items():
            assert f"{name}:{value}" in block


def test_everything_the_page_asks_for_is_served_from_beside_it():
    """Mutation: name a font file that is not there, or load a script from
    another host, and this fails."""
    text, served = dock.page("t", "T", "", PANELS, SIDE_BY_SIDE), dock.assets()
    asked = [a["src"] for a in tags(text, "script")] + [a["href"] for a in tags(text, "link")]
    asked += [f"/dock/{path}" for path in re.findall(r"url\('([^']+)'\)", dock.tokens())]
    asked += [f"/dock/{path}" for path in re.findall(
        r"from '\./([^']+)'", served["/dock/dock.js"][1].decode("utf-8"))]
    assert len(asked) > 8 and set(asked) == set(served)
    assert "http" not in "".join(asked)


def test_the_page_runs_under_the_policy_it_is_served_with():
    """`CSP` refuses an inline script or style, silently. Mutation: put either
    in the page and this fails."""
    assert "unsafe" not in dock.CSP
    text = dock.page("t", "T", "", PANELS, SIDE_BY_SIDE)
    assert all("src" in attrs for attrs in tags(text, "script"))
    assert not tags(text, "style") and "style=" not in text


def test_titles_are_escaped_and_the_arrangement_survives_its_attribute():
    """Mutation: drop the escape from a title, or from the layout."""
    text = dock.page("t", "<T>", "", PANELS, SIDE_BY_SIDE)
    assert "<title>&lt;T&gt;</title>" in text and "<h2>Two &lt;&amp;&gt;</h2>" in text
    assert json.loads(tags(text, "main")[0]["data-layout"]) == SIDE_BY_SIDE
    assert [s["data-panel"] for s in tags(text, "section")] == ["one", "two"]


@pytest.mark.parametrize("panels, layout", [
    (PANELS, dock.stack("one", "three")),
    (PANELS, dock.row(dock.stack("one"), dock.stack("one", "two"))),
    (PANELS + PANELS[:1], SIDE_BY_SIDE),
    (PANELS, dock.stack()),
], ids=["a panel the page lacks", "one placed twice", "one declared twice", "none placed"])
def test_an_arrangement_the_dock_could_not_draw_is_refused(panels, layout):
    """Mutation: drop either check in `page` and a case here passes through."""
    with pytest.raises(ValueError):
        dock.page("t", "T", "", panels, layout)


def test_a_panel_left_out_of_the_arrangement_is_still_on_the_page():
    text = dock.page("t", "T", "", PANELS, dock.stack("one"))
    assert len(tags(text, "section")) == 2


def test_a_page_may_have_several_scripts_and_styles_and_a_panel_that_is_still():
    """A still panel's own HTML is replaced only when the server's changes, so
    a table somebody is reading stays as it is. Mutation: write the tuple as
    one address, or mark every panel."""
    page = dock.page("x", "X", "", [PANELS[0], dock.Panel("two", "Two", "", still=True)],
                     SIDE_BY_SIDE, script=("/a.js", "/b.js"), styles=("/a.css", "/b.css"))
    asked = [s.get("src") for s in tags(page, "script")]
    asked += [s.get("href") for s in tags(page, "link")]
    assert {"/a.js", "/b.js", "/a.css", "/b.css"} <= set(asked)
    still = [s["data-panel"] for s in tags(page, "section") if "data-still" in s]
    assert still == ["two"]


def test_a_divider_can_move_and_the_last_tab_can_close():
    """Golden Layout adds up the least width of every tab in a group, so its own
    default pins the dividers; and it closes a last tab only where the group's
    close button exists, which the stylesheet then hides."""
    root = Path(dock.__file__).resolve().parent / "assets" / "dock"
    script, sheet = ((root / name).read_text(encoding="utf-8") for name in ("dock.js", "dock.css"))
    assert "defaultMinItemWidth: '24px'" in script and "defaultMinItemHeight: '12px'" in script
    assert "close: 'Close all'" in script
    assert ".lm_controls .lm_close" in sheet


def test_a_grouped_page_names_each_panels_group_and_marks_where_each_begins():
    """Mutation: mark every panel of a group, and the narrow page heads each
    panel with its group's name and not each group once."""
    text = dock.page("p", "T", "", [
        dock.Panel("a", "A", "", group="One"), dock.Panel("b", "B", "", group="One"),
        dock.Panel("c", "C", "", group="Two"), dock.Panel("d", "D", "")], dock.stack("a", "b", "c", "d"))
    assert text.count("data-group-first") == 2
    assert '<section data-panel="a" data-title="A" data-group="One" data-group-first>' in text
    assert '<section data-panel="b" data-title="B" data-group="One">' in text
    assert '<section data-panel="d" data-title="D">' in text
