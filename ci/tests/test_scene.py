"""`ci/scene.py` makes a sound scene of every graph there is, and what the
browser shows of one is what `ci/scene-vectors.json` says it is.

No test here opens a browser: `uv run qm app --walk` goes through the Space
panel by keyboard in each browser that is here.
"""

from __future__ import annotations

import http.client
import json
import math
import os
import re
import shutil
import subprocess
import sys
import threading
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import scene  # noqa: E402
import splash  # noqa: E402

VECTORS = CI_DIR / "scene-vectors.json"
SPACE = CI_DIR / "assets" / "space"
NAMES = [row["id"] for row in scene.committed()]


def silent(url):
    return 0, "nothing answers"


def graph(edges, **nodes):
    return {"nodes": {key: {"metadata": said} for key, said in nodes.items()},
            "edges": [{"source": a, "target": b, "metadata": {"kind": kind} if kind else {}}
                      for a, b, kind in edges]}


def built(edges, **nodes):
    return scene.build(graph(edges, **nodes), name="n", title="t")


def held(document):
    return {node["id"]: node["in"] for node in document["nodes"]}


# --- a graph, as a scene

def test_a_graph_becomes_the_scene_the_vectors_hold():
    """Mutation: drop a link a node has with itself, count a link inside a
    holder among its ties, or leave `left_out` at none."""
    vectors = json.loads(VECTORS.read_text(encoding="utf-8"))
    made = scene.build(vectors["graph"], name="vectors", title="Two folders and a neighbour",
                       opens=lambda n: "project/away/estate" if n.get("show") else None)
    assert made == vectors["scene"]


def test_an_edge_with_no_kind_holds_only_what_is_deeper():
    """Mutation: read every edge with no kind as holding, and `c` is in `b`."""
    found = built([("a", "b", ""), ("b", "c", "")], a={"depth": 0}, b={"depth": 1}, c={"depth": 1})
    assert held(found) == {"a": None, "b": "a", "c": None}
    assert found["links"] == [{"from": "b", "to": "c", "kind": "unstated"}]


def test_nothing_is_inside_itself_or_in_two_places():
    """Mutation: take the holder without walking up from it, and `a` and `b`
    hold each other and are never drawn; let a second holder win, and `c` moves."""
    found = built([("a", "b", "contains"), ("b", "a", "contains"), ("a", "c", "contains"),
                   ("b", "c", "contains"), ("a", "a", "contains")], a={}, b={}, c={})
    assert held(found) == {"a": None, "b": "a", "c": "a"}
    assert [(k["from"], k["to"]) for k in found["links"]] == [("b", "a"), ("b", "c"), ("a", "a")]


@pytest.mark.parametrize("sizes", [
    [1] * n for n in (2, 3, 7, 40, 400)] + [[30, 1, 1, 1], [5, 5, 4, 1, 1, 1, 1, 9], [2, 100]])
def test_no_two_things_touch_and_all_are_inside(sizes):
    """Mutation: raise SPREAD to 3.2, or lower GAP under 1."""
    places, edge = scene.pack([float(s) for s in sizes])
    for i, (one, size) in enumerate(zip(places, sizes)):
        assert math.hypot(*one) + size <= edge + 1e-6
        for other, wide in list(zip(places, sizes))[:i]:
            assert math.dist(one, other) >= size + wide - 1e-6


def test_every_fault_in_a_scene_is_named():
    """Mutation: return an empty list from any one of the checks."""
    sound = json.loads(VECTORS.read_text(encoding="utf-8"))["scene"]
    assert scene.problems(sound) == []

    def broken(change):
        document = json.loads(json.dumps(sound))
        change(document)
        return " ".join(scene.problems(document))
    assert "schema" in broken(lambda d: d.update(schema="scene/2"))
    assert "twice" in broken(lambda d: d["nodes"].append(d["nodes"][-1]))
    assert "before" in broken(lambda d: d["nodes"].reverse())
    assert "outside" in broken(lambda d: d["nodes"][1].update(at=[99, 0, 0]))
    assert "parts" in broken(lambda d: d["nodes"][0].update(parts=5))
    assert "not there" in broken(lambda d: d["links"][0].update(to="gone"))


