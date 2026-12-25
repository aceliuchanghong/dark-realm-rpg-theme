#!/usr/bin/env python3
"""Generate detailed retro pixel-art SVGs for the Dark Realm RPG v2.2.0 theme.

World lore: "The Blighted Seal — Age of the Obsidian Dragon"
- Organic multi-layered biome terrain (no boxy rectangles)
- 4 Zelda-style Elemental Realms: Fire, Forest, Thunder, Water + Obsidian Dragon Spire
- 16+ detailed multi-race characters & biome-authentic monsters
- Interconnected Elemental Leylines firing energy orbs into the Dragon Spire's 4 Seal Sockets
- Radiant Spirit Messenger flying a 47s grand tour connecting all 5 realms
"""

from __future__ import annotations

import argparse
import math
import random
import struct
import zlib
from collections import defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

PLUGIN_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = PLUGIN_DIR / "assets"


# ---------------------------------------------------------------------------
# Color palette
# ---------------------------------------------------------------------------

PAL: Dict[str, str] = {
    ".": "", " ": "",
    # Outlines / Obsidian
    "k": "#08090f", "K": "#0d0f17", "o": "#171826", "O": "#27243b", "u": "#423a5e",
    # Stone / Slate / Marble
    "s": "#24293b", "S": "#353d57", "t": "#4e587a", "T": "#6e799c", "U": "#94a0c4",
    "m": "#2a3548", "M": "#3c4d66", "n": "#5c7594", "N": "#89adc7", "W": "#c7e2f2",
    # Wood / Leather / Earth
    "b": "#382218", "B": "#5c3926", "d": "#855635", "D": "#b07a4a", "e": "#d9b382",
    # Fire / Lava / Copper / Gold
    "r": "#5c171b", "R": "#9e2524", "x": "#cf3f29", "X": "#f06d2e",
    "a": "#f59d38", "A": "#f7cb5e", "w": "#fff3c9",
    # Dragon / Void / Blight Crimson-Violet
    "v": "#231233", "V": "#3f1f5c", "p": "#6d3499", "P": "#a55ee0", "z": "#d988ff",
    "q": "#7a142d", "Q": "#d92b4c", "h": "#ff617a",
    # Forest / Emerald / Moss
    "g": "#0f241f", "G": "#193b32", "f": "#255743", "F": "#39825c",
    "l": "#58b073", "L": "#8ce09b", "j": "#c9ffcb",
    # Water / Ice / Cyan
    "c": "#0f2b3d", "C": "#184661", "i": "#256e8f", "I": "#3fa4c4",
    "y": "#70d6eb", "Y": "#c2f7ff",
    # Hero / Skin / Silver / Steel
    "E": "#e8c4a0", "H": "#c99770", "Z": "#22468a", "J": "#3870c7", "1": "#6ca4f2",
    "2": "#dfe6f2", "3": "#f5f7fa",
    # Goblin / Bone / Rust
    "4": "#3d542d", "5": "#5e7d3f", "6": "#84a852", "7": "#6b4736",
    "8": "#d6ccb8", "9": "#a39885",
}

# Daylight / Light-mode sprite palette (soft warm ink outlines + richer VFX contrast on bright sky)
PAL_LIGHT: Dict[str, str] = dict(PAL)
PAL_LIGHT.update({
    "k": "#241f2b", "K": "#332d3d",
    "A": "#e89b1e", "w": "#fff7d9",
    "y": "#259ec4", "Y": "#7cdaf0",
    "l": "#358f55", "L": "#5ec47c", "j": "#9ce6aa",
    "2": "#cbd4e3", "3": "#f0f4fa",
    "8": "#e8dfd0", "9": "#b5a892",
})

# Exact hex remap from dark night environment -> sunlit Zelda daylight overworld
COLOR_MAP_LIGHT: Dict[str, str] = {
    # Base background & Home fade target
    "#0d0f17": "#f5f0e4",
    # Sky & horizon (bright azure daylight)
    "#080b14": "#84bfe6",
    "#0f1424": "#c8e3f5",
    "#111626": "#8faec9",
    "#182038": "#a9c4dc",
    "#7e88a6": "#ffffff",
    "#c7e2f2": "#eef6fc",
    "#f2c46d": "#ffe285",
    # Continent base meadow
    "#121622": "#e6dcc6",
    # Fire Caldera (warm terracotta volcanic rock)
    "#1f1214": "#d9b398",
    "#291618": "#c79477",
    "#331b1b": "#b3765b",
    "#42211d": "#9e634b",
    "#42211b": "#9e634b",
    "#211214": "#cc9c82",
    "#261416": "#cc9c82",
    "#542a20": "#8f533b",
    "#211216": "#7a4a42",
    "#2e181c": "#945a4e",
    "#422124": "#ab6b5c",
    "#2b2a38": "#d6d1cb",
    "#2d2530": "#827370",
    "#4a3c4d": "#9e8d89",
    "#2a232e": "#827370",
    "#45394a": "#9e8d89",
    "#191012": "#e3c7b1",
    # Obsidian Dragon Spire (dramatic dark brooding bastion in sunlit world!)
    "#171324": "#52486b",
    "#201833": "#403759",
    "#2e2247": "#5f527d",
    "#14101f": "#332a4a",
    "#381c2c": "#5e364c",
    "#161421": "#2a223d",
    "#221e33": "#3b3154",
    "#3a3552": "#5d507d",
    "#191626": "#2f2645",
    "#262238": "#40355c",
    "#423a5e": "#65568a",
    "#171421": "#2e2642",
    "#171424": "#342a4a",
    "#272238": "#43385e",
    "#362f4d": "#594c78",
    "#12101c": "#3a3152",
    "#1b1729": "#4b4069",
    "#2c2540": "#695b8c",
    # Elderwood Canopy / Forest (lush sunlit meadow greens)
    "#0e1f1c": "#c6deb3",
    "#132b26": "#aad097",
    "#1b3d33": "#8abf7c",
    "#244d3e": "#74ab68",
    "#0f241f": "#99c487",
    "#30664d": "#5b9453",
    "#0c1b18": "#d2e6c3",
    "#0d1f1a": "#99c487",
    "#20473a": "#74ab68",
    "#153028": "#99c487",
    # Stormspire Highland / Thunder (warm sunlit slate-gold plateau)
    "#161a29": "#d9d2c1",
    "#1e2438": "#c9c2b0",
    "#262e47": "#b8b09c",
    "#313b59": "#a19986",
    "#1a1f30": "#d1cab8",
    "#3d496e": "#8f8775",
    "#121624": "#e0d9c8",
    "#1f263b": "#b8b09c",
    "#2b3552": "#a19986",
    "#171c2b": "#d1cab8",
    # Shattered Seal Plaza & stone roads (warm limestone)
    "#1a1e2e": "#ded5c0",
    "#24293d": "#ccc1a7",
    "#313854": "#b8ab8f",
    "#212538": "#d6cbb2",
    "#24293b": "#7c8396",
    "#353d57": "#959db0",
    "#4e587a": "#aeb6c7",
    "#6e799c": "#ced5e3",
    # Moonlake Sanctum / Water (sparkling turquoise daylight lake & marble)
    "#102130": "#b8e1ed",
    "#143047": "#8fd0e3",
    "#194261": "#63b8d4",
    "#215678": "#49a2bf",
    "#0f2738": "#7ec6db",
    "#2d6e94": "#3a8faf",
    "#0f2b3d": "#79c4db",
    "#184661": "#54adc9",
    "#256e8f": "#3391b5",
    "#1c102e": "#3c2d5c",
    "#2a3548": "#b9c7d4",
    "#5c7594": "#d3dfe8",
    "#89adc7": "#e8eff5",
    "#3c4d66": "#9fb1c2",
    "#0d1c29": "#c5e6f0",
    "#0d2233": "#7ec6db",
    "#15344d": "#54adc9",
    "#1e4b6b": "#3a8faf",
    # Lower cliff fade into #f5f0e4 (exact match to Light background!)
    "#2a3147": "#c7bca5",
    "#1a1f30_cliff": "#d9cfba",
    "#131724": "#e6decc",
    "#0f121c": "#ede7d8",
    "#2d354f": "#b5a990",
    "#4d5980": "#e3d9c3",
    "#151926": "#dcd2bd",
    "#151a29": "#d9cfba",
    "#1c2336": "#d6ccb8",
    "#29334d": "#cfc5b0",
    # Chat reading corridor flagstones (ultra-subtle warm parchment tiles)
    "#10131e": "#ebe3d2",
    "#161b29": "#e0d6c1",
    "#141827": "#e3d9c3",
    "#1d2438": "#cfc4ac",
    "#1d2233": "#ccc1a8",
    # Softened moon curse shadow on daylight sun
    "#090b12": "#35294d",
    # Warm timber wood contrast
    "#382218": "#5e3c27",
    "#5c3926": "#7d5034",
    "#855635": "#a86f47",
}


def hex_to_rgb(h: str) -> Tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# ---------------------------------------------------------------------------
# Lightweight Software Pixel Canvas (for PNG preview verification)
# ---------------------------------------------------------------------------

class PixelCanvas:
    def __init__(self, width: int, height: int, bg_hex: str = "#0d0f17"):
        self.w = width
        self.h = height
        r, g, b = hex_to_rgb(bg_hex)
        self.buf = bytearray([r, g, b] * (width * height))

    def fill_rect(self, x: int, y: int, w: int, h: int, color_hex: str, alpha: float = 1.0) -> None:
        if not color_hex or alpha <= 0:
            return
        sr, sg, sb = hex_to_rgb(color_hex)
        x0 = max(0, int(x))
        y0 = max(0, int(y))
        x1 = min(self.w, int(x + w))
        y1 = min(self.h, int(y + h))
        if x1 <= x0 or y1 <= y0:
            return
        if alpha >= 0.999:
            row = bytes([sr, sg, sb]) * (x1 - x0)
            for py in range(y0, y1):
                i = (py * self.w + x0) * 3
                self.buf[i:i + len(row)] = row
        else:
            inv = 1.0 - alpha
            for py in range(y0, y1):
                base = (py * self.w + x0) * 3
                for px in range(x1 - x0):
                    i = base + px * 3
                    self.buf[i] = int(self.buf[i] * inv + sr * alpha)
                    self.buf[i + 1] = int(self.buf[i + 1] * inv + sg * alpha)
                    self.buf[i + 2] = int(self.buf[i + 2] * inv + sb * alpha)

    def blit_grid(self, grid: Sequence[str], palette: Dict[str, str], ox: int, oy: int, flip_x: bool = False) -> None:
        for r, row in enumerate(grid):
            line = row[::-1] if flip_x else row
            py = oy + r
            if py < 0 or py >= self.h:
                continue
            for c, ch in enumerate(line):
                col = palette.get(ch)
                if not col:
                    continue
                px = ox + c
                if 0 <= px < self.w:
                    sr, sg, sb = hex_to_rgb(col)
                    i = (py * self.w + px) * 3
                    self.buf[i] = sr
                    self.buf[i + 1] = sg
                    self.buf[i + 2] = sb

    def save_png(self, path: Path, scale: int = 2) -> None:
        sw, sh = self.w * scale, self.h * scale
        raw = bytearray()
        for y in range(self.h):
            line = bytearray([0])
            row_start = y * self.w * 3
            for x in range(self.w):
                px = self.buf[row_start + x * 3:row_start + x * 3 + 3]
                line.extend(px * scale)
            for _ in range(scale):
                raw.extend(line)

        def chunk(tag: bytes, data: bytes) -> bytes:
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        ihdr = struct.pack(">IIBBBBB", sw, sh, 8, 2, 0, 0, 0)
        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
        path.write_bytes(png)


# ---------------------------------------------------------------------------
# Color-grouped SVG <path> pixel helpers
# ---------------------------------------------------------------------------

def pixel_paths(
    grid: Sequence[str],
    palette: Dict[str, str],
    ox: int = 0,
    oy: int = 0,
    flip_x: bool = False,
    canvas: Optional[PixelCanvas] = None,
) -> str:
    if canvas is not None:
        canvas.blit_grid(grid, palette, ox, oy, flip_x=flip_x)
    by_color: Dict[str, List[str]] = defaultdict(list)
    for r, row in enumerate(grid):
        line = row[::-1] if flip_x else row
        c = 0
        n = len(line)
        while c < n:
            ch = line[c]
            col = palette.get(ch)
            if not col:
                c += 1
                continue
            start = c
            c += 1
            while c < n and line[c] == ch:
                c += 1
            w = c - start
            by_color[col].append(f"M{ox + start} {oy + r}h{w}v1h-{w}z")
    return "".join(f'<path fill="{col}" d="{"".join(cmds)}"/>' for col, cmds in by_color.items())


class RectBatch:
    def __init__(self, canvas: Optional[PixelCanvas] = None, color_map: Optional[Dict[str, str]] = None):
        self.canvas = canvas
        self.color_map = color_map
        self.groups: Dict[Tuple[str, Optional[float]], List[str]] = defaultdict(list)

    def _map(self, fill: str) -> str:
        if self.color_map and fill:
            return self.color_map.get(fill, fill)
        return fill

    def add(self, x: int, y: int, w: int, h: int, fill: str, opacity: Optional[float] = None) -> None:
        if w <= 0 or h <= 0 or not fill:
            return
        fill = self._map(fill)
        if self.canvas is not None:
            self.canvas.fill_rect(x, y, w, h, fill, 1.0 if opacity is None else opacity)
        op_key = None if (opacity is None or opacity >= 0.999) else round(opacity, 2)
        self.groups[(fill, op_key)].append(f"M{x} {y}h{w}v{h}h-{w}z")

    def ellipse(self, cx: int, cy: int, rx: int, ry: int, fill: str, opacity: Optional[float] = None, jitter: Optional[random.Random] = None) -> None:
        """Pixelated organic ellipse for biomes, lakes, lava pools, and mosaics."""
        for dy in range(-ry, ry + 1):
            t = 1.0 - (dy / max(0.5, ry)) ** 2
            if t < 0:
                continue
            hw = int(round(rx * math.sqrt(t)))
            if jitter is not None:
                hw = max(1, hw + jitter.randint(-2, 2))
            self.add(cx - hw, cy + dy, hw * 2, 1, fill, opacity)

    def to_svg(self) -> str:
        out: List[str] = []
        for (fill, op), cmds in self.groups.items():
            op_attr = f' opacity="{op}"' if op is not None else ""
            out.append(f'<path fill="{fill}"{op_attr} d="{"".join(cmds)}"/>')
        return "".join(out)


def rect(x: int, y: int, w: int, h: int, fill: str, opacity: Optional[float] = None, cls: Optional[str] = None) -> str:
    attrs = [f'x="{x}"', f'y="{y}"', f'width="{w}"', f'height="{h}"', f'fill="{fill}"']
    if opacity is not None:
        attrs.append(f'opacity="{opacity}"')
    if cls:
        attrs.append(f'class="{cls}"')
    return f'<rect {" ".join(attrs)}/>'


def group(children: Iterable[str] | str, cls: Optional[str] = None, gid: Optional[str] = None, transform: Optional[str] = None) -> str:
    attrs: List[str] = []
    if gid:
        attrs.append(f'id="{gid}"')
    if cls:
        attrs.append(f'class="{cls}"')
    if transform:
        attrs.append(f'transform="{transform}"')
    attr_str = (" " + " ".join(attrs)) if attrs else ""
    body = children if isinstance(children, str) else "".join(children)
    return f"<g{attr_str}>{body}</g>"


def wrap_svg(viewbox: str, preserve_aspect_ratio: str, css: str, body: str) -> str:
    style_tag = f"<style>{css}</style>" if css else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}" '
        f'preserveAspectRatio="{preserve_aspect_ratio}" shape-rendering="crispEdges">'
        f"{style_tag}{body}</svg>\n"
    )


def bresenham_pts(x0: int, y0: int, x1: int, y1: int) -> List[Tuple[int, int]]:
    pts: List[Tuple[int, int]] = []
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    x, y = x0, y0
    while True:
        pts.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy
    return pts


def draw_leyline_conduit(rb: RectBatch, waypoints: Sequence[Tuple[int, int]], base_col: str, glow_col: str, wide: bool = False) -> None:
    for i in range(len(waypoints) - 1):
        pts = bresenham_pts(waypoints[i][0], waypoints[i][1], waypoints[i + 1][0], waypoints[i + 1][1])
        for idx, (px, py) in enumerate(pts):
            if idx % 2 == 0:
                rb.add(px - 1, py - 1, 3, 3, "#121624", 0.9)
            rb.add(px, py, 2 if wide else 1, 1, base_col, 0.9)
            if idx % 4 == 0:
                rb.add(px, py, 1, 1, glow_col, 0.85)


def draw_cobble_road(rb: RectBatch, waypoints: Sequence[Tuple[int, int]], col_a: str = "#353d57", col_b: str = "#24293b") -> None:
    for i in range(len(waypoints) - 1):
        pts = bresenham_pts(waypoints[i][0], waypoints[i][1], waypoints[i + 1][0], waypoints[i + 1][1])
        for idx, (px, py) in enumerate(pts):
            if idx % 3 == 0:
                rb.add(px - 1, py, 3, 2, col_b)
                rb.add(px, py, 2, 1, col_a)


def add_noise(rb: RectBatch, rng: random.Random, x0: int, y0: int, x1: int, y1: int, count: int, colors: Sequence[str], w: int = 2, h: int = 1) -> None:
    for _ in range(count):
        px = rng.randint(x0, x1 - w)
        py = rng.randint(y0, y1 - h)
        rb.add(px, py, w, h, rng.choice(colors))


def draw_pointed_spire(rb: RectBatch, cx: int, bottom_y: int, width: int, height: int, dark: str, mid: str, light: str) -> None:
    for row in range(height):
        t = row / max(1, height - 1)
        w = max(2, int(round(width * t)))
        x = cx - w // 2
        y = bottom_y - height + row
        rb.add(x, y, w, 1, dark)
        if w > 3:
            rb.add(x + 1, y, w - 2, 1, mid)
        if w > 5:
            rb.add(x + 2, y, 2, 1, light)


# ---------------------------------------------------------------------------
# High-Detail Pixel Sprites
# ---------------------------------------------------------------------------

DRAGON_UP = [
    "....k..............................k........",
    "...kOk....k....................k...kOk......",
    "..kOuk...kVk..................kVk..kOuk.....",
    ".kOuuuk.kVpk....kk....kk......kpk.kOuuuk....",
    ".kOupuukVppk...kOk...kOuk....kppk.kOupuuk...",
    "kOuvppuuppvk..kOuuukkOuuuk...kppukOuvppuuk..",
    "kOuvVpppVvok..kOuOOkkOOuuk..kVppvVOuvVpppuk.",
    ".kOuvVVVvvok...kOOhQQhOOk...kVVvVVouvVVvok..",
    "..kOouvVVook...kOQQQQQOOk...koovVvoouvvok...",
    "...kkoovvook...kOOkOOkOOk...koovvookkko.....",
    ".....kkooooookkkOOOOOOOOkkkkoooookk.........",
    "........kkkoooOOOOOOOOOOOOooookk............",
    "..........koOOOOOuuuuuuOOOOOok..............",
    ".........kOOOOuuOOppppOOuuOOOOk.............",
    "........kOOOuuOOpPzzzzPpOOuuOOOk............",
    ".......kOOOuuOOpPzzwwzzPpOOuuOOOk...........",
    "......kOOuuOOuuOOpPzzPpOOuuOOuuOOk..........",
    "......kOOuO..kOOuOOOOOOuOOk..OuOOk..........",
    ".....kOOuO...kOOOuuuuuuOOOk...OuOOk.........",
    ".....kOOOk...kOOuOkkkkOuOOk...kOOOk.........",
    "....kOOOkk...kOOOk....kOOOk...kkOOOk........",
    "...kOukkk...kOOuk......kuOOk...kkkuOk..k....",
    "..kOOk......kOOOk......kOOOk......kOOkkOk...",
    "...........kOOuOk......kOuOOk......kOuuOk...",
    "..........kOuuOOk......kOOuuOk...kkOuuOk....",
    ".........kOuuuuOk......kOuuuuOk.kOuuuOk.....",
    ".........kkkkkkkk......kkkkkkkkkkOukkk......",
    "................................kkk.........",
]

DRAGON_DOWN = [
    "............................................",
    "............................................",
    "...............kk....kk.....................",
    "..............kOk...kOuk....................",
    ".............kOuuukkOuuuk...................",
    "....kkk......kOuOOkkOOuuk......kkk..........",
    "..kkOOukk...kOOhQQhOOk...kkOOukk............",
    ".kOuvVppuk..kOQQQQQOOk..kOuvVppuk...........",
    "kOuvVVppvok.kOOkOOkOOk.kOuvVVppvok..........",
    "kOuvVVVVvokkkOOOOOOOOkkkOuvVVVVvok..........",
    "kOuvVVVvvvoooOOOOOOOOooovvvVVVvvok..........",
    "kOuvvVVvvOOOuuOOOOuuOOOvvVVvvvok............",
    ".kOuvvVVOOuuOOppppOOuuOOVVvvvok.............",
    ".kOouvvOOuuOOpPzzzzPpOOuuOOvook.............",
    "..koouuOOuOOpPzzwwzzPpOOuOOuok..............",
    "..koouOOuuOOuuOOpPzzPpOOuuOOuok.............",
    "...kkoOOuO..kOOuOOOOOOuOOk..OuOkk...........",
    "...kkoOOOk..kOOOuuuuuuOOOk..kOOkk...........",
    "....kOukkk..kOOuOkkkkOuOOk..kkkuOk..........",
    "....kOk.....kOOOk....kOOOk.....kOk.....k....",
    "............kOOuk....kuOOk..........kkOk....",
    "...........kOOuOk....kOuOOk........kOuuOk...",
    "..........kOuuOOk....kOOuuOk......kOuuOk....",
    ".........kOuuuuOk....kOuuuuOk...kkOuuOk.....",
    ".........kkkkkkkk....kkkkkkkk..kOuuuOk......",
    "...............................kOukkk.......",
    "................................kkk.........",
    "............................................",
]

