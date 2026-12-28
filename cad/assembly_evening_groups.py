"""Part groups of the one-evening order, read from assembly_evening.py without its CAD imports."""
import ast, os
_t = ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assembly_evening.py")).read())
for _n in _t.body:
    if isinstance(_n, ast.Assign) and _n.targets[0].id in ("MODULE", "D1", "BAY", "F2151", "D2", "RELAY", "LEADS", "IN_SHELL"):
        exec(compile(ast.Module([_n], []), "groups", "exec"))
