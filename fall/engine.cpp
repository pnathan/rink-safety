// Archived articulated solver. This adapter preserves the original study.py
// ABI. See human/MODEL.md, especially the section on differences between
// generations. All mechanical quantities are SI. Angles use radians. World z
// points upward.
#include <algorithm>
#include <cmath>
#include <mujoco/mujoco.h>
using namespace std;
namespace {
struct Parameters {
  double fineStep, headOffset, contactK, exponent, loss, friction;
  double onset, flexionTorque, twistTorque;
  int surface;
  double foamStrength, hardening, foamLoss;
  explicit Parameters(const double *p)
      : fineStep(p[0]), headOffset(p[1]), contactK(p[2]), exponent(p[3]),
        loss(p[4]), friction(p[5]), onset(p[6]), flexionTorque(p[7]),
        twistTorque(p[8]), surface(int(p[9])), foamStrength(p[10]),
        hardening(p[11]), foamLoss(p[12]) {}
};

// Local floor oscillator only under the skull. Other body parts interact with
// MuJoCo's plane. Positive travel is downward, opposite world vertical.
struct Floor {
  double travel = 0, velocity = 0;
  void advance(const Parameters &p, double dt, double normal, double incoming) {
    if (p.surface == 1) {
      velocity += dt * (normal - 5e6 * travel - 2800 * velocity) / 8;
      travel += dt * velocity;
    }
    if (p.surface == 2) {
      // 50.8 mm mat. The pressure integral matches two compression data points.
      // Above half compression the hardening curve is an extrapolation.
      double strain = max(0., travel / .0508);
      double integral = 16.4 * strain * strain +
                        1.4 * pow(max(0., strain - .25), 2) +
                        p.hardening * pow(max(0., strain - .5), 4);
      double support =
          (2 * 3.14159265 * .09 * .0508 * 6894.757 * p.foamStrength * integral +
           2e7 * max(0., travel - .95 * .0508)) *
          max(0., 1 + p.foamLoss * velocity / incoming);
      velocity += dt * (normal - support) / .08;
      travel += dt * velocity;
    }
  }
};

struct Contact {
  double point[3], velocity[3], worldTwist[6], angularLocal[3];
  Contact(mjModel *m, mjData *d, int head, double offset) {
    const auto R = d->xmat + 9 * head;
    // The ellipsoid support point minimizes z. Rotate its lever arm into
    // world coordinates before computing the material velocity v + omega x r.
    double local[] = {-.01 * R[6], -.078 * .078 * R[7], -.115 * .115 * R[8]};
    double radius = sqrt(-mju_dot3(local, R + 6));
    mju_scl3(local, local, 1 / radius);
    local[2] += offset;
    double lever[3];
    mju_mulMatVec3(lever, R, local);
    mju_add3(point, d->xipos + 3 * head, lever);
    mj_objectVelocity(m, d, mjOBJ_XBODY, head, worldTwist, 0);
    mju_cross(velocity, worldTwist, lever);
    mju_addTo3(velocity, worldTwist + 3);
    mju_mulMatTVec3(angularLocal, R, worldTwist);
  }
};

int contacts(mjModel *m, mjData *d) {
  // Plane is geom 0. Bit values: pelvis 1, back 2, shoulder 4, leg 8, skate 16.
  int mask = 0;
  for (int j = 0; j < d->ncon; j++) {
    int id = max(d->contact[j].geom[0], d->contact[j].geom[1]);
    mask |= int(m->geom_user[id]);
  }
  return mask;
}
} // namespace
extern "C" int simulate(mjModel *m, mjData *d, double *inputs, double *out,
                        int cap) {
  const Parameters p(inputs);
  const int head = mj_name2id(m, mjOBJ_BODY, "head"),
            neck = mj_name2id(m, mjOBJ_JOINT, "neck"),
            turn = mj_name2id(m, mjOBJ_JOINT, "turn");
  Floor floor;
  double firstHead = -1, incoming = 1, firstBody = -1;
  bool fine = false;
  int rows = 0;
  while (d->time < 1.35 && rows < cap) {
    const double t = d->time;
    mju_zero(d->qfrc_applied, m->nv);
    mj_step1(m, d);
    Contact contact(m, d, head, p.headOffset);
    auto point = contact.point, velocity = contact.velocity;
    double depth = -point[2] - floor.travel,
           rate = -velocity[2] - floor.velocity;
    // Once close to the floor, keep the smaller step through the rebound.
    if (point[2] < .18 || t > .95)
      fine = true;
    double dt = fine ? p.fineStep : p.fineStep * 10;
    m->opt.timestep = dt;
    double normal = 0;
    if (depth > 0) {
      // Normalize damping once on first touch. No tensile normal force.
      if (firstHead < 0) {
        firstHead = t;
        incoming = max(.75, rate);
      }
      normal = p.contactK * pow(depth, p.exponent) *
               max(0., 1 + p.loss * rate / incoming);
      double drag =
          -normal * p.friction /
          sqrt(velocity[0] * velocity[0] + velocity[1] * velocity[1] + .0009);
      double force[] = {drag * velocity[0], drag * velocity[1], normal};
      mj_applyFT(m, d, force, nullptr, point, head, d->qfrc_applied);
    }
    // Historical open-loop torques. The successor uses activation dynamics.
    double ramp = clamp((t - p.onset) / .08, 0., 1.);
    d->qfrc_applied[m->jnt_dofadr[neck]] += ramp * p.flexionTorque;
    d->qfrc_applied[m->jnt_dofadr[turn]] += ramp * p.twistTorque;
    int mask = contacts(m, d);
    if (firstBody < 0 && (mask & 15))
      firstBody = t;
    // study.py reads pre-integration values. Preserve its twenty-column order.
    auto v = contact.worldTwist, w = contact.angularLocal,
         R = d->xmat + 9 * head;
    double row[] = {t,
                    v[3],
                    v[4],
                    v[5],
                    w[0],
                    w[1],
                    w[2],
                    normal,
                    double(mask),
                    floor.travel,
                    d->xipos[3 * head + 2],
                    point[2],
                    R[6],
                    R[7],
                    R[8],
                    velocity[0],
                    velocity[1],
                    velocity[2],
                    d->qpos[m->jnt_qposadr[neck]],
                    d->qpos[m->jnt_qposadr[turn]]};
    copy(row, row + 20, out);
    out += 20;
    rows++;
    mj_step2(m, d);
    floor.advance(p, dt, normal, incoming);
    if (firstHead >= 0 && t > firstHead + .10)
      break;
    if (firstHead < 0 && firstBody >= 0 && t > firstBody + .45)
      break;
  }
  return rows;
}