DRAGON_ROAR = [
    "...kOuk....k....................k...kOuk....",
    "..kOuuuk..kVk..................kVk.kOuuuk...",
    ".kOupuuk.kVpk....kk....kk......kpk.kOupuuk..",
    "kOuvppuukVppk...kOk...kOuk....kppkkOuvppuuk.",
    "kOuvVpppVvppk..kOuuukkOuuuk...kppvVuvVpppuk.",
    ".kOuvVVVvvvok..kOuOOkkOOuuk..kVVvVVouvVVvok.",
    "..kOouvVVvvok..kOOhwwhOOk...koovVvoouvvok...",
    "...kkoovvvook..kOQhhhhQOOk..koovvookkko.....",
    ".....kkooooookkOQhwwwwhQOOkkkoooookk........",
    "........kkkoooOOhwzzzzwhOOOOoookk...........",
    "..........koOOOOOuhwwhuOOOOOok..............",
    ".........kOOOOuuOOzzzzOOuuOOOOk.............",
    "........kOOOuuOOpPzzzzPpOOuuOOOk............",
    ".......kOOOuuOOpPzzwwzzPpOOuuOOOk...........",
    "......kOOuuOOuuOOpPzzPpOOuuOOuuOOk..........",
    "......kOOuO..kOOuOOOOOOuOOk..OuOOk..........",
    ".....kOOuO...kOOOuuuuuuOOOk...OuOOk.........",
    ".....kOOOk...kOOuOkkkkOuOOk...kOOOk.........",
    "....kOOOkk...kOOOk....kOOOk...kkOOOk........",
    "...kOukkk...kOOuk......kuOOk...kkkuOk..k....",
    "..kOOk......kOOOk......kOOOk......kOOkkOk...",
    "...........kOOuOk......kOuOOk......kOuuOk...",
    "..........kOuuOOk......kOOuuOk...kkOuuOk....",
    ".........kOuuuuOk......kOuuuuOk.kOuuuOk.....",
    ".........kkkkkkkk......kkkkkkkkkkOukkk......",
    "................................kkk.........",
    "............................................",
    "............................................",
]

IMP_UP = [
    "k...k.k...k",
    "kVk.kOk.kVk",
    "kVpOkhOkpVk",
    ".kVOOOOOVk.",
    "..kOQQQOk..",
    "..kOOOOOk..",
    "...kOuOk...",
    "...kO.Ok...",
    "...kk.kk...",
    "...........",
]
IMP_DOWN = [
    "....k.k....",
    "....kOk....",
    "...OkhOk...",
    "..kOOOOOk..",
    "kVpOQQQOpVk",
    "kVpkOOOkpVk",
    "kVk.kOOk.kVk",
    "...kO.Ok...",
    "...kk.kk...",
    "...........",
]

DWARF_SMITH_A = [
    "...k.kTTk.k...",
    "..kTkTSSSTk...",
    "..kSSTAAASk...",
    "...kSkkEkkSk..",
    "...kEEEEEEk...",
    "..kEXaaaXaEk..",
    "..kEXaAAaXEk..",
    ".kkbBXXXXBbk..",
    "kTTbBBBBBBbk..",
    "kSTkbBddBbk...",
    ".kSkbBbbBbk...",
    "..kkbBBBBbk...",
    "...kBbk.kBbk..",
    "...kbbk.kbbk..",
    "...kkk..kkk...",
    "..............",
]
DWARF_SMITH_B = [
    "...k.kTTk.k...",
    "..kTkTSSSTk...",
    "..kSSTAAASk...",
    "...kSkkEkkSk..",
    "...kEEEEEEk...",
    "..kEXaaaXaEk..",
    "..kEXaAAaXEk..",
    ".kkbBXXXXBbk..",
    "kTTbBBBBBBbk..",
    "kSTkbBddBbk...",
    ".kSkbBbbBbk...",
    "..kkbBBBBbk...",
    "....kBbbBk....",
    "...kbbk.kbbk..",
    "...kkk..kkk...",
    "..............",
]
DWARF_SMITH_UP = [
    ".kTTTkk.......",
    "kTSTUk.kTTk.k.",
    ".kTTk.kTSSSTk.",
    "...kd.kSSTASk.",
    "....kdkSkkEkk.",
    "....kdkEEEEEk.",
    "...kEXaaaXaEk.",
    "...kEXaAAaXEk.",
    "...kbBXXXXBbk.",
    "...kbBBBBBBbk.",
    "...kbBddBbbk..",
    "...kbBBBBbk...",
    "...kBbk.kBbk..",
    "...kbbk.kbbk..",
    "...kkk..kkk...",
    "..............",
]
DWARF_SMITH_DOWN = [
    "....k.kTTk.k..",
    "...kTkTSSSTk..",
    "...kSSTAAASk..",
    "....kSkkEkkSk.",
    "....kEEEEEEk..",
    "...kEXaaaXaEk.",
    "...kEXaAAaXEk.",
    "...kbBXXXXBbk.",
    "...kbBBBBBBbdk",
    "...kbBddBbbdkk",
    "...kbBbbBbkTTT",
    "...kbBBBBbkTST",
    "...kBbk.kBbkTT",
    "...kbbk.kbbk..",
    "...kkk..kkk...",
    "..............",
]

DWARF_GUARD_A = [
    "...k.kSSk.k...",
    "..kRkSTTTSk...",
    "..kSSTTXTSk...",
    "...kSkkEkkSk..",
    "...kEEEEEEk...",
    "..kEaaaaaaEk..",
    ".kSTXaAAaXTSk.",
    "kSTUXBBBBXUTSk",
    "kSTUXaAAaXUTSk",
    "kSSTXaXXaXTSk.",
    ".kSSkbBBbkSSk.",
    "..kkbBBBBbkk..",
    "...kBbk.kBbk..",
    "...kbbk.kbbk..",
    "...kkk..kkk...",
    "..............",
]
DWARF_GUARD_B = [
    "...k.kSSk.k...",
    "..kRkSTTTSk...",
    "..kSSTTXTSk...",
    "...kSkkEkkSk..",
    "...kEEEEEEk...",
    "..kEaaaaaaEk..",
    ".kSTXaAAaXTSk.",
    "kSTUXBBBBXUTSk",
    "kSTUXaAAaXUTSk",
    "kSSTXaXXaXTSk.",
    ".kSSkbBBbkSSk.",
    "..kkbBBBBbkk..",
    "....kBbbBk....",
    "...kbbk.kbbk..",
    "...kkk..kkk...",
    "..............",
]

MAGMA_A = [
    "....kXXk.....",
    "..kXaaaaXk...",
    ".kXaAwwAaXk..",
    "kXrakkkkarXk.",
    "kXXaAwAwAaXk.",
    "kRXXaaaaXXRk.",
    "kRrXXXXXXrRk.",
    "kRrrRRRRrrRk.",
    "krrkRRRRkrrk.",
    ".kk..kk..kk..",
    ".............",
]
MAGMA_B = [
    ".....kk......",
    "...kXaaXk....",
    ".kXaawwaaXk..",
    "kXraAkkkAaXk.",
    "kXXaAwAwAaXk.",
    "kRXXaaaaXXRk.",
    "kRrrXXXXrrRk.",
    "kRrRRRRRRrRk.",
    ".kk.kkkk.kk..",
    ".............",
    ".............",
]

ELF_ARCHER_A = [
    ".....kjjk.....",
    "....kLeELk....",
    "...kLEeeELk...",
    "..kkEEkkEEkk..",
    "...kEEEEEEk...",
    "...kEfFFfEk...",
    "..kFfLFFLfFk..",
    ".kdkFffffFkd..",
    "kdk.kffffkdk..",
    "kd..kFLLFk.d..",
    "kd..kGFFGk.k..",
    ".k..kGffGk....",
    "....kG..Gk....",
    "....kb..bk....",
    "....kB..Bk....",
    "....kk..kk....",
    "..............",
    "..............",
]
ELF_ARCHER_B = [
    ".....kjjk.....",
    "....kLeELk....",
    "...kLEeeELk...",
    "..kkEEkkEEkk..",
    "...kEEEEEEk...",
    "...kEfFFfEk...",
    "..kFfLFFLfFk..",
    ".kdkFffffFkd..",
    "kdk.kffffkdk..",
    "kd..kFLLFk.d..",
    "kd..kGFFGk.k..",
    ".k..kGffGk....",
    ".....kGGk.....",
    "....kbk.kbk...",
    "....kBk.kBk...",
    "....kk...kk...",
    "..............",
    "..............",
]
ELF_ARCHER_SHOOT = [
    ".....kjjk.....",
    "....kLeELk....",
    "...kLEeeELk...",
    "..kkEEkkEEkk..",
    "...kEEEEEEk...",
    "...kEfFFfEk.k.",
    ".kFffLFFLfFkd.",
    "kGLffFFFFfjjd.",
    ".kG.kffffkjjd.",
    "....kFLLFk.kd.",
    "....kGFFGk..k.",
    "....kGffGk....",
    "....kG..Gk....",
    "....kb..bk....",
    "....kB..Bk....",
    "....kk..kk....",
    "..............",
    "..............",
]

ELF_DRUID_A = [
    ".....kLLk.....",
    "....k3223k....",
    "...k3LjjL3k...",
    "..kkEEkkEEkk..",
    "...kEEEEEEk.k.",
    "...k2YYYY2kYk.",
    "..k32yYYy2kdk.",
    "..k32yccy2kdk.",
    "..k22CCCC2kdk.",
    "..k32yyyy2kdk.",
    "..k32YYYY2kdk.",
    "..k22yYYy2kdk.",
    "..k32CCCC2kdk.",
    "..k2222222kdk.",
    "...k32..23kdk.",
    "...kk....kk...",
    "..............",
    "..............",
]
ELF_DRUID_CAST = [
    "...........kY.",
    ".....kLLk.kYwk",
    "....k3223k.kY.",
    "...k3LjjL3kdk.",
    "..kkEEkkEEkdk.",
    "...kEEEEEEkdk.",
    "..k22YYYY2kdk.",
    "..k32yYYy2kdk.",
    "..k32yccy2kdk.",
    "..k22CCCC2kdk.",
    "..k32yyyy2kdk.",
    "..k32YYYY2kdk.",
    "..k22yYYy2kdk.",
    "..k32CCCC2kdk.",
    "..k2222222kdk.",
    "...k32..23k...",
    "...kk....kk...",
    "..............",
]

GOBLIN_A = [
    ".............",
    "k...k555k...k",
    "k55k56665k55k",
    ".kk5kAAk5kk..",
    "...k55555k...",
    "..k4566654k..",
    ".k74544454k..",
    "k7d4455544k..",
    "k7d.k777k.k..",
    "k7..k5.5k....",
    "k...k4.4k....",
    "....kk.kk....",
    ".............",
    ".............",
]
GOBLIN_B = [
    ".............",
    "k...k555k...k",
    "k55k56665k55k",
    ".kk5kAAk5kk..",
    "...k55555k...",
    "..k4566654k..",
    ".k74544454k..",
    "k7d4455544k..",
    "k7d.k777k.k..",
    "k7...k5k.....",
    "k...k4.k4k...",
    "....kk..kk...",
    ".............",
    ".............",
]

HERO_A = [
    ".....kAAk......",
    "....kAeeAk.....",
    "...kAeEAeAk..k.",
    "...kEEkkEEk.k2k",
    "...kEEEEEEk.k3k",
    "..kRkJ11JkRkk3k",
    ".kRrkJAAJkRRk3k",
    "kRrrkJJJJkRkAk.",
    "kRRrk1UU1kRkdk.",
    ".kRkJ1ZZ1JkRk..",
    ".kR.kJZZJk.k...",
    "..k.kZ..Zk.....",
    "....kb..bk.....",
    "....kB..Bk.....",
    "....kk..kk.....",
    "...............",
    "...............",
    "...............",
]
HERO_B = [
    ".....kAAk......",
    "....kAeeAk.....",
    "...kAeEAeAk..k.",
    "...kEEkkEEk.k2k",
    "...kEEEEEEk.k3k",
    "..kRkJ11JkRkk3k",
    ".kRrkJAAJkRRk3k",
    "kRrrkJJJJkRkAk.",
    "kRRrk1UU1kRkdk.",
    ".kRkJ1ZZ1JkRk..",
    ".kR.kJZZJk.k...",
    "..k..kZZk......",
    "....kbk.kbk....",
    "....kBk.kBk....",
    "....kk...kk....",
    "...............",
    "...............",
    "...............",
]
HERO_BEAM = [
    "......kAAk..k..",
    ".....kAeeAkkwk.",
    "....kAeEAekAwk.",
    "....kEEkkEkAwk.",
    "....kEEEEEkAwk.",
    "..kRkJ11JkkAwk.",
    ".kRrkJAAJkkwwk.",
    "kRrrkJJJJkkAk..",
    "kRRrk1UU1k.dk..",
    ".kRkJ1ZZ1Jk....",
    "..k.kJZZJk.....",
    "....kZ..Zk.....",
    "....kb..bk.....",
    "....kB..Bk.....",
    "....kk..kk.....",
    "...............",
    "...............",
    "...............",
]

CLERIC_A = [
    "....kAAAAk....",
    "...kA3333Ak...",
    "...k332233k...",
    "...kEEkkEEk...",
    "...kEEEEEEk.k.",
    "..k32AA232kAk.",
    "..k3222232kwk.",
    "..k2A333A2kdk.",
    "..k32AA232kdk.",
    "..k3222232kdk.",
    "..k2333332kdk.",
    "..k32AAAA2kdk.",
    "..k2222222kdk.",
    "...k32..23k...",
    "...kk....kk...",
    "..............",
    "..............",
]
CLERIC_CAST = [
    "...........kA.",
    "....kAAAAkkAwk",
    "...kA3333AkAwk",
    "...k332233kkAk",
    "...kEEkkEEkdk.",
    "...kEEEEEEkdk.",
    "..k32AA232kdk.",
    "..k3222232kdk.",
    "..k2A333A2kdk.",
    "..k32AA232kdk.",
    "..k3222232kdk.",
    "..k2333332kdk.",
    "..k32AAAA2kdk.",
    "..k2222222k...",
    "...k32..23k...",
    "...kk....kk...",
    "..............",
]

SKEL_A = [
    "....k3333k....",
    "...k388883k...",
    "...k8kQkQk8k..",
    "...k888888k...",
    "....k8k8k8k...",
    "..k..k888k.k..",
    ".k9k.k8k8k.k7k",
    "k99k.k888k.k7k",
    "k97k.k8k8k.k8k",
    ".kk..k999k..k.",
    ".....k8.8k....",
    ".....k9.9k....",
    ".....k8.8k....",
    ".....kk.kk....",
    "..............",
    "..............",
]
SKEL_B = [
    "....k3333k....",
    "...k388883k...",
    "...k8kQkQk8k..",
    "...k888888k...",
    "....k8k8k8k...",
    "..k..k888k.k..",
    ".k9k.k8k8k.k7k",
    "k99k.k888k.k7k",
    "k97k.k8k8k.k8k",
    ".kk..k999k..k.",
    "......k8k.....",
    ".....k9.k9k...",
    ".....k8..k8k..",
    ".....kk...kk..",
    "..............",
    "..............",
]

MER_GUARD_A = [
    ".....kYYk..k...",
    "....kyIIyk.kYk.",
    "...kIyNNyIk.y..",
    "...kINkkNIk.N..",
    "...kINNNNIk.N..",
    "..kCkIyyIkCkk..",
    ".kCIkIYYIkICN..",
    ".kCikIIIIkICN..",
    "..kCkCiiCkC.N..",
    "...kCiiiiC..N..",
    "...kCIIIIk..N..",
    "...kCcyycC..N..",
    "...kCi..iC..k..",
    "...kIc..cI.....",
    "...kk....kk....",
    "...............",
    "...............",
    "...............",
]
MER_GUARD_B = [
    ".....kYYk..k...",
    "....kyIIyk.kYk.",
    "...kIyNNyIk.y..",
    "...kINkkNIk.N..",
    "...kINNNNIk.N..",
    "..kCkIyyIkCkk..",
    ".kCIkIYYIkICN..",
    ".kCikIIIIkICN..",
    "..kCkCiiCkC.N..",
    "...kCiiiiC..N..",
    "...kCIIIIk..N..",
    "...kCcyycC..N..",
    "....kCiik...k..",
    "...kIc..cI.....",
    "...kk....kk....",
    "...............",
    "...............",
    "...............",
]

MER_SINGER_A = [
    "....kYYYYk....",
    "...kYyNNyYk...",
    "...kYNkkNYk...",
    "...kYNNNNYk...",
    "..kyIIYYIIyk..",
    "..kyIyyyyIyk..",
    "..kCiIIIIiCk..",
    "..kCiyyyyiCk..",
    "..kCiCCCCiCk..",
    "...kCiiiiCk...",
    "...kCIyyICk...",
    "...kCiiiCk....",
    "....kCIICk....",
    "...kcyyyCk....",
    "..kyYYykCkk...",
    "..kkkk..kk....",
    "..............",
]
MER_SINGER_SING = [
    "..kY.kYYYYk.kY",
    "..kykyNNyYkyk.",
    "...kYNkkNYk...",
    "...kYNNNNYk...",
    "..kyIIYYIIyk..",
    "..kyIyyyyIyk..",
    "..kCiIIIIiCk..",
    "..kCiyyyyiCk..",
    "..kCiCCCCiCk..",
    "...kCiiiiCk...",
    "...kCIyyICk...",
    "...kCiiiCk....",
    "....kCIICk....",
    "...kcyyyCk....",
    "..kyYYykCkk...",
    "..kkkk..kk....",
    "..............",
]

JELLY_A = [
    "....kkkkk....",
    "..kkVpppVkk..",
    ".kVPzzzzzPVk.",
    "kVPpPPPPPpPVk",
    "kVpPhkPkPhPVk",
    "kVVpPPPPPpVVk",
    ".kVVvvvvvVVk.",
    "..kpkVkpkVk..",
    "..kpkVk.kpk..",
    "..kp.k..kp...",
    "...k.k...k...",
    ".............",
    ".............",
    ".............",
]
JELLY_B = [
    ".............",
    "...kkkkkkk...",
    ".kkVpppppVkk.",
    "kVPzzzzzzzPVk",
    "kVpPhkPkPhPVk",
    "kVVpPPPPPpVVk",
    ".kVVvvvvvVVk.",
    ".kpk.kpk.kpk.",
    ".kp..kpk..kp.",
    "kpk...k...kpk",
    "k.....k.....k",
    ".............",
    ".............",
    ".............",
]

CHRONICLER = [
    "....kBBBk....",
    "...kBdddBk...",
    "..kBBBBBBBk..",
    "...kEkkEk....",
    "...kEEEEEk...",
    "..kBdAAAdBk..",
    "..kbBdddBbk..",
    "..kBBbBbBBk..",
    "..kB33233Bk..",
    "..kbBdddBbk..",
    "...kB...Bk...",
    "...kb...bk...",
    "...kk...kk...",
    ".............",
    ".............",
]

FAIRY_A = ["k.k.k.k", "kjLjLj.", ".kLLjk.", ".kjwjk.", ".kLLjk.", "kj..jk.", ".k..k.."]
FAIRY_B = [".......", ".k...k.", "kjLkjLk", ".kjwjk.", ".kLLjk.", "..k.k..", "......."]
SPIRIT_MSG_A = ["k.k.k.k", "kwAwAw.", ".kAAwk.", ".kwwyk.", ".kAAwk.", "kw..wk.", ".k..k.."]
SPIRIT_MSG_B = [".......", ".k...k.", "kwAkwAk", ".kwwyk.", ".kAAwk.", "..k.k..", "......."]
WISP_THUNDER = ["...k...", "..kAk..", ".kAwAk.", "kAwwAwk", ".kAwAk.", "..kAk..", "...k..."]
BUBBLE_WISP = ["..kkk..", ".kYYyk.", "kYwyyy.", "kyyyIk.", ".kIIk..", "..kk..."]

BUB_EXCL = [".kkkkkkk.", "kw3wQw3wk", "kw3wQw3wk", "kw3wQw3wk", "kw3w3w3wk", "kw3wQw3wk", ".kkk3kk..", "...kk...."]
BUB_SWORD = [".kkkkkkk.", "k3332A33k", "k332A333k", "k32A3333k", "k3AA3333k", "k3d33333k", ".kkk3kk..", "...kk...."]
BUB_MUSIC = [".kkkkkkk.", "k333yYY3k", "k333y333k", "k333y333k", "k3yyy3y3k", "k3yy3yy3k", ".kkk3kk..", "...kk...."]
BUB_STAR = [".kkkkkkk.", "k333A333k", "k3AAwAA3k", "k33AwA33k", "k3A3.3A3k", ".kkk3kk..", "...kk...."]
BUB_HEART = [".kkkkkkk.", "k3QhQhQ3k", "kQQQQQQQk", "k3QQQQQ3k", "k33QQQ33k", "k333Q333k", ".kkk3kk..", "...kk...."]
BUB_SPARK = [".kkkkkkk.", "k33YPP33k", "k3YPwPY3k", "k33YPP33k", "k3PP33Y3k", ".kkk3kk..", "...kk...."]

