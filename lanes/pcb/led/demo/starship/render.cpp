// Fluid simulation of steam and exhaust, and the renderer. One scene per run:  render WORK scene [layerless]
// Reads WORK/frames.txt, writes WORK/led_<scene>.f32 (34 x 21 x 3 floats a frame, linear LED values) and WORK/fine_<scene>.rgb (272 x 168, 8-bit for the eye).
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
typedef float F;
struct V3 { F r, g, b; };
static V3 operator*(V3 a, F k) { return {a.r * k, a.g * k, a.b * k}; }
static V3 operator*(V3 a, V3 b) { return {a.r * b.r, a.g * b.g, a.b * b.b}; }
static V3 operator+(V3 a, V3 b) { return {a.r + b.r, a.g + b.g, a.b + b.b}; }
static V3 mix(V3 a, V3 b, F k) { return a * (1 - k) + b * k; }
static F cl(F x, F a = 0, F b = 1) { return x < a ? a : x > b ? b : x; }
static F ss(F a, F b, F x) { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }
static F h3(int x, int y, int z) { uint32_t h = x * 374761393u + y * 668265263u + z * 2147483647u + 1013904223u * (uint32_t)(z ^ 77); h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; return (h & 0xffffff) / 16777216.f; }
static F noise(F x, F y, F z) { int i = floorf(x), j = floorf(y), k = floorf(z); F a = x - i, b = y - j, c = z - k; a *= a * (3 - 2 * a); b *= b * (3 - 2 * b); c *= c * (3 - 2 * c);
  auto L = [](F p, F q, F t) { return p + (q - p) * t; };
  return L(L(L(h3(i, j, k), h3(i + 1, j, k), a), L(h3(i, j + 1, k), h3(i + 1, j + 1, k), a), b), L(L(h3(i, j, k + 1), h3(i + 1, j, k + 1), a), L(h3(i, j + 1, k + 1), h3(i + 1, j + 1, k + 1), a), b), c); }
static F fbm(F x, F y, F z) { return (noise(x, y, z) + .5f * noise(2.1f * x + 9, 2.1f * y, 1.7f * z + 5) + .25f * noise(4.3f * x, 4.3f * y + 7, 2.9f * z)) / 1.75f; }

// ------------------------------------------------------------------------------------------------ fluid
// Air as an incompressible flow on a 1.5 m grid (staggered), MacCormack advection, multigrid pressure, moist thermodynamics:
// total water q and liquid-water temperature T_l are carried along; what is above saturation is cloud. Coming together of steam and cool air makes the white.
static const int NX = 512, NZ = 320; static const F DX = 1.5f, X0 = -560;     // pad axis at x = 0
static const F TA = 289, QA = .0086f, LVCP = 2490, LIFT = 12e-6f;            // 16 C, 75 % humidity
struct Moist { static const int A = 700, B = 256; vector<F> ql, T; Moist() : ql(A * B), T(A * B) {
    for (int i = 0; i < A; i++) for (int j = 0; j < B; j++) { double Tl = 250 + i * .5, q = pow(j / 255., 2) * .6, t = Tl, lo = Tl, hi = Tl + LVCP * q;
      auto qs = [](double t) { double e = 610.94 * exp(17.625 * (t - 273.15) / (t - 30.11)); return e > 90000 ? 5. : .622 * e / (101325 - .378 * e); };
      if (q <= qs(Tl)) { ql[i * B + j] = 0; T[i * B + j] = Tl; continue; }
      for (int k = 0; k < 40; k++) { t = (lo + hi) / 2; (t - LVCP * max(0., q - qs(t)) > Tl ? hi : lo) = t; }
      ql[i * B + j] = max(0., q - qs(t)); T[i * B + j] = t; } }
  void get(F Tl, F q, F &l, F &t) const { F a = cl((Tl - 250) * 2, 0, A - 1.01f), b = cl(sqrtf(cl(q, 0, .6f) / .6f) * 255, 0, B - 1.01f); int i = a, j = b; a -= i; b -= j; const int k = i * B + j;
    l = (ql[k] * (1 - b) + ql[k + 1] * b) * (1 - a) + (ql[k + B] * (1 - b) + ql[k + B + 1] * b) * a; t = (T[k] * (1 - b) + T[k + 1] * b) * (1 - a) + (T[k + B] * (1 - b) + T[k + B + 1] * b) * a; } };
static Moist *moist;
struct Grid { int w, h; vector<F> a; Grid(int w = 0, int h = 0, F v = 0) : w(w), h(h), a((size_t)w * h, v) {} F &operator()(int i, int j) { return a[(size_t)j * w + i]; } F operator()(int i, int j) const { return a[(size_t)j * w + i]; }
  F at(F x, F y) const { x = cl(x, 0, w - 1.001f); y = cl(y, 0, h - 1.001f); int i = x, j = y; x -= i; y -= j; const F *p = &a[(size_t)j * w + i]; return (p[0] * (1 - x) + p[1] * x) * (1 - y) + (p[w] * (1 - x) + p[w + 1] * x) * y; } };
