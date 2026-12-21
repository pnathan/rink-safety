#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iostream>
#include <numbers>
#include <numeric>
#include <stdexcept>
#include <vector>
using namespace std;
constexpr double pi = std::numbers::pi;
void check(bool condition, const char *why) {
  if (!condition)
    throw runtime_error(why);
}
struct Vec {
  double x{}, y{}, z{};
  Vec operator+(Vec a) const { return {x + a.x, y + a.y, z + a.z}; }
  Vec operator-(Vec a) const { return {x - a.x, y - a.y, z - a.z}; }
  Vec operator*(double s) const { return {x * s, y * s, z * s}; }
  double norm() const { return sqrt(x * x + y * y + z * z); }
};
// Concentric torsion shells. Divide out 8*pi/3. Fixed outer face.
// Implicit midpoint with a factored symmetric tridiagonal system.
template <int N = 24> struct Brain {
  using Line = array<double, N>;
  using Field = array<Vec, N>;
  Field q{}, v{}, rhs{};
  Line mass{}, left{}, right{}, inv{}, sub{}, upper{}, weight{};
  double G, h;
  Brain(double radius, double modulus, double viscosity, double dt)
      : G(modulus), h(dt) {
    double dr = radius / N, scale = h * (viscosity * .5 + G * h * .25);
    for (int i = 0; i < N; i++) {
      double r = i * dr;
      mass[i] = 1040 * (pow(r + dr, 5) - pow(r, 5)) / 5;
      weight[i] = (pow(i + 1., 3) - pow(i, 3)) / pow(N, 3);
      left[i] = pow(r, 4) / dr;
      right[i] = pow(r + dr, 4) / dr * (i == N - 1 ? 2 : 1);
      upper[i] = -right[i] * scale;
      sub[i] = i ? -left[i] * scale * inv[i - 1] : 0;
      inv[i] = 1 / (mass[i] + scale * (left[i] + right[i]) -
                    (i ? sub[i] * upper[i - 1] : 0));
    }
  }
  double advance(Vec deltaOmega) {
    for (int i = 0; i < N; i++) {
      Vec kq = (q[i] - (i ? q[i - 1] : Vec{})) * left[i] +
               (q[i] - (i + 1 < N ? q[i + 1] : Vec{})) * right[i];
      rhs[i] = (v[i] - deltaOmega * .5) * mass[i] - kq * (G * h * .5);
      if (i)
        rhs[i] = rhs[i] - rhs[i - 1] * sub[i];
    }
    for (int i = N - 1; i >= 0; i--) {
      if (i + 1 < N)
        rhs[i] = rhs[i] - rhs[i + 1] * upper[i];
      rhs[i] = rhs[i] * inv[i];
      q[i] = q[i] + rhs[i] * h;
      v[i] = rhs[i] * 2 - v[i];
    }
    // Spatial 95th percentile of local shear, exact polar volume at each
    // radius.
    Line sq{};
    double lo = 0, hi = 0;
    for (int i = 0; i < N; i++) {
      double s =
          ((i + 1 < N ? q[i + 1] : q[i] * -1) - (i ? q[i - 1] : q[i])).norm() *
          (i + .5) * .5;
      sq[i] = s * s;
      hi = max(hi, s);
    }
    for (int k = 0; k < 16; k++) {
      double g = (lo + hi) / 2, above = 0;
      for (int i = 0; i < N; i++)
        if (sq[i] > g * g)
          above += weight[i] * sqrt(1 - g * g / sq[i]);
      (above > .05 ? lo : hi) = g;
    }
    double g = (hi + lo) / 2;
    return (g * g + g * sqrt(g * g + 4)) /
           4; // max principal Green strain for simple shear
  }
};
// Half-sine stopping pulse. Its analytic velocity increments sum to minus
// the specified starting speed. Do not infer a subject trace from this input.
template <int N = 24>
double pulse(double speed, double peak, double G, double dt = .0002,
             double eta = 3) {
  Brain<N> b(.07, G, eta, dt);
  double D = pi * speed / (2 * peak), m = 0;
  for (double t = 0; t < .13; t += dt) {
    double du =
        speed * .5 * (cos(pi * min(t + dt, D) / D) - cos(pi * min(t, D) / D));
    m = max(m, b.advance({0, 0, du}));
  }
  return m;
}
double calibrate() {
  double l = 1000, u = 6000;
  for (int i = 0; i < 18; i++) {
    double g = (l + u) / 2;
    (pulse(3.21, 212.8, g) > .0395 ? l : u) = g;
  }
  return (l + u) / 2;
}
