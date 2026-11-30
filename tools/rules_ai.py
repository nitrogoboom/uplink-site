"""painter.py rules for ai.svg: the boxes in drawing order (painter calls z0 once per box, in order).
usage: python tools/painter.py src/assets/img/ai.svg 265.7 200.9 23 tools/rules_ai.py
check: python tools/check.py src/assets/img/ai.svg
check: python tools/check.py src/assets/img/ai-compact.svg
check: python tools/check.py src/assets/img/ai-card.svg"""
BOXES = [('desk', 0), ('monitor foot', 2.625), ('monitor neck', 2.75), ('monitor', 3.125),
         ('keyboard', 2.625), ('mouse', 2.625), ('file locked', 7.75), ('file 2', 5.0), ('file 3', 2.5)]
_order = {}
def _k(b): return _order.setdefault(b['idx'], len(_order))
def z0(b): return BOXES[_k(b)][1]
def label(b): return BOXES[_k(b)][0]