struct Src { F jets, column, mist = 0, water, xv, zv, r; };     // strength of the trench jets, of the free jet, of the bare deluge; where the vehicle is
struct Fluid {
  Grid u{NX + 1, NZ}, w{NX, NZ + 1}, q{NX, NZ, QA}, tl{NX, NZ, TA}, sp{NX, NZ}, bump{NX, NZ, .5f}, cur{NX, NZ}, dv{NX, NZ}; vector<Grid> P, R; int seed; F t = 0, side;
  Fluid(int seed, F side) : seed(seed), side(side) { for (int a = NX, b = NZ; b >= 10; a /= 2, b /= 2) P.emplace_back(a, b), R.emplace_back(a, b);
    for (int j = 0; j < NZ; j++) for (int i = 0; i <= NX; i++) u(i, j) = -2.6f * powf((j + 1) * DX / 60, .2f); }
  static F bc(const Grid &p, int i, int j) { if (j < 0) return p(i, 0); if (i < 0 || i >= p.w || j >= p.h) return 0; return p(i, j); }   // ground closed, the rest open
  static void smooth(Grid &p, const Grid &r, int n) { for (int k = 0; k < 2 * n; k++)
#pragma omp parallel for schedule(static)
    for (int j = 0; j < p.h; j++) for (int i = (j + k) & 1; i < p.w; i += 2) { const F d = j ? 4 : 3; const F s = (i ? p(i - 1, j) : 0) + (i + 1 < p.w ? p(i + 1, j) : 0) + (j ? p(i, j - 1) : 0) + (j + 1 < p.h ? p(i, j + 1) : 0); p(i, j) = (s - r(i, j)) / d; } }
  void cycle(size_t l) { Grid &p = P[l], &r = R[l]; if (l + 1 == P.size()) { smooth(p, r, 40); return; } smooth(p, r, 2); Grid &c = R[l + 1];
#pragma omp parallel for schedule(static)
    for (int j = 0; j < c.h; j++) for (int i = 0; i < c.w; i++) { F s = 0; for (int b = 0; b < 2; b++) for (int a = 0; a < 2; a++) { const int x = 2 * i + a, y = 2 * j + b; s += r(x, y) - (bc(p, x - 1, y) + bc(p, x + 1, y) + bc(p, x, y - 1) + bc(p, x, y + 1) - 4 * p(x, y)); } c(i, j) = s; }
    fill(P[l + 1].a.begin(), P[l + 1].a.end(), 0.f); cycle(l + 1); const Grid &e = P[l + 1];
#pragma omp parallel for schedule(static)
    for (int j = 0; j < p.h; j++) for (int i = 0; i < p.w; i++) { const int a = i / 2, b = j / 2, c = i & 1 ? a + 1 : a - 1, d = j & 1 ? b + 1 : b - 1; p(i, j) += (9 * e(a, b) + 3 * bc(e, c, b) + 3 * bc(e, a, d) + (c < 0 || c >= e.w ? 0 : bc(e, c, d))) / 16; }
    smooth(p, r, 2); }
  void project() { Grid &r = R[0]; for (int i = 0; i < NX; i++) w(i, 0) = 0;
#pragma omp parallel for schedule(static)
    for (int j = 0; j < NZ; j++) for (int i = 0; i < NX; i++) r(i, j) = (u(i + 1, j) - u(i, j) + w(i, j + 1) - w(i, j)) - dv(i, j) * DX;
    cycle(0); cycle(0); const Grid &p = P[0];
#pragma omp parallel for schedule(static)
    for (int j = 0; j < NZ; j++) for (int i = 0; i <= NX; i++) u(i, j) -= bc(p, i, j) - bc(p, i - 1, j);
#pragma omp parallel for schedule(static)
    for (int j = 1; j <= NZ; j++) for (int i = 0; i < NX; i++) w(i, j) -= bc(p, i, j) - bc(p, i, j - 1);
    for (int i = 0; i < NX; i++) w(i, 0) = 0; }
  // values of a grid whose sample (0,0) lies at (ox, oy) cells, carried by the flow: MacCormack with limits
  void advect(Grid &g, F ox, F oy, F dt, const Grid &U, const Grid &Wz, F sink = 0) { const F k = dt / DX; Grid a(g.w, g.h); auto vel = [&](F x, F y, F &p, F &r) { p = U.at(x, y - .5f); r = Wz.at(x - .5f, y) - sink; };
#pragma omp parallel for schedule(static)
    for (int j = 0; j < g.h; j++) for (int i = 0; i < g.w; i++) { F x = i + ox, y = j + oy, p, r; vel(x, y, p, r); vel(x - .5f * k * p, y - .5f * k * r, p, r); a(i, j) = g.at(x - k * p - ox, y - k * r - oy); }
    Grid o(g.w, g.h);
#pragma omp parallel for schedule(static)
    for (int j = 0; j < g.h; j++) for (int i = 0; i < g.w; i++) { F x = i + ox, y = j + oy, p, r; vel(x, y, p, r); F xm = x - .5f * k * p, ym = y - .5f * k * r, xp = x + .5f * k * p, yp = y + .5f * k * r; F p2, r2; vel(xp, yp, p2, r2); vel(xm, ym, p, r);
      const F back = a.at(x + k * p2 - ox, y + k * r2 - oy), v = a(i, j) + .5f * (g(i, j) - back); const F gx = cl(x - k * p - ox, 0, g.w - 1.001f), gy = cl(y - k * r - oy, 0, g.h - 1.001f); const int I = gx, J = gy;
      const F c0 = g(I, J), c1 = g(I + 1, J), c2 = g(I, J + 1), c3 = g(I + 1, J + 1); o(i, j) = cl(v, min(min(c0, c1), min(c2, c3)), max(max(c0, c1), max(c2, c3))); }
    g.a.swap(o.a); }
  void step(F dt, const Src &s) { t += dt; const int g0 = (int)lroundf(-X0 / DX);
    advect(q, .5f, .5f, dt, u, w); advect(tl, .5f, .5f, dt, u, w); advect(sp, .5f, .5f, dt, u, w, 3.5f); advect(bump, .5f, .5f, dt, u, w); { Grid U = u, Q = w; advect(u, 0, .5f, dt, U, Q); advect(w, .5f, 0, dt, U, Q); }
    // buoyancy, slow decay of the finest eddies, spray falling and drying
#pragma omp parallel for schedule(static)
    for (int j = 1; j < NZ; j++) for (int i = 0; i < NX; i++) { F l, T, b = 0; for (int k = 0; k < 2; k++) { moist->get(tl(i, j - k), q(i, j - k), l, T); const F amb = TA + .005f * (j - k) * DX; b += .5f * (T * (1 + .61f * (q(i, j - k) - l) - l) / (amb * 1.00525f) - 1); } w(i, j) += dt * 9.81f * cl(b, -.3f, .9f); }
    for (auto &v : sp.a) v *= 1 - .10f * dt;
    // eddies smaller than the source, stirred in where there is cloud; bump: how far it bulges towards the viewer, carried along and slowly renewed
#pragma omp parallel for schedule(dynamic, 8)
    for (int j = 1; j < NZ - 1; j++) for (int i = 1; i < NX - 1; i++) { const F wet = cl((q(i, j) - .0105f) * 160); if (wet < .02f) continue; const F x = i * .10f, y = j * .10f, tt = t * .9f + 50 * seed, a = noise(x, y, tt) + .6f * noise(x * 2.3f, y * 2.3f, tt * 1.7f), k = dt * 95 * wet;
      u(i, j) += k * (noise(x, y + .1f, tt) + .6f * noise(x * 2.3f, y * 2.3f + .23f, tt * 1.7f) - a); w(i, j) -= k * (noise(x + .1f, y, tt) + .6f * noise(x * 2.3f + .23f, y * 2.3f, tt * 1.7f) - a); bump(i, j) += (cl(1.7f * fbm(i * .085f, j * .085f, tt * .4f + 9) - .35f) - bump(i, j)) * dt * 1.1f; }
    // curl, pushed up a little where the grid would lose it
#pragma omp parallel for schedule(static)
    for (int j = 1; j < NZ - 1; j++) for (int i = 1; i < NX - 1; i++) cur(i, j) = ((w(i + 1, j) + w(i + 1, j + 1) - w(i - 1, j) - w(i - 1, j + 1)) - (u(i, j + 1) + u(i + 1, j + 1) - u(i, j - 1) - u(i + 1, j - 1))) / (4 * DX);
#pragma omp parallel for schedule(static)
    for (int j = 2; j < NZ - 2; j++) for (int i = 2; i < NX - 2; i++) { const F gx = fabsf(cur(i + 1, j)) - fabsf(cur(i - 1, j)), gy = fabsf(cur(i, j + 1)) - fabsf(cur(i, j - 1)), m = 1e-3f + sqrtf(gx * gx + gy * gy), c = cur(i, j), e = .38f * DX * dt; u(i, j) += e * gy / m * c; w(i, j) -= e * gx / m * c; }
    fill(dv.a.begin(), dv.a.end(), 0.f);
    // exhaust turned by the flame bucket: two jets out of the trench, with the steam it made; a third part towards the viewer or away
    auto put = [&](int i, int j, F k, F Q, F TL, F S) { if (i < 0 || i >= NX || j < 0 || j >= NZ) return; k = cl(k); q(i, j) += (Q - q(i, j)) * k; tl(i, j) += (TL - tl(i, j)) * k; sp(i, j) += (max(S, sp(i, j)) - sp(i, j)) * k; };
    const F wob = noise(t * 1.3f, seed, 3), wob2 = noise(t * 1.1f, seed + 40, 3);
    if (s.jets > .01f) for (int d = -1; d <= 1; d += 2) { const F W = d < 0 ? wob : wob2, U = 82 * powf(s.jets, .4f) * (.75f + .5f * W) * side; const int h = 6 + 4 * W;
      for (int j = 0; j < h; j++) for (int n = 0; n < 7; n++) { const int i = g0 + d * (14 + n); const F tur = .6f + .8f * noise(t * 6 + n, j * .6f, seed + d); put(i, j, 14 * dt * s.jets * tur, .46f, 415, 9e-3f * tur); const F a = cl(20 * dt); u(i, j) += (d * U * tur - u(i, j)) * a; w(i, j + 1) += (U * (.16f + .32f * wob) * tur - w(i, j + 1)) * a; dv(i, j) = 9.f * s.jets * tur * side; } }
    if (s.jets > .01f) for (int i = g0 - 17; i <= g0 + 17; i++) for (int j = 1; j < 9; j++) { const F tur = noise(i * .3f, j * .4f, t * 4 + seed); if (tur < .45f) continue; put(i, j, 7 * dt * s.jets * tur, .4f, 395, 8e-3f); dv(i, j) = 2.2f * s.jets * tur; w(i, j + 1) += dt * 60 * s.jets * tur; }
    // deluge without fire: fine spray thrown up around the mount, falling back
    if (s.water > .01f) for (int i = g0 - 19; i <= g0 + 19; i++) for (int j = 2; j < 9; j++) { const F tur = noise(i * .35f, j * .5f, t * 5 + seed); put(i, j, 5 * dt * s.water * tur, .0125f + s.mist * .012f, 288.5f + s.mist * 11, 9e-3f * tur); dv(i, j) = (.5f + 1.6f * s.mist) * s.water * tur; const int e = i - g0; u(i, j) += dt * s.water * (e > 0 ? 34 : -34) * tur; w(i, j + 1) += dt * (26 + 40 * s.mist) * s.water * tur; }
    // the free jet under the climbing or landing vehicle drags air down and leaves warm wet exhaust
    if (s.column > .01f) { const int ic = lroundf((s.xv - X0) / DX), jt = min(NZ - 1, (int)(s.zv / DX)); for (int j = 0; j < jt; j++) { const F d = (jt - j) * DX, r = (s.r + .085f * d) / DX, f = s.column * expf(-d / 190); if (f < .02f) continue;
        for (int i = max(1, (int)(ic - 2 * r)); i <= min(NX - 2, (int)(ic + 2 * r)); i++) { const F y = (i - ic) / r, k = f * expf(-y * y); w(i, j) += (-88 * k - w(i, j)) * cl(9 * dt * k); if (j < 7) { u(i, j) += dt * 420 * k * (y > 0 ? 1 : -1) * min(1.f, fabsf(y) * 2); } put(i, j, 2.4f * dt * k, .06f, 360, .4e-3f); } } }
#pragma omp parallel for schedule(static)
    for (int j = 0; j < NZ; j++) for (int i = 0; i <= NX; i++) u(i, j) = cl(u(i, j), -95, 95);
    project(); }
};

