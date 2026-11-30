"""Run every drawing generator, then (with --check) every drawing check. Run it from the project root. What CI's
drawings job does with it, and why gen_og.py is left out: docs/drawing-tools.md, "Generators" and "Check a drawing".

    python tools/regen.py            # rewrite the 33 SVGs from their gen_*.py, then the light theme (gen_light.py)
    python tools/regen.py --check    # then check.py and painter.py, as each rules_NAME.py lists them
    python tools/regen.py --checks-only
"""
import concurrent.futures
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS = ROOT / 'tools'
SCENES = ['ai', 'automation', 'backup', 'cloud', 'helpdesk', 'hq', 'network', 'security', 'strategy', 'voip']
GENERATORS = ([[f'tools/gen_{s}.py', f'src/assets/img/{s}.svg'] for s in SCENES]
              + [['tools/gen_office.py', 'src'], ['tools/gen_grow.py'], ['tools/gen_campus.py'],
                 ['tools/gen_light.py']])   # last: the light copies are made from the SVGs above


def commands():
    """The checks the rules files name: their docstring lines that start usage:, check: or also:."""
    for rules in sorted(TOOLS.glob('rules_*.py')):
        for line in rules.read_text(encoding='utf-8').split('"""')[1].splitlines():
            m = re.match(r'\s*(?:usage|check|also):\s*python (tools/\S+\.py .*?)(?:\s{2,}\(.*)?$', line)
            if m:
                yield m[1].split()


def run(args):
    """(args, exit code, what it printed)"""
    r = subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True)
    return args, r.returncode, (r.stdout + r.stderr).strip()


def report(results):
    failed = []
    for args, code, out in results:
        last = out.splitlines()[-1] if out else ''
        print(f'{"FAIL" if code else "ok  "} python {" ".join(args)}  {last}', flush=True)
        if code:
            print(out, flush=True)
            failed.append(' '.join(args))
    return failed


if __name__ == '__main__':
    args = sys.argv[1:]
    failed = [] if '--checks-only' in args else report(map(run, GENERATORS))   # one at a time: simple to read
    if {'--check', '--checks-only'} & set(args):
        with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as pool:   # the checks only read
            failed += report(pool.map(run, list(commands())))
    if failed:
        sys.exit('failed: ' + ', '.join(failed))
