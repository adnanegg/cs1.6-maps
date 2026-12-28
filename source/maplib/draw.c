/* draw.c: flat picture of a scanned plant (depth buffer, textured, see-through leaves). Used by assets.py. */
#include <math.h>
#include <stdint.h>

/* P: screen x, y, depth (small = near); uv 0..1; light per corner; tex RGBA tw x th; out RGBA w x h; zb depth */
void draw(const float *P, const float *uv, const float *lit, const int32_t *tri, int nt, const uint8_t *tex, int tw, int th, uint8_t *out, float *zb, int w, int h)
{
    for (int t = 0; t < nt; t++) {
        const int32_t *q = tri + 3 * t;
        const float *a = P + 3 * q[0], *b = P + 3 * q[1], *c = P + 3 * q[2];
        float d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
        if (fabsf(d) < 1e-9f) continue;
        int x0 = floorf(fminf(a[0], fminf(b[0], c[0]))), x1 = ceilf(fmaxf(a[0], fmaxf(b[0], c[0])));
        int y0 = floorf(fminf(a[1], fminf(b[1], c[1]))), y1 = ceilf(fmaxf(a[1], fmaxf(b[1], c[1])));
        if (x0 < 0) x0 = 0;
        if (y0 < 0) y0 = 0;
        if (x1 > w - 1) x1 = w - 1;
        if (y1 > h - 1) y1 = h - 1;
        for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
            float px = x + .5f, py = y + .5f;
            float v = ((px - a[0]) * (c[1] - a[1]) - (py - a[1]) * (c[0] - a[0])) / d, s = ((b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0])) / d, u = 1 - v - s;
            if (u < 0 || v < 0 || s < 0) continue;
            float z = u * a[2] + v * b[2] + s * c[2];
            long i = (long)y * w + x;
            if (z >= zb[i]) continue;
            float U = u * uv[2 * q[0]] + v * uv[2 * q[1]] + s * uv[2 * q[2]], V = u * uv[2 * q[0] + 1] + v * uv[2 * q[1] + 1] + s * uv[2 * q[2] + 1];
            int tx = (int)((U - floorf(U)) * tw) % tw, ty = (int)((V - floorf(V)) * th) % th;
            const uint8_t *k = tex + 4 * ((long)ty * tw + tx);
            if (k[3] < 110) continue;
            float l = u * lit[q[0]] + v * lit[q[1]] + s * lit[q[2]];
            zb[i] = z;
            for (int j = 0; j < 3; j++) { float g = k[j] * l; out[4 * i + j] = g > 255 ? 255 : g; }
            out[4 * i + 3] = 255;
        }
    }
}
