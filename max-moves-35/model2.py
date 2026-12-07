"""Independent second encoding: explicit rays, no shared code with model.py.

R[i,d,k]: from cell i in direction d, cells at distance 1..k are O and the cell at distance k+1 is P.
Cell i is a move (M[i]) only if empty and some R[i,d,k] holds.
"""

def build2():
    cnt = 0
    def v():
        nonlocal cnt
        cnt += 1
        return cnt
    P = [v() for _ in range(64)]
    O = [v() for _ in range(64)]
    M = [v() for _ in range(64)]
    cls = [[-P[i], -O[i]] for i in range(64)]
    for r in range(8):
        for c in range(8):
            i = 8 * r + c
            rays = []
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    for k in range(1, 7):
                        rr, cc = r + (k + 1) * dr, c + (k + 1) * dc
                        if not (0 <= rr < 8 and 0 <= cc < 8):
                            break
                        x = v()
                        rays.append(x)
                        for t in range(1, k + 1):
                            cls.append([-x, O[8 * (r + t * dr) + (c + t * dc)]])
                        cls.append([-x, P[8 * rr + cc]])
            cls.append([-M[i], -P[i]])
            cls.append([-M[i], -O[i]])
            cls.append([-M[i]] + rays)
    return cnt, P, O, M, cls
