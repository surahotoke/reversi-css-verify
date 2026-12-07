"""式1（前回の model.py を A/B に分けたもの）。

盤: マス番号 i = 8*r + c。r=0 が1段目（上）、c=0 が a列（左）。
変数（すべて真偽値）:
  P[i]   手番側の石
  O[i]   相手の石（P と同時には真にならない）
  MA[i]  A組（← ↑ ↖ ↗）で返せるマスとして数える
  MB[i]  B組（→ ↓ ↘ ↙）で返せるマスとして数える
  G[i,d] 「マス i から方向 d に読むと、O が0個以上続き、その後に P」
  F[i,d] 「空きマス i から方向 d で返せる」 = O[i+d] かつ G[i+2d,d]

点数 = ΣMA + ΣMB を大きくしたいので、制約は「MA → 空き かつ A組のどれかの F」の
片方向だけで十分（前回と同じ理由）。
"""

# (dr, dc)。dr=-1 が上（1段目の方向）、dc=-1 が左。
DIRS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
#          ↖        ↑        ↗        ←        →        ↙        ↓        ↘
GROUP_A = [0, 1, 2, 3]   # ↖ ↑ ↗ ←
GROUP_B = [4, 5, 6, 7]   # → ↙ ↓ ↘


def inb(r, c):
    return 0 <= r < 8 and 0 <= c < 8


def build_ab():
    nv = [0]

    def new():
        nv[0] += 1
        return nv[0]

    P = [new() for _ in range(64)]
    O = [new() for _ in range(64)]
    MA = [new() for _ in range(64)]
    MB = [new() for _ in range(64)]
    G = {(i, d): new() for i in range(64) for d in range(8)}
    clauses = [[-P[i], -O[i]] for i in range(64)]
    for i in range(64):
        r, c = divmod(i, 8)
        for d, (dr, dc) in enumerate(DIRS):
            g = G[i, d]
            nr, nc = r + dr, c + dc
            if inb(nr, nc):
                j = nr * 8 + nc
                clauses.append([-g, P[i], O[i]])
                clauses.append([-g, P[i], G[j, d]])
            else:
                clauses.append([-g, P[i]])
    for i in range(64):
        r, c = divmod(i, 8)
        fl = {}
        for d, (dr, dc) in enumerate(DIRS):
            r1, c1, r2, c2 = r + dr, c + dc, r + 2 * dr, c + 2 * dc
            if inb(r1, c1) and inb(r2, c2):
                f = new()
                clauses.append([-f, O[r1 * 8 + c1]])
                clauses.append([-f, G[r2 * 8 + c2, d]])
                fl[d] = f
        for Mv, grp in ((MA, GROUP_A), (MB, GROUP_B)):
            clauses.append([-Mv[i], -P[i]])
            clauses.append([-Mv[i], -O[i]])
            clauses.append([-Mv[i]] + [fl[d] for d in grp if d in fl])
    return nv[0], P, O, MA, MB, clauses