// ------------------------------------------------------------------------------------------------ story
static map<string, int> col; struct Fr { vector<F> v; F operator[](const char *k) const { return v[col.at(k)]; } };
static const int SS = 8, SW = 21 * SS, SH = 34 * SS;

// light inside the cloud, on a 3 m grid: engines, lamps, sky; thinned by the cloud on the way, fewer than real because light scatters forward
struct Lit { static const int w = NX / 2, h = NZ / 2; Grid tau{w, h}, bl{w, h}, bl2{w, h}; vector<V3> c{(size_t)w * h}; };
struct Lamp { F x, z; V3 c; F d0; };
static void blur(Grid &g, int r) { Grid o(g.w, g.h); for (int p = 0; p < 2; p++) {
#pragma omp parallel for
    for (int j = 0; j < g.h; j++) { F s = 0; for (int i = -r; i <= r; i++) s += g(cl(i, 0, g.w - 1), j); for (int i = 0; i < g.w; i++) { o(i, j) = s / (2 * r + 1); s += g(min(g.w - 1, i + r + 1), j) - g(max(0, i - r), j); } }
#pragma omp parallel for
    for (int i = 0; i < g.w; i++) { F s = 0; for (int j = -r; j <= r; j++) s += o(i, cl(j, 0, g.h - 1)); for (int j = 0; j < g.h; j++) { g(i, j) = s / (2 * r + 1); s += o(i, min(g.h - 1, j + r + 1)) - o(i, max(0, j - r)); } } } }
