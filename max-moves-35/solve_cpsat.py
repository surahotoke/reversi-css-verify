import sys, time
from ortools.sat.python import cp_model
from model import build_clauses

target = int(sys.argv[1]) if len(sys.argv) > 1 else 0   # 0 = optimise; k = decide "sum M >= k"
tlimit = float(sys.argv[2]) if len(sys.argv) > 2 else 3600
symbreak = (sys.argv[3] == "1") if len(sys.argv) > 3 else True
workers = int(sys.argv[4]) if len(sys.argv) > 4 else 2

nv, P, O, M, G, F, clauses = build_clauses()
m = cp_model.CpModel()
x = [None] + [m.NewBoolVar(f"v{k}") for k in range(1, nv + 1)]
lit = lambda l: x[l] if l > 0 else x[-l].Not()
for cl in clauses:
    m.AddBoolOr([lit(l) for l in cl])
Mv = [x[v] for v in M]
tot = sum(Mv)

if symbreak:
    # D4 symmetry breaking on move counts (valid: see README)
    top = sum(Mv[r * 8 + c] for r in range(4) for c in range(8))
    bot = sum(Mv[r * 8 + c] for r in range(4, 8) for c in range(8))
    lef = sum(Mv[r * 8 + c] for r in range(8) for c in range(4))
    rig = sum(Mv[r * 8 + c] for r in range(8) for c in range(4, 8))
    above = sum(Mv[r * 8 + c] for r in range(8) for c in range(8) if c > r)
    below = sum(Mv[r * 8 + c] for r in range(8) for c in range(8) if c < r)
    m.Add(top >= bot)
    m.Add(lef >= rig)
    m.Add(above >= below)

if target:
    m.Add(tot >= target)
else:
    m.Maximize(tot)

s = cp_model.CpSolver()
s.parameters.max_time_in_seconds = tlimit
s.parameters.num_workers = workers
s.parameters.log_search_progress = True
t = time.time()
st = s.Solve(m)
print("status", s.StatusName(st), "time", time.time() - t)
if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
    if not target:
        print("objective", s.ObjectiveValue(), "bound", s.BestObjectiveBound())
    rows = []
    for r in range(8):
        row = ""
        for c in range(8):
            i = r * 8 + c
            row += "P" if s.Value(x[P[i]]) else ("O" if s.Value(x[O[i]]) else "E")
        rows.append(row)
    print("\n".join(rows))
    print("M count", sum(s.Value(v) for v in Mv))
