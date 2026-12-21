#pragma once
#include "neck.hpp"
#include <iomanip>
#include <memory>
#include <mujoco/mujoco.h>
#include <sstream>
// Order is caudal to cranial. Index 0 is C7/T1, 7 is skull/C1.
// Values from Table 1 and sec. 3 of doi:10.3390/app15126519.
namespace cervical {
constexpr int count = 8;
constexpr double neckMass = 5 * .0946 + 2 * .0953;
constexpr array<double, count> restDegrees{-20.8, 5.6, 5.2, 4.7,
                                           5.3,   3.8, 1.2, -5};
using Model = unique_ptr<mjModel, decltype(&mj_deleteModel)>;
using State = unique_ptr<mjData, decltype(&mj_deleteData)>;

int id(const mjModel *m, mjtObj type, const string &name) {
  int index = mj_name2id(m, type, name.c_str());
  check(index >= 0, "invalid model name");
  return index;
}
double length(int i) { return i < 5 ? .0144 : .0145; }

// For the sled, T1 translation enters via gravity and its pitch via the
// lowest joint's moving spring reference. No extra free body or head support.
string xml(bool sled) {
  ostringstream s;
  s << setprecision(14);
  if (sled)
    s << "<mujoco><compiler angle='radian'/><option "
         "timestep='.0001'/><worldbody>";
  else {
    ifstream file("body.xml");
    string body((istreambuf_iterator<char>(file)), {});
    auto end = body.find("<body name=\"head\"");
    check(end != string::npos, "body template");
    s << body.substr(0, end);
  }
  double angle = 0, x = 0, z = 0;
  for (int i = 0; i < 7; i++) {
    angle -= restDegrees[i] * pi / 180;
    x += length(i) * sin(angle);
    z += length(i) * cos(angle);
  }
  // Offset the neck root for the fall to preserve nominal skull center.
  for (int i = 0; i < count; i++) {
    const double half = -restDegrees[i] * pi / 360;
    s << "<body name='" << (i == 7 ? "head" : "C" + to_string(7 - i))
      << "' pos='";
    if (i == 0)
      s << (sled ? 0 : -x) << " 0 " << (sled ? 0 : .537 - z - .055);
    else
      s << "0 0 " << length(i - 1);
    s << "' quat='" << cos(half) << " 0 " << sin(half) << " 0'>";
    s << "<joint name='pitch" << i << "' axis='0 1 0'/>";
    if (i < 7) {
      const double mass = i < 5 ? .0946 : .0953;
      double I = mass * (3 * .0492 * .0492 + pow(length(i), 2)) / 12;
      s << "<inertial pos='0 0 " << length(i) / 2 << "' mass='" << mass
        << "' diaginertia='" << I << " " << I << " " << mass * .0492 * .0492 / 2
        << "'/>";
    } else {
      if (!sled)
        s << "<joint name='tilt' axis='1 0 0' stiffness='26' damping='1.2' "
             "range='-.6 .6' solreflimit='.004 1'/><joint name='yaw' axis='0 0 "
             "1' stiffness='18' damping='1' range='-1 1' solreflimit='.004 "
             "1'/>";
      s << "<inertial pos='0 0 .055' mass='" << (sled ? 3.47 : 4.6)
        << "' diaginertia='" << (sled ? ".017 .018 .012" : ".022 .0242 .0159")
        << "'/>";
    }
  }
  for (int i = 0; i < count + (sled ? 0 : 2); i++)
    s << "</body>";
  return s.str() + "</worldbody></mujoco>";
}
Model makeModel(bool sled) {
  auto text = xml(sled);
  char error[1024] = {};
  mjSpec *spec = mj_parseXMLString(text.c_str(), nullptr, error, sizeof(error));
  check(spec != nullptr, error);
  Model m(mj_compile(spec, nullptr), mj_deleteModel);
  if (!m)
    cerr << mjs_getError(spec) << endl;
  mj_deleteSpec(spec);
  check(bool(m), "model compile failed");
  return m;
}
struct Parameters {
  double stiffness, damping, boost;
};
struct Bending {
  array<int, count> qidx, didx;
  Parameters p;
  double sum = 0, rate = 0, maxLocal = 0, upper = 0, lower = 0;
  Bending(mjModel *m, Parameters param) : p(param) {
    for (int i = 0; i < count; i++) {
      int j = id(m, mjOBJ_JOINT, "pitch" + to_string(i));
      qidx[i] = m->jnt_qposadr[j];
      didx[i] = m->jnt_dofadr[j];
      m->jnt_stiffness[j] = p.stiffness;
      m->dof_damping[didx[i]] = p.damping;
    }
  }
  void measure(const mjData *d, double base = 0, double baseRate = 0) {
    sum = -base;
    rate = -baseRate;
    maxLocal = 0;
    upper = 0;
    for (int i = 0; i < count; i++) {
      double q = d->qpos[qidx[i]];
      sum += q;
      rate += d->qvel[didx[i]];
      maxLocal = max(maxLocal, abs(q - (i == 0 ? base : 0)));
      if (i >= 5)
        upper += q;
    }
    lower = sum - upper;
  }
  // Native implicit damping avoids explicit forces on the small link inertias.
  // Each hinge transmits a common muscle moment by virtual work.
  void apply(mjModel *m, mjData *d, double timeSinceEvent, double moment,
             double base = 0, double baseRate = 0) {
    // Sensitivity experiment, not an anatomical hard limit. Oppose outward
    // motion only. No extra damping on return. This is a common torque
    // because its work is moment times the sum of the pitch increments.
#ifndef LOCAL_ONLY
    const double sign = sum < 0 ? -1. : 1.;
    const double excessTotal = max(0., abs(sum) - (sum < 0 ? 1.05 : .90));
    const double elastic = 1200 * pow(excessTotal, 3);
    const double dissipative = 12 * excessTotal * max(0., sign * rate);
    moment -= sign * (elastic + dissipative);
#endif
    double envelope =
        clamp(min((timeSinceEvent - .08) / .04, (.18 - timeSinceEvent) / .03),
              0., 1.);
    double damping = p.damping + p.boost * envelope;
    for (int i = 0; i < count; i++) {
      const double q = d->qpos[qidx[i]] - (i == 0 ? base : 0);
      // Progressive resistance past 6 degrees, no hinge angle clipping.
      double excess = max(0., abs(q) - pi / 30);
      const double stop = copysign(4000 * excess * excess * excess, q);
      m->dof_damping[didx[i]] = damping;
      d->qfrc_applied[didx[i]] += moment - stop;
    }
    d->qfrc_applied[didx[0]] += p.stiffness * base + damping * baseRate;
  }
};
} // namespace cervical
