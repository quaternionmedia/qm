#!/usr/bin/env python3
"""The tools this work stands on, and any a repository uses or credits unlisted.

    uv run qm credits                    # evidence for each listed tool, then what is unlisted
    uv run qm credits --org-folder DIR   # look for clones in DIR as well
    uv run qm credits --write            # write the list into docs/catalogue/systems-map.md
    uv run qm credits --check            # refuse an incomplete entry or a page that differs

`ci/credits-registry.yaml` is the list, and a person writes it. The scan reads
clones of the org's public repositories, each at the commit its clone has
checked out, and looks in four places:

  - paths, such as a lockfile or a tool's settings folder;
  - names in package manifests, workflows and container files;
  - credits: the links in a CREDITS, AUTHORS, NOTICE or THIRDPARTY file, and in
    a section of a Markdown page headed credits, thanks or built with;
  - links in a repository's front README.

What it finds and the list lacks is printed as a candidate, with the
repositories that hold it. Nothing is added: a dependency is not a tool worth
crediting because many repositories have it, and that judgement is a person's.
A name left out on purpose goes under `passed_over` with its reason.

The scan is advisory and local. It reads sibling clones, so it says different
things on two machines, and it exits 0 whatever it finds. `--check` reads
committed files only, which is why it can run in a workflow.

What this cannot do: tell that an installed dependency is used, find a tool
that leaves no file behind (an operating system, a chat service, most desktop
programs), read a branch no clone has checked out, or check that a licence is
stated correctly. A private repository is not read. A repository with no clone
is counted as unread, never as holding nothing.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
import tomllib
from collections import defaultdict
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import systems  # noqa: E402
from interop import clone_of  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "ci" / "credits-registry.yaml"
ROSTER = ROOT / "ci" / "workspace.yaml"
INVENTORY = ROOT / "status" / "inventory.yaml"
PAGE = ROOT / "docs" / "catalogue" / "systems-map.md"
DEFAULT_ROOTS = (ROOT.parent, ROOT.parent.parent)
OWN = ("github.com/quaternionmedia", "quaternion.media", "quaternionmedia.github.io")

BEGIN = "<!-- credits: begin, written by `uv run qm credits --write` -->"
END = "<!-- credits: end -->"
LINKS_BEGIN = "<!-- links: begin, written by `uv run qm credits --write` -->"
LINKS_END = "<!-- links: end -->"

REQUIRED = ("id", "name", "layer", "open", "licence", "basis")
OPEN = {"yes": "Yes", "partly": "Partly", "no": "No"}
BASIS = {
    "evidence": "Found in a repository",
    "stated": "Stated in use",
    "suggested": "Common choice, not confirmed in use",
}
KINDS = ("files", "packages", "actions", "images", "credits")

# Somebody else's files, carried in the tree. What they use is not what the
# repository's authors chose.
CARRIED = {"node_modules", "vendor", "governance", "third_party", "addons", "site-packages"}

CREDIT_FILE = re.compile(r"^(credits|authors|notice|third.?party|acknowledge?ments?)\b", re.I)
CREDIT_HEADING = re.compile(
    r"\b(credits?|acknowledge?ments?|thanks|built (with|on)|powered by|inspired by)\b", re.I)
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*$")
LINK = re.compile(r"https?://[^\s)>\]\"'`]+")
FROM = re.compile(r"^\s*FROM\s+(?:--\S+\s+)*(\S+)", re.I | re.M)
IMAGE = re.compile(r"^\s*(?:-\s*)?image:\s*[\"']?([^\s\"'#]+)", re.M)
USES = re.compile(r"^\s*(?:-\s*)?uses:\s*[\"']?([^\s\"'#@]+)", re.M)
REQUIREMENT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*")


# -- the registry -------------------------------------------------------------

def load(path: Path = REGISTRY) -> dict:
    if not path.is_file():
        raise SystemExit(f"{path}: no credits registry. Nothing is listed.")
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def rostered() -> set[str]:
    """Every repository a link may name, a private one by its reference."""
    entries = yaml.safe_load(ROSTER.read_text(encoding="utf-8"))["repositories"]
    return {entry.get("ref") or entry["name"] for entry in entries}


def problems(document: dict) -> list[str]:
    """Every entry a reader or the scan could not use."""
    found: list[str] = []
    layers = document.get("layers") or []
    tools = document.get("tools") or []
    if not tools:
        found.append("the registry lists no tool")
    seen: set[str] = set()
    for entry in tools:
        name = entry.get("id") or "<no id>"
        missing = [key for key in REQUIRED if not entry.get(key)]
        if missing:
            found.append(f"{name}: missing {', '.join(missing)}")
            continue
        if name in seen:
            found.append(f"{name}: listed twice")
        seen.add(name)
        if entry["layer"] not in layers:
            found.append(f"{name}: layer {entry['layer']!r} is not one of `layers`")
        if entry["open"] not in OPEN:
            found.append(f"{name}: open is {entry['open']!r}, not one of {', '.join(OPEN)}")
        elif entry["open"] == "partly" and not entry.get("note"):
            found.append(f"{name}: open is 'partly' and no note says which part")
        if entry["basis"] not in BASIS:
            found.append(f"{name}: basis is {entry['basis']!r}, not one of {', '.join(BASIS)}")
        unknown = set(entry.get("finds") or {}) - set(KINDS)
        if unknown:
            found.append(f"{name}: finds has no kind {', '.join(sorted(unknown))}")
    ends = seen | {o.get("name") for o in document.get("outside") or []} | rostered()
    for link in document.get("links") or []:
        said = f"link {link.get('from')} to {link.get('to')}"
        if not all(link.get(key) for key in ("from", "to", "crosses")):
            found.append(f"{said}: needs from, to and crosses")
            continue
        found += [f"{said}: {link[key]!r} is no repository on the roster, tool or `outside` name"
                  for key in ("from", "to") if link[key] not in ends]
    for entry in document.get("passed_over") or []:
        if not entry.get("names") or not entry.get("why"):
            found.append(f"passed_over: {entry.get('names') or '<no names>'} needs names and why")
    return found


# -- the page -----------------------------------------------------------------

def table(document: dict) -> str:
    """The list as a Markdown table, layer by layer and in registry order."""
    rows = ["| Layer | Tool | Open source | Licence | How it is known |", "|---|---|---|---|---|"]
    for layer in document["layers"]:
        for entry in document["tools"]:
            if entry["layer"] != layer:
                continue
            name = f"[{entry['name']}]({entry['url']})" if entry.get("url") else entry["name"]
            is_open = OPEN[entry["open"]] + (f": {entry['note']}" if entry.get("note") else "")
            rows.append(f"| {layer} | {name} | {is_open} | {entry['licence']} "
                        f"| {BASIS[entry['basis']]} |")
    return "\n".join(rows)


def links(joined: dict) -> str:
    """What passes between two systems, and what is planned, as Markdown: a
    drawing and a table of each, from the map every view draws."""
    names = {one["id"]: one["name"] for one in joined["outside"]}
    ids: dict[str, str] = {}

    def box(end: str) -> str:
        first = end not in ids
        name = ids.setdefault(end, f"n{len(ids)}")
        return f'{name}["{names.get(end, end)}"]' if first else name

    out = ["```mermaid", "flowchart LR"]
    out += [f'  {box(link["from"])} {"-.->" if link.get("planned") else "-->"} {box(link["to"])}'
            for link in joined["links"]]
    out += ["```", "", "A dotted arrow is planned.", "", "| From | To | What passes |", "|---|---|---|"]
    out += [f'| {names.get(link["from"], link["from"])} | {names.get(link["to"], link["to"])} '
            f'| {link["what"]} |' for link in joined["links"] if not link.get("planned")]
    later = [link for link in joined["links"] if link.get("planned")]
    if later:
        out += ["", "### Planned", "", "| From | To | What it still needs |", "|---|---|---|"]
        out += [f'| {names.get(link["from"], link["from"])} | {names.get(link["to"], link["to"])} '
                f'| {"; ".join(link["needs"])} |' for link in later]
    return "\n".join(out)


def with_block(page: str, begin: str, end: str, body: str) -> str:
    """The page with one marked block replaced. Refuses a page without it."""
    if page.count(begin) != 1 or page.count(end) != 1 or page.index(begin) > page.index(end):
        raise SystemExit(f"{PAGE}: needs one `{begin}` above one `{end}`")
    head, rest = page.split(begin)
    return f"{head}{begin}\n\n{body}\n\n{end}{rest.split(end)[1]}"


def with_table(page: str, document: dict) -> str:
    """The page with both its blocks written from the registry."""
    return with_block(with_block(page, BEGIN, END, table(document)),
                      LINKS_BEGIN, LINKS_END, links(systems.stated()))


# -- one repository -----------------------------------------------------------

def git(clone: Path, *argv: str) -> str:
    done = subprocess.run(["git", "-C", str(clone), *argv], capture_output=True,
                          encoding="utf-8", errors="replace")
    return done.stdout if done.returncode == 0 else ""


def contents(clone: Path, paths: list[str]) -> dict[str, str]:
    """Each path's text at the checked-out commit, in one git process."""
    if not paths:
        return {}
    done = subprocess.run(["git", "-C", str(clone), "cat-file", "--batch"],
                          input="".join(f"HEAD:{p}\n" for p in paths).encode("utf-8"),
                          capture_output=True)
    out, texts, at = done.stdout, {}, 0
    for path in paths:
        end = out.find(b"\n", at)
        if end < 0:
            break
        head = out[at:end].split()
        at = end + 1
        if len(head) != 3 or not head[2].isdigit():
            continue  # `missing`: a path git could not resolve
        size = int(head[2])
        if head[1] == b"blob":
            texts[path] = out[at:at + size].decode("utf-8", errors="replace")
        at += size + 1
    return texts


