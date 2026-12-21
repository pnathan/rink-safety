#pragma once
#include "fall.hpp"
struct Bench {
  const char *name;
  double mass, low, lowSD, high, highSD;
};
// doi:10.3390/biomechanics4030034, posterior columns only. SI except g.
constexpr Bench helmets[] = {
    {"Bont", .260, 90.15, 1.73, 170.40, 3.71},
    {"SkateTec010", .293, 85.69, 2.18, 147.54, 6.17},
    {"VitesseMIPS", .350, 105.52, 2.54, 170.50, 14.49}};

// Relative coordinate of ram and head. For an isolated drop the ram is
// replaced by an immovable plane. Return specific acceleration and closure.
struct Pulse {
  double g, depth;
};
Pulse pulse(double speed, double mass, double stiffness, bool ram,
            double dt = 1e-6, double exponent = 1.5) {
  double x = 0, v = speed;
  Pulse peak{};
  for (int i = 0; i * dt < .3; i++) {
    double force = stiffness * pow(x, exponent) * max(0., 1 + 1.2 * v / speed);
    peak.g = max(peak.g, force / mass / 9.80665);
    peak.depth = max(peak.depth, x);
    v +=
        dt * ((ram ? 0 : 9.80665) - force * (1 / mass + (ram ? 1 / 19.82 : 0)));
    x += dt * v;
    if (x < 0)
      return peak;
  }
  throw runtime_error("pulse did not separate");
}
double fitLow(Bench b, double target, double exponent = 1.5) {
  double lo = 1e4, hi = 1e8;
  for (int i = 0; i < 48; i++) {
    double mid = (lo + hi) / 2;
    if (pulse(3.8, 4.45 + b.mass, mid, true, 1e-6, exponent).g < target)
      lo = mid;
    else
      hi = mid;
  }
  return (lo + hi) / 2;
}
