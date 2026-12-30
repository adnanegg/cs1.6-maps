/* holes.c: sight lines from many eyes; what they hit has to be drawn from there (a face at that spot, in a leaf that the eye's leaf may see). Used by lab/holes.py. */
#include <math.h>
#include <pthread.h>
#include <string.h>
#include <stdlib.h>
typedef struct { float n[3], d; int t; } Plane;
typedef struct { int p; short c[2], b[6]; unsigned short f, k; } Node;
typedef struct { int c, v; short b[6]; unsigned short m, k; unsigned char a[4]; } Leaf;
typedef struct { unsigned short p, side; int e; unsigned short k, tex; unsigned char st[4]; int lit; } Face;
static const Plane *PL; static const Node *NO; static const Leaf *LE; static const Face *FA; static const unsigned short *MA; static const int *SE; static const unsigned short *ED; static const float *VE; static const unsigned char *VI;
static int NL, NF, HEAD, ND; static const float *EY; static int NE; static float *OUT; static unsigned SEED;
static int leafat(const float *p) { int n = HEAD; while (n >= 0) { const Plane *q = PL + NO[n].p; n = NO[n].c[q->n[0]*p[0] + q->n[1]*p[1] + q->n[2]*p[2] < q->d]; } return -1 - n; }
/* first solid on the way from a to b: 1 and the node whose plane was crossed */
typedef struct { int node, side, what; float p[3]; } Hit;
static int walk(int n, const float *a, const float *b, int from, int side, Hit *h) {
    if (n < 0) { int c = LE[-1 - n].c; if (c == -2 || c == -6) { h->node = from; h->side = side; h->what = c; memcpy(h->p, a, 12); return 1; } return 0; }
    const Plane *q = PL + NO[n].p; float x = q->n[0]*a[0] + q->n[1]*a[1] + q->n[2]*a[2] - q->d, y = q->n[0]*b[0] + q->n[1]*b[1] + q->n[2]*b[2] - q->d;
    if (x >= 0 && y >= 0) return walk(NO[n].c[0], a, b, from, side, h);
    if (x < 0 && y < 0) return walk(NO[n].c[1], a, b, from, side, h);
    float t = x / (x - y), m[3]; for (int i = 0; i < 3; i++) m[i] = a[i] + (b[i] - a[i]) * t;
    int s = x < 0;
    if (walk(NO[n].c[s], a, m, from, side, h)) return 1;
    return walk(NO[n].c[!s], m, b, n, s, h);
}
static int inside(const Face *f, const float *p) {                     /* on the face, or within 1 unit of it */
    const Plane *q = PL + f->p; float g = 0; int sign = 0, in = 1;
    for (int i = 0; i < f->k; i++) {
        int e = SE[f->e + i]; const float *a = VE + 3 * ED[e < 0 ? -2*e + 1 : 2*e], *b = VE + 3 * ED[e < 0 ? -2*e : 2*e + 1];
        float d[3] = {b[0]-a[0], b[1]-a[1], b[2]-a[2]}, r[3] = {p[0]-a[0], p[1]-a[1], p[2]-a[2]}, L = sqrtf(d[0]*d[0] + d[1]*d[1] + d[2]*d[2]); if (L < .01) continue;
        g = ((d[1]*r[2] - d[2]*r[1]) * q->n[0] + (d[2]*r[0] - d[0]*r[2]) * q->n[1] + (d[0]*r[1] - d[1]*r[0]) * q->n[2]) / L;
        if (f->side) g = -g;
        if (g > 1) in = 0;
        if (g < -1) sign = 1;
    }
    return in && sign;
}
/* a face at p that looks towards n (or anywhere): 0 none, 1 drawn, 2 or 3 not drawn from here */
static int at_face(const float *p, const float *n, float far, const char *seen) {
    int out = 0;
    for (int k = 0; k < NF; k++) {
        const Plane *q = PL + FA[k].p; float x = q->n[0]*p[0] + q->n[1]*p[1] + q->n[2]*p[2] - q->d;
        if (x > far || x < -far) continue;
        if (n && (q->n[0]*n[0] + q->n[1]*n[1] + q->n[2]*n[2]) * (FA[k].side ? -1 : 1) < .98f) continue;
        if (inside(FA + k, p)) { if (seen[k]) return 1; out = 3; }
    }
    return out;
}
/* a drawn face that looks at the eye, less than far behind p: the floor or wall that an invisible block stands against */
static int behind(const float *p, const float *D, float far, const char *seen) {
    for (int k = 0; k < NF; k++) {
        if (!seen[k]) continue;
        const Plane *q = PL + FA[k].p; float c = q->n[0]*D[0] + q->n[1]*D[1] + q->n[2]*D[2]; if ((FA[k].side ? -c : c) > -.001f) continue;
        float s = (q->d - q->n[0]*p[0] - q->n[1]*p[1] - q->n[2]*p[2]) / c; if (s < -1 || s > far) continue;
        float m[3] = {p[0] + D[0]*s, p[1] + D[1]*s, p[2] + D[2]*s}; if (inside(FA + k, m)) return 1;
    }
    return 0;
}
static void *run(void *arg) {
    int me = (int)(long)arg; unsigned r = SEED + me * 7919; char *seen = malloc(NF);
    for (int i = me; i < NE; i += 4) {
        const float *e = EY + 3 * i; int l = leafat(e); if (LE[l].c == -2 || LE[l].c == -6 || !l) continue;
        memset(seen, 0, NF); int at = LE[l].v;
        for (int k = 1; k <= NL;) {                                     /* leaves the eye may see, and their faces */
            if (at >= 0 && !VI[at]) { k += 8 * VI[at + 1]; at += 2; continue; }
            int v = at < 0 ? 255 : VI[at++];
            for (int j = 0; j < 8 && k <= NL; j++, k++) if (v >> j & 1) for (int m = 0; m < LE[k].k; m++) seen[MA[LE[k].m + m]] = 1;
        }
        for (int m = 0; m < LE[l].k; m++) seen[MA[LE[l].m + m]] = 1;
        for (int d = 0; d < ND; d++) {
            float *o = OUT + 8 * ((long)i * ND + d), u = rand_r(&r) / (float)RAND_MAX * 2 - 1, w = rand_r(&r) / (float)RAND_MAX * 6.2831853f, s; u *= .75f; s = sqrtf(1 - u*u);
            float b[3] = {e[0] + 9000 * s * cosf(w), e[1] + 9000 * s * sinf(w), e[2] + 9000 * u}; Hit h; float from[3] = {e[0], e[1], e[2]}; int turn = 0;
            again:
            if (!walk(HEAD, from, b, -1, 0, &h) || h.what == -6 || h.node < 0) continue;
            int how = 1;                                                 /* 1 nothing there, 2 there but not sent from here */
            for (int k = NO[h.node].f; k < NO[h.node].f + NO[h.node].k && how; k++)
                if (FA[k].side == h.side && inside(FA + k, h.p)) how = seen[k] ? 0 : 2;
            if (how == 1) {
                const Plane *w = PL + NO[h.node].p; float n[3] = {w->n[0], w->n[1], w->n[2]}; if (h.side) n[0] = -n[0], n[1] = -n[1], n[2] = -n[2];
                int k = at_face(h.p, n, .6f, seen); if (k) how = k - 1;    /* filed under another node with the same plane */
            }
            if (how == 1 && turn < 6) {                                   /* an invisible block for the body of a model has no face where one leaves it either: look on behind it */
                float q[3], D[3] = {(b[0] - e[0]) / 9000, (b[1] - e[1]) / 9000, (b[2] - e[2]) / 9000}; int s, c = -2;
                for (s = 1; s < 130 && c == -2; s++) { for (int i = 0; i < 3; i++) q[i] = h.p[i] + D[i] * s * 2; c = LE[leafat(q)].c; }
                if (behind(h.p, D, s * 2, seen)) continue;
                if (c != -2 && c != -6 && !at_face(q, 0, 2.5f, seen)) { memcpy(from, q, 12); turn++; goto again; }
            }
            if (how) o[0] = how, memcpy(o + 1, h.p, 12), o[4] = i, o[5] = PL[NO[h.node].p].n[0] * (h.side ? -1 : 1), o[6] = PL[NO[h.node].p].n[1] * (h.side ? -1 : 1), o[7] = PL[NO[h.node].p].n[2] * (h.side ? -1 : 1);
        }
    }
    free(seen); return 0;
}
void holes(const void *pl, const void *no, const void *le, const void *fa, const void *ma, const void *se, const void *ed, const void *ve, const void *vi, int nl, int nf, int head, const float *eyes, int ne, int nd, unsigned seed, float *out) {
    PL = pl; NO = no; LE = le; FA = fa; MA = ma; SE = se; ED = ed; VE = ve; VI = vi; NL = nl; NF = nf; HEAD = head; EY = eyes; NE = ne; ND = nd; SEED = seed; OUT = out;
    pthread_t t[4]; for (long i = 0; i < 4; i++) pthread_create(t + i, 0, run, (void *)i); for (int i = 0; i < 4; i++) pthread_join(t[i], 0);
}
