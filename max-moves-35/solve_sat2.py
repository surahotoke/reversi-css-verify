"""Decide '>= K legal moves' with the independent ray encoding (model2) and a chosen solver.
Optional 3rd arg 'center' forces d4,e4,d5,e5 to be occupied (reproduces the known 34 result)."""
import sys, time
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver
from model2 import build2

K = int(sys.argv[1]); solver = sys.argv[2]
center = len(sys.argv) > 3 and sys.argv[3] == "center"
nv, P, O, M, cls = build2()
if center:
    for i in (27, 28, 35, 36):
        cls.append([P[i], O[i]])
card = CardEnc.atleast(lits=M, bound=K, top_id=nv, encoding=EncType.totalizer)
t = time.time()
with Solver(name=solver, bootstrap_with=cls + card.clauses) as s:
    res = s.solve()
    print("K", K, "solver", solver, "center" if center else "free",
          "SAT" if res else "UNSAT", "time %.1f" % (time.time() - t), flush=True)
    if res:
        mod = set(l for l in s.get_model() if l > 0)
        for r in range(8):
            print("".join("P" if P[8*r+c] in mod else "O" if O[8*r+c] in mod else "E" for c in range(8)))