# --- SLEEK PIXEL-ART BATTLE AND FAREWELL VFX SPRITES ---
HERO_JUMP_SLASH = [
    ".......kwA......",
    "......kwAAk.....",
    ".....kwAAk......",
    "....kwAAkAAk....",
    "...kwAAkAeeAk...",
    "..kRwkAeEAeAk...",
    ".kRrkkEEkkEEk...",
    "kRrrkJEEEEEEk...",
    "kRRrkJ11AA1Jk...",
    ".kRrkJJJJJJk....",
    "..kRk1UZZU1k....",
    "...kkJZZZZJk....",
    "....kZ....Zk....",
    "...kbk....kbk...",
    "...kkk....kkk...",
    "................",
]

VFX_WATER_DOME = [
    "...........Y..Y....Y..Y...............",
    ".............YYyyyyYY.................",
    ".........yyYYwwwwwwwwYYyy.............",
    "......yyYwwyyyyyyyyyyyywwYyy..........",
    "....yYwwyyIIIyyyyyyyyIIIyywwYy........",
    "...YwyIIiiiiiIIIIIIIIiiiiiIIywY.......",
    "..YwyIiiCCCCiiiiiiiiiCCCCiiIywY.......",
    ".YwyIiiC....CCiiiiiiCC....CiiIywY.....",
    ".YwIiiC....................CiiIwY.....",
    "YwIiiC......................CiiIwY....",
    "YwIii........................iiIwY....",
    "YwIi..........................iIwY....",
    "Ywyi..........................iywY....",
    "Ywy............................ywY....",
    "yI..............................Iy....",
    "i................................i....",
]

VFX_DRAGON_BREATH = [
    "..........kQhhQk............",
    ".........kQhwwhQk...........",
    "........kPQhwwhQPk..........",
    ".......kPQhhwwhhQPk.........",
    "......kVPQhwwwwhQPVk........",
    ".....kVPQhhwwwwhhQPVk.......",
    "....kVVpQhwwzzwwhQpVVk......",
    "...kVVpQhhwzzzzwhhQpVVk.....",
    "..kVpPQhhwzzwwzzwhhQPpVk....",
    ".kVpPQQhwzzwwwwzzwhQQPpVk...",
    "kVpPQhhwzzww..wwzzwhhQPpVk..",
    ".kPQhhwzzw......wzzwhhQPk...",
    "..kQhhzzw........wzzhhQk....",
    "...kQhzw..kQ..Qk..wzhQk.....",
    "....kQ....h....h....Qk......",
    "..........w....w............",
]

VFX_CRESCENT_SLASH = [
    "A.........................A.",
    ".wA.....................Aw..",
    "..wwA.................Aww...",
    "...AwwA.............AwwA....",
    "....AAwwA.........AwwAA.....",
    ".....AAwwwA.....AwwwAA......",
    "......AAwwwA...AwwwAA.......",
    ".......AAwwwA.AwwwAA........",
    "........AAwwwAwwwAA.........",
    ".........AAwwwwwAA..........",
    "..........AAwwwAA...........",
    "...........AwwA.............",
    "..........AAwwwAA...........",
    ".........AAwwwwwAA..........",
    "........AAwwwAwwwAA.........",
    ".......AAwwwA.AwwwAA........",
    "......AAwwwA...AwwwAA.......",
    ".....AAwwwA.....AwwwAA......",
    "....AAwwA.........AwwAA.....",
    "...AwwA.............AwwA....",
    "..wwA.................Aww...",
    ".wA.....................Aw..",
    "A.........................A.",
]

VFX_FIRE_WAVE = [
    ".......w........",
    "......wAw.......",
    ".....wAAw...A...",
    "....XAAAw..Aw...",
    "...XAAwwAXAAw...",
    "..xXAAwwAAXX....",
    "..xXAAAwwwXX....",
    ".RxXXAAwwwXXx...",
    ".RxxXAAwwwXxx...",
    "rRxXXAAwwXXxR...",
    "rRxxXAAwwXxxRr..",
    "rRxxXXAAAXXxRr..",
    ".rRxxXXXXXxxRr..",
    "..rRxxxXXxxxRr..",
    "...rRRxxxxRRr...",
    "....rrRRRRrr....",
]

VFX_SPIRIT_ARROW = [
    "..L.......j.",
    ".LL......jj.",
    "jLLlllllLjjw",
    ".LL......jj.",
    "..L.......j.",
]

VFX_IMPACT_STAR = [
    ".....w.....",
    ".A...w...A.",
    "..A.AwA.A..",
    "...AAwAA...",
    "..AAwwwAA..",
    "wwAwwwwwAww",
    "..AAwwwAA..",
    "...AAwAA...",
    "..A.AwA.A..",
    ".A...w...A.",
    ".....w.....",
]

VFX_IMPACT_CYAN = [
    ".....Y.....",
    ".y...Y...y.",
    "..y.yYy.y..",
    "...yyYyy...",
    "..yyYYYyy..",
    "YYyYYYYYyYY",
    "..yyYYYyy..",
    "...yyYyy...",
    "..y.yYy.y..",
    ".y...Y...y.",
    ".....Y.....",
]

VFX_BLESS_RING_FIRE = [
    "....aAAAa.........",
    "..XAAwwwAAX.......",
    ".Xa.......aX......",
    "X...........X.....",
    ".Xa.......aX......",
    "..XAAwwwAAX.......",
    "....aAAAa.........",
]
VFX_BLESS_RING_FOREST = [
    "....lLLLl.........",
    "..FLLjjjLLF.......",
    ".Fl.......lF......",
    "F...........F.....",
    ".Fl.......lF......",
    "..FLLjjjLLF.......",
    "....lLLLl.........",
]
VFX_BLESS_RING_THUNDER = [
    "....aAAAa.........",
    "..AAAwwwAAA.......",
    ".Aa.......aA......",
    "A...........A.....",
    ".Aa.......aA......",
    "..AAAwwwAAA.......",
    "....aAAAa.........",
]
VFX_BLESS_RING_WATER = [
    "....yYYYy.........",
    "..IYYwwwYYI.......",
    ".Iy.......yI......",
    "I...........I.....",
    ".Iy.......yI......",
    "..IYYwwwYYI.......",
    "....yYYYy.........",
]

PINE_TREE = [
    ".....kg.....",
    "....kgGk....",
    "...kgFGgk...",
    "....kgGk....",
    "...kGFfGk...",
    "..kgFfFFgk..",
    "...kGffGk...",
    "..kGFfFFGk..",
    ".kgFfFlFFgk.",
    "kgGffFFffGgk",
    "..kkGggGkk..",
    "....kbBk....",
    "....kbbk....",
]

DEAD_TREE = [
    ".k......k..",
    "..k.kk.k...",
    "..kbBBbk...",
    "...kBBk.k..",
    "...kbBk.k..",
    ".k.kbBk.k..",
    "..kkbBkk...",
    "...kBBk....",
    "...kbBk....",
    "..kbBBbk...",
    "..kk..kk...",
]

THORN_BRAMBLE = [
    "..k..k..k...",
    ".kvkkVkkpk..",
    "kvVokVpkvVk.",
    "kVVppvVpVVk.",
    ".kkvvkkvvkk.",
]

WORLD_TREE_CANOPY = [
    "....................kkkkkkkkkkkkkk....................",
    "...............kkkkkggggGGGGGGGGggkkkkk...............",
    "...........kkkgggGGffffFFFFFFffFFFFGGgggkkk...........",
    "........kkggGGfffFllLLLLjjLLllLLLLlFFffGGggkk.........",
    "......kggGffFFllLLjjjLLLjjLLLLjjjLLllFFFffGGgk........",
    ".....kgGffFlLLLjLLlFFfLLllLLFFfLLlLjLLLflFFfGgk.......",
    "....kgGfFllLLljlFFffFllLLLllFffFFlljLLllFFffFGgk......",
    "...kgGfFlLLlFfFFfGgfFlljjjllFfgGffFFflLLlFFfGfGgk.....",
    "..kgGfFllLLfFFGgGGfFlLLjjjLLlFfGGgFFfLLllFFfFGfGgk....",
    ".kgGfFlLLlFffGggfFFllLLLlLLllFFfggGfFlLLlFFffFGfGgk...",
    ".kgGfFLlLFffGgGGfFllLLljjjLLllFfGGgFFfLlLFffGfgfGgk...",
    "kgGfFllLFffgGGffFllLLllFFllLLllFffGGgffFLllFFgGgFGgk..",
    "kgGffFLlFfgGGfFFllLLfFGggGFfLLllFFfGGgfFlLFffgGgfGgk..",
    "kgGffFllFfgGfFFlLLlFfgG..GgFfLlLLFFfGgfFllFffgGgfGgk..",
    ".kgGffFFffgGfFlLLlFfGg....gGFfLlLLfFGgffFFffgGGfGgk...",
    ".kgGgffFFfGGffFLlFfGg..bb..gGFfLlFffGGfFFffgGGfGgk....",
    "..kgGggfFFgGGffFFfgG..bBBb..GgffFFffGGfFFfggGGggk.....",
    "...kkggGGgggGggffGg..bBddBb..gGffggGgggGGggkk.........",
    ".....kkkggggGggggG..kBBddBBk..GggggGggggkkk...........",
    ".........kkkkkkkk...kBddddBk...kkkkkkkk...............",
    "....................kBdbbBBk..........................",
    "....................kbBkkBbk..........................",
    "...................kbBkkkkBbk.........................",
    "...................kBbkkkkbBk.........................",
    "..................kbBkkYYkkBbk........................",
    "..................kBBkYwwYkBBk........................",
    ".................kbBkkYwwYkkBbk.......................",
    "................kbBBkYYwwYYkBBbk......................",
    "..............kkbBddBkkkkkkBddBbk.....................",
    ".............kbBddBBbBkkkkBbBBddBbk...................",
    "...........kkbBBbBBk.kBddBk.kBBbBBbkk.................",
    "..........kbbbk.kkk..kk..kk..kkk.kbbbk................",
]

THUNDER_TOWER = [
    ".........kAAk.........",
    "........kAwwAk........",
    ".........kAAk.........",
    "........kkyykk........",
    ".......kCyYYyCk.......",
    "........kkyykk........",
    ".......kdDDDDdk.......",
    "......kBddddBBdk......",
    ".......kSSSSSSk.......",
    ".......kStTUtSk.......",
    "......kkyyyyyykk......",
    "......kCyYYYYyCk......",
    ".......kStTUtSk.......",
    "......kSsttttsSk......",
    "......kStTUtSTSk......",
    ".....kBddddddddBk.....",
    ".....kSstTTTTtsSk.....",
    ".....kStTkyyktTSk.....",
    ".....kSsSkYYkSsSk.....",
    "....kStTSkyyktSTSk....",
    "....kSsStTssTtSsSk....",
    "....kSstTTTTTTtsSk....",
    "...kStTsSkkkkSsTtSk...",
    "...kSsStSkKKkStSsSk...",
    "...kSstTSkKKkSTtsSk...",
    "..kSstTTSkKKkSTTTsSk..",
    "..kssssssssssssssssk..",
    ".kkkkkkkkkkkkkkkkkkkk.",
]

WAR_TENT = [
    "..........kA..........",
    ".........kAAk.........",
    "........kJ11Jk........",
    ".......kJJ11JJk.......",
    "......kZJJAAJJZk......",
    ".....kZZJ1111JZZk.....",
    "....kZZJJJkkJJJZZk....",
    "...kZZJJJkkkkJJJZZk...",
    "..kZZJJJkkAAkkJJJZZk..",
    ".kZZJJkkKkkkkKkkJJZZk.",
    "kZZbbkkKKKKKKKKkkbbZZk",
    "kkkkkkkkkkkkkkkkkkkkkk",
]

ANVIL = [
    "..kkkkkkkkk..",
    "kSTTTTTTTTTUk",
    ".kSSSSSSSSSk.",
    "...kSsssSk...",
    "...ksssssk...",
    "..kSsssssSk..",
    ".kkkkkkkkkkk.",
]

SEAL_BRAZIER = [
    ".kk....kk.",
    "kSTTTTTTSk",
    ".kSssssSk.",
    "..kSssSk..",
    "..kssssk..",
    ".kSssssSk.",
    ".kkkkkkkk.",
]


def animated_flame(x: int, y: int, c_inner: str = "#fff3c9", c_mid: str = "#f7cb5e", c_out: str = "#f06d2e") -> str:
    fa = rect(x + 1, y - 2, 1, 2, c_inner) + rect(x, y, 3, 2, c_mid) + rect(x - 1, y + 1, 5, 2, c_out)
    fb = rect(x, y - 3, 1, 2, c_mid) + rect(x + 2, y - 2, 1, 2, c_inner) + rect(x - 1, y, 5, 2, c_mid) + rect(x, y + 1, 3, 2, c_out)
    return group(fa, cls="flick-a") + group(fb, cls="flick-b")


def npc_walk_pair(
    fa: Sequence[str],
    fb: Sequence[str],
    pal: Dict[str, str],
    face_l_cls: str,
    face_r_cls: str,
    w: int = 14,
    h: int = 16,
    canvas: Optional[PixelCanvas] = None,
    preview_ox: int = 0,
    preview_oy: int = 0,
    preview_face_r: bool = True,
    shadow_col: str = "#06070c",
    shadow_op: float = 0.5,
) -> str:
    if canvas is not None:
        canvas.fill_rect(preview_ox + 2, preview_oy + h - 3, w - 4, 2, shadow_col, shadow_op)
        canvas.blit_grid(fa, pal, preview_ox, preview_oy, flip_x=(not preview_face_r))
    sh = rect(2, h - 3, w - 4, 2, shadow_col, shadow_op)
    r_g = group(group(pixel_paths(fa, pal), cls="walk-a") + group(pixel_paths(fb, pal), cls="walk-b"), cls=face_r_cls)
    l_g = group(group(pixel_paths(fa, pal, flip_x=True), cls="walk-a") + group(pixel_paths(fb, pal, flip_x=True), cls="walk-b"), cls=face_l_cls)
    return sh + r_g + l_g


# ---------------------------------------------------------------------------
# 1. Symmetrical Logo SVG (32x32) — Obsidian Dragon & 4 Elemental Gems
# ---------------------------------------------------------------------------

def build_logo(preview_path: Optional[Path] = None) -> str:
    pal = {
        ".": "",
        "k": "#08090f", "o": "#171826", "O": "#2b2640", "u": "#4b416b",
        "y": "#d98a3c", "Y": "#f2c46d", "w": "#fff3c9",
        "X": "#f06d2e", "a": "#f7cb5e",
        "f": "#39825c", "l": "#58b073", "L": "#8ce09b",
        "i": "#256e8f", "c": "#70d6eb", "C": "#c2f7ff",
        "Q": "#d92b4c", "h": "#ff617a",
        "p": "#9f6be0", "P": "#c58cf2",
    }
    grid = [
        "................................",
        "................................",
        "................................",
        "......kkkkkkkkkkkkkkkkkkkk......",
        ".....kyYYYYYYYYYYYYYYYYYYyk.....",
        "....kYooooooooooooooooooooYk....",
        "....kYoXXooooooooooooooLLoYk....",
        "....kYoXaaXooooooooooofLLoYk....",
        "....kYooXXoooookkkoooooffoYk....",
        "....kYooooooookOuuOkooooooYk....",
        "....kYoookkkooOuhhuOookkkoYk....",
        "....kYokOupOkoOQwwQOkoOupkYk....",
        "....kYokOuppOoOOOOOOoOppukYk....",
        "....kYoOupPOooOuuOOooOPpukYk....",
        "....kYoOuOOoooOPpPOoooOOukYk....",
        "....kYooOooooookOkoooooOooYk....",
        "....kYoooooooooOuuOoooooooYk....",
        "....kYooaAaooooOOOOoooocCoYk....",
        ".....kYoAwaooooOOOOoooiccoYk....",
        ".....kYoaAaooooOuuOooooicoYk....",
        "......kYoooooooOOOOooooooYk.....",
        ".......kYoooooOOppOOooooYk......",
        "........kYoooOopPPpooooYk.......",
        ".........kYoooooooooooYk........",
        "..........kYoooYwwYooYk.........",
        "...........kYoooYYooYk..........",
        "............kYooooooYk..........",
        ".............kYyyyyYk...........",
        "..............kkkkkk............",
        "................................",
        "................................",
        "................................",
    ]
    canvas = PixelCanvas(32, 32, "#0d0f17") if preview_path else None
    body = pixel_paths(grid, pal, canvas=canvas)
    if canvas and preview_path:
        canvas.save_png(preview_path, scale=6)
    return wrap_svg("0 0 32 32", "xMidYMid meet", "", body)


# ---------------------------------------------------------------------------
# 2. HOME MAP SVG (480x270) — Organic Interconnected 4-Elemental World
# ---------------------------------------------------------------------------

