#pragma once
#include "chain.hpp"
namespace cervical {
// Approximate input sampled from Figure 7 at 10 ms. Positive x forward.
// Prescribed T1 angular displacement from Figure 10 via cubic spline.
struct Input {
  array<double, 31> x{0, 0, 0, 0, 2,  10, 26, 38, 39, 36, 32, 27, 21, 15, 11, 9,
                      7, 4, 2, 0, -1, 0,  1,  1,  0,  0,  0,  0,  1,  1,  1};
  array<double, 31> z{0, 0,  0,  8,  21,  24,  14,  4,  1,  1,  0,
                      0, -1, -2, -5, -11, -19, -16, -5, -2, -1, 0,
                      1, 3,  3,  2,  2,   2,   1,   1,  1};
  Curve pitch{{0, 0, 0, 3, 8, 11, 12, 12, 11, 10, 9, 8, 7}};
  double interp(const array<double, 31> &a, double t) const {
    double f = clamp(t * 100, 0., 30.);
    int j = min(29, int(f));
    return lerp(a[j], a[j + 1], f - j);
  }
};
struct Trace {
  double ms, relative, absolute, upper, lower, angularAccel, forwardAccel, dx,
      dz, maxLocal;
};
vector<Trace> replay(const mjModel *base, Parameters par, double step = .0001,
                     double initial = 0, bool alt = false,
                     bool transfer = false) {
  Model m(mj_copyModel(nullptr, base), mj_deleteModel);
  State d(mj_makeData(m.get()), mj_deleteData);
  Bending spine(m.get(), par);
  int skull = id(m.get(), mjOBJ_BODY, "head");
  Input in;
  // Rough cross-study forcing, Fig. 11 of doi:10.1243/09544070JAUTO467.
  // Retain the fitted anatomy so this tests transfer, not an individual fit.
  if (transfer) {
    in.x = {0, 0, 0, 0, 2, 9, 22, 32, 36, 32, 28, 23, 18, 14, 10, 7,
            4, 2, 1, 0, 1, 2, 4,  5,  5,  4,  4,  3,  3,  3,  3};
    in.z = {0, 0,  0,  6,  18, 25, 17, 7, 0, 1, 2, 4, 6, 5, 4, 2,
            0, -3, -6, -8, -6, -4, -2, 0, 2, 4, 6, 7, 5, 3, 2};
    in.pitch =
        Curve({0, 0, 0, -5, -13, -17, -19, -20, -20, -20, -20, -19.5, -19});
  }
  Curve oldX(
      {0, 0, .003, .014, .048, .099, .164, .239, .316, .396, .476, .556, .636});
  Curve oldZ(
      {0, 0, .004, .018, .030, .038, .046, .050, .052, .054, .055, .055, .054});
  m->opt.timestep = step;
  vector<Trace> out;
  double x = 0, z = 0, vx = 0, vz = 0, startX = 0, startZ = 0;
  for (int i = 0; i < count; i++)
    d->qpos[spine.qidx[i]] = initial / count;
  for (int j = 0; j <= lround(.3 / step); j++) {
    double t = j * step;
    auto [deg, slope, _] = in.pitch.at(t);
    double angle = deg * pi / 180, rate = slope * pi / 180;
    double ax = in.interp(in.x, t), az = in.interp(in.z, t);
    if (!alt) {
      ax = oldX.at(t)[2];
      az = oldZ.at(t)[2];
    }
    m->opt.gravity[0] = -ax;
    m->opt.gravity[2] = -9.80665 - az;
    mju_zero(d->qfrc_applied, m->nv);
    spine.measure(d.get(), angle, rate);
    spine.apply(m.get(), d.get(), t, 0, angle, rate);
    mj_forward(m.get(), d.get());
    if (j == 0) {
      startX = d->xipos[3 * skull];
      startZ = d->xipos[3 * skull + 2];
    }
    if (j % lround(.001 / step) == 0) {
      mj_rnePostConstraint(m.get(), d.get());
      double acc[6];
      mj_objectAcceleration(m.get(), d.get(), mjOBJ_BODY, skull, acc, 0);
      out.push_back({t * 1000, (spine.sum - initial) * 180 / pi,
                     (spine.sum + angle - initial) * 180 / pi,
                     spine.upper * 180 / pi, spine.lower * 180 / pi, acc[1],
                     acc[3], x + d->xipos[3 * skull] - startX,
                     z + d->xipos[3 * skull + 2] - startZ,
                     spine.maxLocal * 180 / pi});
    }
    x += step * (vx + .5 * ax * step);
    z += step * (vz + .5 * az * step);
    vx += step * ax;
    vz += step * az;
    mj_Euler(m.get(), d.get());
  }
  return out;
}
} // namespace cervical
