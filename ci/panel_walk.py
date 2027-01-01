"""Open the splash page's panels in a real browser, with no window, and say what held.

    python ci/panel_walk.py URL PROGRAM

It runs where Playwright is, which this corpus's own environment is not:
`ci/tests/test_panel_walk.py` runs it at the family demo's pin against a page
it serves itself, and `uv run qm app --panels` against the page on this
machine. `PROGRAM` is a Chromium, driven by Playwright. It is given its own
throwaway profile, so nothing a person's browser keeps is read or changed.

It writes what the page keeps in a browser, which is the arrangement of the
dock, and reads the page back. It opens every panel at full width, as a tab in
the dock, and again on a narrow page, where the panels follow one another, and
fails where the console holds an error, a panel is empty, a panel or the
page scrolls sideways, or the bar of the narrow page is taller than two lines. It presses nothing that acts on a repository.

The status is 0 when every assertion held, 1 when one did not or the browser
could not be driven, and 2 when no page or no browser was named.
"""

from __future__ import annotations

import sys

WIDE = {"width": 1400, "height": 900}
NARROW = {"width": 375, "height": 812}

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


PANELS = "() => [...document.querySelectorAll('section[data-panel]')].map(s => [s.dataset.panel, s.dataset.title])"
SHOW = "id => document.querySelector('main').dispatchEvent(new CustomEvent('dock:show', { detail: id }))"
SHOWN = "id => document.getElementById(`tab-${id}`)?.getAttribute('aria-selected') === 'true'"
# What is wrong with one panel, as words, or nothing: it has no room, it holds
# nothing to read or look at beneath its title, or it is wider than its room.
# On the narrow page a panel whose own style scrolls it sideways, as the map's
# does, is left to: there it is the panel that scrolls, and the page does not.
WRONG = """id => {
  const panel = document.querySelector(`section[data-panel="${id}"]`)
  const said = [...panel.children].filter(child => child.tagName !== 'H2')
    .some(child => child.innerText?.trim() || child.querySelector?.('svg, canvas, img, input, select, textarea'))
  return [!(panel.offsetWidth && panel.offsetHeight) && 'is not drawn', !said && 'is empty',
          panel.scrollWidth > panel.clientWidth + 1
          && (panel.closest('.dock') || getComputedStyle(panel).overflowX === 'visible') && 'scrolls sideways',
         ].filter(Boolean)
}"""
SIDEWAYS = "() => document.scrollingElement.scrollWidth > innerWidth + 1"
# The bar's lines: its title, and each paragraph of what the page says. They
# are on two lines or fewer where none wraps and those paragraphs share a line.
LINES = """() => {
  const bar = document.querySelector('header.bar')
  const said = [...bar.querySelectorAll('#status p')]
  const wraps = part => part.offsetHeight > 1.5 * parseFloat(getComputedStyle(part).lineHeight)
  const tops = said.map(part => part.offsetTop + part.offsetHeight / 2)
  const apart = Math.max(...tops) - Math.min(...tops) > 8     // a baseline apart is the same line
  return [bar.querySelector('h1'), ...said].some(wraps) || apart ? 3 : 2
}"""


def every_panel(page, soon):
    """Every panel, as a tab in the dock and then one after another on a
    narrow page: each is drawn, holds something, and is no wider than its room."""
    for size, docked in ((WIDE, True), (NARROW, False)):
        page.set_viewport_size(size)
        page.reload()
        where = f"{size['width']} wide"
        yield (f"at {where} the panels are " + ("in the dock" if docked else "one page"),
               soon(DOCKED if docked else "() => !document.querySelector('.dock') && !document.querySelector('main').hidden"))
        if docked and page.evaluate("() => 'grouped' in document.querySelector('.dock').dataset"):
            yield "each stack is headed by what its panels are for", soon(
                "() => [...document.querySelectorAll('.lm_header')].every(header => header.dataset.group)")
        for panel, title in page.evaluate(PANELS):
            page.evaluate(SHOW, panel)
            front = soon(SHOWN, panel) if docked else True
            page.wait_for_timeout(150)               # a panel that draws when it is opened has begun
            wrong = page.evaluate(WRONG, panel) if front else ["does not come forward"]
            yield f"at {where}, {title}" + (": it " + " and ".join(wrong) if wrong else " opens"), not wrong
        yield f"at {where} the page does not scroll sideways", not page.evaluate(SIDEWAYS)
        if not docked:
            yield f"at {where} the bar is no taller than two lines", page.evaluate(LINES) <= 2


