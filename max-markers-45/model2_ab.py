"""式2（前回の model2.py を A/B に分けたもの。式1とは別に記述）。

R = 「マス s から方向 (dr,dc) に、距離 1..k が O、距離 k+1 が P」を表す変数を直接列挙する。
A組: 左(0,-1) 上(-1,0) 左上(-1,-1) 右上(-1,+1)
B組: 右(0,+1) 下(+1,0) 右下(+1,+1) 左下(+1,-1)
"""

A_DIRS = [(0, -1), (-1, 0), (-1, -1), (-1, 1)]
B_DIRS = [(0, 1), (1, 0), (1, 1), (1, -1)]


def build2_ab():
    cnt = 0

    def v():
        nonlocal cnt
        cnt += 1
        return cnt

    P = [v() for _ in range(64)]
    O = [v() for _ in range(64)]
    MA = [v() for _ in range(64)]
    MB = [v() for _ in range(64)]
    cls = [[-P[i], -O[i]] for i in range(64)]
    for r in range(8):
        for c in range(8):
            s = 8 * r + c
            for M, dirs in ((MA, A_DIRS), (MB, B_DIRS)):
                rays = []
                for dr, dc in dirs:
                    for k in range(1, 7):
                        rr, cc = r + (k + 1) * dr, c + (k + 1) * dc
                        if not (0 <= rr < 8 and 0 <= cc < 8):
                            break
                        x = v()
                        rays.append(x)
                        for t in range(1, k + 1):
                            cls.append([-x, O[8 * (r + t * dr) + (c + t * dc)]])
                        cls.append([-x, P[8 * rr + cc]])
                cls.append([-M[s], -P[s]])
                cls.append([-M[s], -O[s]])
                cls.append([-M[s]] + rays)
    return cnt, P, O, MA, MB, cls
