# A grid of badges and a chess board, each a site: a plan

*A plan, dated. Decided: the answers under [Decided](#decided). Built: every slice
below, and the ring the owner asked for after them ([parts/badge_set](../../../../parts/badge_set/README.md#a-ring),
[parts/chess](../../../../parts/chess/README.md#on-a-board), [viewer.md](../../../../docs/viewer.md#pages)).
Open: what is under [Open](#open).*

## What this plans

A set of badges is three emoji written into the part. Its default `badges` list holds 😀,
🤖 and 🚀, and the Set window draws one numbered button for each badge, up to 24.

The Characters window draws every character of the font chosen as a button, at once.
That is 1432 buttons for the emoji font, with nothing to choose from but a search.

The six chess pieces are loose parts on the universe's Things shelf, with nothing to say
they are one set.

This plans four things. A set of badges is a **grid** that is defined, not a list
written out. The set and the chess board are each a **site** of their own. A list of a
site's pieces **groups** the pieces of one part into one row with a count, and a set's
cells into the set's row, and pages them. The Characters window is a **palette**: paged, by category, with the
emoji used last and the ones marked as favourites.

## What was found

| | |
|---|---|
| The set's badges | `BADGES` in `apothecary/projects/parts/badge_set.py` is the set's default list: three small emoji badges. `badges` and `marks` hold 24 at most |
| The Set window | One button for each item, numbered, and `+` and `−` (`widgets/set.js`, `showList`). A set of 24 badges is 26 buttons in a row that wraps |
| The Characters window | `paintGrid` draws one button for each character found (`widgets/characters.js`). `/characters` takes `limit` and `start`, and the page sends neither |
| Paging | No window pages a list today. Six places cut a list short, such as eight camera pictures and the first four numbers in Feedback |
| A site | A factory in `apothecary/sites.py` that returns an `Assembly`. A piece in it names its part (`part_ref`), the numbers that differ (`params`) and where it stands. No site is made from a part |
| The universe | One leaf for each part, on the continent of the site that holds it or on its kind's shelf. Things holds 15 parts, six of them chess. The universe opens on the site that holds the most, and that is the garage, with 15 (`static/sphere.js`, `opensOn`) |

## Decided

1. **A set of badges is a grid that is defined.** Its columns, its rows and the emoji
   its cells take make the badges. Three emoji are not written into the part.
2. **A set of badges makes a site.** The site `badges` holds the set, and the set's
   cells are its badges, each where the grid puts it.
3. **A list groups a site's pieces.** The pieces of one part are one row with a count,
   and so are a set's cells. The pieces themselves are paged, never listed one by one.
4. **The palette is the Characters window.** It pages its grid, and it has categories
   read from the font's names, the emoji used last, and favourites. No window is added.
5. **The chess board is a site of the full set.** All 32 pieces stand on their squares of
   an 8 by 8 board, as a game starts.
6. **A ring is a layout, and two words make one plate's marks.** The first word goes
   round, as its letters or repeated whole, a setting; the second stands in the middle.
   A word may be an emoji. A mark may be an SVG path, typed or read from a file, and the
   faces stay a kind. One plate's marks are engraved or raised, a setting.
7. **The palette's page and its ★ Mark are ring cells.** Panels › Part › Characters is a
   group: Open, ‹ Page, Page ›, ★ Mark. The census ceiling and floor move with them.

## How it goes

### The grid

`badge_set` gains `rows`, beside the `columns` it has, and `emoji`, the emoji its cells
take in order. A grid has `columns` times `rows` cells. Cell *n* is the *n*th badge
of `badges` where there is one. Past the list, a cell is a badge at the set's own numbers
with the next emoji of `emoji`. `fill` says what a cell takes once `emoji` runs out. As
it starts, `fill` is `cycle`, which starts the emoji again. It can be `blank`, a plate
with no mark. As the set starts, it is the three cells of one row, `😀🤖🚀`, so it is
drawn as it is today.

`badges` is then what was changed by hand. Changing a cell in the Set window writes the
list as far as that cell. The cap of 24 is a field's limit and stays where it is, along
with the router's 24 tiles. Raising it is a question for the owner, with its cost in
render time.

### A site made from a set

The site `badges` holds one piece, the set, at the numbers kept for it there. Selected's
⇩ Keep here keeps its grid, as it keeps any piece's numbers. The set is drawn as one
piece, so no badge is drawn twice. Its cells are chosen in the list, in the Set window
and by a click in the world, and the Badge window composes the cell chosen. The universe
holds `badges` as it holds any site.

### A list that groups

The Site window shows the pieces of one part as one row: the part and how many, such as
`chess_pawn ×16`. A set's row says its cells, such as `badge_set, 24 badges`. Opening
either row shows one page of its pieces or cells, with ‹ and › and *1–12 of 24*. The
page size is a setting with a default of 12. The Set window shows the grid the same way:
a page of its cells drawn as the grid, in place of one button for each badge.

### The palette

The Characters window asks `/characters` for one page at a time. Its categories are
read from the Unicode names, such as faces, animals, food, travel, objects and symbols.
The server gives each character its category. **Recent** is the emoji taken last, and
**★ Favourites** is the emoji marked with a star. Both are kept in the state folder, so
a reload and another browser see them. The page size is a setting with a default.

### The chess board

The site `chess` is written as the garage is. The site has a board of 8 by 8 squares at
the source's 32 mm and 32 pieces on their squares, the dark side turned to face the
light. Its pieces are the six chess parts at their own numbers. A list groups them as
`chess_pawn ×16`, `chess_rook ×4` and so on. The six chess parts leave the Things shelf
for the site `chess`. Things then holds 9, and the universe still opens on the garage.
Page 62's pictures change, and they are committed with that change.

The rotary plan is unchanged. Its demo turns one side's 16 pieces from bar, and the
board is where those 16 would stand.

## Slices

Each slice is one commit or a few, each with its tests, docs and pictures.

1. The grid: `rows`, `emoji` and `fill`, the problems, the CLI and a walkthrough page.
2. The site `badges`. Unit tests and the universe's counts.
3. The grouped row and its pages, in the Site window and the Set window. Browser tests
   seen red.
4. The palette: categories on the server, recent and favourites kept, and the window
   paged.
5. The chess board: the site `chess`, and page 62's pictures.

## Open

- Whether a saved variant of the set makes a site of its own as well.
- The cap of 24 badges and marks.
- How the board's squares are made: drawn only, as now, or a part that can be cut.
- A path or relief for a batch's own badges: a path and `raised` are one plate's.
- Each palette button's tip naming its ring cell, as the Badge window's do.
