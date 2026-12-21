#pragma once
#include "tissue.hpp"
// Approximate JARI T1 motion, visually sampled at 25 ms from Fig 10.
// Natural spline first and second derivatives. SI.
struct Curve {
  array<double, 13> y, z{};
  static constexpr double h = .025;
  Curve(array<double, 13> a) : y(a) {
    array<double, 13> c{};
    for (int i = 1; i < 12; i++) {
      c[i] = 1 / (4 - c[i - 1]);
      z[i] = (6 * (y[i - 1] - 2 * y[i] + y[i + 1]) / (h * h) - z[i - 1]) * c[i];
    }
    for (int i = 11; i > 0; i--)
      z[i] -= c[i] * z[i + 1];
  }
  array<double, 3> at(double t) const {
    int i = min(11, int(t / h));
    double b = t / h - i, a = 1 - b;
    return {a * y[i] + b * y[i + 1] +
                ((a * a * a - a) * z[i] + (b * b * b - b) * z[i + 1]) * h * h /
                    6,
            (y[i + 1] - y[i]) / h +
                h * ((1 - 3 * a * a) * z[i] + (3 * b * b - 1) * z[i + 1]) / 6,
            a * z[i] + b * z[i + 1]};
  }
};
// Smooth end-range resistance in parallel with the passive cervical joint.
inline double endRange(double angle) {
#ifdef LINEAR_NECK
  (void)angle;
  return 0;
#else
  return copysign(800 * pow(max(0., abs(angle) - .56), 3), angle);
#endif
}
// MODEL section 5. Exact piecewise-constant drive update. The output is
// the active flexion component only, in N m.
struct Muscle {
  double activation = 0;
  double torque(double t, double dt, double onset, double target,
                double strength, double angle, double rate) {
    double drive = t < onset ? 0 : target;
    activation += (drive - activation) *
                  (-expm1(-dt / (drive > activation ? .035 : .065)));
    double fl = exp(-.5 * pow(angle / .85, 2));
    double fv = clamp(1 - rate / 12., .05, 1.35);
    return strength * activation * fl * fv;
  }
};
struct Checkpoint {
  double relative, absolute;
};
// MODEL section 6. Sagittal reduction with a prescribed translating T1 pivot.
// This comparison deliberately contains no skull contact or head restraint.
array<Checkpoint, 3> sled(double k, double damping, double drive, ostream* history=nullptr) {
  Curve x(
      {0, 0, .003, .014, .048, .099, .164, .239, .316, .396, .476, .556, .636});
  Curve z(
      {0, 0, .004, .018, .030, .038, .046, .050, .052, .054, .055, .055, .054});
  Curve base({0, 0, 0, 3, 8, 11, 12, 12, 11, 10, 9, 8, 7});
  double q = 0, w = 0, dt = .0001, m = 3.9, L = .15, I = .020 + m * L * L;
  Muscle muscle;
  array<Checkpoint, 3> out{};
  for (int i = 0; i <= 3000; i++) {
    double t = i * dt;
    auto [a, v, alpha] = base.at(t);
    a *= pi / 180;
    v *= pi / 180;
    double r = q - a, rate = w - v;
    if (i >= 2000 && i % 500 == 0)
      out[(i - 2000) / 500] = {r * 180 / pi, q * 180 / pi};
    double torque = muscle.torque(t, dt, .08, drive, 15, r, rate);
    torque -= endRange(r) + k * r + damping * rate +
              muscle.activation * (14 * r + 1.2 * rate);
    double accel =
        (torque +
         m * L * ((9.80665 + z.at(t)[2]) * sin(q) - x.at(t)[2] * cos(q))) /
        I;
    if(history && i%10==0) *history<<i/10<<","<<r*180/pi<<","<<accel<<","<<x.at(t)[0]+L*sin(q)<<","<<z.at(t)[0]+L*(cos(q)-1)<<"\n";
    w += accel * dt;
    q += w * dt;
  }
  return out;
}
struct Passive {
  double stiffness, damping;
};
Passive fitNeck() {
  // Approximate relative extension midlines at 200 and 250 ms. Reserve 300 ms.
  double best = 1e9;
  Passive fit{};
  for (int k = 8; k <= 36; k += 2)
    for (int d = 6; d <= 30; d++) {
      auto a = sled(k, d * .1, .15);
      double e = pow(a[0].relative + 35, 2) + pow(a[1].relative + 50, 2);
      if (e < best) {
        best = e;
        fit = {double(k), d * .1};
      }
    }
  return fit;
}
