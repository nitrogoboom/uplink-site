"""Draws ai.svg (Services: AI assistants) from a world-space description.
Edit the numbers below and run again; don't hand-edit the SVG.
usage: python tools/gen_ai.py src/assets/img/ai.svg
World: 1 unit = 23px. x runs right-down, y left-down, z up. Desk's back-left corner is the origin.
The help desk's desk and monitor, with an assistant answering on screen from a stack of the company's own files,
the top one locked: the assistant reads only what the person asking may open.
"""
import sys
from shapely.ops import unary_union
from iso import W, fmt
from isoprops import monitor, screen_glass, on_top, rect
from isogen import ORANGE, BLUE, INK, faces, label, doc, write, silhouette, floor_grid, disc_arcs, label_text_gaps, ROOMY_PAD
import palette as pal

w = W(0, 0, 23)                       # inside the group's translate(265.7,200.9)
GREEN = pal.GREEN

DESK = (0, 8, 0, 3.5, 0, 2.625)       # x0 x1 y0 y1 z0 z1 (the isoprops grid: x, y in 0.25s, z in 0.125s)
TOP = DESK[5]
MON_PARTS, SCREEN = monitor(4, 0.75, TOP, '+y')
MONITOR = dict(MON_PARTS)['panel']
KEYBOARD = (2.5, 5.5, 1.5, 2.5, TOP, TOP + 0.125)
MOUSE = (6.0, 6.5, 1.75, 2.5, TOP, TOP + 0.125)

# the chat on the screen: local units, u across from the screen's left edge, v down from its top
SPARK = (0.42, 0.78, 0.2)             # the assistant's mark: centre u, v and radius (a four-point star)
QUESTION = (1.38, 0.5, 1.9, 0.42)     # the person's question, right
ANSWER = (0.22, 1.12, 3.1, 0.66)      # the assistant's answer, left, three lines
SOURCE = (0.22, 1.94, 1.3, 0.34)      # the file it read, a chip under the answer

FILE = (3.75, 2.5, 0.25)              # width (x), depth (y), thickness
FILES = [(9.5, -2.25, 7.75, True), (9.25, -2.0, 5.0, False), (9.0, -1.75, 2.5, False)]   # x0, y0, z0, locked; top to bottom
SHADOW = (0.4, 0.35, 5)               # soft floor shadow under the bottom file: opacity, inset (units), blur (px)
LINK = 0.6                            # the dashed line from the files to the screen: opacity

DISC = (5.5, 1.5, 7.65)               # floor disc centre x, y and radius

LABELS = [
    dict(dot=(3.1, MONITOR[3], MONITOR[5] - 0.16 - 1.05), elbow=(43.7, -124.0), x=16.7, title='AI ASSISTANT', sub='Copilot or Gemini', tw=95, sw=88, colour=ORANGE),
    dict(dot=(FILES[2][0] + FILE[0] - 0.55, FILES[2][1] + FILE[1] / 2, FILES[2][2] + FILE[2]), elbow=(250.9, 145.1), x=223.9, title='YOUR FILES', sub='only what each person may open', tw=80, sw=155, colour=BLUE),
]
COMPACT = dict(crop=(165, 38, 470, 352.5), scale=1.6, labels=[
    dict(dot=LABELS[0]['dot'], elbow=(116.0, -147.9), x=74.3, title='AI ASSISTANT', sub='Copilot or Gemini', tw=95, sw=88, colour=ORANGE, anchor='end'),
    dict(dot=(9.5, 0.4, FILES[2][2] + FILE[2]), elbow=(148.3, 124.9), x=189.3, title='YOUR FILES', sub='only what each\nperson may open', tw=80, sw=80, colour=BLUE, anchor='start'),
])
TITLE = 'An AI assistant answering on screen from a stack of the company files, the top one locked'


def file_boxes():
    fw, fd, fh = FILE
    return [(x0, x0 + fw, y0, y0 + fd, z0, z0 + fh) for x0, y0, z0, _l in FILES]


def objects():
    return [DESK] + [b for _n, b in MON_PARTS] + [KEYBOARD, MOUSE] + file_boxes()


def hidden(compact=False):
    gaps = ([g for L in COMPACT['labels'] for g in label_text_gaps(L, COMPACT['scale'])] if compact
            else [g for L in LABELS for g in label_text_gaps(dict(L, anchor='end'), pad=ROOMY_PAD)])
    return unary_union([silhouette(w, *b) for b in objects()] + gaps)


def spark(u, v, r, fill):
    """Four-point star: the usual mark for an assistant."""
    k = r * 0.32
    pts = [(u, v - r), (u + k, v - k), (u + r, v), (u + k, v + k), (u, v + r), (u - k, v + k), (u - r, v), (u - k, v - k)]
    return f'<polygon points="{" ".join(f"{a:.3g},{b:.3g}" for a, b in pts)}" fill="{fill}"/>'


