"""cubes_ab.py の並列版。45 通りの場合を「k % 分割数 == 担当番号」で分担する。
使い方: python3 cubes_ab_par.py K 式(1|2) ソルバー名 担当番号 分割数
  例: python3 cubes_ab_par.py 46 1 cadical195 0 4
"""
import sys, time, itertools
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver
from model_ab import build_ab
from model2_ab import build2_ab

K = int(sys.argv[1]); which = sys.argv[2]; solver = sys.argv[3]
part = int(sys.argv[4]); nparts = int(sys.argv[5])
nv, P, O, MA, MB, cls = (build_ab if which == "1" else build2_ab)()
card = CardEnc.atleast(lits=MA + MB, bound=K, top_id=nv, encoding=EncType.totalizer)
CEN = [27, 28, 35, 36]            # d4 e4 d5 e5
ROT = {27: 36, 28: 35, 35: 28, 36: 27}


def lits(cell, st):
    return {"P": [P[cell], -O[cell]], "O": [-P[cell], O[cell]], "E": [-P[cell], -O[cell]]}[st]


reps = []
seen = set()
for states in itertools.product("POE", repeat=4):
    conf = dict(zip(CEN, states))
    rot = tuple(conf[ROT[c]] for c in CEN)
    if states in seen:
        continue
    seen.add(states); seen.add(rot)
    reps.append(states)
assert len(seen) == 81 and len(reps) == 45
mine = [k for k in range(len(reps)) if k % nparts == part]
print(f"K={K} 式{which} {solver}: 担当 {part}/{nparts}、{len(mine)} 通り（全 45 通り）", flush=True)

t0 = time.time()
any_sat = False
with Solver(name=solver, bootstrap_with=cls + card.clauses) as s:
    for k in mine:
        states = reps[k]
        a = sum((lits(c, st) for c, st in zip(CEN, states)), [])
        t = time.time()
        res = s.solve(assumptions=a)
        print(f"[{k + 1:2d}/45] d4 e4 d5 e5 = {' '.join(states)}: {'SAT' if res else 'UNSAT'}"
              f"  {time.time() - t:7.1f}s  (累計 {time.time() - t0:7.1f}s)", flush=True)
        if res:
            any_sat = True
            mod = set(l for l in s.get_model() if l > 0)
            print("\n".join("".join("P" if P[8*r+c] in mod else "O" if O[8*r+c] in mod else "E"
                                    for c in range(8)) for r in range(8)))
            break
print("結論:", "SAT（点数 ≥ K の盤面あり）" if any_sat else f"担当 {part} の場合はすべて UNSAT",
      f"合計 {time.time() - t0:.1f}s", flush=True)
