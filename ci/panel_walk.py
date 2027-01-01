"""Open the splash page's panels in a real browser, with no window, and say what held.

    python ci/panel_walk.py URL PROGRAM

It runs where Playwright is, which this corpus's own environment is not:
`ci/tests/test_panel_walk.py` runs it at the family demo's pin against a page
it serves itself, and `uv run qm app --panels` against the page on this
machine. `PROGRAM` is a Chromium, driven by Playwright. It is given its own
throwaway profile, so nothing a person's browser keeps is read or changed.

It writes what the page keeps in a browser, which is the arrangement of the
dock, and reads the page back. It presses nothing that acts on a repository.

The status is 0 when every assertion held, 1 when one did not or the browser
could not be driven, and 2 when no page or no browser was named.
"""

from __future__ import annotations

import sys

WIDE = {"width": 1400, "height": 900}

# The arrangement a browser kept before two of the page's panels existed: the
# page's own, without the third and fourth panel of its first stack, and no
# list of what has been shown. It answers with the two it left out.
OLDER = """() => {
  const main = document.querySelector('main[data-dock]')
  const title = id => document.querySelector(`section[data-panel="${id}"]`).dataset.title
  const stacks = node => node.stack ? [node.stack] : (node.row || node.column).flatMap(stacks)
  const gone = stacks(JSON.parse(main.dataset.layout))[0].slice(2, 4)
  const expand = node => {
    const kind = ['row', 'column', 'stack'].find(name => node[name])
    const content = kind === 'stack'
      ? node.stack.filter(id => !gone.includes(id))
          .map(id => ({ type: 'component', componentType: id, id, title: title(id) }))
      : node[kind].map(expand)
    return { type: kind, content, ...(node.size ? { size: node.size } : {}) }
  }
  const key = `qm:dock:${main.dataset.dock}`
  localStorage.setItem(key, JSON.stringify({ root: expand(JSON.parse(main.dataset.layout)) }))
  localStorage.removeItem(`${key}:seen`)
  return gone.map(id => [id, title(id)])
}"""
OPEN = "ids => ids.every(id => document.getElementById(`tab-${id}`))"
FRONT = "() => document.querySelector('.lm_tab[aria-selected=\"true\"]')?.dataset.tab"
DOCKED = "() => !!document.querySelector('.dock .lm_tab[data-tab]')"


def kept_layout(page, soon):
    """A layout kept before a panel existed: the panel opens once, the page
    says so, and closing it lasts."""
    page.set_viewport_size(WIDE)
    yield "the panels are in the dock", soon(DOCKED)
    front = page.evaluate(FRONT)
    page.wait_for_timeout(600)                       # the dock keeps its arrangement a moment after it opens
    gone = page.evaluate(OLDER)
    ids, titles = [id for id, _ in gone], [title for _, title in gone]
    page.reload()
    yield f"a layout kept without {' and '.join(titles)} opens them", soon(DOCKED) and soon(OPEN, ids)
    yield "what was in front stays in front", page.evaluate(FRONT) == front
    said = page.evaluate("() => { const p = document.getElementById('fresh'); return p.hidden ? '' : p.textContent }")
    yield "the page says which are new", all(title in said for title in titles)
    page.click("#panels-button")
    marked = page.evaluate(
        "() => [...document.querySelectorAll('#panels-menu button')]"
        ".filter(b => b.querySelector('small')?.textContent === 'new').map(b => b.firstChild.textContent)")
    yield "and the Panels menu marks them new", marked == titles
    page.keyboard.press("Escape")
    page.focus(f"#tab-{ids[0]}")
    page.keyboard.press("Delete")
    page.wait_for_timeout(600)                       # the arrangement is kept a moment after it changes
    page.reload()
    yield f"{titles[0]}, closed, stays closed, and {titles[1]} stays open", soon(DOCKED) and soon(
        "ids => !document.getElementById(`tab-${ids[0]}`) && !!document.getElementById(`tab-${ids[1]}`)", ids)
    yield "and nothing is said to be new", page.evaluate("() => document.getElementById('fresh').hidden")
    page.evaluate("() => localStorage.clear()")


def steps(page):
    """(what was asked, whether it held), one at a time."""
    def soon(script: str, arg=None, timeout: int = 10000) -> bool:
        try:
            page.wait_for_function(script, arg=arg, timeout=timeout)
            return True
        except Exception:                            # noqa: BLE001
            return False

    yield from kept_layout(page, soon)


def chromium(program: str):
    """A page in the Chromium at `program`, with no window, and its browser."""
    from playwright.sync_api import sync_playwright
    playwright = sync_playwright().start()
    browser = playwright.chromium.launch(executable_path=program, headless=True)
    return browser.new_page(viewport=WIDE), lambda: (browser.close(), playwright.stop())


def main(argv: list[str], open_page=chromium) -> int:
    if len(argv) != 2:
        print("name the page and the browser's program")
        return 2
    url, program = argv
    held = True
    try:
        page, close = open_page(program)
    except Exception as error:                       # noqa: BLE001
        print(f"  [NOT OK] the browser could not be driven: {str(error).splitlines()[0]}")
        return 1
    try:
        page.goto(url)
        for what, well in steps(page):
            held = held and well
            print(f"  [{'ok' if well else 'NOT OK'}] {what}", flush=True)
    except Exception as error:                       # noqa: BLE001
        held = False
        print(f"  [NOT OK] the walk stopped: {str(error).splitlines()[0]}")
    finally:
        close()
    return 0 if held else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
