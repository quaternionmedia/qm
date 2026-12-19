# A piece larger than the table, cut in parts: a plan

*A plan, dated. Nothing here is built. Built beside it: tiles, the same part cut several
times on one piece of stock ([cam.md](../../../../docs/cam.md#tiles)). Decided: the answers under
[Decided](#decided). To decide when it is built: the pitch of the spoilboard's pin holes.*

## What this plans

The router's table holds stock of one size. A piece longer than its travel cannot be cut
in one file: the toolpath's bounds pass the travel and the Cut card refuses it. The piece
can be cut in parts. The stock is moved along the table between files, and each file cuts
the part of the piece that is over the table then.

Tiles are the other thing. A tiled file cuts many pieces on stock that fits the table.
Splitting cuts one piece from stock that does not.

## What is there to build on

| | |
|---|---|
| A part's cuts | `Cuts`: stock, tool, feeds and operations, each with its place on the stock (`apothecary/cam/models.py`) |
| A transform of cuts | `tiles.tiled`, `rotary.on_faces_of` and `rotary.wrapped_of` each take a part's flat cuts and return others. Splitting is one more |
| The bounds a file may reach | The router's travel, held by the Cut card before a file is sent |
| The work zero | Set by a person at the stock's front-left top corner, kept by the controller until changed |
| On the rotary | Stock between a chuck and a tailstock, X along it. A bar longer than the X travel is the same problem along one axis |

## How it could go

1. **Where the cuts divide.** The stock is divided along X and along Y into parts the
   travel holds. A division is moved so that a cut near it is whole in one file. A cut
   longer than a file reaches is split, its two halves overlapping.
2. **Registering the stock after it is moved.** The spoilboard has pin holes at a known
   pitch, bored once by the router. The first file bores holes at the same pitch in the
   stock's waste. The stock is moved by a pitch and pinned, and the next file's zero is a
   known distance from the pins. Each file says where its zero is from them.
3. **The files, in order.** One request writes every file, named in order, each with its
   record saying which part of the piece it is and where its zero lies. The Cut card
   offers them in that order and says, after each, how far to move the stock.
4. **Drawn before it is cut.** The world draws the whole piece with its divisions, and the
   part the file chosen cuts.

## What it costs

- An operation that crosses a division is cut in two halves that must meet. A pocket's
  floor shows a line where they meet unless the overlap is cut twice. An outline's two
  halves meet to within how well the stock was registered.
- Pins register as well as their holes fit. The piece is then as true as a pin in a
  bored hole, which the coupon measures. Four files meet at a corner of the grid, where
  the error of two moves shows at once.
- A through outline frees the piece before its last part is cut, unless tabs hold it.
  Tabs are not built.

## Decided

| Question | Answer |
|---|---|
| A cut that crosses a division | The division is moved so the cut is whole wherever one fits: a hole, a pocket, a groove. A cut longer than a file reaches, an outline or a long groove, is split there and its halves overlap |
| Registering the stock after it is moved | Pins in the spoilboard. The first file bores the stock's holes in its waste, and pins through them into the spoilboard's holes place the stock for every file after |
| Directions | Along X and along Y: a sheet longer and wider than the table is a grid of files |
| The rotary's long bar | Not in this plan. The table alone |
| The first piece cut this way | A coupon made for it, a little larger than the table, with a pocket, holes and an outline that cross a division on purpose |

## To decide when it is built

The pitch of the spoilboard's pin holes, which is how far the stock moves between files.
It depends on the router's travel as kept, the overlap a split cut needs, and whether the
holes are to hold other work as well.

## Slices

1. **The divisions.** A transform of a part's flat cuts into a grid of files' cuts, with
   no router in it: where the divisions fall, which cuts were kept whole by moving one,
   and which were split and by how much they overlap. Tested on cuts written for it.
2. **The coupon.** A part larger than the table whose pocket, holes and outline cross a
   division, with its features named so each side of a seam is measured.
3. **The pins.** The spoilboard's holes as a toolpath of their own, bored once, and the
   stock's holes written into the first file's waste. Each file's zero said from them.
4. **The files in order.** One request writes them all. The Cut card offers them in
   order and says after each where the stock goes next.
5. **Drawn before it is cut.** The whole piece in the world with its divisions, and the
   part the chosen file cuts.
6. **At the bench.** The coupon cut on the real router and measured across each seam,
   which is the only measure of how well pins register.
