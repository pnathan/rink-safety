#include "chain.hpp"
#include "markers.hpp"
using namespace cervical;
using namespace capture;
constexpr double hz = 600;
struct Frame {
  Point head, shoulder;
  double pitch;
};
// At n=30 the triangular kernel equals two 31-frame box passes. This offline
// reconstruction needs no differentiating of noisy head accelerations.
Point smooth(const vector<Point> &v, int i, int n) {
  Point p{};
  for (int k = -n; k <= n; k++)
    p = p + v.at(i + k) * double(n + 1 - abs(k));
  if (!isfinite(p.norm()))
    throw runtime_error("missing bilateral marker at " + to_string(i));
  return p * (1. / ((n + 1) * (n + 1)));
}
vector<Frame> descent(const Trial &a, int n) {
  vector<Frame> f;
  auto initial = smooth(a.shoulder, a.start, n);
  for (int i = a.start; i < a.stop; i++) {
    Point s = smooth(a.shoulder, i, n);
    Point axis = s - smooth(a.hip, i, n);
    f.push_back({smooth(a.head, i, n), s, atan2(axis.x, axis.z)});
    if (initial.z - s.z >= .60)
      return f;
  }
  throw runtime_error("incomplete descent");
}
struct Score {
  double squared = 0, down = 0, back = 0;
  int samples = 0;
  double rmse() const { return sqrt(squared / samples); }
};
// Prescribe shoulder translation and trunk pitch. Initialize the unknown
// helmet marker from its standing offset. Never use later head data as input.
Score evaluate(const vector<Frame> &f, double activation, int sub,
               ofstream *trace, int trial) {
  auto m = makeModel(true);
  State d(mj_makeData(m.get()), mj_deleteData);
  Bending spine(m.get(), {24, 6, 8});
  int skull = id(m.get(), mjOBJ_BODY, "head");
  double dt = 1 / (hz * sub);
  m->opt.timestep = dt;
  mj_forward(m.get(), d.get());
  auto com = [&]() {
    return Point{d->xipos[3 * skull], d->xipos[3 * skull + 2]};
  };
  Point rest = com(), arm = f.front().head - f.front().shoulder;
  // Remaining marker offset is assigned to the rigid thorax.
  Point root = arm - rest;
  auto angle = [&](int i) { return f[i].pitch - f[0].pitch; };
  auto base = [&](int i) { return f[i].shoulder + root.rotate(angle(i)); };
  Score out;
  vector<Point> predicted;
  Muscle muscle;
  int last = int(f.size()) - 1;
  for (int i = 0; i <= last; i++) {
    mj_kinematics(m.get(), d.get());
    mj_comPos(m.get(), d.get());
    auto p =
        activation < 0 ? f[i].shoulder + arm.rotate(angle(i)) : base(i) + com();
    predicted.push_back(p);
    if (i >= 30 && i <= last - 12) {
      Point actual = (f[i + 12].head - f[i - 12].head) * (hz / 24);
      out.down = max(out.down, -actual.z);
      out.back = max(out.back, -actual.x);
    }
    if (i >= 42) {
      out.squared += pow((predicted[i - 12] - f[i - 12].head).norm(), 2);
      out.samples++;
      if (trace)
        *trace << trial << ',' << (i - 12) / hz << ',' << f[i - 12].head.x
               << ',' << f[i - 12].head.z << ',' << predicted[i - 12].x << ','
               << predicted[i - 12].z << '\n';
    }
    if (i == last)
      break;
    int j = max(1, i);
    Point a = (base(j + 1) + base(j - 1) - base(j) * 2) * (hz * hz);
    m->opt.gravity[0] = -a.x;
    m->opt.gravity[2] = -9.80665 - a.z;
    double rate = (angle(i + 1) - angle(i)) * hz;
    for (int k = 0; k < sub; k++) {
      double b = angle(i) + rate * k * dt;
      spine.measure(d.get(), b, rate);
      double torque = muscle.torque(d->time, dt, .1, max(0., activation), 15,
                                    spine.sum, spine.rate);
      mju_zero(d->qfrc_applied, m->nv);
      spine.apply(m.get(), d.get(), -1,
                  torque -
                      muscle.activation * (14 * spine.sum + 1.2 * spine.rate),
                  b, rate);
      mj_step(m.get(), d.get());
    }
  }
  double down = 0, back = 0;
  for (int i = 42; i <= last; i++) {
    auto v = (predicted[i] - predicted[i - 24]) * (hz / 24);
    down = max(down, -v.z);
    back = max(back, -v.x);
  }
  if (trace)
    cout << trial << " " << out.rmse() << " " << out.down << " " << down << " "
         << out.back << " " << back << endl;
  out.down = down - out.down;
  out.back = back - out.back;
  return out;
}
int main() {
  vector<Trial> trials;
  for (int i = 1; i <= 12; i++) {
    cerr << i << " ";
    trials.emplace_back(i);
    descent(trials.back(), 30);
  }
  double best = 1e6, drive = 0;
  ofstream grid("drive.csv"), scores("accuracy.csv"), trace("trajectory.csv");
  grid << "drive,mean_rmse_m\n";
  for (int i = 0; i <= 20; i++) {
    double error = 0;
    for (int j = 0; j < 6; j++)
      error +=
          evaluate(descent(trials[j], 30), i * .05, 16, nullptr, j + 1).rmse() /
          6;
    grid << i * .05 << ',' << error << '\n';
    if (error < best) {
      best = error;
      drive = i * .05;
    }
  }
  cout << "drive " << drive << endl;
  trace << "trial,s,observed_x,observed_z,model_x,model_z\n";
  scores << "trial,mode,rmse_m,peak_down_error_m_s,peak_back_error_m_s\n";
  for (int mode = 0; mode < 7; mode++) {
    double r = 0, v = 0, x = 0;
    for (int j = 0; j < 12; j++) {
      auto f = descent(trials[j], mode == 4 ? 20 : mode == 5 ? 40 : 30);
      auto a = evaluate(f,
                        mode == 1   ? -1
                        : mode == 2 ? 0
                        : mode == 6 ? .445
                                    : drive,
                        mode == 3 ? 32 : 16, mode ? nullptr : &trace, j + 1);
      scores << j + 1 << ',' << mode << ',' << a.rmse() << ',' << a.down << ','
             << a.back << '\n';
      if (j >= 6) {
        r += a.rmse() / 6;
        v += abs(a.down) / 6;
        x += abs(a.back) / 6;
      }
    }
    cout << mode << " test " << r << " " << v << " " << x << endl;
  }
}