def address(url: str) -> str:
    """A link reduced to what names a project: host, and two parts of a forge path."""
    bare = re.sub(r"^https?://(www\.)?", "", url).split("#")[0].split("?")[0].rstrip("/.,;:*")
    parts = bare.lower().split("/")
    keep = 3 if parts[0] in {"github.com", "gitlab.com", "framagit.org", "codeberg.org"} else 1
    return re.sub(r"\.git$", "", "/".join(parts[:keep]))


def credited_text(path: str, text: str) -> str:
    """The part of a file that gives credit: all of a credits file, or the
    sections of a Markdown page whose heading says so."""
    if CREDIT_FILE.match(Path(path).name):
        return text
    kept: list[str] = []
    depth = 0
    fenced = False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        heading = None if fenced else HEADING.match(line)
        if heading:
            level = len(heading.group(1))
            if CREDIT_HEADING.search(heading.group(2)):
                depth = depth or level
            elif depth and level <= depth:
                depth = 0
        if depth:
            kept.append(line)
    return "\n".join(kept)


def python_packages(text: str) -> set[str]:
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError:
        return set()
    project = data.get("project") or {}
    groups = [project.get("dependencies") or []]
    groups += (project.get("optional-dependencies") or {}).values()
    groups += (data.get("dependency-groups") or {}).values()
    pdm = (data.get("tool") or {}).get("pdm") or {}
    groups += (pdm.get("dev-dependencies") or {}).values()
    return {name for group in groups for item in group
            if isinstance(item, str) and (name := requirement(item))}


