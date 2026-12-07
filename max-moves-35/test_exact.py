"""Check both encodings are exact on random boards: with the board fixed,
the maximum of sum(M) equals the true legal-move count from count_moves.py."""
import random
from pysat.solvers import Solver
from model import build_clauses
from model2 import build2
from count_moves import legal_moves

nv1, P1, O1, M1, _, _, cl1 = build_clauses()
nv2, P2, O2, M2, cl2 = build2()
random.seed(1)
bad = 0
for trial in range(300):
    pe = random.random()
    b = ["".join(random.choices("POE", weights=[(1 - pe) / 2, (1 - pe) / 2, pe])[0] for _ in range(8)) for _ in range(8)]
    truth = set(legal_moves(b))
    for (P, O, M, cl) in ((P1, O1, M1, cl1), (P2, O2, M2, cl2)):
        with Solver(name="cadical195", bootstrap_with=cl) as s:
            fix = []
            for i in range(64):
                ch = b[i // 8][i % 8]
                fix += [P[i] if ch == "P" else -P[i], O[i] if ch == "O" else -O[i]]
            for i in range(64):
                name = "abcdefgh"[i % 8] + str(i // 8 + 1)
                can = s.solve(assumptions=fix + [M[i]])
                if can != (name in truth):
                    bad += 1
print("trials 300, mismatches", bad)