# --- the graphs there are

def test_the_whole_corpus_is_the_first_scene_and_every_project_has_one():
    """Mutation: sort by id alone, and a family comes first."""
    assert NAMES[0] == "index/estate"
    shows = [p.parent.name for p in (scene.SHOWS / "project").rglob("show.json")]
    assert {f"project/{one}/estate" for one in shows} <= set(NAMES)


@pytest.mark.parametrize("name", NAMES)
def test_every_committed_graph_is_a_sound_scene(name):
    """Mutation: place a node without its holder's own place, and every nested
    scene reaches outside."""
    found = scene.read(name, silent)
    assert isinstance(found, dict), found
    assert scene.problems(found) == []
    path = scene.SHOWS.joinpath(*name.split("/")[:-1], "show.json")
    drawn = json.loads(path.read_text(encoding="utf-8"))["views"][name.rsplit("/", 1)[1]]["graph"]
    assert {n["id"] for n in found["nodes"]} == set(drawn["nodes"])
    assert set(held(found).values()) - {None} <= set(drawn["nodes"])


def test_what_a_node_opens_is_a_scene_there_is():
    """Mutation: name a project's code whether or not it was exported."""
    ways = [n["opens"] for n in scene.read("index/estate", silent)["nodes"] if "opens" in n]
    assert "project/rad/code" in ways and set(ways) <= set(NAMES)


def test_a_scene_nobody_has_is_said_and_not_raised(tmp_path):
    """Mutation: let a path in the name reach the file system."""
    for name in ("project/nobody/code", "../../ci/estate", "", "index/system"):
        assert "no scene" in scene.read(name, silent)
    assert "not serving" in scene.read("live/capabilities", silent)


def test_the_live_graphs_are_there_only_while_codecartographer_says_so():
    """Mutation: offer them for any server that answers 200."""
    answers = {"/lexicon/": {"languages": ["c"]}, "/topology/available":
               {"topologies": [{"topology": "chain", "caption": "one after another"}]},
               "/topology/gjgf?kind=chain": {"graph": graph([("a", "b", "")], a={}, b={}),
                                             "metadata": {"caveat": "a shape"}}}

    def serving(url):
        path = re.sub(r"^http://[^/]+", "", url)
        return (200, {"results": answers[path]}) if path in answers else (404, {})
    assert set(scene.live(serving)) == {"live/capabilities", "live/topology/chain",
                                        "live/lexicon/c"}
    assert scene.read("live/topology/chain", serving)["says"] == "a shape"
    assert "not with a graph" in scene.read("live/capabilities", serving)
    assert scene.live(lambda url: (200, {"status": "ok"})) == {}
    assert scene.listed(silent) == scene.committed()


def test_the_command_writes_a_scene_and_checks_one(tmp_path, capsys, monkeypatch):
    """Mutation: return 0 for a file that is no scene."""
    monkeypatch.setattr(scene.instances, "fetch", silent)
    out = tmp_path / "one.json"
    assert scene.main(["project/rad/estate", "--out", str(out)]) == 0
    assert scene.main(["--check", str(out)]) == 0
    out.write_text("{}", encoding="utf-8")
    assert scene.main(["--check", str(out)]) == 1
    out.write_text("nothing", encoding="utf-8")
    assert scene.main(["--check", str(out)]) == 1
    assert scene.main(["project/nobody/code"]) == 1
    assert "no scene" in capsys.readouterr().err


# --- what the browser shows