PROGRESS = """what => {
  const panel = document.querySelector('section[data-panel="progress"]')
  const held = panel.querySelector('[data-progress-top="held"]')
  return {
    drawn: () => !!panel.querySelector('[data-progress], [data-running]'),
    reading: () => !panel.querySelector('[data-progress]'),
    offered: () => !!held,
    chosen: () => held?.getAttribute('aria-pressed') === 'true' && document.activeElement === held,
    tallest: () => Math.max(0, ...[...panel.querySelectorAll('.bars rect:not(.hit)')].map(bar => bar.height.baseVal.value)),
    high: () => panel.querySelector('.bars').viewBox.baseVal.height,
  }[what]()
}"""


def progress_scale(page, soon):
    """Progress says that it is reading until it has read, and then draws its
    bars to either scale, whichever is pressed, across a reading of the page."""
    page.set_viewport_size(WIDE)
    page.reload()
    soon(DOCKED)
    page.evaluate(SHOW, "progress")
    yield "Progress is drawn, or says that it is reading", soon(PROGRESS, "drawn")
    if page.evaluate(PROGRESS, "reading"):
        return
    yield "it offers a scale held across spans", page.evaluate(PROGRESS, "offered")
    page.click('[data-progress-top="held"]')
    yield "pressed, that scale is chosen and keeps the focus", soon(PROGRESS, "chosen")
    yield "no bar is taller than the drawing", page.evaluate(PROGRESS, "tallest") <= page.evaluate(PROGRESS, "high")
    page.evaluate("() => document.querySelector('main').dispatchEvent(new Event('dock:again'))")
    page.wait_for_timeout(1500)
    yield "a reading of the page leaves it chosen", soon(
        "() => document.querySelector('[data-progress-top=\"held\"]')?.getAttribute('aria-pressed') === 'true'")
    page.evaluate("() => sessionStorage.clear()")


def reset_layout(page, soon):
    """Reset layout puts the arrangement the page gives in place of the kept
    one, with the first panel of its first stack in front."""
    given, behind = page.evaluate(
        "() => { let node = JSON.parse(document.querySelector('[data-layout]').dataset.layout);"
        " while (!node.stack) node = (node.row || node.column)[0]; return node.stack.slice(0, 2) }")
    page.click(f"#tab-{behind}")                     # so the reset has something to put back
    yield "a tab behind comes to the front", page.evaluate(FRONT) == behind
    page.click("#panels-button")
    page.click("#panels-menu button:has-text('Reset layout')")
    yield "Reset layout puts the page's first panel in front", bool(given) and soon(
        "id => document.getElementById(`tab-${id}`)?.getAttribute('aria-selected') === 'true'", given)


def steps(page):
    """(what was asked, whether it held), one at a time."""
    def soon(script: str, arg=None, timeout: int = 10000) -> bool:
        try:
            page.wait_for_function(script, arg=arg, timeout=timeout)
            return True
        except Exception:                            # noqa: BLE001
            return False

    errors: list[str] = []
    page.on("console", lambda said: errors.append(said.text) if said.type == "error" else None)
    page.on("pageerror", lambda error: errors.append(str(error)))
    yield from kept_layout(page, soon)
    yield from reset_layout(page, soon)
    yield from progress_scale(page, soon)
    yield from every_panel(page, soon)
    yield "the console held no error" + "".join(f"\n      {line}" for line in errors), not errors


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