def build_home_map(preview_path: Optional[Path] = None, light_mode: bool = False) -> str:
    rng = random.Random(2026)
    pal = PAL_LIGHT if light_mode else PAL
    cmap = COLOR_MAP_LIGHT if light_mode else None
    base_bg = "#f5f0e4" if light_mode else "#0d0f17"
    sh_col = "#5e5345" if light_mode else "#06070c"
    sh_op = 0.30 if light_mode else 0.50
    canvas = PixelCanvas(480, 270, base_bg) if preview_path else None
    bg = RectBatch(canvas, color_map=cmap)

    # ===== 1. SKY, ECLIPSE MOON & DISTANT MOUNTAIN RANGE =====
    bg.add(0, 0, 480, 270, "#0d0f17")
    bg.add(0, 0, 480, 22, "#080b14")
    bg.add(0, 14, 480, 12, "#0f1424")
    if light_mode:
        # Fluffy sunlit pixel clouds across the azure sky
        for cx, cy, cw in [(42, 6, 26), (118, 9, 32), (176, 5, 22), (318, 7, 28), (386, 5, 34), (446, 10, 20)]:
            bg.ellipse(cx, cy, cw // 2, 3, "#ffffff", 0.92)
            bg.ellipse(cx - 5, cy - 2, max(3, cw // 4), 2, "#ffffff", 0.95)
            bg.add(cx - cw // 2 + 2, cy + 2, cw - 4, 1, "#dcebf5", 0.85)
        # Radiant daylight sun ring partially eclipsed over the dark Dragon Spire
        bg.ellipse(240, 11, 15, 9, "#ffe285", 0.45)
        bg.ellipse(240, 11, 10, 7, "#ffcf4d", 0.90)
    else:
        for _ in range(48):
            bg.add(rng.randint(4, 475), rng.randint(1, 14), 1, 1, rng.choice(["#7e88a6", "#c7e2f2", "#f2c46d"]), 0.6)
    # Eclipse Moon framed inside y=2..18
    bg.ellipse(240, 11, 12, 8, "#7a142d", 0.35)
    bg.ellipse(240, 11, 8, 6, "#d92b4c", 0.5)
    bg.ellipse(240, 11, 6, 4, "#090b12")
    bg.add(233, 7, 2, 1, "#ff617a", 0.9)
    bg.add(246, 13, 2, 1, "#ff617a", 0.9)
    # Jagged mountain silhouettes along horizon
    for mx in range(0, 480, 14):
        mh = 5 + ((mx * 17) % 10)
        bg.add(mx, 24 - mh, 16, mh, "#111626")
        bg.add(mx + 3, 22 - mh, 9, 3, "#182038")

    # ===== 2. ORGANIC CONTINENT BASE & LAYERED BIOMES =====
    bg.add(0, 22, 480, 144, "#121622")
    # Fire Caldera (organic volcanic plateau)
    bg.ellipse(86, 54, 78, 36, "#1f1214", jitter=rng)
    bg.ellipse(88, 54, 68, 30, "#291618", jitter=rng)
    bg.ellipse(90, 56, 54, 23, "#331b1b", jitter=rng)
    add_noise(bg, rng, 20, 28, 152, 80, 65, ["#42211d", "#211214", "#542a20"])

    # Obsidian Dragon Spire Plateau
    bg.ellipse(240, 52, 68, 32, "#171324", jitter=rng)
    bg.ellipse(240, 52, 54, 26, "#201833", jitter=rng)
    add_noise(bg, rng, 186, 26, 294, 76, 48, ["#2e2247", "#14101f", "#381c2c"])

    # Elderwood Canopy / Forest (organic lush clearing)
    bg.ellipse(394, 54, 78, 36, "#0e1f1c", jitter=rng)
    bg.ellipse(392, 54, 68, 30, "#132b26", jitter=rng)
    bg.ellipse(388, 54, 54, 23, "#1b3d33", jitter=rng)
    add_noise(bg, rng, 326, 26, 456, 82, 80, ["#244d3e", "#0f241f", "#30664d"])

    # Stormspire Highland / Thunder & Hero (organic slate cliff)
    bg.ellipse(98, 126, 86, 36, "#161a29", jitter=rng)
    bg.ellipse(100, 126, 74, 30, "#1e2438", jitter=rng)
    bg.ellipse(102, 126, 58, 22, "#262e47", jitter=rng)
    add_noise(bg, rng, 24, 98, 174, 154, 70, ["#313b59", "#1a1f30", "#3d496e"])

    # Shattered Seal Plaza (center stepped stone valley)
    bg.ellipse(240, 122, 46, 30, "#1a1e2e", jitter=rng)
    bg.ellipse(240, 122, 34, 22, "#24293d")
    bg.ellipse(240, 122, 24, 16, "#313854")
    bg.ellipse(240, 122, 15, 10, "#212538")
    # 4 corner elemental inlay runes on plaza mosaic
    bg.add(226, 113, 3, 2, "#f06d2e")
    bg.add(251, 113, 3, 2, "#58b073")
    bg.add(226, 129, 3, 2, "#f7cb5e")
    bg.add(251, 129, 3, 2, "#70d6eb")

    # Moonlake Sanctum / Water (organic shoreline)
    bg.ellipse(384, 126, 84, 35, "#102130", jitter=rng)
    bg.ellipse(384, 126, 72, 29, "#143047", jitter=rng)
    bg.ellipse(382, 128, 56, 22, "#194261", jitter=rng)
    add_noise(bg, rng, 314, 100, 452, 154, 48, ["#215678", "#0f2738", "#2d6e94"])

    # ===== 3. CONNECTING ROADS & 4 ELEMENTAL LEYLINES =====
    draw_cobble_road(bg, [(124, 128), (198, 124), (222, 122)])
    draw_cobble_road(bg, [(258, 122), (288, 124), (318, 124)])
    draw_cobble_road(bg, [(240, 102), (240, 74)])
    draw_leyline_conduit(bg, [(146, 62), (176, 56), (206, 54)], "#5c1f17", "#f06d2e", wide=True)
    draw_leyline_conduit(bg, [(334, 62), (304, 56), (274, 54)], "#163b2a", "#58b073", wide=True)
    draw_leyline_conduit(bg, [(170, 114), (202, 92), (222, 66)], "#4d3e17", "#f7cb5e", wide=True)
    draw_leyline_conduit(bg, [(310, 114), (278, 92), (258, 66)], "#143c4d", "#70d6eb", wide=True)

    # ===== 4. LOWER ABYSSAL CLIFFS, VINES & MISTY WATERFALLS =====
    bg.add(0, 162, 480, 7, "#2a3147")
    bg.add(0, 169, 480, 9, "#1a1f30")
    bg.add(0, 178, 480, 14, "#131724")
    bg.add(0, 192, 480, 22, "#0f121c")
    bg.add(0, 214, 480, 56, "#0d0f17")
    for cx in range(0, 480, 8):
        ch = 3 + ((cx * 11) % 8)
        bg.add(cx, 160, 7, ch, "#2d354f")
        bg.add(cx + 1, 160, 5, 1, "#4d5980")
        bg.add(cx + 2, 160 + ch, 4, 5, "#151926")
        if cx % 40 == 8:
            bg.add(cx + 3, 162, 1, 8 + (cx % 5), "#255743", 0.7)  # hanging moss vine
    # Cooling magma trickle from caldera cliff
    bg.add(78, 161, 4, 24, "#5c171b", 0.75)
    bg.add(79, 161, 2, 15, "#cf3f29", 0.65)
    # Twin plunging waterfalls turning to mist
    for wx in (348, 412):
        bg.add(wx, 154, 12, 30, "#256e8f", 0.65)
        bg.add(wx + 2, 154, 8, 24, "#3fa4c4", 0.55)
        bg.add(wx + 4, 154, 4, 16, "#c2f7ff", 0.45)
        bg.ellipse(wx + 6, 182, 14, 4, "#70d6eb", 0.14)
    for px in (110, 196, 276, 326):
        bg.add(px, 170, 11, 26, "#171c2b")
        bg.add(px + 1, 170, 9, 2, "#29334d")
    add_noise(bg, rng, 10, 170, 470, 214, 70, ["#151a29", "#1c2336"], w=3, h=1)

    # ===== 5. REALM ARCHITECTURE & ENVIRONMENTAL STORYTELLING =====
    # --- OBSIDIAN DRAGON SPIRE ---
    draw_pointed_spire(bg, 192, 72, 18, 52, "#161421", "#221e33", "#3a3552")
    draw_pointed_spire(bg, 288, 72, 18, 52, "#161421", "#221e33", "#3a3552")
    draw_pointed_spire(bg, 208, 74, 14, 40, "#191626", "#262238", "#423a5e")
    draw_pointed_spire(bg, 272, 74, 14, 40, "#191626", "#262238", "#423a5e")
    # Crimson slit windows on spires
    bg.add(191, 44, 2, 6, "#d92b4c", 0.7); bg.add(287, 44, 2, 6, "#d92b4c", 0.7)
    bg.add(207, 50, 2, 5, "#a55ee0", 0.6); bg.add(271, 50, 2, 5, "#a55ee0", 0.6)
    # Central throne dais + magma fissure
    bg.add(212, 46, 56, 28, "#171421")
    bg.add(216, 48, 48, 22, "#272238")
    bg.add(222, 50, 36, 16, "#362f4d")
    bg.add(216, 68, 48, 3, "#5c171b")
    bg.add(224, 69, 32, 1, "#d92b4c")
    # 4 Seal Sockets
    bg.add(204, 52, 5, 5, "#0d0f17"); bg.add(205, 53, 3, 3, "#5c1f17")
    bg.add(271, 52, 5, 5, "#0d0f17"); bg.add(272, 53, 3, 3, "#163b2a")
    bg.add(220, 64, 5, 5, "#0d0f17"); bg.add(221, 65, 3, 3, "#4d3e17")
    bg.add(255, 64, 5, 5, "#0d0f17"); bg.add(256, 65, 3, 3, "#143c4d")

    # --- FIRE: CINDERPEAK CALDERA & DWARVEN FORGE ---
    # Stepped volcanic cone + glowing crater + drifting smoke
    draw_pointed_spire(bg, 38, 36, 44, 28, "#211216", "#2e181c", "#422124")
    bg.ellipse(38, 10, 10, 3, "#cf3f29")
    bg.ellipse(38, 9, 6, 2, "#f7cb5e")
    bg.ellipse(44, 4, 5, 2, "#2b2a38", 0.55)
    # Organic rounded molten lava river
    for lx, ly, rx, ry in [(38, 28, 8, 5), (36, 38, 11, 6), (32, 50, 14, 7), (32, 62, 16, 6), (48, 70, 22, 6), (76, 76, 22, 5)]:
        bg.ellipse(lx, ly, rx, ry, "#9e2524")
        bg.ellipse(lx, ly, max(2, rx - 3), max(1, ry - 2), "#f06d2e")
        bg.ellipse(lx, ly, max(1, rx - 6), max(1, ry - 3), "#f7cb5e")
    # Jagged caldera boulders
    for bx, by in [(16, 46), (18, 66), (128, 74), (144, 40)]:
        bg.ellipse(bx, by, 6, 4, "#2d2530")
        bg.add(bx - 3, by - 2, 5, 2, "#4a3c4d")
    # Stone bridge over lava
    bg.add(48, 52, 22, 16, "#353d57")
    bg.add(50, 54, 18, 12, "#4e587a")
    bg.add(48, 51, 22, 2, "#6e799c")
    bg.add(48, 67, 22, 2, "#24293b")
    # Dwarven Forge Hall
    bg.add(80, 22, 54, 34, "#24293b")
    bg.add(84, 26, 46, 26, "#353d57")
    bg.add(88, 34, 38, 18, "#0d0f17")
    bg.add(92, 36, 30, 14, "#9e2524")
    bg.add(96, 40, 22, 10, "#f06d2e")
    bg.add(100, 44, 14, 6, "#f7cb5e")
    for px in (82, 98, 114, 128):
        bg.add(px, 24, 4, 32, "#4e587a")
        bg.add(px + 1, 24, 2, 32, "#6e799c")
    bg.add(80, 20, 54, 3, "#6e799c")
    # Hanging chains
    for chx in (92, 108, 122):
        bg.add(chx, 23, 1, 10, "#6e799c")
    # Weapon rack
    bg.add(122, 52, 2, 10, "#5c3926"); bg.add(128, 52, 2, 10, "#5c3926")
    bg.add(121, 54, 10, 2, "#855635")
    bg.add(124, 49, 1, 9, "#dfe6f2"); bg.add(127, 49, 1, 9, "#f7cb5e")
    anvil_svg = pixel_paths(ANVIL, pal, 99, 62, canvas=canvas)
    brazier_fire_svg = pixel_paths(SEAL_BRAZIER, pal, 141, 61, canvas=canvas)

    # --- FOREST: ELDERWOOD CANOPY ---
    # Surrounding pine trees & organic thorn brambles
    forest_props_svg: List[str] = []
    for tx, ty in [(324, 28), (338, 22), (350, 32), (426, 26), (442, 20), (332, 68)]:
        forest_props_svg.append(pixel_paths(PINE_TREE, pal, tx, ty, canvas=canvas))
    for bx, by in [(438, 36), (446, 48), (442, 62), (434, 72)]:
        forest_props_svg.append(pixel_paths(THORN_BRAMBLE, pal, bx, by, canvas=canvas))
    # Elven wooden walkway deck
    bg.add(334, 58, 92, 10, "#382218")
    for ex in range(336, 424, 5):
        bg.add(ex, 59, 4, 8, "#5c3926")
        bg.add(ex + 1, 59, 2, 1, "#855635")
    # Glowing mushrooms + moss flowers
    for mx, my in [(348, 72), (366, 76), (404, 74), (422, 72), (358, 38)]:
        bg.add(mx, my, 4, 2, "#70d6eb")
        bg.add(mx + 1, my - 1, 2, 1, "#c2f7ff")
        bg.add(mx + 1, my + 2, 2, 2, "#c7e2f2")
    brazier_forest_svg = pixel_paths(SEAL_BRAZIER, pal, 329, 61, canvas=canvas)
    world_tree_svg = pixel_paths(WORLD_TREE_CANOPY, pal, 368, 24, canvas=canvas)

    # --- THUNDER: STORMSPIRE HIGHLAND & HERO'S CAMP ---
    # Ruined knight stones + dead storm trees
    bg.add(18, 114, 16, 26, "#24293b"); bg.add(20, 108, 10, 8, "#353d57")
    bg.add(36, 122, 9, 18, "#24293b"); bg.add(20, 134, 26, 4, "#4e587a")
    bg.add(30, 130, 1, 5, "#dfe6f2"); bg.add(29, 131, 3, 1, "#f7cb5e")  # ancient sword in stone
    thunder_props_svg: List[str] = []
    for dx, dy in [(46, 98), (160, 128), (118, 140)]:
        thunder_props_svg.append(pixel_paths(DEAD_TREE, pal, dx, dy, canvas=canvas))
    # Vanguard banners
    for bx in (78, 132):
        bg.add(bx, 106, 2, 22, "#5c3926")
        bg.add(bx + 2, 108, 7, 10, "#22468a")
        bg.add(bx + 3, 110, 5, 6, "#3870c7")
        bg.add(bx + 4, 112, 3, 2, "#f7cb5e")
    # Expedition map table
    bg.add(84, 128, 16, 8, "#5c3926")
    bg.add(86, 129, 12, 5, "#d9b382")
    bg.add(88, 130, 8, 2, "#6ca4f2")
    brazier_thunder_svg = pixel_paths(SEAL_BRAZIER, pal, 165, 113, canvas=canvas)
    war_tent_svg = pixel_paths(WAR_TENT, pal, 88, 106, canvas=canvas)
    thunder_tower_svg = pixel_paths(THUNDER_TOWER, pal, 138, 92, canvas=canvas)

    # --- WATER: MOONLAKE SANCTUM ---
    # Terraced marble arc + glowing pool
    bg.ellipse(384, 130, 62, 22, "#0f2b3d", jitter=rng)
    bg.ellipse(384, 130, 54, 18, "#184661")
    bg.ellipse(382, 130, 42, 13, "#256e8f")
    # Organic shadowy Void pool corner
    bg.ellipse(428, 134, 16, 10, "#1c102e", 0.72)
    bg.add(314, 96, 140, 10, "#2a3548")
    bg.add(318, 98, 132, 6, "#5c7594")
    bg.add(322, 98, 124, 2, "#c7e2f2")
    for wx in (348, 412):
        bg.add(wx, 99, 12, 25, "#3fa4c4")
        bg.add(wx + 2, 99, 8, 25, "#70d6eb")
        bg.add(wx + 4, 99, 3, 25, "#c2f7ff")
        bg.ellipse(wx + 6, 123, 8, 2, "#c2f7ff", 0.85)
    # Marble aqueduct bridge
    bg.add(330, 120, 94, 10, "#5c7594")
    bg.add(332, 121, 90, 8, "#89adc7")
    bg.add(330, 119, 94, 2, "#c7e2f2")
    for px in range(334, 422, 16):
        bg.add(px, 128, 8, 9, "#3c4d66")
    # Lilypads & reeds
    for lx, ly in [(324, 138), (336, 142), (398, 144), (366, 138)]:
        bg.ellipse(lx, ly, 4, 2, "#39825c")
        bg.add(lx, ly - 1, 2, 1, "#ff9ea8")
    # Central Tide Crystal pedestal
    bg.add(376, 104, 14, 12, "#5c7594"); bg.add(378, 102, 10, 4, "#c7e2f2")
    bg.add(380, 92, 6, 11, "#70d6eb"); bg.add(382, 93, 2, 8, "#c2f7ff")
    brazier_water_svg = pixel_paths(SEAL_BRAZIER, pal, 305, 113, canvas=canvas)

    # --- CHRONICLER'S COVERED WAGON (Center Plaza) ---
    bg.add(210, 134, 20, 10, "#5c3926")
    bg.add(212, 127, 16, 8, "#d9b382")
    bg.add(214, 128, 12, 5, "#e8c4a0")
    bg.add(212, 143, 5, 4, "#382218"); bg.add(223, 143, 5, 4, "#382218")
    chronicler_svg = pixel_paths(CHRONICLER, pal, 244, 128, canvas=canvas)

    # ===== 6. ANIMATION CSS (strictly XML-safe: no unescaped &) =====
    css = """
@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
.flick-a { animation: fA 0.55s steps(1,end) infinite; }
.flick-b { animation: fB 0.55s steps(1,end) infinite; }
@keyframes fA { 0%,49%{opacity:1;} 50%,100%{opacity:0;} }
@keyframes fB { 0%,49%{opacity:0;} 50%,100%{opacity:1;} }
.walk-a { animation: fA 0.45s steps(1,end) infinite; }
.walk-b { animation: fB 0.45s steps(1,end) infinite; }
.wing-a { animation: fA 0.7s steps(1,end) infinite; }
.wing-b { animation: fB 0.7s steps(1,end) infinite; }

/* DRAGON SPIRE (29s, delay -6s) */
.d-idle { animation: dIdle 29s steps(1,end) -6s infinite; }
.d-roar { animation: dRoar 29s steps(1,end) -6s infinite; }
@keyframes dIdle { 0%,51.9%{opacity:1;} 52%,71.9%{opacity:0;} 72%,100%{opacity:1;} }
@keyframes dRoar { 0%,51.9%{opacity:0;} 52%,71.9%{opacity:1;} 72%,100%{opacity:0;} }
.d-breath { animation: dBreath 29s ease-in-out -6s infinite; }
@keyframes dBreath { 0%,53%,71%,100%{opacity:0;} 56%,68%{opacity:0.85;} }
.imp-l { animation: impL 29s ease-in-out -6s infinite; }
.imp-r { animation: impR 29s ease-in-out -6s infinite; }
@keyframes impL { 0%,100%{transform:translate(184px,24px);} 30%{transform:translate(194px,16px);} 60%{transform:translate(178px,32px);} }
@keyframes impR { 0%,100%{transform:translate(284px,24px);} 35%{transform:translate(274px,15px);} 65%{transform:translate(290px,34px);} }

/* FIRE REALM (23s, delay -3s) */
.f-smith-pos { animation: fSmP 23s linear -3s infinite; }
@keyframes fSmP {
  0%{transform:translate(84px,52px);} 28%{transform:translate(114px,52px);}
  52%{transform:translate(94px,52px);} 76%{transform:translate(94px,52px);} 100%{transform:translate(84px,52px);}
}
.f-sm-fr { animation: fSmFR 23s steps(1,end) -3s infinite; }
.f-sm-fl { animation: fSmFL 23s steps(1,end) -3s infinite; }
@keyframes fSmFR { 0%,27.9%{opacity:1;} 28%,100%{opacity:0;} }
@keyframes fSmFL { 0%,27.9%{opacity:0;} 28%,100%{opacity:1;} }
.f-sm-w { animation: fSmW 23s steps(1,end) -3s infinite; }
.f-sm-u { animation: fSmU 23s steps(1,end) -3s infinite; }
.f-sm-d { animation: fSmD 23s steps(1,end) -3s infinite; }
@keyframes fSmW { 0%,51.9%{opacity:1;} 52%,75.9%{opacity:0;} 76%,100%{opacity:1;} }
@keyframes fSmU { 0%,51.9%,56%,60%,64%,68%,72%,100%{opacity:0;} 52%,55.9%,58%,59.9%,62%,63.9%,66%,67.9%{opacity:1;} }
@keyframes fSmD { 0%,55.9%,58%,59.9%,62%,63.9%,66%,67.9%,76%,100%{opacity:0;} 56%,57.9%,60%,61.9%,64%,65.9%,68%,75.9%{opacity:1;} }
.f-guard-pos { animation: fGdP 23s linear -3s infinite; }
@keyframes fGdP {
  0%{transform:translate(58px,50px);} 30%{transform:translate(72px,50px);}
  54%{transform:translate(48px,50px);} 76%{transform:translate(48px,50px);} 100%{transform:translate(58px,50px);}
}
.f-gd-fr { animation: fGdFR 23s steps(1,end) -3s infinite; }
.f-gd-fl { animation: fGdFL 23s steps(1,end) -3s infinite; }
@keyframes fGdFR { 0%,29.9%{opacity:1;} 30%,100%{opacity:0;} }
@keyframes fGdFL { 0%,29.9%{opacity:0;} 30%,100%{opacity:1;} }
.f-magma { animation: fMag 23s ease-in-out -3s infinite; }
@keyframes fMag {
  0%,50%,80%,100%{opacity:0; transform:translate(28px,64px);}
  56%,74%{opacity:1; transform:translate(34px,52px);}
}
.f-sparks { animation: fSpk 23s steps(1,end) -3s infinite; }
@keyframes fSpk { 0%,55.9%,58.5%,60%,62.5%,64%,66.5%,68%,70.5%,100%{opacity:0;} 56%,58.4%,60.1%,62.4%,64.1%,66.4%,68.1%,70.4%{opacity:1;} }
.f-bub { animation: fBub 23s steps(1,end) -3s infinite; }
@keyframes fBub { 0%,60%{opacity:0;} 61%,75%{opacity:1;} 76%,100%{opacity:0;} }
.f-pulse { animation: fPulse 23s linear -3s infinite; }
@keyframes fPulse {
  0%,66%{opacity:0; transform:translate(146px,62px);}
  68%{opacity:1; transform:translate(146px,62px);}
  82%{opacity:1; transform:translate(206px,54px);}
  86%,100%{opacity:0; transform:translate(206px,54px);}
}
.sock-fire { animation: sFire 23s ease-in-out -3s infinite; }
@keyframes sFire { 0%,79%,96%,100%{opacity:0.15;} 83%,91%{opacity:1;} }

/* FOREST REALM (31s, delay -14s) */
.e-arch-pos { animation: eArP 31s linear -14s infinite; }
@keyframes eArP {
  0%{transform:translate(348px,48px);} 30%{transform:translate(404px,48px);}
  50%{transform:translate(396px,48px);} 74%{transform:translate(396px,48px);} 100%{transform:translate(348px,48px);}
}
.e-ar-fr { animation: eArFR 31s steps(1,end) -14s infinite; }
.e-ar-fl { animation: eArFL 31s steps(1,end) -14s infinite; }
@keyframes eArFR { 0%,29.9%{opacity:1;} 30%,49.9%{opacity:0;} 50%,73.9%{opacity:1;} 74%,100%{opacity:0;} }
@keyframes eArFL { 0%,29.9%{opacity:0;} 30%,49.9%{opacity:1;} 50%,73.9%{opacity:0;} 74%,100%{opacity:1;} }
.e-ar-w { animation: eArW 31s steps(1,end) -14s infinite; }
.e-ar-s { animation: eArS 31s steps(1,end) -14s infinite; }
@keyframes eArW { 0%,49.9%{opacity:1;} 50%,73.9%{opacity:0;} 74%,100%{opacity:1;} }
@keyframes eArS { 0%,49.9%{opacity:0;} 50%,73.9%{opacity:1;} 74%,100%{opacity:0;} }
.e-goblin { animation: eGob 31s linear -14s infinite; }
@keyframes eGob {
  0%,47%{opacity:0; transform:translate(454px,52px);}
  52%{opacity:1; transform:translate(428px,52px);}
  61%{opacity:1; transform:translate(426px,52px);}
  64%{opacity:1; transform:translate(432px,49px);}
  72%{opacity:1; transform:translate(456px,52px);}
  73%,100%{opacity:0; transform:translate(456px,52px);}
}
.e-arrow { animation: eArr 31s linear -14s infinite; }
@keyframes eArr {
  0%,57%{opacity:0; transform:translate(408px,54px);}
  58%{opacity:1; transform:translate(408px,54px);}
  62%{opacity:1; transform:translate(429px,54px);}
  63%,100%{opacity:0; transform:translate(429px,54px);}
}
.e-dr-idle { animation: eDrI 31s steps(1,end) -14s infinite; }
.e-dr-cast { animation: eDrC 31s steps(1,end) -14s infinite; }
@keyframes eDrI { 0%,55.9%{opacity:1;} 56%,77.9%{opacity:0;} 78%,100%{opacity:1;} }
@keyframes eDrC { 0%,55.9%{opacity:0;} 56%,77.9%{opacity:1;} 78%,100%{opacity:0;} }
.e-bub { animation: eBub 31s steps(1,end) -14s infinite; }
@keyframes eBub { 0%,54%{opacity:0;} 55%,73%{opacity:1;} 74%,100%{opacity:0;} }
.e-pulse { animation: ePulse 31s linear -14s infinite; }
@keyframes ePulse {
  0%,66%{opacity:0; transform:translate(334px,62px);}
  68%{opacity:1; transform:translate(334px,62px);}
  82%{opacity:1; transform:translate(274px,54px);}
  86%,100%{opacity:0; transform:translate(274px,54px);}
}
.sock-forest { animation: sFor 31s ease-in-out -14s infinite; }
@keyframes sFor { 0%,79%,96%,100%{opacity:0.15;} 83%,91%{opacity:1;} }
.fairy-1 { animation: fy1 7.1s ease-in-out infinite; }
.fairy-2 { animation: fy2 9.3s ease-in-out -3s infinite; }
@keyframes fy1 { 0%,100%{transform:translate(372px,26px);} 50%{transform:translate(390px,18px);} }
@keyframes fy2 { 0%,100%{transform:translate(412px,30px);} 50%{transform:translate(396px,22px);} }

/* THUNDER REALM and HERO (37s, delay -22s) */
.h-pos { animation: hPos 37s linear -22s infinite; }
@keyframes hPos {
  0%{transform:translate(110px,120px);} 28%{transform:translate(66px,120px);}
  48%{transform:translate(64px,120px);} 74%{transform:translate(64px,120px);} 100%{transform:translate(110px,120px);}
}
.h-fr { animation: hFR 37s steps(1,end) -22s infinite; }
.h-fl { animation: hFL 37s steps(1,end) -22s infinite; }
@keyframes hFR { 0%,27.9%{opacity:1;} 28%,73.9%{opacity:0;} 74%,100%{opacity:1;} }
@keyframes hFL { 0%,27.9%{opacity:0;} 28%,73.9%{opacity:1;} 74%,100%{opacity:0;} }
.h-w { animation: hW 37s steps(1,end) -22s infinite; }
.h-b { animation: hB 37s steps(1,end) -22s infinite; }
@keyframes hW { 0%,49.9%{opacity:1;} 50%,71.9%{opacity:0;} 72%,100%{opacity:1;} }
@keyframes hB { 0%,49.9%{opacity:0;} 50%,71.9%{opacity:1;} 72%,100%{opacity:0;} }
.h-bolt { animation: hBolt 37s steps(1,end) -22s infinite; }
@keyframes hBolt { 0%,46%,48.5%,50.5%,53%,100%{opacity:0;} 46.5%,48%,51%,52.5%{opacity:1;} }
.h-beam { animation: hBeam 37s linear -22s infinite; }
@keyframes hBeam {
  0%,54%{opacity:0; transform:translate(62px,126px);}
  55%{opacity:1; transform:translate(60px,126px);}
  62%{opacity:1; transform:translate(28px,126px);}
  63%,100%{opacity:0; transform:translate(28px,126px);}
}
.h-skel { animation: hSkel 37s linear -22s infinite; }
@keyframes hSkel {
  0%,45%{opacity:0; transform:translate(20px,121px);}
  50%{opacity:1; transform:translate(42px,121px);}
  60%{opacity:1; transform:translate(42px,121px);}
  63%{opacity:1; transform:translate(34px,117px);}
  71%{opacity:1; transform:translate(16px,121px);}
  72%,100%{opacity:0; transform:translate(16px,121px);}
}
.cl-idle { animation: clI 37s steps(1,end) -22s infinite; }
.cl-cast { animation: clC 37s steps(1,end) -22s infinite; }
@keyframes clI { 0%,47.9%{opacity:1;} 48%,71.9%{opacity:0;} 72%,100%{opacity:1;} }
@keyframes clC { 0%,47.9%{opacity:0;} 48%,71.9%{opacity:1;} 72%,100%{opacity:0;} }
.h-bub { animation: hBub 37s steps(1,end) -22s infinite; }
@keyframes hBub { 0%,51%{opacity:0;} 52%,71%{opacity:1;} 72%,100%{opacity:0;} }
.t-pulse { animation: tPulse 37s linear -22s infinite; }
@keyframes tPulse {
  0%,64%{opacity:0; transform:translate(170px,114px);}
  66%{opacity:1; transform:translate(170px,114px);}
  82%{opacity:1; transform:translate(222px,66px);}
  86%,100%{opacity:0; transform:translate(222px,66px);}
}
.sock-thunder { animation: sThn 37s ease-in-out -22s infinite; }
@keyframes sThn { 0%,79%,96%,100%{opacity:0.15;} 83%,91%{opacity:1;} }
.wisp-t { animation: wT 5.3s ease-in-out infinite; }
@keyframes wT { 0%,100%{transform:translate(132px,94px);} 50%{transform:translate(158px,88px);} }

/* WATER REALM (41s, delay -10s) */
.w-guard-pos { animation: wGP 41s linear -10s infinite; }
@keyframes wGP {
  0%{transform:translate(338px,106px);} 30%{transform:translate(396px,106px);}
  46%{transform:translate(402px,106px);} 70%{transform:translate(402px,106px);} 100%{transform:translate(338px,106px);}
}
.w-fr { animation: wFR 41s steps(1,end) -10s infinite; }
.w-fl { animation: wFL 41s steps(1,end) -10s infinite; }
@keyframes wFR { 0%,29.9%{opacity:1;} 30%,69.9%{opacity:0;} 70%,100%{opacity:1;} }
@keyframes wFL { 0%,29.9%{opacity:0;} 30%,69.9%{opacity:1;} 70%,100%{opacity:0;} }
.w-s-idle { animation: wSI 41s steps(1,end) -10s infinite; }
.w-s-sing { animation: wSS 41s steps(1,end) -10s infinite; }
@keyframes wSI { 0%,45.9%{opacity:1;} 46%,69.9%{opacity:0;} 70%,100%{opacity:1;} }
@keyframes wSS { 0%,45.9%{opacity:0;} 46%,69.9%{opacity:1;} 70%,100%{opacity:0;} }
.w-jelly { animation: wJel 41s linear -10s infinite; }
@keyframes wJel {
  0%,42%{opacity:0; transform:translate(432px,142px);}
  48%{opacity:1; transform:translate(426px,120px);}
  58%{opacity:1; transform:translate(422px,118px);}
  68%{opacity:1; transform:translate(434px,142px);}
  70%,100%{opacity:0; transform:translate(434px,142px);}
}
.w-wave { animation: wWav 41s ease-out -10s infinite; }
@keyframes wWav {
  0%,53%,67%,100%{opacity:0; transform:translate(382px,104px);}
  56%{opacity:0.9; transform:translate(396px,112px);}
  63%{opacity:0.5; transform:translate(418px,116px);}
}
.w-bub-m { animation: wBM 41s steps(1,end) -10s infinite; }
.w-bub-e { animation: wBE 41s steps(1,end) -10s infinite; }
@keyframes wBM { 0%,47.9%{opacity:0;} 48%,65.9%{opacity:1;} 66%,100%{opacity:0;} }
@keyframes wBE { 0%,45.9%{opacity:0;} 46%,58.9%{opacity:1;} 59%,100%{opacity:0;} }
.w-pulse { animation: wPulse 41s linear -10s infinite; }
@keyframes wPulse {
  0%,62%{opacity:0; transform:translate(310px,114px);}
  64%{opacity:1; transform:translate(310px,114px);}
  80%{opacity:1; transform:translate(258px,66px);}
  84%,100%{opacity:0; transform:translate(258px,66px);}
}
.sock-water { animation: sWat 41s ease-in-out -10s infinite; }
@keyframes sWat { 0%,79%,96%,100%{opacity:0.15;} 83%,91%{opacity:1;} }
.bw-1 { animation: bwM 6.1s ease-in-out infinite; }
.bw-2 { animation: bwM 7.9s ease-in-out -2s infinite; }
@keyframes bwM { 0%,100%{transform:translate(0px,0px);} 50%{transform:translate(0px,-3px);} }

/* GRAND-TOUR RADIANT SPIRIT MESSENGER (47s loop connecting ALL 5 realms) */
.spirit-tour { animation: sTour 47s linear infinite; }
@keyframes sTour {
  0%   { transform: translate(118px, 114px); }
  18%  { transform: translate(106px, 48px); }
  36%  { transform: translate(236px, 66px); }
  54%  { transform: translate(388px, 42px); }
  74%  { transform: translate(378px, 108px); }
  88%  { transform: translate(240px, 118px); }
  100% { transform: translate(118px, 114px); }
}

/* =====================================================================
   RARE EVENT: 6-ACT FOUR-REALM GRAND CONVERGENCE (163s prime, delay -114s)
   Normal patrol ~127.1s; first eruption at t~13.1s (78.0% -> 100%)
   ===================================================================== */
.stride-bob { animation: sBob 0.24s ease-in-out infinite; }
@keyframes sBob { 0%,100%{transform:translate(0px,0px);} 50%{transform:translate(0px,-1px);} }

/* Zero-clone handoffs for Champions, Elders, and Boss Dragon */
.raid-hide-champ { animation: rHideC 163s steps(1,end) -114s infinite; }
@keyframes rHideC { 0%,80.3%{opacity:1;} 80.4%,99.5%{opacity:0;} 99.6%,100%{opacity:1;} }
.raid-hide-elder { animation: rHideE 163s steps(1,end) -114s infinite; }
@keyframes rHideE { 0%,80.3%{opacity:1;} 80.4%,85.1%{opacity:0;} 85.2%,100%{opacity:1;} }
.raid-hide-dragon { animation: rHideD 163s steps(1,end) -114s infinite; }
@keyframes rHideD { 0%,88.7%{opacity:1;} 88.8%,99.5%{opacity:0;} 99.6%,100%{opacity:1;} }

/* Act 1: Awakening seals, plaza, eclipse moon */
.raid-leylines { animation: rLey 163s ease-in-out -114s infinite; }
@keyframes rLey { 0%,77.8%,99.5%,100%{opacity:0;} 79.4%,97.8%{opacity:0.95;} 98.8%{opacity:0.5;} }
.raid-plaza { animation: rPlaza 163s ease-in-out -114s infinite; }
@keyframes rPlaza { 0%,78.0%,99.2%,100%{opacity:0;} 79.8%,98.0%{opacity:0.88;} }
.raid-eclipse-gold { animation: rEcl 163s ease-in-out -114s infinite; }
@keyframes rEcl { 0%,78.2%,99.5%,100%{opacity:0;} 80.0%,98.8%{opacity:1;} }
.raid-dawn { animation: rDawn 163s ease-in-out -114s infinite; }
@keyframes rDawn { 0%,96.0%,99.8%,100%{opacity:0;} 97.2%,98.8%{opacity:1;} }

/* Act 2: Elder/Companion Farewells and Elemental Blessing Rings (80.4% -> 85.1%) */
.elder-farewell { animation: eFare 163s steps(1,end) -114s infinite; }
@keyframes eFare { 0%,80.3%{opacity:0;} 80.4%,85.1%{opacity:1;} 85.2%,100%{opacity:0;} }
.fare-bub { animation: fBubA 163s steps(1,end) -114s infinite; }
@keyframes fBubA { 0%,81.0%{opacity:0;} 81.1%,84.5%{opacity:1;} 84.6%,100%{opacity:0;} }
.bless-ring { animation: bRing 163s ease-out -114s infinite; }
@keyframes bRing {
  0%,81.3%,84.5%,100% { opacity:0; transform:translate(0px,6px); }
  82.0%,83.8%         { opacity:0.95; transform:translate(0px,-5px); }
}

/* Act 3 Plaza Chronicler notice */
.chronicler-alert { animation: chAl 163s steps(1,end) -114s infinite; }
@keyframes chAl { 0%,86.8%{opacity:0;} 86.9%,89.0%{opacity:1;} 89.1%,100%{opacity:0;} }

/* 4 Champions: Farewell -> Road March -> Plaza Rendezvous -> Boss Fight -> Staggered Celebration -> Retreat */
.raid-dwarf { animation: rDwarf 163s linear -114s infinite; }
@keyframes rDwarf {
  0%,80.3% { opacity:0; transform:translate(66px,50px); }
  80.5%,84.5% { opacity:1; transform:translate(66px,50px); }
  85.6% { opacity:1; transform:translate(146px,62px); animation-timing-function:cubic-bezier(0.35,0,0.65,1); }
  86.6% { opacity:1; transform:translate(196px,94px); }
  87.2% { opacity:1; transform:translate(210px,114px); }
  87.6% { opacity:1; transform:translate(210px,114px); animation-timing-function:cubic-bezier(0.2,0.85,0.3,1); }
  87.9% { opacity:1; transform:translate(210px,109px); animation-timing-function:cubic-bezier(0.6,0,0.9,0.4); }
  88.2% { opacity:1; transform:translate(210px,114px); }
  89.2% { opacity:1; transform:translate(198px,52px); animation-timing-function:cubic-bezier(0.2,0.85,0.3,1); }
  89.8% { opacity:1; transform:translate(210px,44px); animation-timing-function:cubic-bezier(0.6,0,0.9,0.4); }
  90.3%,97.1% { opacity:1; transform:translate(200px,52px); }
  97.4% { opacity:1; transform:translate(200px,47px); }
  97.7% { opacity:1; transform:translate(200px,52px); }
  98.0% { opacity:1; transform:translate(200px,48px); }
  98.3%,98.6% { opacity:1; transform:translate(200px,52px); }
  99.4% { opacity:0.25; transform:translate(226px,86px); }
  99.6%,100% { opacity:0; transform:translate(66px,50px); }
}
.raid-elf { animation: rElf 163s linear -114s infinite; }
@keyframes rElf {
  0%,80.3% { opacity:0; transform:translate(374px,48px); }
  80.5%,84.5% { opacity:1; transform:translate(374px,48px); }
  85.6% { opacity:1; transform:translate(324px,62px); animation-timing-function:cubic-bezier(0.35,0,0.65,1); }
  86.6% { opacity:1; transform:translate(284px,94px); }
  87.2% { opacity:1; transform:translate(264px,114px); }
  87.6% { opacity:1; transform:translate(264px,114px); animation-timing-function:cubic-bezier(0.2,0.85,0.3,1); }
  87.9% { opacity:1; transform:translate(264px,109px); animation-timing-function:cubic-bezier(0.6,0,0.9,0.4); }
  88.2% { opacity:1; transform:translate(264px,114px); }
  89.2%,93.5% { opacity:1; transform:translate(268px,50px); }
  93.8% { opacity:1; transform:translate(272px,46px); }
  94.2%,96.8% { opacity:1; transform:translate(268px,50px); }
  97.1% { opacity:1; transform:translate(268px,45px); }
  97.4% { opacity:1; transform:translate(268px,50px); }
  97.7% { opacity:1; transform:translate(268px,46px); }
  98.0%,98.6% { opacity:1; transform:translate(268px,50px); }
  99.4% { opacity:0.25; transform:translate(248px,86px); }
  99.6%,100% { opacity:0; transform:translate(374px,48px); }
}
.raid-hero { animation: rHero 163s linear -114s infinite; }
@keyframes rHero {
  0%,80.3% { opacity:0; transform:translate(96px,120px); }
  80.5%,84.5% { opacity:1; transform:translate(96px,120px); }
  85.8% { opacity:1; transform:translate(156px,124px); animation-timing-function:cubic-bezier(0.35,0,0.65,1); }
  87.2% { opacity:1; transform:translate(226px,116px); }
  87.6% { opacity:1; transform:translate(226px,116px); animation-timing-function:cubic-bezier(0.2,0.85,0.3,1); }
  87.9% { opacity:1; transform:translate(226px,111px); animation-timing-function:cubic-bezier(0.6,0,0.9,0.4); }
  88.2% { opacity:1; transform:translate(226px,116px); }
  89.2%,94.0% { opacity:1; transform:translate(222px,54px); animation-timing-function:cubic-bezier(0.2,0.85,0.3,1); }
  94.7% { opacity:1; transform:translate(232px,24px); animation-timing-function:cubic-bezier(0.6,0,0.9,0.4); }
  95.4%,96.5% { opacity:1; transform:translate(222px,54px); }
  96.8% { opacity:1; transform:translate(222px,48px); }
  97.1% { opacity:1; transform:translate(222px,54px); }
  97.4% { opacity:1; transform:translate(222px,49px); }
  97.7%,98.6% { opacity:1; transform:translate(222px,54px); }
  99.4% { opacity:0.25; transform:translate(230px,92px); }
  99.6%,100% { opacity:0; transform:translate(96px,120px); }
}
.raid-mer { animation: rMer 163s linear -114s infinite; }
@keyframes rMer {
  0%,80.3% { opacity:0; transform:translate(374px,106px); }
  80.5%,84.5% { opacity:1; transform:translate(374px,106px); }
  85.8% { opacity:1; transform:translate(312px,122px); animation-timing-function:cubic-bezier(0.35,0,0.65,1); }
  87.2% { opacity:1; transform:translate(248px,116px); }
  87.6% { opacity:1; transform:translate(248px,116px); animation-timing-function:cubic-bezier(0.2,0.85,0.3,1); }
  87.9% { opacity:1; transform:translate(248px,111px); animation-timing-function:cubic-bezier(0.6,0,0.9,0.4); }
  88.2% { opacity:1; transform:translate(248px,116px); }
  89.2%,90.5% { opacity:1; transform:translate(246px,54px); animation-timing-function:cubic-bezier(0.15,0.9,0.25,1); }
  90.8%,92.3% { opacity:1; transform:translate(232px,52px); }
  92.7%,97.4% { opacity:1; transform:translate(246px,54px); }
  97.7% { opacity:1; transform:translate(246px,49px); }
  98.0% { opacity:1; transform:translate(246px,54px); }
  98.3% { opacity:1; transform:translate(246px,50px); }
  98.6% { opacity:1; transform:translate(246px,54px); }
  99.4% { opacity:0.25; transform:translate(244px,92px); }
  99.6%,100% { opacity:0; transform:translate(374px,106px); }
}

/* Sprite pose toggles */
.raid-dw-walk { animation: rDwW 163s steps(1,end) -114s infinite; }
.raid-dw-fare { animation: rDwF 163s steps(1,end) -114s infinite; }
.raid-dw-atk  { animation: rDwA 163s steps(1,end) -114s infinite; }
@keyframes rDwF { 0%,80.3%{opacity:0;} 80.4%,84.5%{opacity:1;} 84.6%,100%{opacity:0;} }
@keyframes rDwW { 0%,84.5%{opacity:0;} 84.6%,89.1%{opacity:1;} 89.2%,98.5%{opacity:0;} 98.6%,99.5%{opacity:1;} 99.6%,100%{opacity:0;} }
@keyframes rDwA { 0%,89.1%{opacity:0;} 89.2%,98.5%{opacity:1;} 98.6%,100%{opacity:0;} }

.raid-he-walk { animation: rHeW 163s steps(1,end) -114s infinite; }
.raid-he-atk  { animation: rHeA 163s steps(1,end) -114s infinite; }
.raid-he-jump { animation: rHeJ 163s steps(1,end) -114s infinite; }
@keyframes rHeW { 0%,80.3%{opacity:0;} 80.4%,89.1%{opacity:1;} 89.2%,98.5%{opacity:0;} 98.6%,99.5%{opacity:1;} 99.6%,100%{opacity:0;} }
@keyframes rHeA { 0%,89.1%{opacity:0;} 89.2%,94.0%{opacity:1;} 94.1%,95.3%{opacity:0;} 95.4%,98.5%{opacity:1;} 98.6%,100%{opacity:0;} }
@keyframes rHeJ { 0%,94.0%{opacity:0;} 94.1%,95.3%{opacity:1;} 95.4%,100%{opacity:0;} }

.raid-el-walk { animation: rElW 163s steps(1,end) -114s infinite; }
.raid-el-atk  { animation: rElA 163s steps(1,end) -114s infinite; }
@keyframes rElW { 0%,80.3%{opacity:0;} 80.4%,89.1%{opacity:1;} 89.2%,98.5%{opacity:0;} 98.6%,99.5%{opacity:1;} 99.6%,100%{opacity:0;} }
@keyframes rElA { 0%,89.1%{opacity:0;} 89.2%,98.5%{opacity:1;} 98.6%,100%{opacity:0;} }

.raid-rally-bub { animation: rRalB 163s steps(1,end) -114s infinite; }
@keyframes rRalB { 0%,87.2%{opacity:0;} 87.3%,88.3%{opacity:1;} 88.4%,100%{opacity:0;} }
.raid-def-bub { animation: rDefB 163s steps(1,end) -114s infinite; }
@keyframes rDefB { 0%,90.7%{opacity:0;} 90.8%,92.2%{opacity:1;} 92.3%,100%{opacity:0;} }
.raid-vic-bub { animation: rVicB 163s steps(1,end) -114s infinite; }
@keyframes rVicB { 0%,96.6%{opacity:0;} 96.7%,98.5%{opacity:1;} 98.6%,100%{opacity:0;} }

/* Boss Multi-Phase Animation (88.8% -> 99.5%) */
.raid-boss { animation: rBoss 163s steps(1,end) -114s infinite; }
@keyframes rBoss {
  0%,88.7%,99.6%,100% { opacity:0; transform:translate(0px,0px); }
  88.8%,89.7% { opacity:1; transform:translate(0px,0px); }
  89.8% { opacity:1; transform:translate(-2px,0px); }
  90.1% { opacity:1; transform:translate(2px,0px); }
  90.4%,94.4% { opacity:1; transform:translate(0px,0px); }
  94.5% { opacity:1; transform:translate(-3px,-2px); }
  94.8% { opacity:1; transform:translate(3px,0px); }
  95.1% { opacity:1; transform:translate(-2px,-1px); }
  95.4% { opacity:1; transform:translate(2px,0px); }
  95.7% { opacity:1; transform:translate(-1px,0px); }
  96.0%,96.4% { opacity:1; transform:translate(0px,0px); }
  96.5%,99.5% { opacity:0.42; transform:translate(0px,1px); }
}
.raid-boss-flash { animation: rBossFl 163s steps(1,end) -114s infinite; }
@keyframes rBossFl {
  0%,89.7%,90.0%,94.4%,94.7%,95.0%,95.3%,95.6%,96.0%,100% { opacity:0; }
  89.8%,94.5%,94.8%,95.1%,95.4% { opacity:0.7; }
}

/* Phase 1: Dragon Breath vs Tide Guardian Water Dome */
.raid-dragon-breath { animation: rDBr 163s ease-out -114s infinite; }
@keyframes rDBr {
  0%,90.7%,92.2%,100% { opacity:0; transform:translate(0px,-4px); }
  91.0%,91.9%         { opacity:0.95; transform:translate(0px,0px); }
}
.raid-water-dome { animation: rWDome 163s ease-out -114s infinite; }
@keyframes rWDome {
  0%,90.7%,92.3%,100% { opacity:0; transform:translate(0px,3px); }
  90.9%,92.0%         { opacity:0.95; transform:translate(0px,0px); }
}

/* Phase 1.5: Elemental Blade Infusion into Hero's Sword (92.2% -> 93.4%) */
.inf-fire { animation: iFire 163s cubic-bezier(0.3,0,0.2,1) -114s infinite; }
@keyframes iFire { 0%,92.1%,93.4%,100%{opacity:0;transform:translate(206px,52px);} 92.3%{opacity:1;transform:translate(206px,52px);} 93.2%{opacity:1;transform:translate(232px,50px);} }
.inf-forest { animation: iFor 163s cubic-bezier(0.3,0,0.2,1) -114s infinite; }
@keyframes iFor { 0%,92.1%,93.4%,100%{opacity:0;transform:translate(270px,50px);} 92.3%{opacity:1;transform:translate(270px,50px);} 93.2%{opacity:1;transform:translate(232px,50px);} }
.inf-water { animation: iWat 163s cubic-bezier(0.3,0,0.2,1) -114s infinite; }
@keyframes iWat { 0%,92.1%,93.4%,100%{opacity:0;transform:translate(244px,52px);} 92.3%{opacity:1;transform:translate(244px,52px);} 93.2%{opacity:1;transform:translate(232px,50px);} }
.hero-charge { animation: hChg 163s ease-in-out -114s infinite; }
@keyframes hChg { 0%,92.9%,94.2%,100%{opacity:0;} 93.2%,93.9%{opacity:1;} }

/* Phase 2: Sleek Staggered Ultimate Combos + Hero Airborne Crescent Slash */
.raid-fire-a { animation: rFA 163s ease-out -114s infinite; }
.raid-fire-b { animation: rFB 163s ease-out -114s infinite; }
@keyframes rFA { 0%,93.4%,94.8%,100%{opacity:0;transform:translate(0px,6px);} 93.8%,94.5%{opacity:1;transform:translate(0px,-2px);} }
@keyframes rFB { 0%,93.9%,95.4%,100%{opacity:0;transform:translate(0px,6px);} 94.3%,95.1%{opacity:1;transform:translate(0px,-3px);} }

.raid-arr-1 { animation: rAr1 163s linear -114s infinite; }
.raid-arr-2 { animation: rAr2 163s linear -114s infinite; }
@keyframes rAr1 { 0%,89.7%,90.4%,100%{opacity:0;transform:translate(264px,50px);} 89.8%{opacity:1;transform:translate(264px,50px);} 90.3%{opacity:1;transform:translate(246px,36px);} }
@keyframes rAr2 { 0%,93.5%,94.4%,100%{opacity:0;transform:translate(266px,50px);} 93.6%{opacity:1;transform:translate(266px,50px);} 94.2%{opacity:1;transform:translate(244px,32px);} }

.raid-crescent { animation: rCres 163s steps(1,end) -114s infinite; }
@keyframes rCres { 0%,94.4%,94.9%,95.2%,95.7%,100%{opacity:0;} 94.5%,94.8%,95.3%,95.6%{opacity:1;} }
.raid-sky-bolt { animation: rBolt 163s steps(1,end) -114s infinite; }
@keyframes rBolt { 0%,94.3%,94.8%,95.2%,95.6%,100%{opacity:0;} 94.4%,94.7%,95.3%,95.5%{opacity:1;} }
.raid-imp-1 { animation: rI1 163s steps(1,end) -114s infinite; }
.raid-imp-2 { animation: rI2 163s steps(1,end) -114s infinite; }
@keyframes rI1 { 0%,89.7%,90.1%,94.4%,94.9%,100%{opacity:0;} 89.8%,90.0%,94.5%,94.8%{opacity:1;} }
@keyframes rI2 { 0%,93.8%,94.3%,94.9%,95.5%,100%{opacity:0;} 93.9%,94.2%,95.0%,95.4%{opacity:1;} }

/* Sequential Golden Seal Chains + Stardust */
.raid-chain-a { animation: rChA 163s ease-in-out -114s infinite; }
.raid-chain-b { animation: rChB 163s ease-in-out -114s infinite; }
@keyframes rChA { 0%,96.1%,99.4%,100%{opacity:0;} 96.6%,99.0%{opacity:1;} }
@keyframes rChB { 0%,96.6%,99.4%,100%{opacity:0;} 97.1%,99.0%{opacity:1;} }
.raid-stardust { animation: rDust 163s ease-out -114s infinite; }
@keyframes rDust { 0%,96.5%,99.6%,100%{opacity:0;transform:translate(0px,6px);} 97.5%,98.9%{opacity:0.95;transform:translate(0px,-10px);} }
"""

    parts: List[str] = [
        bg.to_svg(),
        *forest_props_svg,
        *thunder_props_svg,
        anvil_svg,
        brazier_fire_svg,
        brazier_forest_svg,
        world_tree_svg,
        brazier_thunder_svg,
        war_tent_svg,
        thunder_tower_svg,
        brazier_water_svg,
        chronicler_svg,
    ]

    # Ambient flames
    parts.append(animated_flame(145, 59, "#fff3c9", "#f7cb5e", "#f06d2e"))
    parts.append(animated_flame(333, 59, "#c9ffcb", "#8ce09b", "#39825c"))
    parts.append(animated_flame(169, 111, "#fff3c9", "#f7cb5e", "#6ca4f2"))
    parts.append(animated_flame(309, 111, "#c2f7ff", "#70d6eb", "#256e8f"))
    parts.append(animated_flame(235, 136, "#fff3c9", "#f7cb5e", "#f06d2e"))
    parts.append(animated_flame(74, 128, "#fff3c9", "#f7cb5e", "#f06d2e"))  # Hero's camp fire
    if canvas:
        for fx, fy, fc in [(145, 58, "#f7cb5e"), (333, 58, "#8ce09b"), (169, 110, "#f7cb5e"), (309, 110, "#70d6eb"), (235, 135, "#f06d2e"), (74, 127, "#f06d2e")]:
            canvas.fill_rect(fx - 1, fy, 4, 4, fc)

    # Dragon Spire Seal Socket glows
    parts.append(rect(203, 51, 7, 7, "#f06d2e", cls="sock-fire"))
    parts.append(rect(270, 51, 7, 7, "#58b073", cls="sock-forest"))
    parts.append(rect(219, 63, 7, 7, "#f7cb5e", cls="sock-thunder"))
    parts.append(rect(254, 63, 7, 7, "#70d6eb", cls="sock-water"))
    if canvas:
        canvas.fill_rect(204, 52, 5, 5, "#f06d2e", 0.9)
        canvas.fill_rect(271, 52, 5, 5, "#58b073", 0.9)
        canvas.fill_rect(220, 64, 5, 5, "#f7cb5e", 0.9)
        canvas.fill_rect(255, 64, 5, 5, "#70d6eb", 0.9)

    # Traveling Elemental Leyline Energy Orbs
    parts.append(group(rect(-2, -2, 5, 5, "#f06d2e") + rect(-1, -1, 3, 3, "#fff3c9"), cls="f-pulse"))
    parts.append(group(rect(-2, -2, 5, 5, "#58b073") + rect(-1, -1, 3, 3, "#c9ffcb"), cls="e-pulse"))
    parts.append(group(rect(-2, -2, 5, 5, "#f7cb5e") + rect(-1, -1, 3, 3, "#fff3c9"), cls="t-pulse"))
    parts.append(group(rect(-2, -2, 5, 5, "#70d6eb") + rect(-1, -1, 3, 3, "#c2f7ff"), cls="w-pulse"))
    if canvas:
        for (px, py, c1, c2) in [(176, 56, "#f06d2e", "#fff3c9"), (304, 56, "#58b073", "#c9ffcb"), (200, 92, "#f7cb5e", "#fff3c9"), (280, 92, "#70d6eb", "#c2f7ff")]:
            canvas.fill_rect(px - 2, py - 2, 5, 5, c1)
            canvas.fill_rect(px - 1, py - 1, 3, 3, c2)

    # Dragon Spire entities (hidden during Grand Convergence handoff)
    dragon_idle = group(group(pixel_paths(DRAGON_UP, pal, 218, 22), cls="wing-a") + group(pixel_paths(DRAGON_DOWN, pal, 218, 22), cls="wing-b"), cls="d-idle")
    dragon_roar = group(pixel_paths(DRAGON_ROAR, pal, 218, 22), cls="d-roar")
    dragon_breath = group(rect(236, 48, 8, 18, "#d92b4c", 0.55) + rect(238, 48, 4, 20, "#ff617a", 0.8) + rect(239, 50, 2, 18, "#fff3c9", 0.9), cls="d-breath")
    imp_sprite = group(pixel_paths(IMP_UP, pal), cls="wing-a") + group(pixel_paths(IMP_DOWN, pal), cls="wing-b")
    parts.extend([group(dragon_idle + dragon_roar + dragon_breath, cls="raid-hide-dragon"), group(imp_sprite, cls="imp-l"), group(imp_sprite, cls="imp-r")])
    if canvas:
        canvas.blit_grid(DRAGON_UP, pal, 218, 22)
        canvas.blit_grid(IMP_UP, pal, 184, 24)
        canvas.blit_grid(IMP_UP, pal, 284, 24)

    # Fire Realm entities
    parts.append(group(group(pixel_paths(MAGMA_A, pal), cls="flick-a") + group(pixel_paths(MAGMA_B, pal), cls="flick-b"), cls="f-magma"))
    parts.append(group(group(npc_walk_pair(DWARF_GUARD_A, DWARF_GUARD_B, pal, "f-gd-fl", "f-gd-fr", 14, 16, canvas, 50, 50, False, shadow_col=sh_col, shadow_op=sh_op), cls="f-guard-pos"), cls="raid-hide-elder"))
    parts.append(group(group(
        group(npc_walk_pair(DWARF_SMITH_A, DWARF_SMITH_B, pal, "f-sm-fl", "f-sm-fr", 14, 16, shadow_col=sh_col, shadow_op=sh_op), cls="f-sm-w")
        + group(pixel_paths(DWARF_SMITH_UP, pal), cls="f-sm-u")
        + group(pixel_paths(DWARF_SMITH_DOWN, pal), cls="f-sm-d")
        + group(pixel_paths(BUB_SWORD, pal, 2, -9), cls="f-bub"),
        cls="f-smith-pos",
    ), cls="raid-hide-champ"))
    parts.append(group(rect(103, 59, 2, 2, "#fff3c9") + rect(107, 57, 2, 2, "#f7cb5e") + rect(100, 56, 1, 2, "#f06d2e"), cls="f-sparks"))
    if canvas:
        canvas.blit_grid(MAGMA_A, pal, 32, 54)
        canvas.blit_grid(DWARF_SMITH_DOWN, pal, 94, 52)
        canvas.blit_grid(BUB_SWORD, pal, 96, 43)

    # Forest Realm entities
    parts.append(group(group(pixel_paths(GOBLIN_A, pal, flip_x=True), cls="walk-a") + group(pixel_paths(GOBLIN_B, pal, flip_x=True), cls="walk-b"), cls="e-goblin"))
    parts.append(group(rect(0, 0, 8, 2, "#8ce09b") + rect(6, -1, 2, 4, "#c9ffcb"), cls="e-arrow"))
    parts.append(group(group(
        group(npc_walk_pair(ELF_ARCHER_A, ELF_ARCHER_B, pal, "e-ar-fl", "e-ar-fr", 14, 18, shadow_col=sh_col, shadow_op=sh_op), cls="e-ar-w")
        + group(pixel_paths(ELF_ARCHER_SHOOT, pal), cls="e-ar-s")
        + group(pixel_paths(BUB_EXCL, pal, 2, -9), cls="e-bub"),
        cls="e-arch-pos",
    ), cls="raid-hide-champ"))
    parts.append(group(group(pixel_paths(ELF_DRUID_A, pal, 356, 46), cls="e-dr-idle") + group(pixel_paths(ELF_DRUID_CAST, pal, 356, 46), cls="e-dr-cast"), cls="raid-hide-elder"))
    fairy_sp = group(pixel_paths(FAIRY_A, pal), cls="wing-a") + group(pixel_paths(FAIRY_B, pal), cls="wing-b")
    parts.extend([group(fairy_sp, cls="fairy-1"), group(fairy_sp, cls="fairy-2")])
    if canvas:
        canvas.blit_grid(ELF_DRUID_CAST, pal, 356, 46)
        canvas.blit_grid(ELF_ARCHER_SHOOT, pal, 396, 48)
        canvas.blit_grid(GOBLIN_A, pal, 428, 52, flip_x=True)
        canvas.blit_grid(FAIRY_A, pal, 376, 22)
        canvas.blit_grid(FAIRY_A, pal, 412, 26)
        canvas.fill_rect(412, 54, 8, 2, "#8ce09b")

    # Thunder Realm entities
    parts.append(group(rect(147, 56, 3, 24, "#fff3c9") + rect(144, 72, 4, 22, "#70d6eb") + rect(146, 86, 3, 14, "#f7cb5e"), cls="h-bolt"))
    parts.append(group(group(pixel_paths(SKEL_A, pal), cls="walk-a") + group(pixel_paths(SKEL_B, pal), cls="walk-b"), cls="h-skel"))
    parts.append(group(rect(0, 0, 12, 3, "#f7cb5e") + rect(2, 1, 8, 1, "#fff3c9"), cls="h-beam"))
    parts.append(group(group(
        group(npc_walk_pair(HERO_A, HERO_B, pal, "h-fl", "h-fr", 15, 18, shadow_col=sh_col, shadow_op=sh_op), cls="h-w")
        + group(pixel_paths(HERO_BEAM, pal, flip_x=True), cls="h-b")
        + group(pixel_paths(BUB_SWORD, pal, 3, -9), cls="h-bub"),
        cls="h-pos",
    ), cls="raid-hide-champ"))
    parts.append(group(group(pixel_paths(CLERIC_A, pal, 114, 120), cls="cl-idle") + group(pixel_paths(CLERIC_CAST, pal, 114, 120), cls="cl-cast"), cls="raid-hide-elder"))
    parts.append(group(pixel_paths(WISP_THUNDER, pal), cls="wisp-t"))
    if canvas:
        canvas.blit_grid(SKEL_A, pal, 40, 121)
        canvas.blit_grid(HERO_BEAM, pal, 64, 120, flip_x=True)
        canvas.blit_grid(CLERIC_CAST, pal, 114, 120)
        canvas.blit_grid(WISP_THUNDER, pal, 134, 92)
        canvas.fill_rect(48, 126, 12, 3, "#f7cb5e")

    # Water Realm entities
    parts.append(group(group(pixel_paths(JELLY_A, pal), cls="flick-a") + group(pixel_paths(JELLY_B, pal), cls="flick-b"), cls="w-jelly"))
    parts.append(group(rect(0, 0, 14, 4, "#70d6eb", 0.7) + rect(2, 1, 10, 2, "#c2f7ff", 0.9), cls="w-wave"))
    parts.append(group(group(npc_walk_pair(MER_GUARD_A, MER_GUARD_B, pal, "w-fl", "w-fr", 15, 18, shadow_col=sh_col, shadow_op=sh_op) + group(pixel_paths(BUB_EXCL, pal, 3, -9), cls="w-bub-e"), cls="w-guard-pos"), cls="raid-hide-champ"))
    parts.append(group(group(pixel_paths(MER_SINGER_A, pal, 356, 106), cls="w-s-idle") + group(pixel_paths(MER_SINGER_SING, pal, 356, 106), cls="w-s-sing") + group(pixel_paths(BUB_MUSIC, pal, 358, 97), cls="w-bub-m"), cls="raid-hide-elder"))
    parts.append(group(pixel_paths(BUBBLE_WISP, pal, 336, 112), cls="bw-1"))
    parts.append(group(pixel_paths(BUBBLE_WISP, pal, 424, 110), cls="bw-2"))
    if canvas:
        canvas.blit_grid(MER_SINGER_SING, pal, 356, 106)
        canvas.blit_grid(MER_GUARD_A, pal, 400, 106)
        canvas.blit_grid(JELLY_A, pal, 426, 120)
        canvas.blit_grid(BUBBLE_WISP, pal, 336, 112)
        canvas.blit_grid(BUB_MUSIC, pal, 358, 97)

    # Grand-tour Spirit Messenger + Chronicler alert during Plaza Rendezvous
    parts.append(group(group(pixel_paths(SPIRIT_MSG_A, pal), cls="wing-a") + group(pixel_paths(SPIRIT_MSG_B, pal), cls="wing-b"), cls="spirit-tour"))
    parts.append(group(pixel_paths(BUB_EXCL, pal, 246, 119), cls="chronicler-alert"))
    if canvas:
        canvas.blit_grid(SPIRIT_MSG_A, pal, 236, 66)
        canvas.save_png(preview_path, scale=2)

    # ===== 8. RARE 6-ACT GRAND CONVERGENCE LAYERS (163s prime, delay -114s) =====
    # Blazing simultaneous 4-elemental leylines
    ley_rb = RectBatch()
    draw_leyline_conduit(ley_rb, [(146, 62), (176, 56), (206, 54)], "#f06d2e", "#fff3c9", wide=True)
    draw_leyline_conduit(ley_rb, [(334, 62), (304, 56), (274, 54)], "#58b073", "#c9ffcb", wide=True)
    draw_leyline_conduit(ley_rb, [(170, 114), (202, 92), (222, 66)], "#f7cb5e", "#fff3c9", wide=True)
    draw_leyline_conduit(ley_rb, [(310, 114), (278, 92), (258, 66)], "#70d6eb", "#c2f7ff", wide=True)
    ley_rb.add(202, 50, 9, 9, "#f06d2e", 0.9)
    ley_rb.add(269, 50, 9, 9, "#58b073", 0.9)
    ley_rb.add(218, 62, 9, 9, "#f7cb5e", 0.9)
    ley_rb.add(253, 62, 9, 9, "#70d6eb", 0.9)
    parts.append(group(ley_rb.to_svg(), cls="raid-leylines"))

    # Awakened Plaza rings, Solar-Gold Eclipse Moon, Golden Dawn halo
    plaza_rb = RectBatch()
    plaza_rb.ellipse(240, 122, 36, 23, "#f7cb5e", 0.18)
    plaza_rb.ellipse(240, 122, 26, 17, "#70d6eb", 0.25)
    plaza_rb.ellipse(240, 122, 16, 10, "#fff3c9", 0.35)
    parts.append(group(plaza_rb.to_svg(), cls="raid-plaza"))

    ecl_rb = RectBatch()
    ecl_rb.ellipse(240, 11, 18, 11, "#f7cb5e", 0.22)
    ecl_rb.ellipse(240, 11, 11, 8, "#f7cb5e", 0.72)
    ecl_rb.ellipse(240, 11, 7, 5, "#fff3c9", 0.9)
    parts.append(group(ecl_rb.to_svg(), cls="raid-eclipse-gold"))

    dawn_rb = RectBatch()
    dawn_rb.add(0, 0, 480, 26, "#f7cb5e", 0.22 if light_mode else 0.12)
    dawn_rb.ellipse(240, 32, 110, 42, "#f7cb5e", 0.18 if light_mode else 0.12)
    dawn_rb.ellipse(240, 40, 62, 28, "#fff3c9", 0.26 if light_mode else 0.16)
    parts.append(group(dawn_rb.to_svg(), cls="raid-dawn"))

    # Act 2: Dedicated face-to-face Elder/Companion Farewell scenes + Elemental Blessing Rings
    elders_farewell = (
        # Fire: Dwarf Shieldbearer facing right <-> Dwarf Smith at (66,50)
        pixel_paths(DWARF_GUARD_A, pal, 48, 50)
        + group(pixel_paths(BUB_SWORD, pal, 50, 40), cls="fare-bub")
        + group(pixel_paths(VFX_BLESS_RING_FIRE, pal, 65, 58), cls="bless-ring")
        # Forest: Elven Elder Druid raising crystal staff <-> Elven Archer at (374,48)
        + pixel_paths(ELF_DRUID_CAST, pal, 356, 46)
        + group(pixel_paths(BUB_SPARK, pal, 358, 36), cls="fare-bub")
        + group(pixel_paths(VFX_BLESS_RING_FOREST, pal, 373, 56), cls="bless-ring")
        # Thunder: Companion Cleric facing left toward Hero at (96,120)
        + pixel_paths(CLERIC_CAST, pal, 114, 120, flip_x=True)
        + group(pixel_paths(BUB_SPARK, pal, 116, 110), cls="fare-bub")
        + group(pixel_paths(VFX_BLESS_RING_THUNDER, pal, 96, 128), cls="bless-ring")
        # Water: Tide Singer singing <-> Tide Guardian at (374,106)
        + pixel_paths(MER_SINGER_SING, pal, 356, 106)
        + group(pixel_paths(BUB_MUSIC, pal, 358, 96), cls="fare-bub")
        + group(pixel_paths(VFX_BLESS_RING_WATER, pal, 373, 114), cls="bless-ring")
    )
    parts.append(group(elders_farewell, cls="elder-farewell"))

    # Boss under multi-phase assault (roaring + shaking + white hit-flash)
    parts.append(group(
        pixel_paths(DRAGON_ROAR, pal, 218, 22)
        + group(rect(222, 26, 36, 22, "#fff3c9"), cls="raid-boss-flash"),
        cls="raid-boss",
    ))

    # Phase 1: Dragon tapered dark crimson breath vs Tide Guardian curved Water Barrier Dome
    parts.append(group(pixel_paths(VFX_DRAGON_BREATH, pal, 226, 34), cls="raid-dragon-breath"))
    parts.append(group(pixel_paths(VFX_WATER_DOME, pal, 221, 41), cls="raid-water-dome"))

    # Phase 1.5: 3 Elemental Infusion Orbs flying into Hero's raised blade (232,50)
    parts.append(group(rect(-2, -2, 5, 5, "#f06d2e") + rect(-1, -1, 3, 3, "#fff3c9"), cls="inf-fire"))
    parts.append(group(rect(-2, -2, 5, 5, "#58b073") + rect(-1, -1, 3, 3, "#c9ffcb"), cls="inf-forest"))
    parts.append(group(rect(-2, -2, 5, 5, "#70d6eb") + rect(-1, -1, 3, 3, "#c2f7ff"), cls="inf-water"))
    parts.append(group(pixel_paths(VFX_IMPACT_STAR, pal, 225, 44), cls="hero-charge"))

    # Phase 2: Sleek Pixel-Art Finishing Combo VFX
    parts.append(group(pixel_paths(VFX_FIRE_WAVE, pal, 210, 34), cls="raid-fire-a"))
    parts.append(group(pixel_paths(VFX_FIRE_WAVE, pal, 202, 40), cls="raid-fire-b"))
    parts.append(group(pixel_paths(VFX_SPIRIT_ARROW, pal, 0, 0, flip_x=True), cls="raid-arr-1"))
    parts.append(group(pixel_paths(VFX_SPIRIT_ARROW, pal, 0, 0, flip_x=True), cls="raid-arr-2"))
    # Sky lightning + tapered Golden Crescent Cross-Slash + 8-point Impact Stars
    bolt_svg = rect(238, 0, 3, 24, "#fff3c9") + rect(236, 8, 3, 14, "#70d6eb") + rect(241, 10, 3, 12, "#f7cb5e")
    parts.append(group(bolt_svg, cls="raid-sky-bolt"))
    parts.append(group(pixel_paths(VFX_CRESCENT_SLASH, pal, 226, 26), cls="raid-crescent"))
    parts.append(group(pixel_paths(VFX_IMPACT_STAR, pal, 218, 30) + pixel_paths(VFX_IMPACT_STAR, pal, 240, 34), cls="raid-imp-1"))
    parts.append(group(pixel_paths(VFX_IMPACT_CYAN, pal, 244, 30) + pixel_paths(VFX_IMPACT_STAR, pal, 232, 24), cls="raid-imp-2"))

    # Sequential Golden Seal Chains (Beat A -> Beat B + central lock rune)
    chain_a_rb = RectBatch()
    for k in range(0, 40, 3):
        chain_a_rb.add(218 + k, 24 + int(k * 0.6), 2, 2, "#f7cb5e")
        if k % 6 == 0:
            chain_a_rb.add(218 + k, 24 + int(k * 0.6), 1, 1, "#fff3c9")
    chain_b_rb = RectBatch()
    for k in range(0, 40, 3):
        chain_b_rb.add(258 - k, 24 + int(k * 0.6), 2, 2, "#f7cb5e")
        if k % 6 == 0:
            chain_b_rb.add(258 - k, 24 + int(k * 0.6), 1, 1, "#fff3c9")
    chain_b_rb.add(218, 38, 44, 2, "#f7cb5e")
    chain_b_rb.add(236, 33, 8, 8, "#f7cb5e")
    chain_b_rb.add(238, 35, 4, 4, "#fff3c9")
    parts.append(group(chain_a_rb.to_svg(), cls="raid-chain-a"))
    parts.append(group(chain_b_rb.to_svg(), cls="raid-chain-b"))

    # Golden victory stardust across all 5 realms
    dust_rb = RectBatch()
    for dx, dy, dc in [
        (60, 42, "#f7cb5e"), (110, 56, "#f06d2e"), (170, 38, "#fff3c9"), (215, 22, "#f7cb5e"),
        (264, 24, "#fff3c9"), (320, 40, "#8ce09b"), (390, 34, "#c9ffcb"), (430, 58, "#f7cb5e"),
        (82, 114, "#fff3c9"), (140, 108, "#f7cb5e"), (240, 110, "#fff3c9"), (342, 116, "#70d6eb"),
        (410, 110, "#c2f7ff"), (204, 88, "#f7cb5e"), (276, 86, "#f7cb5e"),
    ]:
        dust_rb.add(dx, dy, 2, 2, dc)
        dust_rb.add(dx + 6, dy - 6, 1, 1, "#fff3c9")
    parts.append(group(dust_rb.to_svg(), cls="raid-stardust"))

    # The 4 Storming Champions with stride-bob, farewell poses, combat poses, Hero Jump Slash, rally/defense/victory bubbles
    ch_dwarf = group(
        rect(0, 13, 14, 3, "#f06d2e", 0.42)
        + group(pixel_paths(DWARF_SMITH_A, pal, flip_x=True) + group(pixel_paths(BUB_HEART, pal, 2, -9), cls="fare-bub"), cls="raid-dw-fare")
        + group(group(group(pixel_paths(DWARF_SMITH_A, pal), cls="walk-a") + group(pixel_paths(DWARF_SMITH_B, pal), cls="walk-b"), cls="stride-bob"), cls="raid-dw-walk")
        + group(pixel_paths(DWARF_SMITH_UP, pal), cls="raid-dw-atk")
        + group(pixel_paths(BUB_SWORD, pal, 2, -9), cls="raid-rally-bub")
        + group(pixel_paths(BUB_EXCL, pal, 2, -9), cls="raid-def-bub")
        + group(pixel_paths(BUB_SWORD, pal, 2, -9), cls="raid-vic-bub"),
        cls="raid-dwarf",
    )
    ch_elf = group(
        rect(0, 15, 14, 3, "#58b073", 0.42)
        + group(pixel_paths(ELF_ARCHER_A, pal, flip_x=True) + group(pixel_paths(BUB_HEART, pal, 2, -9), cls="fare-bub"), cls="raid-dw-fare")
        + group(group(group(pixel_paths(ELF_ARCHER_A, pal, flip_x=True), cls="walk-a") + group(pixel_paths(ELF_ARCHER_B, pal, flip_x=True), cls="walk-b"), cls="stride-bob"), cls="raid-el-walk")
        + group(pixel_paths(ELF_ARCHER_SHOOT, pal, flip_x=True), cls="raid-el-atk")
        + group(pixel_paths(BUB_SPARK, pal, 2, -9), cls="raid-rally-bub")
        + group(pixel_paths(BUB_EXCL, pal, 2, -9), cls="raid-def-bub")
        + group(pixel_paths(BUB_STAR, pal, 2, -9), cls="raid-vic-bub"),
        cls="raid-elf",
    )
    ch_hero = group(
        rect(0, 15, 15, 3, "#f7cb5e", 0.48)
        + group(group(group(pixel_paths(HERO_A, pal), cls="walk-a") + group(pixel_paths(HERO_B, pal), cls="walk-b"), cls="stride-bob"), cls="raid-he-walk")
        + group(pixel_paths(HERO_BEAM, pal), cls="raid-he-atk")
        + group(pixel_paths(HERO_JUMP_SLASH, pal), cls="raid-he-jump")
        + group(pixel_paths(BUB_SWORD, pal, 3, -9), cls="fare-bub")
        + group(pixel_paths(BUB_SWORD, pal, 3, -9), cls="raid-rally-bub")
        + group(pixel_paths(BUB_STAR, pal, 3, -9), cls="raid-vic-bub"),
        cls="raid-hero",
    )
    ch_mer = group(
        rect(0, 15, 15, 3, "#70d6eb", 0.42)
        + group(pixel_paths(MER_GUARD_A, pal, flip_x=True) + group(pixel_paths(BUB_HEART, pal, 3, -9), cls="fare-bub"), cls="raid-dw-fare")
        + group(group(group(pixel_paths(MER_GUARD_A, pal, flip_x=True), cls="walk-a") + group(pixel_paths(MER_GUARD_B, pal, flip_x=True), cls="walk-b"), cls="stride-bob"), cls="raid-el-walk")
        + group(pixel_paths(MER_GUARD_A, pal, flip_x=True), cls="raid-el-atk")
        + group(pixel_paths(BUB_SPARK, pal, 3, -9), cls="raid-rally-bub")
        + group(pixel_paths(BUB_SPARK, pal, 3, -9), cls="raid-def-bub")
        + group(pixel_paths(BUB_HEART, pal, 3, -9), cls="raid-vic-bub"),
        cls="raid-mer",
    )
    parts.extend([ch_dwarf, ch_elf, ch_hero, ch_mer])

    # Render 3 dedicated Home Climax PNG previews for visual inspection
    if preview_path is not None:
        base_buf = bytearray(canvas.buf)

        def make_snap(filename: str) -> Tuple[PixelCanvas, RectBatch, Path]:
            sc = PixelCanvas(480, 270, base_bg)
            sc.buf[:] = base_buf
            return sc, RectBatch(sc), preview_path.with_name(filename)

        # 1. Act 2: Elder/Companion Farewells & Blessing Rings
        sc, sb, sp = make_snap("home_light_farewell_preview.png" if light_mode else "home_farewell_preview.png")
        draw_leyline_conduit(sb, [(146, 62), (176, 56), (206, 54)], "#f06d2e", "#fff3c9", wide=True)
        draw_leyline_conduit(sb, [(334, 62), (304, 56), (274, 54)], "#58b073", "#c9ffcb", wide=True)
        draw_leyline_conduit(sb, [(170, 114), (202, 92), (222, 66)], "#f7cb5e", "#fff3c9", wide=True)
        draw_leyline_conduit(sb, [(310, 114), (278, 92), (258, 66)], "#70d6eb", "#c2f7ff", wide=True)
        sb.ellipse(240, 122, 36, 23, "#f7cb5e", 0.22)
        sc.blit_grid(DWARF_GUARD_A, pal, 48, 50); sc.blit_grid(BUB_SWORD, pal, 50, 40)
        sc.blit_grid(DWARF_SMITH_A, pal, 66, 50, flip_x=True); sc.blit_grid(BUB_HEART, pal, 68, 41); sc.blit_grid(VFX_BLESS_RING_FIRE, pal, 65, 55)
        sc.blit_grid(ELF_DRUID_CAST, pal, 356, 46); sc.blit_grid(BUB_SPARK, pal, 358, 36)
        sc.blit_grid(ELF_ARCHER_A, pal, 374, 48, flip_x=True); sc.blit_grid(BUB_HEART, pal, 376, 39); sc.blit_grid(VFX_BLESS_RING_FOREST, pal, 373, 53)
        sc.blit_grid(HERO_A, pal, 96, 120); sc.blit_grid(BUB_SWORD, pal, 99, 111); sc.blit_grid(VFX_BLESS_RING_THUNDER, pal, 96, 125)
        sc.blit_grid(CLERIC_CAST, pal, 114, 120, flip_x=True); sc.blit_grid(BUB_SPARK, pal, 116, 110)
        sc.blit_grid(MER_SINGER_SING, pal, 356, 106); sc.blit_grid(BUB_MUSIC, pal, 358, 96)
        sc.blit_grid(MER_GUARD_A, pal, 374, 106, flip_x=True); sc.blit_grid(BUB_HEART, pal, 377, 97); sc.blit_grid(VFX_BLESS_RING_WATER, pal, 373, 111)
        sc.save_png(sp, scale=2)

        # 2. Act 4: Dragon Dark Breath blocked by Tide Guardian Water Dome
        sc, sb, sp = make_snap("home_light_defense_preview.png" if light_mode else "home_defense_preview.png")
        draw_leyline_conduit(sb, [(146, 62), (176, 56), (206, 54)], "#f06d2e", "#fff3c9", wide=True)
        draw_leyline_conduit(sb, [(334, 62), (304, 56), (274, 54)], "#58b073", "#c9ffcb", wide=True)
        draw_leyline_conduit(sb, [(170, 114), (202, 92), (222, 66)], "#f7cb5e", "#fff3c9", wide=True)
        draw_leyline_conduit(sb, [(310, 114), (278, 92), (258, 66)], "#70d6eb", "#c2f7ff", wide=True)
        sb.ellipse(240, 11, 16, 10, "#f7cb5e", 0.25)
        sc.blit_grid(DRAGON_ROAR, pal, 218, 22)
        sc.blit_grid(VFX_DRAGON_BREATH, pal, 226, 34)
        sc.blit_grid(DWARF_SMITH_UP, pal, 200, 52); sc.blit_grid(BUB_EXCL, pal, 202, 43)
        sc.blit_grid(HERO_BEAM, pal, 222, 54)
        sc.blit_grid(MER_GUARD_A, pal, 232, 52, flip_x=True); sc.blit_grid(BUB_SPARK, pal, 235, 43)
        sc.blit_grid(ELF_ARCHER_SHOOT, pal, 268, 50, flip_x=True); sc.blit_grid(BUB_EXCL, pal, 270, 41)
        sc.blit_grid(VFX_WATER_DOME, pal, 221, 41)
        sc.save_png(sp, scale=2)

        # 3. Act 5: Hero Airborne Finishing Cross-Slash + sleek VFX
        sc, sb, sp = make_snap("home_light_finisher_preview.png" if light_mode else "home_finisher_preview.png")
        draw_leyline_conduit(sb, [(146, 62), (176, 56), (206, 54)], "#f06d2e", "#fff3c9", wide=True)
        draw_leyline_conduit(sb, [(334, 62), (304, 56), (274, 54)], "#58b073", "#c9ffcb", wide=True)
        draw_leyline_conduit(sb, [(170, 114), (202, 92), (222, 66)], "#f7cb5e", "#fff3c9", wide=True)
        draw_leyline_conduit(sb, [(310, 114), (278, 92), (258, 66)], "#70d6eb", "#c2f7ff", wide=True)
        sb.ellipse(240, 11, 18, 11, "#f7cb5e", 0.25)
        sb.ellipse(240, 32, 96, 36, "#f7cb5e", 0.14)
        sb.add(238, 0, 3, 24, "#fff3c9"); sb.add(236, 8, 3, 14, "#70d6eb")
        sc.blit_grid(DRAGON_ROAR, pal, 218, 22)
        sc.blit_grid(VFX_FIRE_WAVE, pal, 210, 34)
        sc.blit_grid(VFX_FIRE_WAVE, pal, 202, 40)
        sc.blit_grid(VFX_SPIRIT_ARROW, pal, 250, 36, flip_x=True)
        sc.blit_grid(VFX_SPIRIT_ARROW, pal, 248, 44, flip_x=True)
        sc.blit_grid(VFX_CRESCENT_SLASH, pal, 226, 26)
        sc.blit_grid(VFX_IMPACT_STAR, pal, 218, 30)
        sc.blit_grid(VFX_IMPACT_CYAN, pal, 244, 30)
        sc.blit_grid(DWARF_SMITH_UP, pal, 200, 52)
        sc.blit_grid(HERO_JUMP_SLASH, pal, 232, 24)
        sc.blit_grid(MER_GUARD_A, pal, 246, 54, flip_x=True)
        sc.blit_grid(ELF_ARCHER_SHOOT, pal, 268, 50, flip_x=True)
        sc.save_png(sp, scale=2)

    return wrap_svg("0 0 480 270", "xMidYMid slice", css, "".join(parts))


# ---------------------------------------------------------------------------
# 3. CHAT MAP SVG (480x300) — Calm center + richly detailed elemental flanks
# ---------------------------------------------------------------------------

def build_chat_map(preview_path: Optional[Path] = None, light_mode: bool = False) -> str:
    rng = random.Random(303)
    pal = PAL_LIGHT if light_mode else PAL
    cmap = COLOR_MAP_LIGHT if light_mode else None
    base_bg = "#f5f0e4" if light_mode else "#0d0f17"
    canvas = PixelCanvas(480, 300, base_bg) if preview_path else None
    bg = RectBatch(canvas, color_map=cmap)

    bg.add(0, 0, 480, 300, "#0d0f17")
    for row in range(0, 300, 20):
        off = 12 if (row // 20) % 2 == 1 else 0
        for col in range(124, 356, 24):
            cx = col + off
            if cx + 22 <= 356:
                bg.add(cx, row, 22, 18, "#10131e")
                bg.add(cx, row, 22, 1, "#161b29", 0.5)
    # Subtle carved 4-elemental compass motif behind center reading area
    bg.ellipse(240, 150, 36, 26, "#141827", 0.55)
    bg.ellipse(240, 150, 24, 17, "#0d0f17", 0.65)
    bg.add(239, 114, 2, 72, "#1d2438", 0.4)
    bg.add(196, 149, 88, 2, "#1d2438", 0.4)

    # Ruin border walls framing center corridor
    for wy in range(0, 300, 10):
        bg.add(118, wy, 5, 9, "#1d2233")
        bg.add(122, wy, 1, 9, "#2d354f")
        bg.add(357, wy, 5, 9, "#1d2233")
        bg.add(357, wy, 1, 9, "#2d354f")

    # Rich organic flanking biome panels
    bg.add(0, 0, 118, 150, "#191012")
    bg.ellipse(58, 76, 56, 66, "#291618", jitter=rng)
    bg.ellipse(62, 78, 46, 52, "#331b1b", jitter=rng)
    add_noise(bg, rng, 6, 8, 112, 142, 65, ["#42211b", "#261416", "#542a20"])

    bg.add(0, 150, 118, 150, "#121624")
    bg.ellipse(58, 226, 56, 66, "#1e2438", jitter=rng)
    bg.ellipse(62, 228, 46, 52, "#262e47", jitter=rng)
    add_noise(bg, rng, 6, 158, 112, 292, 65, ["#313b59", "#171c2b", "#3d496e"])

    bg.add(362, 0, 118, 150, "#0c1b18")
    bg.ellipse(422, 76, 56, 66, "#132b26", jitter=rng)
    bg.ellipse(418, 78, 46, 52, "#1b3d33", jitter=rng)
    add_noise(bg, rng, 368, 8, 474, 142, 70, ["#244d3e", "#0d1f1a", "#30664d"])

    bg.add(362, 150, 118, 150, "#0d1c29")
    bg.ellipse(422, 226, 56, 66, "#143047", jitter=rng)
    bg.ellipse(418, 228, 46, 52, "#194261", jitter=rng)
    add_noise(bg, rng, 368, 158, 474, 292, 65, ["#215678", "#0d2233", "#2d6e94"])

    # Faint elemental leylines running from all 4 flanks toward top-center spire
    draw_leyline_conduit(bg, [(114, 72), (176, 36), (218, 28)], "#5c1f17", "#f06d2e")
    draw_leyline_conduit(bg, [(366, 72), (304, 36), (262, 28)], "#163b2a", "#58b073")
    draw_leyline_conduit(bg, [(114, 210), (146, 150), (222, 44)], "#4d3e17", "#f7cb5e")
    draw_leyline_conduit(bg, [(366, 210), (334, 150), (258, 44)], "#143c4d", "#70d6eb")

    # Top-Center Distant Dragon Spire
    draw_pointed_spire(bg, 206, 48, 16, 42, "#12101c", "#1b1729", "#2c2540")
    draw_pointed_spire(bg, 274, 48, 16, 42, "#12101c", "#1b1729", "#2c2540")
    bg.add(212, 0, 56, 46, "#171424")
    dragon_chat_svg = pixel_paths(DRAGON_UP, pal, 218, 6, canvas=canvas)

    # --- Top-Left: FIRE Caldera (richly dressed) ---
    draw_pointed_spire(bg, 26, 42, 34, 26, "#211216", "#2e181c", "#422124")
    bg.ellipse(26, 18, 8, 2, "#cf3f29"); bg.ellipse(26, 17, 5, 1, "#f7cb5e")
    for lx, ly, rx, ry in [(26, 34, 8, 6), (24, 52, 11, 8), (22, 74, 12, 10), (26, 98, 14, 10), (34, 118, 18, 8)]:
        bg.ellipse(lx, ly, rx, ry, "#9e2524")
        bg.ellipse(lx, ly, max(2, rx - 3), max(2, ry - 2), "#f06d2e")
        bg.ellipse(lx, ly, max(1, rx - 6), max(1, ry - 4), "#f7cb5e")
    bg.add(30, 68, 24, 16, "#353d57"); bg.add(32, 70, 20, 12, "#4e587a")
    bg.add(52, 22, 54, 34, "#24293b"); bg.add(56, 28, 46, 24, "#9e2524"); bg.add(62, 34, 34, 18, "#f06d2e")
    for px in (54, 70, 86, 100):
        bg.add(px, 24, 4, 32, "#4e587a")
    bg.add(52, 20, 54, 3, "#6e799c")
    bg.add(78, 102, 24, 16, "#2a232e"); bg.add(80, 98, 16, 6, "#45394a")
    anvil_c = pixel_paths(ANVIL, pal, 66, 78, canvas=canvas)
    braz_fc = pixel_paths(SEAL_BRAZIER, pal, 102, 68, canvas=canvas)

    # --- Bottom-Left: THUNDER Highland & Hero ---
    tower_c = pixel_paths(THUNDER_TOWER, pal, 82, 178, canvas=canvas)
    tent_c = pixel_paths(WAR_TENT, pal, 24, 188, canvas=canvas)
    c_extra_props: List[str] = [
        pixel_paths(DEAD_TREE, pal, 12, 174, canvas=canvas),
        pixel_paths(DEAD_TREE, pal, 94, 242, canvas=canvas),
        pixel_paths(PINE_TREE, pal, 62, 256, canvas=canvas),
    ]
    bg.add(8, 222, 14, 32, "#24293b"); bg.add(10, 214, 10, 10, "#353d57")
    bg.add(16, 242, 1, 5, "#dfe6f2"); bg.add(15, 243, 3, 1, "#f7cb5e")
    bg.add(54, 198, 2, 18, "#5c3926"); bg.add(56, 199, 6, 8, "#22468a"); bg.add(57, 201, 4, 4, "#f7cb5e")
    bg.add(32, 252, 46, 24, "#24293b"); bg.add(36, 256, 38, 16, "#313b59")
    braz_tc = pixel_paths(SEAL_BRAZIER, pal, 102, 206, canvas=canvas)

    # --- Top-Right: FOREST Elderwood ---
    for tx, ty in [(374, 18), (384, 34), (452, 16), (458, 34), (378, 96), (434, 106)]:
        c_extra_props.append(pixel_paths(PINE_TREE, pal, tx, ty, canvas=canvas))
    for bx, by in [(446, 54), (448, 86), (402, 114)]:
        c_extra_props.append(pixel_paths(THORN_BRAMBLE, pal, bx, by, canvas=canvas))
    for mx, my in [(394, 88), (416, 96), (444, 98)]:
        bg.add(mx, my, 4, 2, "#70d6eb"); bg.add(mx + 1, my - 1, 2, 1, "#c2f7ff"); bg.add(mx + 1, my + 2, 2, 2, "#c7e2f2")
    tree_c = pixel_paths(WORLD_TREE_CANOPY, pal, 396, 20, canvas=canvas)
    bg.add(374, 72, 92, 10, "#382218")
    for ex in range(376, 462, 5):
        bg.add(ex, 73, 4, 8, "#5c3926")
    braz_ec = pixel_paths(SEAL_BRAZIER, pal, 368, 68, canvas=canvas)

    # --- Bottom-Right: WATER Moonlake ---
    bg.add(370, 178, 100, 12, "#2a3548"); bg.add(374, 180, 92, 8, "#5c7594"); bg.add(376, 180, 88, 2, "#c7e2f2")
    bg.ellipse(422, 232, 46, 30, "#0f2b3d", jitter=rng)
    bg.ellipse(422, 232, 38, 24, "#184661")
    bg.ellipse(420, 232, 28, 17, "#256e8f")
    bg.add(402, 184, 12, 28, "#3fa4c4"); bg.add(405, 184, 6, 28, "#c2f7ff")
    bg.ellipse(408, 212, 9, 2, "#c2f7ff", 0.85)
    bg.add(380, 214, 80, 10, "#89adc7"); bg.add(380, 213, 80, 2, "#c7e2f2")
    bg.ellipse(438, 236, 14, 9, "#1c102e", 0.72)
    for lx, ly in [(388, 242), (404, 248), (448, 250)]:
        bg.ellipse(lx, ly, 4, 2, "#39825c"); bg.add(lx, ly - 1, 2, 1, "#ff9ea8")
    # Tide Crystal pedestal
    bg.add(426, 182, 12, 10, "#5c7594"); bg.add(430, 172, 4, 10, "#70d6eb"); bg.add(431, 173, 2, 7, "#c2f7ff")
    braz_wc = pixel_paths(SEAL_BRAZIER, pal, 368, 206, canvas=canvas)

    css = """
@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
.flick-a { animation: fA 0.55s steps(1,end) infinite; }
.flick-b { animation: fB 0.55s steps(1,end) infinite; }
@keyframes fA { 0%,49%{opacity:1;} 50%,100%{opacity:0;} }
@keyframes fB { 0%,49%{opacity:0;} 50%,100%{opacity:1;} }
.walk-a { animation: fA 0.45s steps(1,end) infinite; }
.walk-b { animation: fB 0.45s steps(1,end) infinite; }
.wing-a { animation: fA 0.7s steps(1,end) infinite; }
.wing-b { animation: fB 0.7s steps(1,end) infinite; }

.c-f-pulse { animation: cfP 23s linear -5s infinite; }
@keyframes cfP { 0%,65%{opacity:0;transform:translate(114px,72px);} 68%{opacity:1;transform:translate(114px,72px);} 84%{opacity:1;transform:translate(218px,28px);} 88%,100%{opacity:0;transform:translate(218px,28px);} }
.c-e-pulse { animation: ceP 31s linear -11s infinite; }
@keyframes ceP { 0%,65%{opacity:0;transform:translate(366px,72px);} 68%{opacity:1;transform:translate(366px,72px);} 84%{opacity:1;transform:translate(262px,28px);} 88%,100%{opacity:0;transform:translate(262px,28px);} }
.c-t-pulse { animation: ctP 37s linear -19s infinite; }
@keyframes ctP { 0%,65%{opacity:0;transform:translate(114px,210px);} 68%{opacity:1;transform:translate(114px,210px);} 84%{opacity:1;transform:translate(222px,44px);} 88%,100%{opacity:0;transform:translate(222px,44px);} }
.c-w-pulse { animation: cwP 41s linear -25s infinite; }
@keyframes cwP { 0%,65%{opacity:0;transform:translate(366px,210px);} 68%{opacity:1;transform:translate(366px,210px);} 84%{opacity:1;transform:translate(258px,44px);} 88%,100%{opacity:0;transform:translate(258px,44px);} }

.cf-sm { animation: cfSm 23s linear -5s infinite; }
@keyframes cfSm { 0%,100%{transform:translate(58px,68px);} 40%{transform:translate(82px,68px);} 60%{transform:translate(62px,68px);} }
.cf-mag { animation: cfMag 23s ease-in-out -5s infinite; }
@keyframes cfMag { 0%,52%,80%,100%{opacity:0;transform:translate(18px,84px);} 60%,72%{opacity:1;transform:translate(24px,68px);} }

.ct-hero { animation: ctH 37s linear -19s infinite; }
@keyframes ctH { 0%,100%{transform:translate(52px,214px);} 38%{transform:translate(72px,214px);} 62%{transform:translate(42px,214px);} }
.ct-skel { animation: ctS 37s linear -19s infinite; }
@keyframes ctS { 0%,46%,75%,100%{opacity:0;transform:translate(12px,215px);} 54%,68%{opacity:1;transform:translate(28px,215px);} }
.ct-bolt { animation: ctB 37s steps(1,end) -19s infinite; }
@keyframes ctB { 0%,48%,52%,100%{opacity:0;} 49%,51%{opacity:1;} }

.ce-arch { animation: ceA 31s linear -11s infinite; }
@keyframes ceA { 0%,100%{transform:translate(390px,62px);} 45%{transform:translate(422px,62px);} 68%{transform:translate(414px,62px);} }
.ce-gob { animation: ceG 31s linear -11s infinite; }
@keyframes ceG { 0%,48%,74%,100%{opacity:0;transform:translate(462px,64px);} 54%,66%{opacity:1;transform:translate(442px,64px);} }

.cw-gd { animation: cwG 41s linear -25s infinite; }
@keyframes cwG { 0%,100%{transform:translate(384px,200px);} 42%{transform:translate(424px,200px);} 66%{transform:translate(416px,200px);} }
.cw-jel { animation: cwJ 41s linear -25s infinite; }
@keyframes cwJ { 0%,44%,72%,100%{opacity:0;transform:translate(440px,240px);} 52%,66%{opacity:1;transform:translate(436px,222px);} }

/* TEXT-SAFE RARE GRAND CONVERGENCE ON CHAT (179s prime, delay -136s; first at t~14.4s) */
.c-raid-ley { animation: crLey 179s ease-in-out -136s infinite; }
@keyframes crLey { 0%,83.8%,99.4%,100%{opacity:0;} 85.6%,97.8%{opacity:0.95;} 98.6%{opacity:0.5;} }
.c-raid-fare { animation: crFare 179s steps(1,end) -136s infinite; }
@keyframes crFare { 0%,84.4%{opacity:0;} 84.5%,88.0%{opacity:1;} 88.1%,100%{opacity:0;} }
.c-raid-hide { animation: crHide 179s steps(1,end) -136s infinite; }
@keyframes crHide { 0%,88.7%{opacity:1;} 88.8%,99.1%{opacity:0;} 99.2%,100%{opacity:1;} }
.c-raid-boss { animation: crBoss 179s steps(1,end) -136s infinite; }
@keyframes crBoss {
  0%,88.7%,99.2%,100%{opacity:0;transform:translate(0px,0px);}
  88.8%,91.9%{opacity:1;transform:translate(0px,0px);}
  92.1%{opacity:1;transform:translate(-2px,0px);}
  92.5%{opacity:1;transform:translate(2px,0px);}
  92.9%{opacity:1;transform:translate(-2px,1px);}
  93.4%{opacity:1;transform:translate(2px,-1px);}
  93.9%{opacity:1;transform:translate(-2px,0px);}
  94.4%,95.2%{opacity:1;transform:translate(0px,0px);}
  95.3%,99.1%{opacity:0.42;transform:translate(0px,1px);}
}
.c-raid-breath { animation: crBr 179s ease-out -136s infinite; }
@keyframes crBr { 0%,88.8%,91.2%,100%{opacity:0;transform:translate(0px,-3px);} 89.2%,90.9%{opacity:0.92;transform:translate(0px,0px);} }
.c-raid-dome { animation: crDm 179s ease-out -136s infinite; }
@keyframes crDm { 0%,88.8%,91.3%,100%{opacity:0;transform:translate(0px,2px);} 89.1%,91.0%{opacity:0.95;transform:translate(0px,0px);} }
.c-raid-slash { animation: crSl 179s steps(1,end) -136s infinite; }
@keyframes crSl { 0%,91.9%,92.7%,93.4%,94.2%,95.2%,100%{opacity:0;} 92.0%,92.6%,92.9%,93.3%,93.7%,94.1%,94.6%,95.0%{opacity:1;} }
.c-raid-chain-a { animation: crChA 179s ease-in-out -136s infinite; }
.c-raid-chain-b { animation: crChB 179s ease-in-out -136s infinite; }
@keyframes crChA { 0%,95.0%,99.3%,100%{opacity:0;} 95.6%,98.8%{opacity:1;} }
@keyframes crChB { 0%,95.6%,99.3%,100%{opacity:0;} 96.2%,98.8%{opacity:1;} }
.c-raid-flank { animation: crFl 179s ease-out -136s infinite; }
@keyframes crFl { 0%,95.8%,99.4%,100%{opacity:0;transform:translate(0px,6px);} 97.0%,98.6%{opacity:0.95;transform:translate(0px,-8px);} }
"""

    # Chat-safe Grand Convergence overlay elements (center reading column stays calm!)
    c_ley_rb = RectBatch()
    draw_leyline_conduit(c_ley_rb, [(114, 72), (176, 36), (218, 28)], "#f06d2e", "#fff3c9", wide=True)
    draw_leyline_conduit(c_ley_rb, [(366, 72), (304, 36), (262, 28)], "#58b073", "#c9ffcb", wide=True)
    draw_leyline_conduit(c_ley_rb, [(114, 210), (146, 150), (222, 44)], "#f7cb5e", "#fff3c9", wide=True)
    draw_leyline_conduit(c_ley_rb, [(366, 210), (334, 150), (258, 44)], "#70d6eb", "#c2f7ff", wide=True)

    c_fare_svg = (
        pixel_paths(BUB_SWORD, pal, 36, 52)
        + pixel_paths(BUB_SPARK, pal, 70, 202)
        + pixel_paths(BUB_SPARK, pal, 378, 52)
        + pixel_paths(BUB_MUSIC, pal, 382, 188)
    )

    c_slash_svg = (
        rect(238, 0, 3, 18, "#fff3c9")
        + pixel_paths(VFX_CRESCENT_SLASH, pal, 226, 8)
        + pixel_paths(VFX_IMPACT_STAR, pal, 218, 12)
        + pixel_paths(VFX_IMPACT_CYAN, pal, 246, 14)
    )

    c_chain_a_rb = RectBatch()
    c_chain_b_rb = RectBatch()
    for k in range(0, 40, 3):
        c_chain_a_rb.add(218 + k, 8 + int(k * 0.6), 2, 2, "#f7cb5e")
        c_chain_b_rb.add(258 - k, 8 + int(k * 0.6), 2, 2, "#f7cb5e")
    c_chain_b_rb.add(218, 22, 44, 2, "#f7cb5e")
    c_chain_b_rb.add(236, 17, 8, 8, "#f7cb5e")
    c_chain_b_rb.add(238, 19, 4, 4, "#fff3c9")

    c_flank_rb = RectBatch()
    for fx, fy, fc in [
        (24, 54, "#f7cb5e"), (68, 42, "#f06d2e"), (92, 92, "#fff3c9"),
        (36, 196, "#f7cb5e"), (84, 232, "#70d6eb"), (18, 250, "#fff3c9"),
        (392, 46, "#8ce09b"), (442, 62, "#c9ffcb"), (414, 108, "#f7cb5e"),
        (396, 194, "#70d6eb"), (448, 222, "#c2f7ff"), (424, 258, "#f7cb5e"),
    ]:
        c_flank_rb.add(fx, fy, 2, 2, fc)
        c_flank_rb.add(fx + 5, fy - 5, 1, 1, "#fff3c9")

    parts: List[str] = [
        bg.to_svg(),
        group(dragon_chat_svg, cls="c-raid-hide"),
        *c_extra_props,
        anvil_c, braz_fc,
        tower_c, tent_c, braz_tc,
        tree_c, braz_ec,
        braz_wc,
        animated_flame(106, 66, "#fff3c9", "#f7cb5e", "#f06d2e"),
        animated_flame(106, 204, "#fff3c9", "#f7cb5e", "#6ca4f2"),
        animated_flame(372, 66, "#c9ffcb", "#8ce09b", "#39825c"),
        animated_flame(372, 204, "#c2f7ff", "#70d6eb", "#256e8f"),
        animated_flame(50, 218, "#fff3c9", "#f7cb5e", "#f06d2e"),
        group(c_ley_rb.to_svg(), cls="c-raid-ley"),
        group(c_fare_svg, cls="c-raid-fare"),
        group(rect(-2, -2, 4, 4, "#f06d2e") + rect(-1, -1, 2, 2, "#fff3c9"), cls="c-f-pulse"),
        group(rect(-2, -2, 4, 4, "#58b073") + rect(-1, -1, 2, 2, "#c9ffcb"), cls="c-e-pulse"),
        group(rect(-2, -2, 4, 4, "#f7cb5e") + rect(-1, -1, 2, 2, "#fff3c9"), cls="c-t-pulse"),
        group(rect(-2, -2, 4, 4, "#70d6eb") + rect(-1, -1, 2, 2, "#c2f7ff"), cls="c-w-pulse"),
        group(pixel_paths(DRAGON_ROAR, pal, 218, 6), cls="c-raid-boss"),
        group(pixel_paths(VFX_DRAGON_BREATH, pal, 226, 18), cls="c-raid-breath"),
        group(pixel_paths(VFX_WATER_DOME, pal, 221, 26), cls="c-raid-dome"),
        group(c_slash_svg, cls="c-raid-slash"),
        group(c_chain_a_rb.to_svg(), cls="c-raid-chain-a"),
        group(c_chain_b_rb.to_svg(), cls="c-raid-chain-b"),
        group(c_flank_rb.to_svg(), cls="c-raid-flank"),
        group(pixel_paths(DWARF_SMITH_A, pal), cls="cf-sm"),
        pixel_paths(DWARF_GUARD_A, pal, 34, 62, flip_x=True, canvas=canvas),
        group(pixel_paths(MAGMA_A, pal), cls="cf-mag"),
        group(pixel_paths(HERO_A, pal, flip_x=True), cls="ct-hero"),
        pixel_paths(CLERIC_A, pal, 68, 212, canvas=canvas),
        group(pixel_paths(SKEL_A, pal), cls="ct-skel"),
        group(rect(91, 152, 3, 28, "#fff3c9") + rect(89, 168, 3, 18, "#70d6eb"), cls="ct-bolt"),
        group(pixel_paths(ELF_ARCHER_A, pal), cls="ce-arch"),
        pixel_paths(ELF_DRUID_A, pal, 376, 62, canvas=canvas),
        group(pixel_paths(GOBLIN_A, pal, flip_x=True), cls="ce-gob"),
        group(pixel_paths(FAIRY_A, pal), cls="wing-a", transform="translate(414 26)"),
        group(pixel_paths(MER_GUARD_A, pal), cls="cw-gd"),
        pixel_paths(MER_SINGER_A, pal, 380, 198, canvas=canvas),
        group(pixel_paths(JELLY_A, pal), cls="cw-jel"),
    ]

    if canvas:
        canvas.blit_grid(DWARF_SMITH_DOWN, pal, 60, 68)
        canvas.blit_grid(MAGMA_A, pal, 20, 72)
        canvas.blit_grid(HERO_BEAM, pal, 44, 214, flip_x=True)
        canvas.blit_grid(SKEL_A, pal, 22, 215)
        canvas.blit_grid(ELF_ARCHER_SHOOT, pal, 412, 62)
        canvas.blit_grid(GOBLIN_A, pal, 444, 64, flip_x=True)
        canvas.blit_grid(MER_GUARD_A, pal, 416, 200)
        canvas.blit_grid(JELLY_A, pal, 436, 222)
        canvas.blit_grid(FAIRY_A, pal, 414, 26)
        canvas.save_png(preview_path, scale=2)
        # Render sleek Chat Climax preview snapshot
        cc = PixelCanvas(480, 300, base_bg)
        cc.buf[:] = canvas.buf
        cb = RectBatch(cc)
        draw_leyline_conduit(cb, [(114, 72), (176, 36), (218, 28)], "#f06d2e", "#fff3c9", wide=True)
        draw_leyline_conduit(cb, [(366, 72), (304, 36), (262, 28)], "#58b073", "#c9ffcb", wide=True)
        draw_leyline_conduit(cb, [(114, 210), (146, 150), (222, 44)], "#f7cb5e", "#fff3c9", wide=True)
        draw_leyline_conduit(cb, [(366, 210), (334, 150), (258, 44)], "#70d6eb", "#c2f7ff", wide=True)
        cc.blit_grid(DRAGON_ROAR, pal, 218, 6)
        cb.add(238, 0, 3, 18, "#fff3c9")
        cc.blit_grid(VFX_CRESCENT_SLASH, pal, 226, 8)
        cc.blit_grid(VFX_IMPACT_STAR, pal, 218, 12)
        cc.blit_grid(VFX_IMPACT_CYAN, pal, 246, 14)
        for fx, fy, fc in [(24, 54, "#f7cb5e"), (68, 42, "#f06d2e"), (36, 196, "#f7cb5e"), (392, 46, "#8ce09b"), (448, 222, "#c2f7ff")]:
            cb.add(fx, fy, 2, 2, fc)
        cc.save_png(preview_path.with_name("chat_light_climax_preview.png" if light_mode else "chat_climax_preview.png"), scale=2)

    return wrap_svg("0 0 480 300", "xMidYMid slice", css, "".join(parts))


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Dark Realm RPG pixel-art SVG assets (Dark + Light).")
    parser.add_argument("--preview", type=Path, default=None, help="Optional directory to export 2x PNG preview snapshots.")
    args = parser.parse_args()

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    preview_dir: Optional[Path] = args.preview
    if preview_dir is not None:
        preview_dir.mkdir(parents=True, exist_ok=True)

    logo = build_logo((preview_dir / "logo_preview.png") if preview_dir else None)
    home_dark = build_home_map((preview_dir / "home_preview.png") if preview_dir else None, light_mode=False)
    chat_dark = build_chat_map((preview_dir / "chat_preview.png") if preview_dir else None, light_mode=False)
    home_light = build_home_map((preview_dir / "home_light_preview.png") if preview_dir else None, light_mode=True)
    chat_light = build_chat_map((preview_dir / "chat_light_preview.png") if preview_dir else None, light_mode=True)

    for name, content in [
        ("logo.svg", logo),
        ("home-map.svg", home_dark),
        ("chat-map.svg", chat_dark),
        ("home-map-light.svg", home_light),
        ("chat-map-light.svg", chat_light),
    ]:
        p = ASSETS_DIR / name
        p.write_text(content, encoding="utf-8", newline="\n")
        print(f"Wrote {p} ({p.stat().st_size:,} bytes)")
    if preview_dir is not None:
        print(f"Wrote PNG previews to {preview_dir}")


if __name__ == "__main__":
    main()
