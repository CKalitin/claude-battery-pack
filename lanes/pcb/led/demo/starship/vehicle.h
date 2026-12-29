// Starship Block 3 as a solid 3-D model (distance field), seen from the side without perspective. Written by pcb; render.cpp includes it after V3, F, cl, ss, mix.
// Units: metres. Screen plane x (right), z (up); y points to the viewer. Body axes: a along the hull from the engines up, p towards the belly (heat shield), q sideways.
// roll: 0 = belly towards +r (to the right when the vehicle stands upright), 90 = belly to the viewer, 180 = belly to the left.
// aft, fore: flap angles in degrees, 0 = straight out sideways, 90 = folded flat back, always AWAY from the belly.
#pragma once
struct Body { int type; F x, z, th, n, p, flap, frost, hot; F roll = 180, aft = 62, fore = 62, finRoll = 0; };   // type 1 stack, 2 booster, 3 ship. flap is not used any more
struct Light { V3 sun; F sx, sz, sv; V3 sky, flood; V3 fire; F fireZ; };
static const F LB = 72.3f, LS = 52.1f;                       // total 124.4 m
static F hullR(F s) { if (s < 0 || s > LS) return 0; if (s < 38.5f) return 4.5f; const F e = (s - 38.5f) / 13.6f; return 4.5f * powf(cl(1 - e * e), .60f); }
enum { M_NONE, M_STEEL, M_TILE, M_DARK, M_FIN, M_BELL, M_TRUSS };
struct Hit { F d; int m; };
static inline Hit nearer(Hit a, Hit b) { return a.d < b.d ? a : b; }
static inline F box2(F x, F y, F hx, F hy) { const F a = fabsf(x) - hx, b = fabsf(y) - hy; return hypotf(max(a, 0.f), max(b, 0.f)) + min(max(a, b), 0.f); }
// flap: trapezium in its own plane. u outwards from the hinge, a along the hull, w across the thickness (positive = belly side)
static inline F plate(F u, F a, F w, F a0, F a1, F b0, F b1, F span) { const F k = cl(u / span), lo = a0 + (b0 - a0) * k, hi = a1 + (b1 - a1) * k, mid_ = (lo + hi) / 2, half = (hi - lo) / 2; const F du = max(-u - .6f, u - span), da = (fabsf(a - mid_) - half) * .85f, dw = fabsf(w) - (.42f - .22f * k); return max(max(du, da), dw); }
static Hit shipD(F a, F p, F q, const Body &v) {
  const F rad = hypotf(p, q); Hit h;
  if (a < 0) h = {max(rad - 4.5f, -a), M_STEEL}; else if (a > LS) h = {hypotf(rad, a - LS), M_STEEL}; else h = {(rad - hullR(a)) * (a > 38.5f ? .72f : 1.f), M_STEEL};
  if (h.m == M_STEEL && p > -.15f * rad + .02f * rad && a > .4f) h.m = M_TILE;                                     // a little more than the belly half
  const F Q = fabsf(q);
  { const F t = v.aft * M_PI / 180, u = (Q - 4.25f) * cosf(t) - (p + .5f) * sinf(t), w = (Q - 4.25f) * sinf(t) + (p + .5f) * cosf(t); const F d = plate(u, a, w, 1.2f, 13.2f, 1.6f, 8.2f, 4.25f); h = nearer(h, {d * .9f, w > 0 ? M_TILE : M_STEEL}); }
  { const F t = v.fore * M_PI / 180, R = hullR(cl(a, 37, 47)) * .97f, hq = R * .82f, hp = -R * .57f; const F u = (Q - hq) * cosf(t) - (p - hp) * sinf(t), w = (Q - hq) * sinf(t) + (p - hp) * cosf(t); const F d = plate(u, a, w, 38.f, 46.2f, 38.4f, 42.4f, 3.0f); h = nearer(h, {d * .75f, w > 0 ? M_TILE : M_STEEL}); }
  if (a < 1) { for (int k = 0; k < 6; k++) { const bool vac = k & 1; const F c = k * M_PI / 3, R0 = vac ? 2.9f : 1.15f, L = vac ? 2.0f : 1.3f, r1 = (vac ? 1.15f : .62f) * (.55f + .45f * cl(-a / L)); const F dd = max(hypotf(p - R0 * cosf(c), q - R0 * sinf(c)) - r1, max(a - .2f, -L - a)); h = nearer(h, {dd * .8f, M_BELL}); } }
  return h; }