def chat():
    sw, line = SCREEN[2], pal.EDGE
    out = [rect(0, 0, sw, 0.36, pal.APP_BAR, 0.08)]
    out += [f'<circle cx="{0.2 + k * 0.17:g}" cy="0.18" r="0.055" fill="{c}"/>' for k, c in enumerate((pal.RED_DOT, ORANGE, GREEN))]
    u, v, wd, ht = QUESTION
    out.append(rect(u, v, wd, ht, pal.BUBBLE, 0.16))
    out.append(rect(u + 0.18, v + ht / 2 - 0.035, wd - 0.6, 0.07, line, 0.035, ' fill-opacity="0.55"'))
    out.append(spark(*SPARK, ORANGE))
    u, v, wd, ht = ANSWER
    out.append(rect(u, v, wd, ht, ORANGE, 0.16))
    out += [rect(u + 0.18, v + 0.13 + n * 0.16, wd - f, 0.07, INK, 0.035, f' fill-opacity="{0.55 - n * 0.08:g}"')
            for n, f in enumerate((0.45, 0.8, 1.4))]
    u, v, wd, ht = SOURCE
    out.append(rect(u, v, wd, ht, pal.BUBBLE, 0.12, f' stroke="{BLUE}" stroke-width="1" vector-effect="non-scaling-stroke"'))
    out.append(rect(u + 0.14, v + 0.08, 0.14, 0.18, BLUE, 0.02))
    out.append(rect(u + 0.4, v + ht / 2 - 0.035, wd - 0.6, 0.07, line, 0.035, ' fill-opacity="0.55"'))
    return screen_glass(w, SCREEN, ''.join(out))


def file_card(b, locked):
    """A document on a file's top face: a folder tab, a title and two lines, and a lock on the top one."""
    x0, x1, y0, y1, _z0, z1 = b
    cw, cd = x1 - x0, y1 - y0
    out = [rect(0, 0, 1.1, 0.26, BLUE, 0.06),
           rect(0.55, 0.62, 2.0, 0.2, pal.EDGE, 0.1, ' fill-opacity="0.6"'),
           rect(0.55, 1.1, 2.6, 0.14, pal.EDGE, 0.07, ' fill-opacity="0.28"'),
           rect(0.55, 1.42, 1.8, 0.14, pal.EDGE, 0.07, ' fill-opacity="0.28"')]
    if locked:   # a padlock: body and shackle, in the corner
        px, py = cw - 1.1, cd - 0.95
        out.append(f'<path d="M{px + 0.2:g},{py + 0.3:g}v-0.12a0.2,0.2 0 0 1 0.4,0v0.12" fill="none" stroke="{ORANGE}" '
                   f'stroke-width="2" vector-effect="non-scaling-stroke" stroke-linecap="round"/>')
        out.append(rect(px + 0.08, py + 0.3, 0.64, 0.46, ORANGE, 0.08))
    return f'<g transform="{on_top(w, x0, y0, z1)}">' + ''.join(out) + '</g>'


def link():
    """Dashed line from the top file to the screen's right edge: where the answer came from."""
    x0, x1, y0, y1, _z0, z1 = file_boxes()[0]
    a = w.p((x0 + x1) / 2 - 0.6, (y0 + y1) / 2, z1)
    _f, (sx, sy, sz), sw, sh = SCREEN
    b = w.p(sx + sw - 0.1, sy, sz - sh * 0.55)
    return (f'<polyline class="mark" points="{fmt(a[0])},{fmt(a[1])} {fmt(b[0])},{fmt(b[1])}" fill="none" stroke="{BLUE}" '
            f'stroke-width="1.4" stroke-opacity="{LINK}" stroke-dasharray="4 4"/>'
            f'<circle class="mark" cx="{fmt(b[0])}" cy="{fmt(b[1])}" r="2.5" fill="{BLUE}"/>')


def shadow():
    op, inset, blur = SHADOW
    x0, x1, y0, y1, _z0, _z1 = file_boxes()[-1]
    x0, x1, y0, y1 = x0 + inset, x1 - inset, y0 + inset, y1 - inset
    return (f'<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="{blur}"/></filter>'
            f'<polygon class="shadow" points="{w.pts((x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0))}" fill="{pal.DROP}" fill-opacity="{op}" filter="url(#soft)"/>')


def build(compact=False):
    mask = hidden(compact)
    body = [floor_grid(w, DISC[:2], DISC[2], mask) + disc_arcs(w, DISC[2], *DISC[:2], mask=mask), shadow()]
    body += faces(w, *DESK)
    for _n, b in MON_PARTS: body += faces(w, *b)
    body.append(chat())
    body += faces(w, *KEYBOARD) + faces(w, *MOUSE)
    for b, (*_, locked) in zip(file_boxes(), FILES):
        body += faces(w, *b) + [file_card(b, locked)]
    body.append(link())
    if compact:
        for L in COMPACT['labels']:
            body += label(w.p(*L['dot']), L['elbow'], L['x'], L['title'], L['sub'], colour=L['colour'], anchor=L['anchor'], scale=COMPACT['scale'])
        return doc(TITLE, body, translate=(265.7, 200.9), crop=COMPACT['crop'])
    for L in LABELS:
        body += label(w.p(*L['dot']), L['elbow'], L['x'], L['title'], L['sub'], colour=L['colour'], anchor='end')
    return doc(TITLE, body, translate=(265.7, 200.9))


if __name__ == '__main__':
    write(sys.argv[1], build())
    write(sys.argv[1].replace('.svg', '-compact.svg'), build(compact=True))     # phone cut, served by <picture> on small screens