static void light(const Fluid &f, Lit &L, const vector<Lamp> &lamps, V3 sky, V3 sun, F sunx) { const int w = L.w, h = L.h;
#pragma omp parallel for
  for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) { F s = 0; for (int b = 0; b < 2; b++) for (int a = 0; a < 2; a++) { F l, T; moist->get(f.tl(2 * i + a, 2 * j + b), f.q(2 * i + a, 2 * j + b), l, T); s += l * 1.0f + f.sp(2 * i + a, 2 * j + b); } L.tau(i, j) = s / 4 * 1000; }   // g/kg
  Grid soft(w, h); for (size_t i = 0; i < soft.a.size(); i++) { const int x = i % w, y = i / w; const F b = f.bump(2 * x, 2 * y); L.tau.a[i] *= cl(.35f + 1.5f * b); soft.a[i] = (1 - expf(-L.tau.a[i] * .5f)) * (.45f + 1.1f * b); }
  L.bl = soft; blur(L.bl, 2); L.bl2 = soft; blur(L.bl2, 6);
  Grid up(w, h), sd(w, h);                                  // cloud above, cloud towards the sun
#pragma omp parallel for
  for (int i = 0; i < w; i++) { F s = 0; for (int j = h - 1; j >= 0; j--) { s = s * .985f + min(L.tau(i, j), 4.f) * 3 * .03f; up(i, j) = s; } }
#pragma omp parallel for
  for (int j = 0; j < h; j++) { F s = 0; for (int n = 0; n < w; n++) { const int i = sunx < 0 ? n : w - 1 - n; s = s * .985f + min(L.tau(i, j), 4.f) * 3 * .03f; sd(i, j) = s; } }
#pragma omp parallel for schedule(dynamic, 8)
  for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) { V3 &o = L.c[(size_t)j * w + i]; o = {0, 0, 0}; if (L.tau(i, j) < .02f) continue;
    const F x = X0 + (i + .5f) * 2 * DX, z = (j + .5f) * 2 * DX; const int a = max(1, i - 1), b = min(w - 2, i + 1), c = max(1, j - 1), d = min(h - 2, j + 1);
    F gx = 5 * (L.bl(a, j) - L.bl(b, j)) + 9 * (L.bl2(a, j) - L.bl2(b, j)), gz = 5 * (L.bl(i, c) - L.bl(i, d)) + 9 * (L.bl2(i, c) - L.bl2(i, d)); const F in = L.bl(i, j); const F nn = 1 / sqrtf(gx * gx + gz * gz + .35f + in * .5f); gx *= nn; gz *= nn;   // rounded billows
    const F deep = .35f + .65f * cl(1.35f - .75f * L.bl2(i, j) + .9f * (L.tau(i, j) * .12f)), hold = .55f + .9f * (in - L.bl2(i, j)) + .25f; o = sky * ((.35f + .65f * expf(-up(i, j) * .55f)) * (.65f + .5f * gz) * cl(hold, .35f, 1.3f)) + sun * (expf(-sd(i, j) * .7f) * cl(.4f + .8f * gx * (sunx < 0 ? -1 : 1)));
    for (auto &l : lamps) { F dx = l.x - x, dz = l.z - z, r = sqrtf(dx * dx + dz * dz) + .01f, tr = 0; const int n = 10; for (int k = 1; k <= n; k++) { const F q = (k - .5f) / n; tr += min(3.f, L.tau.at((x + dx * q - X0) / (2 * DX) - .5f, (z + dz * q) / (2 * DX) - .5f)); }
      const F T = .8f * expf(-tr / n * r * .012f) + .2f * expf(-tr / n * r * .003f); o = o + l.c * (T / (1 + r * r / (l.d0 * l.d0)) * cl(.45f + .6f * (gx * dx + gz * dz) / r, .08f) * cl(hold, .4f, 1.3f)); }
    o = o * deep; } }