static Hit boostD(F a, F p, F q, const Body &v) {
  const F rad = hypotf(p, q); Hit h = {max(rad - 4.5f, max(-a, a - (LB - 3.4f))), M_STEEL};
  if (a < 2.4f) h.m = M_DARK;
  // open truss that lets the ship's flames out: ring, rods, and the domed top of the tank inside
  if (a > LB - 8) { const F t = a - (LB - 3.4f); h = nearer(h, {hypotf(rad, (a - (LB - 4.6f)) * 1.6f) * .6f - 2.5f, M_DARK}); h = nearer(h, {max(fabsf(rad - 4.3f) - .22f, fabsf(a - (LB - .3f)) - .3f), M_STEEL}); const F ang = atan2f(q, p), n = 18 / (2 * M_PI), cel = (ang * n - floorf(ang * n) - .5f) / n * 4.3f; const F zig = fabsf(fabsf(cel) - .75f * fabsf(cl(t / 3.4f) * 2 - 1)); h = nearer(h, {max(max(fabsf(rad - 4.3f) - .17f, zig * .6f - .13f), fabsf(t - 1.7f) - 1.75f) * .7f, M_TRUSS}); }
  // three grid fins in a T, fixed, blades along the flow, each with a catch pin below
  for (int k = 0; k < 3; k++) { const F c = (v.finRoll + (k - 1) * 90) * M_PI / 180, u = p * cosf(c) + q * sinf(c), w = -p * sinf(c) + q * cosf(c), A = a - 58.5f; F d = max(box2(u - 7.35f, w, 2.75f, 2.75f), fabsf(A) - .85f);
    if (d < .3f) { const F g = 1.1f, x1 = (u + w) * .7071f, x2 = (u - w) * .7071f, l1 = fabsf(x1 - g * roundf(x1 / g)) - .10f, l2 = fabsf(x2 - g * roundf(x2 / g)) - .10f, rim = -(box2(u - 7.35f, w, 2.75f, 2.75f) + .22f); d = max(d, min(min(l1, l2), rim)); }
    h = nearer(h, {d * .8f, M_FIN}); h = nearer(h, {max(box2(w, A, .5f, .5f), max(4 - u, u - 5.2f)), M_DARK}); h = nearer(h, {max(box2(w, A + 2.6f, .38f, .38f), max(4 - u, u - 5.7f)), M_DARK}); }
  if (a < 1) { static const int N[3] = {3, 10, 20}; static const F R0[3] = {.95f, 2.45f, 3.82f}; for (int o = 0; o < 3; o++) { const F st = 2 * M_PI / N[o], an = atan2f(q, p), c = roundf(an / st) * st; h = nearer(h, {max(hypotf(p - R0[o] * cosf(c), q - R0[o] * sinf(c)) - .36f - .24f * cl(-a / 1.4f), max(a - .1f, -1.5f - a)) * .8f, M_BELL}); } }
  return h; }
static Hit vehD(F a, F p, F q, const Body &v) { if (v.type == 2) return boostD(a, p, q, v); if (v.type == 3) return shipD(a, p, q, v); Hit b = a < LB + 14 ? boostD(a, p, q, v) : Hit{1e9f, 0}, s = a > LB - 16 ? shipD(a - LB, p, q, v) : Hit{1e9f, 0}; return nearer(b, s); }
static bool body(const Body &v, F x, F z, const Light &L, V3 &out) {
  const F a0 = v.th * M_PI / 180, ax = cosf(a0), az = sinf(a0), rx = x - v.x, rz = z - v.z, a = rx * ax + rz * az, r = rx * az - rz * ax; const F top = v.type == 1 ? LB + LS : v.type == 2 ? LB : LS;
  if (a < -2.2f || a > top + .5f || fabsf(r) > 11) return false;
  const F ro = v.roll * M_PI / 180, cr = cosf(ro), sr = sinf(ro); auto D = [&](F A, F R, F Y) { return vehD(A, R * cr + Y * sr, -R * sr + Y * cr, v); };       // r to the right, y to the viewer
  F y = 11; Hit h = {1, 0}; int i = 0; for (; i < 110 && y > -11; i++) { h = D(a, r, y); if (h.d < .035f) break; y -= max(h.d, .03f); } if (h.d >= .035f) return false;
  const F e = .06f; F na = D(a + e, r, y).d - D(a - e, r, y).d, nr = D(a, r + e, y).d - D(a, r - e, y).d, ny = D(a, r, y + e).d - D(a, r, y - e).d; const F nl = 1 / max(1e-6f, sqrtf(na * na + nr * nr + ny * ny)); na *= nl; nr *= nl; ny *= nl;
  // light: directions given on the screen, turned into body axes
  const F la = L.sx * ax + L.sz * az, lr = L.sx * az - L.sz * ax, ly = L.sv; F d = cl(na * la + nr * lr + ny * ly); if (d > 0) { F t = .5f; for (int k = 0; k < 28 && t < 14; k++) { const F q = D(a + la * t, r + lr * t, y + ly * t).d; if (q < .02f) { d *= .12f; break; } t += max(q, .15f); } }
  F ao = 1; { const F q = D(a + na * 1.2f, r + nr * 1.2f, y + ny * 1.2f).d; ao = cl(.45f + .55f * q / 1.0f); }
  const bool onShip = v.type == 3 || (v.type == 1 && a > LB); const F s = v.type == 1 && onShip ? a - LB : a;
  F alb = .9f, gl = .55f; V3 tint = {1, 1, 1.04f};
  switch (h.m) { case M_TILE: alb = .13f; gl = .12f; tint = {.95f, .98f, 1.12f}; if (fmodf(s, 1.83f) < .16f) alb = .10f; break; case M_DARK: alb = .30f; gl = .2f; break; case M_FIN: alb = .42f; gl = .25f; tint = {1, .96f, .9f}; break; case M_BELL: alb = .22f; gl = .5f; tint = {1, .9f, .82f}; break; case M_TRUSS: alb = .55f; gl = .3f; break;
    default: { alb = .88f + .07f * h3((int)floorf(s / 1.83f), onShip, 5); if (fmodf(s, 1.83f) < .13f) alb *= .82f; if (!onShip && fabsf(a - 31) < .3f) alb *= .7f; const F fr = v.frost * (onShip ? ss(3, 6, s) * (1 - ss(31, 35, s)) : ss(4, 8, a) * (1 - ss(27, 30, a)) + ss(32, 36, a) * (1 - ss(60, 64, a))); alb = mix(V3{alb, 0, 0}, V3{1.18f, 0, 0}, fr * .7f).r; gl *= 1 - .7f * fr; } }
  const F hy = ny * ny, sp = powf(cl(d * .55f + .5f * hy), 10);                                // steel: soft bright streak along the hull
  V3 c = L.sun * (d * .85f + gl * sp * (d > .05f)) + L.sky * (.5f + .5f * ny) * ao + L.flood * ((.22f + .78f * powf(max(ny, 0.f), .8f)) * ao);
  const F up = expf(-max(0.f, a) / 26); c = c + L.fire * (up * (.35f + .65f * max(ny, 0.f)) * (.6f + .4f * cl(-na + .6f)));
  c = c * alb * tint; if (h.m == M_BELL || a < 0) c = c + V3{1, .6f, .3f} * (60 * cl(v.n / 3));
  if (v.hot > 0) c = c + V3{26, 5.5f, 1} * (v.hot * (v.type != 3 ? expf(-max(0.f, a) / 5.5f) : h.m == M_TILE ? .35f : 0));
  out = c; return true; }