def requirement(line: str) -> str:
    found = REQUIREMENT.match(line.strip())
    return found.group(0).lower().replace("_", "-") if found else ""


def node_packages(text: str) -> set[str]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return set()
    if not isinstance(data, dict):
        return set()
    return {name for key in ("dependencies", "devDependencies") for name in data.get(key) or {}}


def image_name(raw: str) -> str:
    """An image without its tag or digest; empty for a build variable."""
    bare = raw.split("@")[0]
    head, _, last = bare.rpartition("/")
    bare = f"{head}/{last.split(':')[0]}" if head else last.split(":")[0]
    return "" if "$" in bare or "{" in bare else bare.lower()


def is_read(path: str) -> bool:
    """Whether a file is one the scan opens, rather than only names."""
    name = Path(path).name.lower()
    return bool(name in {"pyproject.toml", "package.json"} or name.endswith(".md")
                or CREDIT_FILE.match(name) or "dockerfile" in name
                or re.match(r"requirements.*\.txt$", name)
                or re.search(r"compose.*\.ya?ml$", name)
                or path.startswith(".github/workflows/"))


def read_repository(clone: Path) -> dict[str, set[str]]:
    """What one clone's checked-out commit holds, by kind."""
    paths = [p for p in git(clone, "ls-tree", "-r", "--name-only", "HEAD").splitlines()
             if not CARRIED & set(Path(p).parts[:-1])]
    held: dict[str, set[str]] = {kind: set() for kind in KINDS}
    held["files"] = set(paths)
    held["credited_words"] = set()
    built = {"", "scratch"}
    for path, text in contents(clone, [p for p in paths if is_read(p)]).items():
        name = Path(path).name
        lower = name.lower()
        is_page = lower.endswith(".md") or CREDIT_FILE.match(name)
        if lower == "pyproject.toml":
            held["packages"] |= python_packages(text)
        elif lower == "package.json":
            held["packages"] |= node_packages(text)
        elif lower.startswith("requirements") and lower.endswith(".txt"):
            held["packages"] |= {r for line in text.splitlines()
                                 if not line.lstrip().startswith(("#", "-"))
                                 and (r := requirement(line))}
        elif "dockerfile" in lower:
            built |= {s.lower() for s in re.findall(r"(?im)^\s*FROM\s.*\sAS\s+(\S+)", text)}
            held["images"] |= {image_name(raw) for raw in FROM.findall(text)}
        elif path.startswith(".github/workflows/"):
            held["actions"] |= {u for u in USES.findall(text) if not u.startswith(".")}
        elif "compose" in lower:
            named = {image_name(raw) for raw in IMAGE.findall(text)}
            held["images"] |= named
            # A file that builds its own services names the result as an image.
            if re.search(r"^\s*build:", text, re.M):
                built |= {n for n in named if "/" not in n}
        elif is_page:
            given = credited_text(path, text)
            held["credits"] |= {address(url) for url in LINK.findall(given)}
            held["credited_words"] |= set(re.findall(r"[a-z0-9][a-z0-9.+-]*", given.lower()))
            if path.lower() == "readme.md":
                held["readme"] = {address(url) for url in LINK.findall(text)}
    held["images"] -= built
    return held


