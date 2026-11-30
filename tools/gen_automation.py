"""Draws automation.svg (Services: workflow automation) from a world-space description.
Edit the numbers below and run again; don't hand-edit the SVG.
usage: python tools/gen_automation.py src/assets/img/automation.svg
World: 1 unit = 28px. Origin = floor disc centre. x runs right-down, y left-down, z up.
A request comes in on the left (an email), runs along the floor into the automation (the amber block, a gear on
top) and comes out on the right as finished work (a filled-in sheet, ticked). The two sides mirror each other
across the screen's middle: (x, y) on one is (y, x) on the other.
"""
import sys
from shapely.ops import unary_union
from iso import W, fmt
from isoprops import on_top, rect
from isogen import FACES, HIGH, ORANGE, BLUE, faces, label, doc, write, silhouette, floor_grid, disc_arcs, label_text_gaps
import palette as pal

w = W(52.7, 90, 28)                   # inside the group's translate(267.3,170.5)
GREEN = pal.GREEN

DISC_R = 8.5
GRID_X0, GRID_Y0 = 0.5, 0.5

IN = (-5, -2, 0.5, 3.5, 0, 0.5)        # the request's plinth (left), x0 x1 y0 y1 z0 z1
HUB = (-1.25, 1.25, -1.25, 1.25, 0, 2.5)  # the automation (middle), lit amber
OUT = (0.5, 3.5, -5, -2, 0, 0.5)       # the finished work's plinth (right): IN mirrored
# the run along the floor: out of the request's right face, into the block's left face; out of its right face, into
# the finished work's left face. Each turn on the grid.
RUN_IN = [(-2, 2), (-0.5, 2), (-0.5, 1.25)]
RUN_OUT = [(1.25, -0.5), (2, -0.5), (2, -2)]
STEP = 4                              # dashes along the run: px on, px off

LABELS = [
    dict(dot=(-3.5, 2, 0.5), elbow=(-125.5, -56.0), x=-94.0, title='NEW REQUEST', sub='a form or an email', tw=92, sw=92, anchor='start'),
    dict(dot=(2, -3.5, 0.5), elbow=(230.5, -56.0), x=199.0, title='DONE FOR YOU', sub='filed, logged, answered', tw=96, sw=118, anchor='end'),
]
# compact phone cut: the whole floor framed a little closer, labels at 1.52x with shorter sublines
COMPACT = dict(crop=(110, 102.5, 420, 315), scale=1.52, labels=[
    dict(dot=LABELS[0]['dot'], elbow=(-139.5, -50.0), x=-98.5, title='NEW REQUEST', sub='form or email', tw=92, sw=70, anchor='start'),
    dict(dot=LABELS[1]['dot'], elbow=(244.5, -50.0), x=203.5, title='DONE FOR YOU', sub='filed and answered', tw=96, sw=95, anchor='end'),
])
TITLE = 'A request runs into an automation block and comes out as finished, filed work'


def boxes():
    return [(IN, FACES), (HUB, HIGH), (OUT, FACES)]


def hidden(compact=False):
    k = COMPACT['scale'] if compact else 1.0
    labels = COMPACT['labels'] if compact else LABELS
    gaps = [g for L in labels for g in label_text_gaps(L, k)]
    return unary_union([silhouette(w, *b) for b, _c in boxes()] + gaps)


def run(points):
    return (f'<polyline class="mark" points="{w.pts(*[(x, y, 0) for x, y in points])}" fill="none" stroke="{ORANGE}" '
            f'stroke-width="1.8" stroke-opacity="0.9" stroke-dasharray="{STEP} {STEP}"/>')


def envelope():
    """An email on the request's plinth."""
    x0, x1, y0, y1, _z0, z1 = IN
    cw, cd = x1 - x0, y1 - y0
    u0, v0, ew, eh = 0.5, 0.6, cw - 1.0, cd - 1.2
    out = [rect(u0, v0, ew, eh, pal.BUBBLE, 0.1, f' stroke="{BLUE}" stroke-width="1" vector-effect="non-scaling-stroke"'),
           f'<polyline points="{u0:g},{v0:g} {u0 + ew / 2:g},{v0 + eh * 0.55:g} {u0 + ew:g},{v0:g}" fill="none" stroke="{BLUE}" '
           f'stroke-width="1.5" vector-effect="non-scaling-stroke" stroke-linejoin="round"/>']
    return f'<g transform="{on_top(w, x0, y0, z1)}">' + ''.join(out) + '</g>'


def gear():
    """A gear on the block's top: a ring of teeth round a hub."""
    x0, x1, y0, y1, _z0, z1 = HUB
    c, r, teeth = (x1 - x0) / 2, 0.7, 8
    out = []
    for n in range(teeth):
        out.append(f'<rect x="{c - 0.17:g}" y="{c - r - 0.28:g}" width="0.34" height="0.4" rx="0.06" fill="{pal.HI_RIGHT}" '
                   f'transform="rotate({n * 360 / teeth:g} {c:g} {c:g})"/>')
    out.append(f'<circle cx="{c:g}" cy="{c:g}" r="{r:g}" fill="{pal.HI_RIGHT}"/>')
    out.append(f'<circle cx="{c:g}" cy="{c:g}" r="{r * 0.4:g}" fill="{pal.HI_TOP}"/>')
    return f'<g transform="{on_top(w, x0, y0, z1)}">' + ''.join(out) + '</g>'


def sheet():
    """Finished work on the right plinth: a filled-in sheet, each row ticked."""
    x0, x1, y0, y1, _z0, z1 = OUT
    cw, cd = x1 - x0, y1 - y0
    out = [rect(0.5, 0.5, cw - 1.0, cd - 1.0, pal.BUBBLE, 0.1)]
    for n in range(3):                 # three rows, each a tick and a line of text
        v = 0.95 + n * 0.55
        out.append(f'<circle cx="0.9" cy="{v:g}" r="0.14" fill="{GREEN}"/>')
        out.append(rect(1.2, v - 0.06, cw - 1.95 - n * 0.25, 0.12, pal.EDGE, 0.06, ' fill-opacity="0.6"'))
    return f'<g transform="{on_top(w, x0, y0, z1)}">' + ''.join(out) + '</g>'


def build(compact=False):
    mask = hidden(compact)
    body = [floor_grid(w, (0, 0), DISC_R, mask, phase=(GRID_X0, GRID_Y0)) + disc_arcs(w, DISC_R, mask=mask),
            run(RUN_IN), run(RUN_OUT)]
    for b, cols in boxes():
        body += faces(w, *b, cols)
    body += [envelope(), gear(), sheet()]
    k = COMPACT['scale'] if compact else 1.0
    for L in (COMPACT['labels'] if compact else LABELS):
        body += label(w.p(*L['dot']), L['elbow'], L['x'], L['title'], L['sub'], anchor=L['anchor'], scale=k)
    return doc(TITLE, body, translate=(267.3, 170.5), crop=COMPACT['crop'] if compact else None)


if __name__ == '__main__':
    write(sys.argv[1], build())
    write(sys.argv[1].replace('.svg', '-compact.svg'), build(compact=True))     # phone cut, served by <picture> on small screens
