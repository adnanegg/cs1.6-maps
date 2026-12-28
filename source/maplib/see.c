/* see.c: which leaves of a map have a clear line to a cloud of points. Used by lod.py. */
#include <math.h>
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

/* ---- leaf against leaf: clears the bit of every pair that has no clear line. pts holds npt points of every leaf, cnt how many are real. */
typedef struct { const float *planes; const int32_t *kids; const uint8_t *full; const float *pts; const int32_t *cnt; int npt; uint8_t *see; const uint8_t *ask; int n, rays, id, step; } Pair;

static void *pairs_work(void *v)
{
    const Pair *q = v;
    Job j = {q->planes, q->kids, q->full, 0, 0, 0, 0, 0, 0, 0, 0};
    for (int a = q->id; a < q->n; a += q->step) {
        if (!q->cnt[a]) continue;
        uint32_t seed = 88172645u + a * 7919u;
        for (int b = a + 1; b < q->n; b++) {
            if (!q->ask[(long)a * q->n + b] || !q->cnt[b]) continue;
            int hit = 0;
            for (int k = 0; k < q->rays && !hit; k++) {
                int s = rnd(&seed) * q->cnt[a], t = rnd(&seed) * q->cnt[b];
                hit = clear(&j, 0, q->pts + 3 * ((long)a * q->npt + s), q->pts + 3 * ((long)b * q->npt + t));
            }
            q->see[(long)a * q->n + b] = q->see[(long)b * q->n + a] = hit;
        }
    }
    return 0;
}

void pairs(const float *planes, const int32_t *kids, const uint8_t *full, const float *pts, const int32_t *cnt, int npt, uint8_t *see, const uint8_t *ask, int n, int rays, int threads)
{
    pthread_t t[64];
    Pair job[64];
    if (threads > 64) threads = 64;
    for (int i = 0; i < threads; i++) {
        job[i] = (Pair){planes, kids, full, pts, cnt, npt, see, ask, n, rays, i, threads};
        pthread_create(&t[i], 0, pairs_work, &job[i]);
    }
    for (int i = 0; i < threads; i++) pthread_join(t[i], 0);
}

/* random points inside every leaf */
void fill(const float *planes, const int32_t *kids, const float *box, const uint8_t *want, float *pts, int32_t *cnt, int npt, int n, int tries)
{
    Job j = {planes, kids, 0, 0, 0, 0, 0, 0, 0, 0, 0};
    for (int l = 0; l < n; l++) {
        cnt[l] = 0;
        if (!want[l]) continue;
        uint32_t seed = 2463534242u + l * 104729u;
        const float *b = box + 6 * l;
        for (int k = 0; k < tries && cnt[l] < npt; k++) {
            float *p = pts + 3 * ((long)l * npt + cnt[l]);
            for (int i = 0; i < 3; i++) p[i] = b[i] + (b[i + 3] - b[i]) * rnd(&seed);
            if (leaf_at(&j, p) == l) cnt[l]++;
        }
    }
}

/* ---- looking around: rays from the eyes in a leaf mark every leaf they pass until something solid stops them */
typedef struct { const float *planes; const int32_t *kids; const uint8_t *full; const float *pts; const int32_t *cnt; int npt; uint8_t *see; const uint8_t *who, *air; int n, rays, id, step; } Gaze;