# -- the scan -----------------------------------------------------------------

def matches(kind: str, pattern: str, value: str) -> bool:
    """A file pattern with a slash is rooted; one without matches a name anywhere."""
    if kind == "files" and "/" not in pattern:
        value = value.rsplit("/", 1)[-1]
    return fnmatch.fnmatchcase(value, pattern)


def evidence(entry: dict, held: dict[str, set[str]]) -> list[str]:
    """The kinds of evidence one repository holds for one tool."""
    finds = entry.get("finds") or {}
    kinds = [kind for kind in KINDS[:-1]
             if any(matches(kind, pattern, value)
                    for pattern in finds.get(kind) or [] for value in held[kind])]
    links = {address(entry["url"])} if entry.get("url") else set()
    words = {str(w).lower() for w in finds.get("credits") or []}
    if links & (held["credits"] | held.get("readme", set())) or words & held["credited_words"]:
        kinds.append("credits")
    return kinds


def unlisted(document: dict, held: dict[str, dict[str, set[str]]],
             at_least: int) -> list[tuple[str, str, list[str]]]:
    """Names in use or credited that no entry matches and nobody passed over.

    A package needs `at_least` repositories, since most are ordinary
    dependencies. An action, an image, a credit or a settings folder needs one.
    """
    tools = document.get("tools") or []
    passed = [p for entry in document.get("passed_over") or [] for p in entry["names"]]
    links = {address(e["url"]) for e in tools if e.get("url")}
    listed = {kind: [p for e in tools for p in (e.get("finds") or {}).get(kind) or []]
              for kind in KINDS}
    where: dict[tuple[str, str], set[str]] = defaultdict(set)
    for repo, found in held.items():
        settings = {path.split("/")[0] for path in found["files"]
                    if path.startswith(".") and "/" in path}
        for kind, values in (("packages", found["packages"]), ("actions", found["actions"]),
                             ("images", found["images"]), ("credits", found["credits"]),
                             ("settings", settings)):
            for value in values:
                if kind == "credits":
                    known = value in links or value.startswith(OWN)
                elif kind == "settings":
                    known = any(p.startswith(value + "/") for p in listed["files"])
                else:
                    known = (any(matches(kind, p, value) for p in listed[kind])
                             or value.lower().startswith(("quaternionmedia/",
                                                          "ghcr.io/quaternionmedia/")))
                if not known and not any(fnmatch.fnmatchcase(value, p) for p in passed):
                    where[(kind, value)].add(repo)
    return sorted(
        ((kind, value, sorted(repos)) for (kind, value), repos in where.items()
         if len(repos) >= (at_least if kind == "packages" else 1)),
        key=lambda row: (row[0], -len(row[2]), row[1]))


