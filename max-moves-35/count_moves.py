"""Plain legal-move counter, written independently of the SAT models.
Usage: python3 count_moves.py board.txt   (8 lines of P/O/E; P = side to move)"""
import sys


def legal_moves(board):
    rows = [line.strip() for line in board if line.strip()]
    assert len(rows) == 8 and all(len(r) == 8 and set(r) <= set("POE") for r in rows)
    moves = []
    for r in range(8):
        for c in range(8):
            if rows[r][c] != "E":
                continue
            ok = False
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if (dr, dc) == (0, 0):
                        continue
                    rr, cc, seen_o = r + dr, c + dc, 0
                    while 0 <= rr < 8 and 0 <= cc < 8 and rows[rr][cc] == "O":
                        rr += dr; cc += dc; seen_o += 1
                    if seen_o and 0 <= rr < 8 and 0 <= cc < 8 and rows[rr][cc] == "P":
                        ok = True
            if ok:
                moves.append("abcdefgh"[c] + str(r + 1))
    return moves


if __name__ == "__main__":
    b = open(sys.argv[1]).read().split()
    mv = legal_moves(b)
    print("\n".join(b))
    print("legal moves:", len(mv))
    print(" ".join(mv))
