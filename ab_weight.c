/* 128個で数えるCPU（記事のCPU）と、64マスから同じ確率で選ぶCPUを、総当たりで対戦させる。

   CSSだけで作ったリバーシ（CPU版）の決まりを、Cで書き直したもの。
   盤は8×8。'B' が黒、'W' が白、'E' が空き。行と列は 0 から数える（記事は 1 から）。

   CPUは4種類。数え方が2通り、優先が2通り。
     128個: script.css と同じく、128個のマーカー（a の層 64個 + b の層 64個）から1つを選ぶ。
            両方の層で置けるマスは、2回数えるので、2倍選ばれやすい。
     64マス: 置けるマスを1回ずつ数えて、64マスから同じ確率で選ぶ。
     優先なし: 置けるマスのどれか。
     角を優先: 角 > 普通 > 角の隣 の順で、種類を絞ってから選ぶ。
   記事のCPUは、128個の方（優先なしが4.、角を優先が5.）。

   使い方: gcc -O3 -o ab_weight ab_weight.c
           ./ab_weight [組み合わせごとの局数=2000000] [乱数の種=20261218]

   これだけCなのは、局数が多いから。128個と64マスの差は小さくて、数百万局は回さないと見えない。
   乱数は、このファイルの中のもので、ブラウザの random() とは別。 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

/* a の層が見る向き（← ↑ ↖ ↗）と、b の層が見る向き（→ ↓ ↘ ↙） */
static const int A_DIRS[4][2] = {{0, -1}, {-1, 0}, {-1, -1}, {-1, 1}};
static const int B_DIRS[4][2] = {{0, 1}, {1, 0}, {1, 1}, {1, -1}};

/* 乱数（xorshift64*）。種は splitmix64 でならしてから使う */
static uint64_t state;

static void seed_random(uint64_t seed) {
  seed += 0x9E3779B97F4A7C15ULL;
  seed = (seed ^ (seed >> 30)) * 0xBF58476D1CE4E5B9ULL;
  seed = (seed ^ (seed >> 27)) * 0x94D049BB133111EBULL;
  state = seed ^ (seed >> 31);
  if (!state) state = 1;
}

static int random_below(int n) {
  state ^= state >> 12;
  state ^= state << 25;
  state ^= state >> 27;
  return (int)(((state * 0x2545F4914F6CDD1DULL) >> 11) % (uint64_t)n);
}

/* (r, c) に me が置いたとき、(dr, dc) の向きで裏返る石の数 */
static int flips(const char *bd, int r, int c, int dr, int dc, char me) {
  int n = 0;
  r += dr;
  c += dc;
  while (r >= 0 && r < 8 && c >= 0 && c < 8 && bd[r * 8 + c] != 'E' && bd[r * 8 + c] != me) {
    n++;
    r += dr;
    c += dc;
  }
  if (n && r >= 0 && r < 8 && c >= 0 && c < 8 && bd[r * 8 + c] == me) return n;
  return 0;
}

/* その層で、置けるマスか */
static int is_valid(const char *bd, int sq, char me, const int dirs[4][2]) {
  if (bd[sq] != 'E') return 0;
  for (int i = 0; i < 4; i++)
    if (flips(bd, sq / 8, sq % 8, dirs[i][0], dirs[i][1], me)) return 1;
  return 0;
}

/* マスの種類。0: 角、1: 普通、2: 角の隣 */
static int square_type(int sq) {
  int r = sq / 8, c = sq % 8;
  if ((r == 0 || r == 7) && (c == 0 || c == 7)) return 0;
  if ((r <= 1 || r >= 6) && (c <= 1 || c >= 6)) return 2;
  return 1;
}

/* 置けるマーカーを、番号の順に並べる（a の層は左上から、b の層は右下から）。
   両方の層で置けるマスは、2回入る */
