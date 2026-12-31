#!/usr/bin/env python3
"""QM's mark, drawn when it is asked for: a Q whose ring is four arcs, one hue
of `ci/palette.py`'s each, on the dark ground.

    icon.png(256)   # one picture
    icon.ico()      # what a Windows shortcut names
    icon.icns()     # what a macOS application holds

Nothing it draws is committed. `ci/dock.py` serves it to a page's window and
`ci/service.py` writes it beside the service it installs.
"""

from __future__ import annotations

import math
import struct
import sys
import zlib
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import palette  # noqa: E402

ARCS = ("performing", "instruments", "core", "performer-display")


def _rgb(colour: str) -> tuple[int, int, int]:
    return tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))


def _cover(distance: float) -> float:
    """How much of a pixel an edge this many pixels away leaves covered."""
    return min(1.0, max(0.0, 0.5 - distance))


@lru_cache
def png(size: int) -> bytes:
    ground = _rgb(palette.NEUTRAL["ground"][palette.DARK])
    ink = _rgb(palette.NEUTRAL["ink"][palette.DARK])
    hues = [_rgb(palette.hue(name, palette.DARK)) for name in ARCS]
    middle, corner = size / 2, size * 0.22
    radius, half = size * 0.28, size * 0.075
    rows = bytearray()
    for y in range(size):
        rows.append(0)
        for x in range(size):
            dx, dy = x + 0.5 - middle, y + 0.5 - middle
            # The tile, with rounded corners.
            qx, qy = abs(dx) - middle + corner, abs(dy) - middle + corner
            tile = _cover(math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - corner)
            pixel = ground
            ring = _cover(abs(math.hypot(dx, dy) - radius) - half)
            if ring:
                hue = hues[(dy >= 0) * 2 + ((dx >= 0) != (dy >= 0))]
                pixel = tuple(a + (b - a) * ring for a, b in zip(pixel, hue))
            # The tail, along the diagonal, from inside the ring to outside it.
            along = min(max((dx + dy) / 2, size * 0.12), size * 0.3)
            tail = _cover(math.hypot(dx - along, dy - along) - half * 0.8)
            if tail:
                pixel = tuple(a + (b - a) * tail for a, b in zip(pixel, ink))
            rows += bytes((*(round(c) for c in pixel), round(255 * tile)))

    def chunk(kind: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b""))


def ico(sizes: tuple[int, ...] = (16, 24, 32, 48, 256)) -> bytes:
    pictures = [png(size) for size in sizes]
    at = 6 + 16 * len(sizes)
    head = struct.pack("<HHH", 0, 1, len(sizes))
    for size, picture in zip(sizes, pictures):
        head += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(picture), at)
        at += len(picture)
    return head + b"".join(pictures)


def icns() -> bytes:
    body = b"".join(kind + struct.pack(">I", len(picture) + 8) + picture
                    for kind, picture in ((b"ic07", png(128)), (b"ic08", png(256))))
    return b"icns" + struct.pack(">I", len(body) + 8) + body