// ---- vehicle (its own file) and flame
#include "vehicle.h"
// turning of the flow at the nozzle lip: the exhaust opens until its pressure is that of the air (Prandtl-Meyer, gamma 1.2, 330 bar, area ratio 34)
static F openAngle(F p) { const double g = 1.2, pc = 33e6, Me = 3.75; auto nu = [&](double M) { const double k = sqrt((g + 1) / (g - 1)); return k * atan(sqrt(M * M - 1) / k) - atan(sqrt(M * M - 1)); }; const double M = sqrt(2 / (g - 1) * (pow(pc / max((double)p, 5.), (g - 1) / g) - 1)); return max(.0, min(1.05, (nu(M) - nu(Me)) * .8)); }
static V3 flame(const Body &v, F x, F z, F t, F sun, F zdeck) { if (v.n < .02f) return {0, 0, 0}; const F a0 = v.th * M_PI / 180, ax = cosf(a0), az = sinf(a0), rx = x - v.x, rz = z - v.z, d = -(rx * ax + rz * az), r0 = rx * az - rz * ax; if (d < 0) return {0, 0, 0}; if (z < zdeck && fabsf(x) < 60) return {0, 0, 0};
  const F e = cl(v.n / 33, .02f, 1), q = sqrtf(e), beta = openAngle(v.p), thin = cl(beta / .75f), R0 = v.type == 3 ? 3.2f * sqrtf(min(1.f, v.n / 6 + .25f)) : 1.3f + 3.1f * q; const F sp = v.type == 1 ? 260 : 170;
  const F nn = fbm(r0 * .09f, d * .035f - t * sp * .035f * .28f, t * 2.2f), n2 = noise(r0 * .22f + 31, d * .09f - t * sp * .09f * .35f, t * 5);
  F r = r0 + (nn - .5f) * d * .13f * (1 - thin); const F rd = R0 + d * (.062f + .035f * thin) + tanf(beta) * d / (1 + d / (900 * q + 60)); const F y = r / rd;
  const F prof = expf(-y * y * (1.6f + .8f * thin)), core = expf(-(r * r) / ((R0 * .8f + d * .02f) * (R0 * .8f + d * .02f))); const F Lv = (v.type == 3 ? 34 : 24 + 62 * q) * (1 + .5f * thin);
  const F tail = expf(-powf(d / Lv, 1.35f)) * cl(.62f + .9f * (n2 - .4f) * cl(d / 40) + .3f), den = powf(R0 / rd, 1.25f);
  const V3 white = {1, .84f, .60f}, orange = {1, .46f, .13f}, red = {.85f, .22f, .04f}, blue = {.42f, .52f, 1.f}, pink = {.9f, .55f, .8f}; const F k = cl(d / Lv);
  V3 sl = mix(mix(white, orange, ss(.12f, .75f, k + .35f * fabsf(y))), red, ss(.9f, 1.8f, k)); V3 lo = sl * (240 * (.45f + .55f * q) * tail * prof);
  const F dia = .75f + .45f * cosf(d / (R0 * 3.1f) * 6.28f) * expf(-d / 40);
  V3 hi = mix(white, pink, cl(d / 30)) * (165 * core * expf(-d / (26 + 40 * q)) * dia) + blue * (95 * (.35f + .65f * q) * den * prof * expf(-d / (90 + 150 * q)) * (.8f + .4f * nn)) + V3{.80f, .86f, 1.f} * (sun * 70 * (.4f + .6f * q) * powf(R0 / rd, .55f) * expf(-y * y * 1.2f) * expf(-d / 420) * (.7f + .6f * nn));
  return mix(lo, hi, ss(.12f, .6f, thin)); }

