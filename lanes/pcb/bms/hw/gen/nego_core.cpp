// A* on a 2-layer grid with per-cell extra cost (soft copper). Built by nego.py into route-work/.
#include <cstdint>
#include <cmath>
#include <queue>
#include <vector>
struct N { float f; int32_t s; bool operator<(const N&o) const { return f > o.f; } };
extern "C" int nego_route(int nx, int ny, const uint8_t* hard /*2*ny*nx*/, const uint8_t* vhard, const float* cost /*2*ny*nx*/,
    const float* vsoft, const uint8_t* start, const uint8_t* goal, float viac, float turn, int32_t* out, int maxout) {
  const int64_t A = (int64_t)nx * ny; std::vector<float> d(2 * A, 1e30f); std::vector<int8_t> pv(2 * A, -1);
  int gx0 = nx, gx1 = -1, gy0 = ny, gy1 = -1;
  for (int64_t s = 0; s < 2 * A; s++) if (goal[s]) { int c = (s % A) % nx, r = (s % A) / nx; if (c < gx0) gx0 = c; if (c > gx1) gx1 = c; if (r < gy0) gy0 = r; if (r > gy1) gy1 = r; }
  auto h = [&](int c, int r) { float x = c < gx0 ? gx0 - c : c > gx1 ? c - gx1 : 0, y = r < gy0 ? gy0 - r : r > gy1 ? r - gy1 : 0; return std::sqrt(x * x + y * y); };
  std::priority_queue<N> q;
  for (int64_t s = 0; s < 2 * A; s++) if (start[s]) { d[s] = 0; q.push({h((s % A) % nx, (s % A) / nx), (int32_t)s}); }
  static const int dx[8] = {1,1,0,-1,-1,-1,0,1}, dy[8] = {0,1,1,1,0,-1,-1,-1};
  int64_t fin = -1;
  std::vector<uint8_t> done(2 * A, 0);
  while (!q.empty()) {
    N t = q.top(); q.pop(); int64_t s = t.s; if (done[s]) continue; done[s] = 1;
    if (goal[s]) { fin = s; break; }
    int l = s / A, c = (s % A) % nx, r = (s % A) / nx;
    for (int k = 0; k < 8; k++) { int x = c + dx[k], y = r + dy[k]; if (x < 0 || y < 0 || x >= nx || y >= ny) continue;
      int64_t n = l * A + (int64_t)y * nx + x; if (hard[n] && !goal[n] && !start[n]) continue;
      float nd = d[s] + ((k & 1) ? 1.4142f : 1.f) * (1.f + cost[n]) + ((pv[s] >= 0 && pv[s] < 8 && pv[s] != k) ? turn : 0.f);
      if (nd < d[n] - 1e-4f) { d[n] = nd; pv[n] = k; q.push({nd + h(x, y), (int32_t)n}); } }
    int64_t a = s % A, n = (1 - l) * A + a;
    if (!vhard[a] && !hard[n]) { float nd = d[s] + viac + vsoft[a]; if (nd < d[n] - 1e-4f) { d[n] = nd; pv[n] = 8; q.push({nd + h(c, r), (int32_t)n}); } }
  }
  if (fin < 0) return 0; int m = 0;
  for (int64_t s = fin; m < maxout;) { out[m++] = (int32_t)s; int k = pv[s]; if (k < 0 || start[s]) break; if (k == 8) s = s >= A ? s - A : s + A; else s -= (int64_t)dy[k] * nx + dx[k]; }
  return m;
}
