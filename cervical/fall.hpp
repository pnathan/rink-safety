#pragma once
#include "shear.hpp"
#include "chain.hpp"
using namespace cervical;
#include "neck.hpp"
#include "tissue.hpp"
#include <iomanip>
#include <memory>
#include <mujoco/mujoco.h>
#include <sstream>
enum class Surface { Rigid, Wood, Mat };
enum class Control { Reflex, Moderate, Soft, Prepared };
// Effective posterior system fit. Zero mass selects the original bare contact.
struct Protection {
  double mass = 0, standOff = 0, stiffness = 0;
  // A linearly growing contact patch on a constant-stress plateau gives
  // exponent 1. Retain 1.5 for the original law and bare skull.
  double exponent = 1.5;
  double stroke = 0; // metres of available interface travel
  bool bottomOut = false; // supplemental uncalibrated pad only
};
struct Case {
  int draw;
  Surface floor;
  bool twist;
  Control drive;
  bool recess;
  Protection helmet{};
};
double sample(int i, int b) {
  double s = 0, f = 1.;
  for (++i; i; i /= b) {
    f /= b;
    s += f * (i % b);
  }
  return s;
}
// MODEL sections 3 and 4. One draw is reused across every surface and control.
// The head mass offset is subtracted from the pelvis to preserve total mass.
struct Anatomy {
  double kg, lever, shoulder, span, radius, strength, latency, friction, lean,
      rate, offset;
  explicit Anatomy(int i)
      : kg(3.8 + 1.2 * sample(i, 2)), lever(.13 + .04 * sample(i, 3)),
        shoulder(.077 + .04 * sample(i, 5)), span(.15 + .05 * sample(i, 7)),
        radius(.065 + .01 * sample(i, 11)), strength(11 + 8 * sample(i, 13)),
        latency(.066 + .065 * sample(i, 17)),
        friction(.12 + .33 * sample(i, 19)), lean(.16 + .18 * sample(i, 23)),
        rate(.45 + 1.15 * sample(i, 29)), offset(.02 * sample(i, 31) - .01) {}
};
struct Result {
  double rotation = 0, travel = 0, shearWork = 0, normalTorque = 0, shearTorque = 0;
  double specificG = 0, closure = 0, alpha = 0;
  double jointPeak = 0, opposedMs = 0;
  double firstBody = -1, head = -1, speed = 0, force = 0, clearance = 2,
         maxAngle = 0, omega = 0, peak = 0, time = 0, pre = 0, activation = 0,
         post = 0, firstLimit = -1, horizontal = 0, ext = 0;
};
int lookup(mjModel *m, mjtObj type, const char *name) {
  int id = mj_name2id(m, type, name);
  check(id >= 0, "missing name");
  return id;
}
// One private MuJoCo model and state per OpenMP task. No shared mutable data.
struct Motion {
  unique_ptr<mjModel, decltype(&mj_deleteModel)> model;
  unique_ptr<mjData, decltype(&mj_deleteData)> data;
  int head, twist, bend;
  Motion(const mjModel *base, Case c, Anatomy a)
      : model(mj_copyModel(nullptr, base), mj_deleteModel),
        data(mj_makeData(model.get()), mj_deleteData) {
    auto m = model.get();
    auto d = data.get();
    head = lookup(m, mjOBJ_BODY, "head");
    bend = lookup(m, mjOBJ_JOINT, "bend");
    twist = lookup(m, mjOBJ_JOINT, "turn");
    int pelvis = lookup(m, mjOBJ_BODY, "pelvis");
    m->body_mass[pelvis] += 4.6 - neckMass - a.kg;
    m->body_mass[head] = a.kg;
    for (int i = 0; i < 3; i++)
      m->body_inertia[3 * head + i] *= (a.kg / 4.6) * pow(a.radius / .07, 2);
    // Keep the head center fixed at release while varying the chain length.
    double delta = a.lever - .156;
    m->body_pos[3 * lookup(m, mjOBJ_BODY, "C7") + 2] -= delta;
    for (auto link : {"C6", "C5", "C4", "C3", "C2", "C1", "head"})
      m->body_pos[3 * lookup(m, mjOBJ_BODY, link) + 2] += delta / 7;
    for (int i = 0; i < m->ngeom; i++) {
      int tag = m->geom_user[i];
      if (tag == 4) {
        m->geom_size[3 * i] = a.shoulder;
        m->geom_pos[3 * i + 1] = copysign(a.span, m->geom_pos[3 * i + 1]);
      }
      if (tag != 16)
        m->geom_solref[2 * i] = c.floor == Surface::Rigid  ? .006
                                : c.floor == Surface::Wood ? .008
                                                           : .021;
    }
    // Approximate a concentric thin shell rigidly carried by the skull.
    m->body_mass[head] += c.helmet.mass;
    for (int axis = 0; axis < 3; ++axis)
      m->body_inertia[3 * head + axis] +=
          2. / 3 * c.helmet.mass * pow(.10 + c.helmet.standOff / 2, 2);
    mj_setConst(m, d);
    mj_resetData(m, d);
    check(abs(mj_getTotalmass(m) - c.helmet.mass - 225 * .45359237) < 1e-7, "mass");
    d->qpos[2] = .955;
    d->qpos[3] = cos(a.lean / 2);
    d->qpos[5] = -sin(a.lean / 2);
    for (auto name : {"ankle-1", "ankle1"}) {
      int j = lookup(m, mjOBJ_JOINT, name);
      d->qpos[m->jnt_qposadr[j]] = a.lean;
      d->qvel[m->jnt_dofadr[j]] = a.rate;
    }
    mj_forward(m, d);
    double minZ = 2;
    for (int i = 0; i < m->ngeom; i++)
      if (m->geom_user[i] == 16)
        minZ = min(minZ, d->geom_xpos[3 * i + 2]);
    d->qpos[2] += .04 - minZ;
    d->qvel[0] = -.955 * cos(a.lean) * a.rate;
    d->qvel[2] = -.955 * sin(a.lean) * a.rate;
    d->qvel[4] = -a.rate;
  }
};
// MODEL section 7. Downward displacement is positive. Only the head sees
// this local floor mode. Body contacts use the native plane constraints.
struct Deck {
  double deflection = 0, velocity = 0;
  void step(Surface type, double dt, double N, double speed) {
    if (type == Surface::Rigid)
      return;
    double force = 5e6 * deflection + 2800 * velocity, mass = 8;
    if (type == Surface::Mat) {
      mass = .08;
      double z = max(0., deflection / .0508);
      double P = 16.4 * z * z + 1.4 * pow(max(0., z - .25), 2) +
                 1150 * pow(max(0., z - .5), 4);
      force = (2 * pi * .09 * .0508 * 6894.757 * 1.75 * P +
               2e7 * max(0., deflection - .95 * .0508)) *
              max(0., 1 + 1.1 * velocity / speed);
    }
    velocity += dt * (N - force) / mass;
    deflection += dt * velocity;
  }
};
Result simulate(const mjModel *base, Case c, Parameters passive, double G,
                double dt = .00002, double tissueScale = 1.) {
  Anatomy a(c.draw * 43 + 41);
  Motion joints(base, c, a);
  auto m = joints.model.get();
  auto d = joints.data.get();
  Bending spine(m, passive);
  Result result;
  Deck deck;
  Shear layer;
  Muscle muscle;
  Brain brain(a.radius, G * tissueScale, 3, 10 * dt);
  Vec previous;
  double scale = 1;
  int ticks = 0;
  for (int i = 0; i < 180000; i++) {
    double t = d->time;
    if (t > 1.5 || (result.firstBody >= 0 && t > result.firstBody + .35))
      break;
    mju_zero(d->qfrc_applied, m->nv);
    mj_step1(m, d);
    int h = joints.head;
    auto R = d->xmat + 9 * h;
    auto x = d->xipos + 3 * h;
    // Minimum-height ellipsoid support point in skull coordinates.
    // Velocity below is that of the contacting material, not the moving support
    // locus.
    double loc[] = {-.01 * R[6], -.078 * .078 * R[7], -.115 * .115 * R[8]};
    mju_scl3(loc, loc, 1 / sqrt(-mju_dot3(loc, R + 6)));
    loc[2] += a.offset;
    double r[3], pt[3], v[6], vc[3], w[3];
    mju_mulMatVec3(r, R, loc);
    r[2] -= c.helmet.standOff;
    mju_add3(pt, x, r);
    mj_objectVelocity(m, d, mjOBJ_BODY, h, v, 0);
    mju_cross(vc, v, r);
    mju_addTo3(vc, v + 3);
    mju_mulMatTVec3(w, R, v);
    result.clearance = min(result.clearance, pt[2]);
    for (int j = 0; j < d->ncon; j++) {
      int id = max(d->contact[j].geom[0], d->contact[j].geom[1]);
      if (result.firstBody < 0 && ((int)m->geom_user[id] & 15))
        result.firstBody = t;
    }
    int stride =
        (pt[2] > .25 && result.firstBody < 0 && ticks % 10 == 0) ? 10 : 1;
    m->opt.timestep = dt * stride;
    double dep = -pt[2] - deck.deflection, rate = -vc[2] - deck.velocity, N = 0;
    // The recess intervention suppresses head force only. Do not truncate
    // trajectories at the missing first strike. Recoil is the outcome of
    // interest.
    if (dep > 0 && !c.recess) {
      if (result.head < 0) {
        result.head = t;
        result.speed = -v[5];
        result.horizontal = hypot(v[3], v[4]);
        scale = max(.75, rate);
      }
      result.closure = max(result.closure, dep);
      const double k = c.helmet.mass ? c.helmet.stiffness : 25662496.643917758;
      N = k * pow(dep, c.helmet.exponent) * max(0., 1 + 1.2 * rate / scale);
      if (c.helmet.bottomOut) {
        // Once the assumed pad is fully compressed, add bare contact in parallel.
        double excess = max(0., dep - c.helmet.standOff);
        N += 25662496.643917758 * pow(excess, 1.5) * max(0., 1 + 1.2 * rate / scale);
      }
      double speedT = hypot(vc[0], vc[1]);
      double drag = speedT>0 ? -layer.solve(speedT,N,a.friction,c.helmet.stroke,dt*stride)/speedT : 0;
      double F[] = {drag * vc[0], drag * vc[1], N};
      if (N>0) {
        result.rotation = max(result.rotation,mju_norm3(v));
        result.travel = layer.used;
        result.shearWork = layer.work;
        // Moments about the skull COM. Component maxima need not coincide.
        result.normalTorque = max(result.normalTorque, N*hypot(r[0],r[1]));
        double tangent[3]={F[0],F[1],0}, moment[3];
        mju_cross(moment,r,tangent);
        result.shearTorque = max(result.shearTorque,mju_norm3(moment));
      }
      mj_applyFT(m, d, F, nullptr, pt, h, d->qfrc_applied);
    }
    result.force = max(result.force, N);
    spine.measure(d);
    double q = spine.sum, u = spine.rate;
    result.maxAngle = max(result.maxAngle, abs(q));
    result.ext = min(result.ext, q);
    result.jointPeak = max(result.jointPeak, spine.maxLocal);
    if (result.firstBody >= 0 && spine.upper * spine.lower < 0 &&
        min(abs(spine.upper), abs(spine.lower)) > pi / 180)
      result.opposedMs += 1000 * dt * stride;
    if ((q >= .9 || q <= -1.05) && result.firstLimit < 0)
      result.firstLimit = t;
    // Passive linear stiffness and damping are already in the MuJoCo joint.
    // Add only the activation, cocontraction and nonlinear components here.
    double start =
        c.drive == Control::Reflex
            ? (result.firstBody < 0 ? 10 : result.firstBody + a.latency)
            : a.latency;
    double drive = c.drive == Control::Reflex     ? .15
                   : c.drive == Control::Moderate ? .445
                   : c.drive == Control::Soft     ? .675
                                                  : .753;
    double torque =
        muscle.torque(t, dt * stride, start, drive, a.strength, q, u);
    // Global muscle moment is conjugate to the sum of sagittal deflections.
    spine.apply(m, d, result.firstBody < 0 ? -1 : t - result.firstBody,
                torque - muscle.activation * (14 * q + 1.2 * u));
    result.activation = max(result.activation, muscle.activation);
    double ramp = clamp((t - a.latency) / .10, 0., 1.);
    if (c.twist)
      d->qfrc_applied[m->jnt_dofadr[joints.twist]] += ramp * 34;
    if (c.drive != Control::Reflex) {
      double effort = c.drive == Control::Prepared ? 1.12
                      : c.drive == Control::Soft   ? .965
                                                   : .75;
      d->qfrc_applied[m->jnt_dofadr[joints.bend]] += ramp * effort * 155;
      for (auto id : {"hip1", "hip-1"})
        d->qfrc_applied[m->jnt_dofadr[lookup(m, mjOBJ_JOINT, id)]] -=
            ramp * effort * 155;
      for (auto id : {"knee1", "knee-1"})
        d->qfrc_applied[m->jnt_dofadr[lookup(m, mjOBJ_JOINT, id)]] +=
            ramp * effort * 98;
    }
    Vec now{w[0], w[1], w[2]};
    result.omega = max(result.omega, now.norm());
    // Integrate a causal tissue observer on a uniform clock. The generalized
    // coordinates never see these relative displacements as added skull loads.
    if (ticks % 10 == 0) {
      if (ticks) {
        double strain = brain.advance(now - previous);
        if (strain > result.peak) {
          result.peak = strain;
          result.time = t;
        }
        if (result.firstBody >= 0)
          result.post = max(result.post, strain);
        if (result.head < 0)
          result.pre = max(result.pre, strain);
      }
      previous = now;
    }
    ticks += stride;
    mj_step2(m, d);
    // Raw COM peaks during loaded contact only. MuJoCo spatial
    // acceleration at the body COM includes the gravity correction.
    if (N > 0) {
      mj_rnePostConstraint(m, d);
      double acc[6];
      mj_objectAcceleration(m, d, mjOBJ_BODY, h, acc, 0);
      result.specificG = max(result.specificG, mju_norm3(acc + 3) / 9.80665);
      result.alpha = max(result.alpha, mju_norm3(acc));
    }
    deck.step(c.floor, dt * stride, N, scale);
    check(d->time > t && isfinite(q) && isfinite(N), "unstable integration");
  }
  check(result.firstBody > 0 && result.peak > 0 &&
            (!c.recess || result.force == 0),
        "invalid fall");
  return result;
}