#include <omp.h>
int main(int argc, char **argv) { omp_set_max_active_levels(2); const string dir = argv[1]; const int scene = atoi(argv[2]); const int only = argc > 3 ? atoi(argv[3]) : 0; moist = new Moist;   // only: render each n-th frame (tests)
  ifstream in(dir + "/frames.txt"); string line; getline(in, line); { stringstream s(line); string k; int i = 0; while (s >> k) col[k] = i++; }
  vector<Fr> fr; while (getline(in, line)) { stringstream s(line); Fr f; F x; while (s >> x) f.v.push_back(x); if ((int)f["scene"] == scene) fr.push_back(f); }
  const string id = to_string(scene); FILE *fl = fopen((dir + "/led_" + id + ".f32").c_str(), "wb"), *ff = fopen((dir + "/fine_" + id + ".rgb").c_str(), "wb");
  const bool wet = scene == 0 || scene == 2 || scene == 4; const bool dawn = scene >= 3; vector<Fluid> fluid; Lit lit[2]; if (wet) { fluid.emplace_back(1, 1.f); fluid.emplace_back(2, .72f); }
  vector<V3> img(SW * SH), glow(21 * 2 * 34 * 2), tmp(glow.size());
  for (size_t n = 0; n < fr.size(); n++) { const Fr &f = fr[n], &g = fr[min(n + 1, fr.size() - 1)]; const F T = f["T"], n1 = f["n"], zv = f["z"], xv = f["x"], full = scene == 0 ? 33 : scene == 2 ? 13 : 6;
    const F eng = powf(cl(n1 / full), .7f) * (scene == 0 ? 1 : scene == 2 ? .8f : .5f), del = f["deluge"], reach = expf(-powf(max(0.f, zv - 25) / (scene == 0 ? 150 : 115), 1.6f));   // how much of the exhaust still meets the pad
    if (wet && zv < 1500) { const F span = max(1e-3f, g["T"] - T), dT = n + 1 < fr.size() ? span : .04f; const int k = max(1, (int)ceilf(dT / (scene == 0 && T < -3.5f ? .034f : .021f)));
      for (int s = 0; s < k; s++) { Src q; q.jets = eng * reach; if (T < -1.9f && scene == 0) q.jets *= ss(-3, -1.2f, T); q.water = del * cl(1 - q.jets * 1.5f); q.mist = scene == 0 ? 1 : 0; q.column = zv > 20 && zv < 700 ? cl(eng * 1.1f) : 0; q.xv = xv; q.zv = zv + (g["z"] - zv) * s / k; q.r = scene == 0 ? 5.5f : 3;
#pragma omp parallel sections num_threads(2)
        {
#pragma omp section
          fluid[0].step(dT / k, q);
#pragma omp section
          { Src p = q; p.column *= .4f; fluid[1].step(dT / k, p); }
        } } }
    if (only && n % only) continue;
    const F s = f["s"], x0 = f["x0"], z0 = f["z0"], h = f["h"], sun = f["sun"], sunx = f["sunx"], limb = f["limb"], tw = n * .04f, P = f["plasma"], fire = cl(n1 / 33);
    const F low = expf(-h / 9000), flick = .88f + .24f * noise(tw * 9, 3, 1);
    const V3 zen = dawn ? V3{1.4f, 2.0f, 5.6f} : V3{.7f, 1.15f, 4.6f}, hor = dawn ? V3{13, 6.5f, 5.5f} : V3{11, 4.6f, 1.6f};
    const F in2 = ss(0, 50, n), climb = 1 - .45f * low, skyK = scene == 1 ? 1 - .45f * low * in2 : scene == 2 ? climb + (.5f - climb) * in2 : scene == 4 ? .5f : 1, freeK = scene == 1 ? 1 + 1.1f * low * in2 : scene == 2 ? (1 + 1.1f * low) * (1 - in2) + 1.7f * in2 : scene == 4 ? 2.f : 1, padK = scene == 2 ? 1.5f : scene == 4 ? 2.1f : 1, towK = scene == 0 ? 1 : 1.6f;
    // lights: a jet of n engines is a row of lamps down its length
    vector<Lamp> lamps; const F jl = 20 + 80 * sqrtf(fire); if (wet) { if (n1 > .05f && zv < 900) for (int k = 0; k < 5; k++) { const F d = jl * (k + .3f) / 5, z = zv - d; const F pw = 520 * powf(fire, .62f) * flick / 5 * expf(-k * .25f); if (z > 8) lamps.push_back({xv, z, V3{1, .60f, .28f} * pw, 62 + .22f * max(0.f, z - 60)}); else { const F o = 30 + (8 - z) * .4f; lamps.push_back({xv - o, 9, V3{1, .50f, .17f} * (pw * .75f), 58}); lamps.push_back({xv + o, 9, V3{1, .50f, .17f} * (pw * .75f), 58}); } }
      lamps.push_back({-75, 32, V3{8, 7.4f, 6.4f}, 60}); lamps.push_back({62, 28, V3{8, 7.4f, 6.4f}, 55}); lamps.push_back({-30, 60, V3{5, 4.6f, 4.f}, 50});
      for (int k = 0; k < 2; k++) light(fluid[k], lit[k], lamps, (zen * .55f + V3{9.5f, 9.8f, 11.0f}) * (scene == 0 ? 1.f : .7f), hor * 1.1f, sunx); }
    Light L; L.sun = mix(V3{1, .55f, .25f}, V3{1, .93f, .82f}, ss(10000, 45000, h)) * (sun * 78); L.sx = sunx * .72f; L.sz = .12f; L.sv = .68f; L.sky = zen * (.7f * low + .1f) + V3{1.6f, 1.8f, 2.4f}; const F pad = expf(-powf(max(0.f, zv) / 330, 2)); L.flood = V3{42, 41, 41} * padK * (wet ? max(pad, .0f) : 0) + V3{27, 28, 31} * (freeK * (1 - (wet ? pad : 0)));
    L.fire = V3{1, .55f, .24f} * (75 * powf(fire, .6f) * (.3f + .7f * low) * flick);
    Body A{(int)f["type"], xv, zv, f["th"], n1, f["p"], f["flap"], f["frost"], f["hot"], f["roll"], f["aft"], f["fore"], f["finroll"]}, B2{(int)f["type2"], f["x2"], f["z2"], f["th2"], f["n2"], f["p2"], .25f, 0, 0, 335, 75, 75, 90};
    const F La = 34, arms = f["arms"], zarm = f["zarm"], qd = f["qd"], armx = -24 + La * cosf((8 + 57 * arms) * M_PI / 180), armx2 = -24 + La * cosf((8 + 52 * arms) * M_PI / 180); const bool padv = wet; const F glowPad = padv ? 330 * powf(fire, .62f) * reach * flick : 0;
#pragma omp parallel for schedule(dynamic, 4)
    for (int j = 0; j < SH; j++) for (int i = 0; i < SW; i++) { const F u = (i + .5f) / SS, v = (j + .5f) / SS, x = x0 + u * s, z = z0 - v * s;
      // sky: twilight band above the limb, black and stars above when high up
      V3 flash = {0, 0, 0}; const F e = limb - v, th = 1.6f + 26 * powf(low, .8f), left = sunx < 0 ? 1.15f - .02f * u : .72f + .02f * u; V3 c;
      if (e > 0) { const F k = e / th; c = zen * (low * (1 - .35f * cl(k)) + 1.6f * (1 - low) * expf(-k * .75f) * .9f) + hor * ((.95f + .9f * (1 - low)) * left * expf(-k * (low > .5f ? 3.3f : 2.2f))) + V3{1, 3.2f, 9} * ((1 - low) * expf(-powf(k - 1.4f, 2)));
        const F dark = 1 - ss(.25f, .85f, low + expf(-k * .6f) * .7f); if (dark > .02f) { const int a = floorf(u), b = floorf(v); const F q = h3(a, b, 900 + (dawn ? 5 : 0)); const F r2 = (u - a - .5f) * (u - a - .5f) + (v - b - .5f) * (v - b - .5f); if (q > .984f && k > 1.5f && r2 < .25f) c = c + V3{1, 1, 1.1f} * (dark * (8 + 500 * (q - .984f)) * expf(-r2 / .05f)); } }
      else c = V3{1.0f, 1.2f, 2.3f} * (.4f + .6f * low) + hor * (.35f * expf(e * .9f));
      // thin cloud layers passing by
      if (h < 14000 && scene != 3) for (int k = 0; k < 3; k++) { static const F Z[3] = {1900, 5200, 9800}, D[3] = {260, 380, 700}, O[3] = {.75f, .45f, .5f}; const F y = (z - Z[k]) / D[k]; if (fabsf(y) > 2.2f) continue; const F q = fbm(x * .010f + 40 * k, z * .016f, 7 + k), al = O[k] * expf(-y * y) * ss(.36f, .66f, q); c = mix(c, zen * 1.7f + hor * .75f + V3{5, 3, 1.6f} * fire + V3{3, 3, 3.4f}, al); }
      c = c * skyK;                                      // darker behind the vehicle, so that it stands out on the board
      if (padv && z < 700) { // ground, tanks, lamps
        if (z < 0) { const F e0 = glowPad * .05f / (1 + x * x / 3600); c = V3{1.7f, 1.8f, 2.3f} * (.7f + .5f * noise(x * .08f, z * .4f, 3)) + V3{1, .5f, .18f} * e0; if (fabsf(fabsf(x) - 22) < 9 && z > -9) c = V3{1, .5f, .15f} * (glowPad * .3f); }
        const F tx[6] = {-150, -163, -176, -189, -214, -230}, tz[6] = {27, 27, 27, 27, 20, 20}; for (int k = 0; k < 6; k++) if (fabsf(x - tx[k]) < 5.4f && z > 0 && z < tz[k]) { const F q = (x - tx[k]) / 5.4f; c = V3{7, 7, 7.6f} * (.35f + .65f * sqrtf(1 - q * q)) + V3{1, .55f, .2f} * (glowPad * .02f * cl(.5f + .5f * q)); }
        if (fabsf(x + 75) < 1.2f && z > 0 && z < 31) c = {2.5f, 2.5f, 2.6f}; if (fabsf(x - 62) < 1 && z > 0 && z < 27) c = {2.5f, 2.5f, 2.6f};
        for (int k = 0; k < 2; k++) { const F q = hypotf(x - (k ? 62 : -75), z - (k ? 28 : 32)); c = c + V3{1, .95f, .82f} * (90 * expf(-q * q / 5)); } }
      auto steam = [&](int k, F keep) { if (!padv || z < 0 || z > NZ * DX) return; const F gx = (x - X0) / (2 * DX) - .5f, gz = z / (2 * DX) - .5f; if (gx < 1 || gx > Lit::w - 2 || gz > Lit::h - 2) return; const F edge = cl(min(gx, Lit::w - gx) / 12) * cl((Lit::h - gz) / 12); const Lit &l = lit[k]; const F t = l.tau.at(gx, gz); if (t < .015f) return; const F al = (1 - expf(-t * 1.15f)) * edge * keep;
        const int a = gx, b = max(0.f, gz); const F p = gx - a, q = cl(gz - b); V3 o = {0, 0, 0}; F ws = 1e-6f; for (int m = 0; m < 4; m++) { const int I = a + (m & 1), J = b + (m >> 1); const F wt = ((m & 1) ? p : 1 - p) * ((m >> 1) ? q : 1 - q) * (l.tau(I, J) < .02f ? 0 : 1); o = o + l.c[(size_t)J * Lit::w + I] * wt; ws += wt; } c = mix(c, o * (1 / ws), al); };
      steam(0, 1);
      V3 o; if (padv && z < 320) { const F fl = .8f + .2f * cl(z / 80), hot = glowPad * .10f / (1 + (z - zv + 40) * (z - zv + 40) / 6400);
        const F dx = x + 30; if (fabsf(dx) < 6 && z > 0 && z < 146) { const F sec = fmodf(z, 12) / 12, tri = fabsf(sec * 2 - 1) * 10 - 5; const bool bar = fabsf(dx) > 4.7f || sec < .09f || fabsf(dx - tri) < .8f || fabsf(dx + tri) < .8f; const V3 k = V3{14, 13.2f, 12} * (fl * towK) + V3{1, .55f, .22f} * (hot * cl(.6f + dx * .07f)); c = bar ? k : mix(c, k * .4f, .55f); }
        if (fabsf(dx) < .8f && z >= 146 && z < 152) c = {8, 7, 7}; c = c + V3{1, .05f, .03f} * ((55 + 45 * sinf(tw * 4.2f)) * expf(-(dx * dx + (z - 150) * (z - 150)) / 7));
        if (x > -24.5f && x < armx2 && fabsf(z - zarm) < 2.6f) c = V3{22, 21, 18} * towK * (fmodf(fabsf(x), 5) < 1 || fabsf(z - zarm) > 1.7f ? 1.f : .5f) + V3{1, .55f, .22f} * hot;                          // far arm
        if (fabsf(x + 23) < 2.5f && fabsf(z - zarm) < 8) c = V3{11, 10.5f, 9.5f} * towK + V3{1, .55f, .22f} * hot;
        const F qx = -24 + 19.3f * cosf(qd * 1.25f); if (T < 100 && scene == 0 && x > -24 && x < qx && fabsf(z - 97) < 1.8f) c = V3{12, 11.5f, 10.5f} + V3{1, .55f, .22f} * hot;
        if (z > 0 && z < 14.1f) { const bool deck = z > 9.5f && fabsf(x) < 13, leg = fabsf(fabsf(x) - 11.2f) < 1.7f; if (deck || leg) c = V3{8.5f, 8.5f, 9} * (deck ? 1 : .8f) + V3{1, .5f, .18f} * (glowPad * .10f); else if (fabsf(x) < 9.5f) c = c * .4f + V3{1, .55f, .2f} * (glowPad * .55f); } }   // launch mount
      if (B2.type) { c = c + flame(B2, x, z, tw + 50, sun, -1e9f); Light M = L; M.fire = V3{.7f, .75f, 1} * 16; if (body(B2, x, z, M, o)) c = o;
        const F since = T - 139.9f, k = since > 0 ? expf(-since / .7f) * cl(since * 6) : 0; if (k > .01f) { const F dx = x - B2.x, dz = z - B2.z, w = 10 + 14 * since; flash = V3{1, .80f, .62f} * (190 * k * expf(-(dx * dx + dz * dz) / (w * w)) * (.75f + .5f * noise(dx * .15f, dz * .15f, tw * 12))); } }   // the ship's exhaust meets the top of the booster
      if (scene == 0 || !padv) c = c + flame(A, x, z, tw, sun, padv ? 14.1f : -1e9f);
      else c = c + flame(A, xv + (x - xv) * (.45f + .55f * ss(0, 50, z)), z, tw, sun, -1e9f) * ss(3, min(46.f, zv * .9f), z);    // spreads and gets lost in the steam above the ground
      if (body(A, x, z, L, o)) c = o;
      if (P > 0) c = c + entryGlow(A, x, z, -.995f, -.10f, P, tw);
      c = c + flash; 
      if (padv && x > -24.5f && x < armx && fabsf(z - zarm) < 2.3f && arms < .999f) c = V3{30, 28, 24} * towK * (fmodf(fabsf(x), 5) < 1 || fabsf(z - zarm) > 1.4f ? 1.f : .62f) + V3{1, .55f, .22f} * (glowPad * .06f);   // near arm
      steam(1, .92f * (1 - .55f * expf(-powf((x - xv) / 9, 2)) * ss(4, 26, z - (zv < 60 ? 0 : zv))));
      img[j * SW + i] = c; }
    // glare of the bright parts, as an eye or a lens sees it
    fill(glow.begin(), glow.end(), V3{0, 0, 0}); for (int j = 0; j < SH; j++) for (int i = 0; i < SW; i++) { const V3 c = img[j * SW + i]; const F m = max(c.r, max(c.g, c.b)), k = m > 45 ? (m - 45) / m / 16 : 0; V3 &q = glow[(j / 4) * 42 + i / 4]; q = q + c * k; }
    vector<V3> g1 = glow, g2 = glow; auto gb = [&](vector<V3> &a, F sg) { const int r = ceilf(sg * 2.5f); vector<F> k(2 * r + 1); F sm = 0; for (int i = -r; i <= r; i++) sm += k[i + r] = expf(-i * i / (2 * sg * sg)); for (int p = 0; p < 2; p++) { for (int y = 0; y < 68; y++) for (int x = 0; x < 42; x++) { V3 o = {0, 0, 0}; for (int i = -r; i <= r; i++) { const int X = p ? x : x + i, Y = p ? y + i : y; if (X >= 0 && X < 42 && Y >= 0 && Y < 68) o = o + a[Y * 42 + X] * (k[i + r] / sm); } tmp[y * 42 + x] = o; } a = tmp; } }; gb(g1, 2.2f); gb(g2, 7);
    const F fade = f["fade"]; vector<F> led(34 * 21 * 3); vector<unsigned char> fine(SW * SH * 3);
    for (int j = 0; j < SH; j++) for (int i = 0; i < SW; i++) { const int k = min(67, j / 4) * 42 + min(41, i / 4); V3 c = (img[j * SW + i] + g1[k] * .16f + g2[k] * .14f) * fade; F *q = &led[((j / SS) * 21 + i / SS) * 3]; const F w = 1.f / (SS * SS); q[0] += c.r * w; q[1] += c.g * w; q[2] += c.b * w;
      const F v[3] = {c.r, c.g, c.b}; for (int a = 0; a < 3; a++) fine[(j * SW + i) * 3 + a] = cl(powf(1 - expf(-v[a] / 62), 1 / 1.9f)) * 255; }
    for (auto &q : led) q = 150 * (1 - expf(-q / 150));
    fwrite(led.data(), 4, led.size(), fl); fwrite(fine.data(), 1, fine.size(), ff);
    if (n % 100 == 0) { printf("%d/%zu ", (int)n, fr.size()); fflush(stdout); } }
  fclose(fl); fclose(ff); printf("scene %d: %zu frames\n", scene, fr.size()); }