def public_repositories(path: Path = INVENTORY) -> list[str]:
    """Named repositories that are the org's own: no private one, no fork."""
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return sorted(r["name"] for r in data.get("repositories") or []
                  if r.get("name") and not r.get("private") and not r.get("fork"))


def report(document: dict, held: dict[str, dict[str, set[str]]], unread: list[str],
           at_least: int) -> str:
    lines = [f"read {len(held)} public repositories; {len(unread)} have no clone here"
             + (f": {', '.join(unread)}" if unread else ""), "", "## Listed"]
    for entry in document["tools"]:
        found = {repo: kinds for repo, h in held.items() if (kinds := evidence(entry, h))}
        kinds = sorted({k for ks in found.values() for k in ks})
        if found:
            say = f"{len(found)} repositories ({', '.join(kinds)})"
        elif entry["basis"] == "evidence":
            say = "NO EVIDENCE in what was read, and the entry says there is some"
        else:
            say = f"no trace; {BASIS[entry['basis']].lower()}"
        if found and entry["basis"] == "suggested":
            say += "; the entry says it is only suggested"
        lines.append(f"  {entry['name']:32} {say}")
    lines += ["", "## Not listed"]
    rows = unlisted(document, held, at_least)
    for kind, value, repos in rows:
        lines.append(f"  {kind:9} {value:48} {len(repos):3}  {', '.join(repos[:4])}"
                     + (", ..." if len(repos) > 4 else ""))
    if not rows:
        lines.append("  nothing, in what was read")
    lines += ["", "To list one, add an entry to ci/credits-registry.yaml and run "
              "`uv run qm credits --write`.",
              "To leave one out, add it to `passed_over` there with the reason.",
              "A tool that leaves no file in a repository is not found by this scan."]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true",
                      help="refuse an incomplete entry or a page that differs from the list")
    mode.add_argument("--write", action="store_true", help="write the list into the page")
    parser.add_argument("--org-folder", action="append", default=[],
                        help="another folder to look for clones in")
    parser.add_argument("--at-least", type=int, default=3, metavar="N",
                        help="repositories a package must be in to be a candidate (default 3)")
    args = parser.parse_args(argv)

    document = load()
    found = problems(document)
    if found:
        for line in found:
            print(f"  {line}")
        print(f"\ncredits registry: {len(found)} problem(s).")
        return 1

    if args.check or args.write:
        page = PAGE.read_text(encoding="utf-8")
        fresh = with_table(page, document)
        if args.write:
            PAGE.write_text(fresh, encoding="utf-8", newline="\n")
            print(f"wrote {PAGE.relative_to(ROOT).as_posix()}")
        elif fresh != page:
            print(f"{PAGE.relative_to(ROOT).as_posix()} differs from what it is written from. "
                  "Run: uv run qm credits --write")
            return 1
        else:
            print(f"credits registry: {len(document['tools'])} tool(s), and the page carries them.")
            print("This does not check that a licence is right or that a tool is missing.")
        return 0

    roots = [Path(p) for p in args.org_folder] + list(DEFAULT_ROOTS)
    held, unread = {}, []
    for name in public_repositories():
        clone = ROOT if name == "qm" else clone_of(name, roots)
        if clone is None:
            unread.append(name)
        else:
            held[name] = read_repository(clone)
    print(report(document, held, unread, args.at_least))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
