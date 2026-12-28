/* 弦をはじいた音（Karplus-Strong）。ハードロックの BGM 用（dev/bgm/hrsynth.py から ctypes で呼ぶ）
   out：n サンプルに「足しこむ」。f0：基本周波数、t60：60dB 減衰する秒数、damp：ループの低域通過（0＝明るい〜0.5＝こもる）、
   bright：はじく音の明るさ（0〜1）、pick：はじく位置（弦長に対する割合）、amp：大きさ、seed：乱数 */
#include <math.h>
#include <stdlib.h>
#include <string.h>

static unsigned int rs;
static double rnd(void){ rs = rs * 1664525u + 1013904223u; return ((rs >> 8) & 0xFFFFFF) / 8388608.0 - 1.0; }

void ks(float *out, int n, double sr, double f0, double t60, double damp, double bright, double pick, double amp, unsigned int seed, int rel)
{
    double L = sr / f0 - damp;           /* ループの遅れ（低域通過の遅れ damp を引く） */
    int N = (int)floor(L); double d = L - N; if (N < 4) { N = 4; d = 0; }
    if (d < 0.1) { N -= 1; d += 1.0; }   /* 全域通過の係数を安定な範囲に */
    double a = (1.0 - d) / (1.0 + d);    /* 1次の全域通過（小数分の遅れ） */
    double g = pow(10.0, -3.0 / (t60 * f0)); /* 1周ごとの減衰 */
    float *buf = (float *)calloc(N + 1, sizeof(float));
    rs = seed * 2654435761u + 12345u;
    /* はじく音：雑音 → 低域通過（明るさ） → はじく位置のくし形 */
    double *ex = (double *)calloc(N, sizeof(double));
    double lpz = 0, cb = 0.15 + 0.85 * bright;
    for (int i = 0; i < N; i++) { double v = rnd(); lpz += cb * (v - lpz); ex[i] = lpz; }
    int P = (int)(pick * N); if (P < 1) P = 1;
    double mean = 0;
    for (int i = 0; i < N; i++) { buf[i] = (float)(ex[i] - ex[(i + P) % N]); mean += buf[i]; }
    mean /= N; double mx = 1e-9;
    for (int i = 0; i < N; i++) { buf[i] -= (float)mean; if (fabs(buf[i]) > mx) mx = fabs(buf[i]); }
    for (int i = 0; i < N; i++) buf[i] = (float)(buf[i] / mx);
    free(ex);
    int idx = 0; double prev = 0, apx = 0, apy = 0;
    int nr = rel > 0 ? rel : 0;
    for (int i = 0; i < n; i++) {
        double y = buf[idx];
        double s = (1.0 - damp) * y + damp * prev; prev = y;   /* ループの低域通過 */
        double v = a * s + apx - a * apy; apx = s; apy = v;     /* 全域通過 */
        buf[idx] = (float)(v * g);
        idx++; if (idx >= N) idx = 0;
        double e = 1.0;
        if (nr && i >= n - nr) e = (double)(n - i) / nr;          /* 終わり：指で止める */
        out[i] += (float)(y * amp * e);
    }
    free(buf);
}