/* air: leaves where nobody can be; they are only marked where a line ends in them, because only their surfaces can be seen. last: that leaf, hit: the end */
static int pass(const Job *j, uint8_t *row, const uint8_t *air, int *last, float *hit, int n, const float *a, const float *b)
{
    float mid[3], s[3] = {a[0], a[1], a[2]};
    while (n >= 0) {
        const float *q = j->planes + 4 * n;
        float d0 = s[0] * q[0] + s[1] * q[1] + s[2] * q[2] - q[3], d1 = b[0] * q[0] + b[1] * q[1] + b[2] * q[2] - q[3];
        int side = d0 < 0;
        if (side == (d1 < 0)) { n = j->kids[2 * n + side]; continue; }
        float t = d0 / (d0 - d1);
        for (int i = 0; i < 3; i++) mid[i] = s[i] + (b[i] - s[i]) * t;
        if (!pass(j, row, air, last, hit, j->kids[2 * n + side], s, mid)) return 0;
        n = j->kids[2 * n + !side];
        s[0] = mid[0], s[1] = mid[1], s[2] = mid[2];
    }
    if (j->full[-n - 1]) { hit[0] = s[0], hit[1] = s[1], hit[2] = s[2]; return 0; }
    *last = -n - 1;
    if (row && *last > 0 && !air[*last]) row[*last] = 1;
    return 1;
}

static void *gaze_work(void *v)
{
    const Gaze *q = v;
    Job j = {q->planes, q->kids, q->full, 0, 0, 0, 0, 0, 0, 0, 0};
    for (int a = q->id; a < q->n; a += q->step) {
        if (!q->who[a] || !q->cnt[a]) continue;
        uint32_t seed = 362436069u + a * 7919u;
        for (int k = 0; k < q->rays; k++) {
            const float *e = q->pts + 3 * ((long)a * q->npt + k % q->cnt[a]);
            float yaw = 6.2831853f * (k + rnd(&seed)) / q->rays * 31, up = k % 5 ? (rnd(&seed) * 2 - 1) * .36f : (rnd(&seed) * 2 - 1) * 1.5f;
            float end[3] = {e[0] + cosf(yaw) * 12000, e[1] + sinf(yaw) * 12000, e[2] + up * 12000};
            int last = 0;
            float hit[3];
            if (!pass(&j, q->see + (long)a * q->n, q->air, &last, hit, 0, e, end) && last > 0) q->see[(long)a * q->n + last] = 1;
        }
    }
    return 0;
}

void gaze(const float *planes, const int32_t *kids, const uint8_t *full, const float *pts, const int32_t *cnt, int npt, uint8_t *see, const uint8_t *who, const uint8_t *air, int n, int rays, int threads)
{
    pthread_t t[64];
    Gaze job[64];
    if (threads > 64) threads = 64;
    for (int i = 0; i < threads; i++) {
        job[i] = (Gaze){planes, kids, full, pts, cnt, npt, see, who, air, n, rays, i, threads};
        pthread_create(&t[i], 0, gaze_work, &job[i]);
    }
    for (int i = 0; i < threads; i++) pthread_join(t[i], 0);
}

/* points right in front of the surfaces of the leaves in `which`; a leaf without any surface gets none */
void skin(const float *planes, const int32_t *kids, const uint8_t *full, const float *from, const int32_t *nfrom, int nf, const uint8_t *which, float *pts, int32_t *cnt, int npt, int n, int tries)
{
    Job j = {planes, kids, full, 0, 0, 0, 0, 0, 0, 0, 0};
    for (int l = 0; l < n; l++) {
        if (!which[l]) continue;
        cnt[l] = 0;
        if (!nfrom[l]) continue;
        uint32_t seed = 521288629u + l * 7919u;
        for (int k = 0; k < tries && cnt[l] < npt; k++) {
            const float *e = from + 3 * ((long)l * nf + k % nfrom[l]);
            float d[3], hit[3], len = 0;
            for (int i = 0; i < 3; i++) d[i] = rnd(&seed) * 2 - 1, len += d[i] * d[i];
            if (len > 1 || len < .01f) continue;
            len = 12000 / sqrtf(len);
            float end[3] = {e[0] + d[0] * len, e[1] + d[1] * len, e[2] + d[2] * len};
            int last = 0;
            if (pass(&j, 0, 0, &last, hit, 0, e, end) || last != l) continue;
            float *p = pts + 3 * ((long)l * npt + cnt[l]);
            for (int i = 0; i < 3; i++) p[i] = hit[i] - d[i] * len / 12000 * 1.5f;
            if (leaf_at(&j, p) == l) cnt[l]++;
        }
    }
}