static int valid_markers(const char *bd, char me, int *out) {
  int n = 0;
  for (int sq = 0; sq < 64; sq++)
    if (is_valid(bd, sq, me, A_DIRS)) out[n++] = sq;
  for (int sq = 63; sq >= 0; sq--)
    if (is_valid(bd, sq, me, B_DIRS)) out[n++] = sq;
  return n;
}

static void place(char *bd, int sq, char me) {
  int r = sq / 8, c = sq % 8;
  for (int k = 0; k < 8; k++) {
    const int *d = k < 4 ? A_DIRS[k] : B_DIRS[k - 4];
    int n = flips(bd, r, c, d[0], d[1], me);
    for (int j = 1; j <= n; j++) bd[(r + d[0] * j) * 8 + c + d[1] * j] = me;
  }
  bd[sq] = me;
}

/* CPU。how は選び方、typed は「角 > 普通 > 角の隣」で絞るか */
enum { FIRST, MARKERS, SQUARES }; /* 1番目 / 128個から均等 / 64マスから均等 */
typedef struct {
  int how, typed;
  const char *name;
} Cpu;

static int pick(Cpu cpu, int *v, int n) {
  if (cpu.typed) {
    for (int t = 0; t < 3; t++) {
      int sub[128], m = 0;
      for (int i = 0; i < n; i++)
        if (square_type(v[i]) == t) sub[m++] = v[i];
      if (m) {
        memcpy(v, sub, m * sizeof(int));
        n = m;
        break;
      }
    }
  }
  if (cpu.how == FIRST) return v[0];
  if (cpu.how == MARKERS) return v[random_below(n)];
  int seen[64] = {0}, squares[64], m = 0; /* 同じマスは、1回だけ数える */
  for (int i = 0; i < n; i++)
    if (!seen[v[i]]) {
      seen[v[i]] = 1;
      squares[m++] = v[i];
    }
  return squares[random_below(m)];
}

/* 1局打って、黒の数 − 白の数を返す */
static int play(Cpu black, Cpu white, int *n_black, int *n_white) {
  char bd[64];
  memset(bd, 'E', 64);
  bd[3 * 8 + 4] = bd[4 * 8 + 3] = 'B'; /* 4行5列と5行4列が黒 */
  bd[3 * 8 + 3] = bd[4 * 8 + 4] = 'W'; /* 4行4列と5行5列が白 */
  char me = 'B';
  int passed = 0, v[128];
  for (;;) {
    int n = valid_markers(bd, me, v);
    if (n) {
      place(bd, pick(me == 'B' ? black : white, v, n), me);
      passed = 0;
    } else {
      if (passed) break; /* 2回続けてパスなら、終わり */
      passed = 1;
    }
    me = me == 'B' ? 'W' : 'B';
  }
  int b = 0, w = 0;
  for (int i = 0; i < 64; i++) {
    b += bd[i] == 'B';
    w += bd[i] == 'W';
  }
  if (n_black) *n_black = b;
  if (n_white) *n_white = w;
  return b - w;
}

/* 総当たりに出るCPU。表の並び順 */
static const Cpu CPUS[4] = {
    {SQUARES, 0, "64マス・優先なし"},
    {MARKERS, 0, "128個・優先なし"},
    {SQUARES, 1, "64マス・角を優先"},
    {MARKERS, 1, "128個・角を優先"},
};

/* 対戦させる10組（CPUS の番号）。違うCPUの組が6つ、同じCPUどうしが4つ */
static const int MATCHES[10][2] = {
    {1, 0}, {3, 2},                 /* 128個 対 64マス（優先は同じ） */
    {3, 1}, {2, 0}, {3, 0}, {2, 1}, /* 角を優先 対 優先なし */
    {0, 0}, {1, 1}, {2, 2}, {3, 3}, /* 同じCPUどうし */
};

/* 1つの組の結果。[0] は x が先攻の局、[1] は y が先攻の局。中身は、先攻の 勝ち・負け・分け */
typedef struct {
  long r[2][3];
} Result;

