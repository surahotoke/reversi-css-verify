"""Shared clause-level model of 'number of legal moves for side to move' on an 8x8 board.

Variables (all Boolean):
  P[i]  cell i holds a stone of the side to move
  O[i]  cell i holds an opponent stone            (P[i] and O[i] never both true)
  M[i]  cell i is counted as a legal move
  G[i,d] "reading from cell i in direction d, we see O* then P" (zero or more O, then a P)
  F[i,d] "from empty cell i, direction d flips":  O[i+d] and G[i+2d,d]

Only the implications needed for an upper bound on sum(M) are encoded
(M -> empty, M -> OR_d F, F -> O & G, G -> P | (O & G_next)). Since we maximise
sum(M), any assignment satisfying these clauses has sum(M) <= true number of legal moves,
and every real position (with M = its legal-move set) satisfies them, so the
optimum of the model equals the true maximum.
"""

DIRS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def inb(r, c):
    return 0 <= r < 8 and 0 <= c < 8


def build_clauses():
    nv = [0]

    def new():
        nv[0] += 1
        return nv[0]

    P = [new() for _ in range(64)]
    O = [new() for _ in range(64)]
    M = [new() for _ in range(64)]
    G = {}
    for i in range(64):
        for d in range(8):
            G[i, d] = new()
    F = {}
    clauses = []
    for i in range(64):
        clauses.append([-P[i], -O[i]])
    # G chain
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
    # F and M
    for i in range(64):
        r, c = divmod(i, 8)
        fl = []
        for d, (dr, dc) in enumerate(DIRS):
            r1, c1 = r + dr, c + dc
            r2, c2 = r + 2 * dr, c + 2 * dc
            if inb(r1, c1) and inb(r2, c2):
                f = new()
                F[i, d] = f
                clauses.append([-f, O[r1 * 8 + c1]])
                clauses.append([-f, G[r2 * 8 + c2, d]])
                fl.append(f)
        clauses.append([-M[i], -P[i]])
        clauses.append([-M[i], -O[i]])
        clauses.append([-M[i]] + fl)
    return nv[0], P, O, M, G, F, clauses
