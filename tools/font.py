"""Builds assets/fonts/bonehead.woff2, the game's own pixel lettering as a web font.

The game draws every word itself from hand-drawn bitmaps (FONT in dist/js/core/font.js in the Bonehead repo);
it has no font file. This reads those bitmaps through node and traces each glyph's pixels into one outline, so
the site's headings are the same letters, pixel for pixel. Rerun it when the game's letters change:

    uv run --with fonttools --with brotli python3 tools/font.py

Metrics: one game pixel is 100 units on a 1000-unit em, so the font is 10 pixels tall (FONT.line) and a
font-size that is a multiple of 10px lands every pixel on whole CSS pixels. Capitals stand 7 pixels on the
baseline and descenders drop 2 below it, as in the game. Each glyph advances its width plus one pixel, which
is FONT.space, the gap the game leaves between letters.
"""
import json, os, re, subprocess
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

GAME = os.path.expanduser(os.environ.get('BONEHEAD', '~/dev/Bonehead'))
SRC = os.path.join(GAME, 'dist/js/core/font.js')
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets/fonts/bonehead.woff2')
PX, CAP = 100, 7

js = f"""const m = await import('file://{SRC}');
const f = m.FONT; console.log(JSON.stringify({{ space: f.space, glyphs: Object.fromEntries(Object.entries(f.glyphs).map(([c, g]) => [c, g.rows])) }}));"""
font = json.loads(subprocess.run(['node', '--input-type=module', '-e', js], check=True, capture_output=True, text=True).stdout)
# ALIAS is not exported (curly quotes, dashes, no-break spaces drawn with another glyph), so read it from the source.
alias_src = re.search(r'const ALIAS = (\{.*?\});', open(SRC).read(), re.S).group(1)
alias = json.loads(subprocess.run(['node', '-e', f'console.log(JSON.stringify({alias_src}))'], check=True, capture_output=True, text=True).stdout)

def outline(rows):
    """The pixels' outer edges as closed loops, clockwise (TrueType's outer direction), with shared edges removed."""
    edges = set()
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch != '#': continue
            x0, x1, y1 = c * PX, (c + 1) * PX, (CAP - r) * PX
            y0 = y1 - PX
            for e in (((x0, y0), (x0, y1)), ((x0, y1), (x1, y1)), ((x1, y1), (x1, y0)), ((x1, y0), (x0, y0))):
                if (e[1], e[0]) in edges: edges.discard((e[1], e[0]))
                else: edges.add(e)
    nxt = {}
    for a, b in edges: nxt.setdefault(a, []).append(b)
    loops = []
    while nxt:
        start = next(iter(nxt)); loop, p = [start], start
        while True:
            q = nxt[p].pop()
            if not nxt[p]: del nxt[p]
            if q == start: break
            loop.append(q); p = q
        # drop points in the middle of a straight run
        loop = [p for i, p in enumerate(loop)
                if not ((loop[i - 1][0] == p[0] == loop[(i + 1) % len(loop)][0]) or (loop[i - 1][1] == p[1] == loop[(i + 1) % len(loop)][1]))]
        loops.append(loop)
    return loops

names, glyphs, widths, cmap = ['.notdef'], {}, {}, {}
pen = TTGlyphPen(None)
for x0, y0, x1, y1 in ((50, 0, 450, 700), (150, 100, 350, 600)):     # .notdef: a hollow box
    pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)] if x0 == 50 else [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    pen.moveTo(pts[0]); [pen.lineTo(p) for p in pts[1:]]; pen.closePath()
glyphs['.notdef'], widths['.notdef'] = pen.glyph(), (500, 50)

for ch, rows in font['glyphs'].items():
    name = f'uni{ord(ch):04X}'
    pen = TTGlyphPen(None)
    for loop in outline(rows):
        pen.moveTo(loop[0]); [pen.lineTo(p) for p in loop[1:]]; pen.closePath()
    w = max(len(r) for r in rows)
    names.append(name); glyphs[name] = pen.glyph(); widths[name] = ((w + font['space']) * PX, 0)
    cmap[ord(ch)] = name
for ch, to in alias.items():
    if ord(ch) not in cmap and ord(to) in cmap: cmap[ord(ch)] = cmap[ord(to)]

fb = FontBuilder(1000, isTTF=True)
fb.setupGlyphOrder(names)
fb.setupCharacterMap(cmap)
fb.setupGlyf(glyphs)
fb.setupHorizontalMetrics(widths)
fb.setupHorizontalHeader(ascent=800, descent=-200)
fb.setupNameTable({'familyName': 'Bonehead Pixel', 'styleName': 'Regular', 'psName': 'BoneheadPixel-Regular',
                   'copyright': 'Bonehead lettering, Beautiful Distraction'})
fb.setupOS2(sTypoAscender=800, sTypoDescender=-200, sTypoLineGap=0, usWinAscent=800, usWinDescent=200,
            sxHeight=500, sCapHeight=700, fsType=0)
fb.setupPost()
fb.font.flavor = 'woff2'
fb.save(OUT)
print(f'{len(names) - 1} glyphs, {len(cmap)} characters -> {os.path.normpath(OUT)} ({os.path.getsize(OUT)} bytes)')