/* x と y を、先攻と後攻を入れ替えながら、games 局ずつ対戦させる。
   x と y が同じCPUなら、入れ替えても同じなので、games 局だけ */
static Result match(int x, int y, long games, uint64_t seed) {
  Result res = {{{0}}};
  seed_random(seed);
  for (long i = 0; i < (x == y ? games : games * 2); i++) {
    int first = x == y ? 0 : i % 2;
    int diff = first == 0 ? play(CPUS[x], CPUS[y], 0, 0) : play(CPUS[y], CPUS[x], 0, 0);
    res.r[first][diff > 0 ? 0 : diff < 0 ? 1 : 2]++;
  }
  return res;
}

int main(int argc, char **argv) {
  long games = argc > 1 ? atol(argv[1]) : 2000000;
  uint64_t seed = argc > 2 ? strtoull(argv[2], 0, 10) : 20261218;

  /* 検算。記事の、ランダムを止めたCPUどうしの結果（●43 - ○21 と ●20 - ○44）になるか */
  const Cpu first_plain = {FIRST, 0, ""}, first_corner = {FIRST, 1, ""};
  int b1, w1, b2, w2;
  play(first_plain, first_plain, &b1, &w1);
  play(first_corner, first_corner, &b2, &w2);
  printf("検算（ランダムなし）: 優先なしどうし ●%d - ○%d、角を優先どうし ●%d - ○%d\n\n", b1, w1, b2, w2);
  fflush(stdout);

  /* 10組を、別々のプロセスで同時に動かす。
     組ごとに種を変えているので、何個同時に動いても、結果は同じ */
  int fds[10];
  for (int k = 0; k < 10; k++) {
    int fd[2];
    if (pipe(fd)) return 1;
    pid_t pid = fork();
    if (pid < 0) return 1;
    if (pid == 0) {
      Result res = match(MATCHES[k][0], MATCHES[k][1], games, seed + k);
      _exit(write(fd[1], &res, sizeof res) != sizeof res);
    }
    close(fd[1]);
    fds[k] = fd[0];
  }

  long cell[4][4][3]; /* [先攻][後攻][先攻の 勝ち・負け・分け] */
  for (int k = 0; k < 10; k++) {
    int x = MATCHES[k][0], y = MATCHES[k][1];
    Result res;
    if (read(fds[k], &res, sizeof res) != sizeof res) return 1;
    memcpy(cell[x][y], res.r[0], sizeof res.r[0]);
    if (x != y) memcpy(cell[y][x], res.r[1], sizeof res.r[1]);
  }
  while (wait(0) > 0) {}

  printf("先攻の勝率（組み合わせごとに %ld局）\n\n| 先攻（黒）＼後攻（白） |", games);
  for (int y = 0; y < 4; y++) printf(" %s |", CPUS[y].name);
  printf("\n|---|---|---|---|---|\n");
  for (int x = 0; x < 4; x++) {
    printf("| %s |", CPUS[x].name);
    for (int y = 0; y < 4; y++) printf(" %.1f%% |", 100.0 * cell[x][y][0] / games);
    printf("\n");
  }

  /* 128個 対 64マス。先攻のときと後攻のときを、合わせて数える */
  printf("\n128個 対 64マス（先攻と後攻を合わせた %ld局）\n", games * 2);
  for (int t = 0; t < 2; t++) {
    const long *a = cell[t * 2 + 1][t * 2], *b = cell[t * 2][t * 2 + 1]; /* 128個が先攻、64マスが先攻 */
    long win = a[0] + b[1], lose = a[1] + b[0], draw = a[2] + b[2];
    printf("%s: 128個が %ld勝 %ld敗 %ld分（勝ち %.1f%%、負け %.1f%%）\n", t ? "角を優先" : "優先なし", win, lose, draw,
           50.0 * win / games, 50.0 * lose / games);
  }
  return 0;
}