ASK = """
const { readFileSync } = await import('node:fs')
const vectors = JSON.parse(readFileSync(process.argv[2], 'utf8'))
const ix = index(vectors.scene)
const of = one => new Set(one.open)
console.log(JSON.stringify({
  sight: vectors.sight.map(({ open }) => ({ open,
    shown: shown(ix, of({ open })).map(node => node.id), ties: ties(ix, of({ open })) })),
  node: vectors.node.map(one => ({ open: one.open, node: one.node,
    holders: holders(ix, one.node), ties: tiesOf(ix, of(one), one.node),
    loops: loops(ix, one.node) })),
  stands: vectors.stands.map(one => ({ open: one.open, node: one.node,
    stands_for: standsFor(ix, of(one), one.node) })),
  first: vectors.first.map(({ most }) => ({ most, open: [...atFirst(ix, most)] })),
}))
"""


def test_the_browser_answers_the_vectors():
    """It needs node, so it is skipped where there is none, and never in CI.
    Mutation: in core.js, stand for the innermost closed holder, keep a link
    inside one node, or open a level that is too wide."""
    node = shutil.which("node")
    if not node and not os.environ.get("CI"):
        pytest.skip("node is not here")
    assert node, "CI has no node to ask"
    said = subprocess.run([node, "--input-type=module", "-", str(VECTORS)], check=True,
                          input=(SPACE / "core.js").read_text(encoding="utf-8") + ASK,
                          capture_output=True, text=True, encoding="utf-8", timeout=60)
    vectors = json.loads(VECTORS.read_text(encoding="utf-8"))
    answers = json.loads(said.stdout)
    assert answers == {part: vectors[part] for part in answers}


# --- the panel

def test_the_panel_has_every_part_its_script_asks_for():
    """Mutation: rename a `data-space` in `panel`, and the script finds nothing."""
    body = scene.panel().body
    has = set(re.findall(r'data-space="(\w+)"', body))
    script = (SPACE / "space.js").read_text(encoding="utf-8")
    asked = set(re.findall(r"\bpart\('(\w+)'\)", script))
    asked |= set(re.findall(r"'(\w+)'", script.split(".map(part)")[0].rsplit("[", 1)[1]))
    assert asked == has


def test_nothing_the_panel_loads_is_from_another_host():
    """Mutation: import three from a CDN."""
    served = scene.assets()
    for name in ("space.js", "core.js", "space.css"):
        text = (SPACE / name).read_text(encoding="utf-8")
        assert not re.search(r"https?://", text)
        for path in re.findall(r"(?m)(?:^import .* from |import\()'([^']+)'", text):
            assert f"/space/{path.removeprefix('./')}" in served


@pytest.fixture
def port(monkeypatch):
    monkeypatch.setattr(scene.live, "__defaults__", (silent,))
    monkeypatch.setattr(scene.read, "__defaults__", (silent,))
    monkeypatch.setattr(scene.listed, "__defaults__", (silent,))
    server = splash.Server(("127.0.0.1", 0), splash.handler(None, {}, None))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server.server_port
    server.shutdown()
    server.server_close()


def ask(port, path):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=20)
    connection.request("GET", path)
    answer = connection.getresponse()
    return answer.status, answer.getheader("Content-Type"), answer.read()


def test_the_page_serves_the_scenes_and_what_draws_them(port):
    """Mutation: answer 200 with an error, and the panel draws nothing and says
    nothing; leave out `scene.assets()`."""
    status, _, body = ask(port, "/scenes.json")
    assert status == 200 and [s["id"] for s in json.loads(body)["scenes"]] == NAMES
    status, _, body = ask(port, "/scene.json?of=project%2Frad%2Festate")
    assert status == 200 and json.loads(body)["id"] == "project/rad/estate"
    status, _, body = ask(port, "/scene.json?of=nothing")
    assert status == 404 and "no scene" in json.loads(body)["said"]
    assert ask(port, "/scene.json")[0] == 404
    for path in ("/space/space.js", "/space/core.js", "/space/three.module.min.js"):
        assert ask(port, path)[:2] == (200, "text/javascript; charset=utf-8")
