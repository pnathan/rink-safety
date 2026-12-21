#include "fall.hpp"
#include "markers.hpp"
using namespace capture;
// One-sided quadratic fit on the last 61 samples. Endpoint position and
// velocity are evaluated without any frames from the forecast interval.
struct Segment {
  Point p{}, v{};
  Segment(const vector<Point> &data, int end) {
    double a = 0, b = 0;
    Point mean{}, slope{}, curvature{};
    for (int k = -30; k <= 30; k++) {
      auto y = data.at(end - 30 + k);
      if (!isfinite(y.norm()))
        throw runtime_error("marker gap");
      double u = k * k - 310.;
      mean = mean + y * (1. / 61);
      slope = slope + y * k;
      curvature = curvature + y * u;
      a += k * k;
      b += u * u;
    }
    slope = slope * (1 / a);
    curvature = curvature * (1 / b);
    p = mean + slope * 30 + curvature * 590;
    v = (slope + curvature * 60) * 600;
  }
};
struct Tilt {
  double q, u;
  Tilt(Segment top, Segment bottom) {
    auto r = top.p - bottom.p, w = top.v - bottom.v;
    q = atan2(r.x, r.z);
    u = (r.z * w.x - r.x * w.z) / pow(r.norm(), 2);
  }
};
void predict(mjModel *base, const Trial &trial, int id, int strategy,
             ofstream &out) {
  int i = trial.start + 60;
  while (i < trial.stop &&
         trial.shoulder[trial.start].z - Segment(trial.shoulder, i).p.z < .25)
    i++;
  Segment h(trial.head, i), s(trial.shoulder, i), g(trial.hip, i),
      k(trial.knee, i), a(trial.ankle, i);
  Tilt trunk(s, g), thigh(g, k), leg(k, a), head(h, s);
  Anatomy body(41);
  Motion model(base, {0, Surface::Mat, false, Control::Reflex, false}, body);
  auto m = model.model.get();
  auto d = model.data.get();
  Bending spine(m, {24, 6, 8});
  mj_resetData(m, d);
  // No pelvis pitch marker. Use the trunk direction for both at release.
  d->qpos[3] = cos(trunk.q / 2);
  d->qpos[5] = sin(trunk.q / 2);
  d->qvel[4] = trunk.u;
  auto joint = [&](string name, double q, double u) {
    int j = cervical::id(m, mjOBJ_JOINT, name);
    d->qpos[m->jnt_qposadr[j]] = q;
    d->qvel[m->jnt_dofadr[j]] = u;
  };
  for (string suffix : {"1", "-1"}) {
    joint("hip" + suffix, thigh.q - trunk.q, thigh.u - trunk.u);
    joint("knee" + suffix, leg.q - thigh.q, leg.u - thigh.u);
    joint("ankle" + suffix, -leg.q, -leg.u);
  }
  for (int n = 0; n < 8; n++)
    joint("pitch" + to_string(n), (head.q - trunk.q) / 8,
          (head.u - trunk.u) / 8);
  mj_forward(m, d);
  double low = 10;
  for (int j = 0; j < m->ngeom; j++)
    if (m->geom_user[j] == 16)
      low = min(low, d->geom_xpos[3 * j + 2] - .04);
  d->qpos[2] = -low;
  d->qvel[0] = g.v.x;
  d->qvel[2] = g.v.z;
  mj_forward(m, d);
  auto position = [&]() {
    return Point{d->xipos[3 * model.head], d->xipos[3 * model.head + 2]};
  };
  auto start = position();
  // Resolve the inconsistent marker and model link lengths by matching
  // velocity at the head rather than the pelvis in modes 2 and 3.
  if (strategy >= 2) {
    double v[6];
    mj_objectVelocity(m, d, mjOBJ_BODY, model.head, v, 0);
    d->qvel[0] += h.v.x - v[3];
    d->qvel[2] += h.v.z - v[5];
  }
  double dt = 1. / 6000;
  m->opt.timestep = dt;
  for (int j = 1; j <= 900; j++) {
    mju_zero(d->qfrc_applied, m->nv);
    spine.measure(d);
    spine.apply(m, d, -1, 0);
    if (strategy % 2) {
      d->qfrc_applied[m->jnt_dofadr[model.bend]] = 155 * .75;
      for (auto side : {"1", "-1"}) {
        d->qfrc_applied[m->jnt_dofadr[cervical::id(
            m, mjOBJ_JOINT, string("hip") + side)]] = -155 * .75;
        d->qfrc_applied[m->jnt_dofadr[cervical::id(
            m, mjOBJ_JOINT, string("knee") + side)]] = 98 * .75;
      }
    }
    mj_step(m, d);
    if (j % 300)
      continue;
    mj_forward(m, d);
    auto actual = Segment(trial.head, i + j / 10).p - h.p;
    auto change = position() - start;
    auto inertial = h.v * (j * dt);
    out << id << ',' << strategy << ',' << i + 1 << ',' << j / 6 << ','
        << actual.x << ',' << actual.z << ',' << change.x << ',' << change.z
        << ',' << (change - actual).norm() << ',' << (inertial - actual).norm()
        << ','
        << (inertial + Point{0, -4.903325 * pow(j * dt, 2)} - actual).norm()
        << '\n';
  }
}
int main() {
  auto base = makeModel(false);
  ofstream out("forecast.csv");
  out << "trial,mode,frame,ms,x,z,pred_x,pred_z,error_m,constant_m,gravity_m\n";
  for (int i = 1; i <= 12; i++) {
    Trial trial(i);
    for (int strategy : {0, 1, 2, 3})
      predict(base.get(), trial, i, strategy, out);
  }
}
