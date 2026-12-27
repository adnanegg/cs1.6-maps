/* see.c: which leaves of a map have a clear line to a cloud of points. Used by lod.py. */
#include <pthread.h>
#include <stdint.h>

typedef struct { const float *planes; const int32_t *kids; const uint8_t *full; const float *box, *pts; int npts; uint8_t *out; int nleaf, rays, id, step; } Job;

static int leaf_at(const Job *j, const float *p)
{
    int n = 0;
    while (n >= 0) {
        const float *q = j->planes + 4 * n;
        n = j->kids[2 * n + (p[0] * q[0] + p[1] * q[1] + p[2] * q[2] < q[3])];
    }
    return -n - 1;
}

/* 1 if the line from a to b only passes open leaves */
static int clear(const Job *j, int n, const float *a, const float *b)
{
    float mid[3], s[3] = {a[0], a[1], a[2]};
    while (n >= 0) {
        const float *q = j->planes + 4 * n;
        float d0 = s[0] * q[0] + s[1] * q[1] + s[2] * q[2] - q[3], d1 = b[0] * q[0] + b[1] * q[1] + b[2] * q[2] - q[3];
        int side = d0 < 0;
        if (side == (d1 < 0)) { n = j->kids[2 * n + side]; continue; }
        float t = d0 / (d0 - d1);
        for (int i = 0; i < 3; i++) mid[i] = s[i] + (b[i] - s[i]) * t;
        if (!clear(j, j->kids[2 * n + side], s, mid)) return 0;
        n = j->kids[2 * n + !side];
        s[0] = mid[0], s[1] = mid[1], s[2] = mid[2];
    }
    return !j->full[-n - 1];
}

static float rnd(uint32_t *s) { *s ^= *s << 13; *s ^= *s >> 17; *s ^= *s << 5; return (*s >> 8) / 16777216.0f; }

static void *work(void *v)
{
    const Job *j = v;
    for (int l = j->id; l < j->nleaf; l += j->step) {
        if (!j->out[l]) continue;
        uint32_t seed = 2463534242u + l * 7919u;
        const float *b = j->box + 6 * l;
        float eye[16][3];
        int ne = 0, hit = 0;
        for (int k = 0; k < 160 && ne < 16; k++) {
            for (int i = 0; i < 3; i++) eye[ne][i] = b[i] + (b[i + 3] - b[i]) * rnd(&seed);
            if (leaf_at(j, eye[ne]) == l) ne++;
        }
        if (!ne) continue;                                  /* a sliver: stays visible */
        for (int k = 0; k < j->rays && !hit; k++)
            hit = clear(j, 0, eye[k % ne], j->pts + 3 * ((k + l * 31) % j->npts));
        j->out[l] = hit;
    }
    return 0;
}

void look(const float *planes, const int32_t *kids, const uint8_t *full, const float *box, const float *pts, int npts, uint8_t *out, int nleaf, int rays, int threads)
{
    pthread_t t[64];
    Job job[64];
    if (threads > 64) threads = 64;
    for (int i = 0; i < threads; i++) {
        job[i] = (Job){planes, kids, full, box, pts, npts, out, nleaf, rays, i, threads};
        pthread_create(&t[i], 0, work, &job[i]);
    }
    for (int i = 0; i < threads; i++) pthread_join(t[i], 0);
}