// Glow of the re-entry, added to the picture: a thin bright layer ahead of the belly, and a wake that streams off behind the hull and the flap edges.
// (gx, gz): direction in which the ship moves through the air, on the screen, length 1. P: strength 0..1. tw: time for the flicker.
static F smoothHull(F a, F rad) { const F b = .197f, c = .9804f, h = a - 37, L = 12.2f, k = c * h - b * rad; if (k < 0) return hypotf(rad, a - cl(a, 4, 37)) - 4.5f; if (k > c * L) return hypotf(rad, h - L) - 2.1f; return rad * c + h * b - 4.5f; }   // the ship without flaps, rounded
static V3 entryGlow(const Body &v, F x, F z, F gx, F gz, F P, F tw) {
  const F a0 = v.th * M_PI / 180, ax = cosf(a0), az = sinf(a0), ro = v.roll * M_PI / 180, cr = cosf(ro), sr = sinf(ro); V3 o = {0, 0, 0};
  const F ra = (x - v.x) * ax + (z - v.z) * az, rr = (x - v.x) * az - (z - v.z) * ax; if (hypotf(max(max(-ra, ra - LS), 0.f), max(fabsf(rr) - 9, 0.f)) > 95) return o;
  auto D = [&](F X, F Y, F Z, F &a) { const F rx = X - v.x, rz = Z - v.z, r = rx * az - rz * ax; a = rx * ax + rz * az; return shipD(a, r * cr + Y * sr, -r * sr + Y * cr, v).d; };
  const F st = 1.5f, ga = gx * ax + gz * az, gr = gx * az - gz * ax; F A; for (F y = -9; y <= 9; y += st) { if (D(x, y, z, A) < 0) { o = {0, 0, 0}; continue; }                 // the hull hides what is behind it
    const F rad = hypotf(rr, y), d = smoothHull(ra, rad); if (d < 9) { const F e = .4f, na = (smoothHull(ra + e, rad) - d) / e, nr = (smoothHull(ra, hypotf(rr + e, y)) - d) / e, face = cl(na * ga + nr * gr); const F lay = expf(-powf((max(d, 0.f) - .5f) / 1.0f, 2)), halo = .26f * expf(-max(d, 0.f) / 2.4f);
      o = o + mix(V3{120, 26, 44}, V3{200, 112, 78}, lay) * ((lay + halo) * powf(face, 3) * .27f * st * ss(-3, 4, ra)); }
    F t = .3f; bool hit = false; const F wob = .9f * (noise(z * .3f, x * .05f + tw * 4, 2) - .5f); for (int k = 0; k < 26 && t < 85; k++) { const F q = D(x + gx * t, y, z + gz * t + wob, A); if (q < .15f) { hit = true; break; } t += max(q * .95f, .2f); }
    if (hit) { const F across = -x * gz + z * gx, along = x * gx + z * gz, n = fbm(across * .30f + y * .15f, along * .022f + tw * 5, y * .25f + tw * 1.3f), k = cl(t / 45); const F ends = ss(-2, 9, A) * (1 - ss(43, 52, A));
      o = o + mix(V3{120, 48, 40}, V3{50, 11, 52}, k) * (expf(-t / 26) * (.05f + 4.2f * n * n * n * n) * .075f * st * ss(0, 4, t) * ends); } }
  return o * P; }
