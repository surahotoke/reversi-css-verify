"""Decide 'is there a board with at least K legal moves?' with CaDiCaL (PySAT)."""
import sys, time
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver
from model import build_clauses

K = int(sys.argv[1])
enc = sys.argv[2] if len(sys.argv) > 2 else "seqcounter"
nv, P, O, M, G, F, clauses = build_clauses()
card = CardEnc.atleast(lits=M, bound=K, top_id=nv, encoding=getattr(EncType, enc))
cls = clauses + card.clauses
print("vars", card.nv, "clauses", len(cls), flush=True)
t = time.time()
with Solver(name="cadical195", bootstrap_with=cls) as s:
    res = s.solve()
    print("K", K, "SAT" if res else "UNSAT", "time %.1f" % (time.time() - t), flush=True)
    if res:
        mod = set(l for l in s.get_model() if l > 0)
        for r in range(8):
            print("".join("P" if P[r*8+c] in mod else "O" if O[r*8+c] in mod else "E" for c in range(8)))
