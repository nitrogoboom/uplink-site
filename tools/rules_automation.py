"""painter.py rules for automation.svg: the request, the automation block and the finished work, on the floor.
usage: python tools/painter.py src/assets/img/automation.svg 320 260.5 28 tools/rules_automation.py
check: python tools/check.py src/assets/img/automation.svg
check: python tools/check.py src/assets/img/automation-compact.svg
check: python tools/check.py src/assets/img/automation-card.svg"""
def z0(b): return 0.0
def label(b): return ('request', 'automation', 'done')[b['idx'] // 3]
