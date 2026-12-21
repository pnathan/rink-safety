#include "fall.hpp"
#include "neck.hpp"
#include "tissue.hpp"
int main() {
  const double g = calibrate();
  auto base = makeModel(false);
  Parameters p{}, wide{};
  ifstream input("parameters.txt");
  check(bool(input >> p.stiffness >> p.damping >> p.boost >> wide.stiffness >>
             wide.damping >> wide.boost),
        "run fit first");
  vector<Case> cases;
  for (int i = 0; i < 24; i++)
    for (int s = 0; s < 3; s++)
      for (bool twist : {false, true})
        for (int drive = 0; drive < 4; drive++)
          for (bool gap : {false, true})
            cases.push_back({i, Surface(s), twist, Control(drive), gap});
  vector<Result> results(cases.size());
#pragma omp parallel for schedule(dynamic)
  for (size_t i = 0; i < cases.size(); i++)
    results[i] = simulate(base.get(), cases[i], p, g);
  ofstream table("runs.csv"), inputs("anatomy.csv"), tests("checks.csv");
  inputs << "draw,kg,lever_m,shoulder_m,halfspan_m,brain_m,strength_Nm,latency_"
            "s,friction,lean_rad,rate_rad_s,offset_m\n";
  for (int i = 0; i < 24; i++) {
    Anatomy a(i * 43 + 41);
    inputs << setprecision(12) << i << "," << a.kg << "," << a.lever << ","
           << a.shoulder << "," << a.span << "," << a.radius << ","
           << a.strength << "," << a.latency << "," << a.friction << ","
           << a.lean << "," << a.rate << "," << a.offset << "\n";
  }
  table << "draw,surface,twist,drive,recess,body_s,head_s,speed,horizontal,"
           "force_N,min_height_m,omega,angle_rad,extension_rad,limit_s,"
           "activation,formal_peak,peak_s,pre,post,local_rad,opposed_ms\n";
  tests << "draw,surface,twist,drive,recess,test,base,changed,head_base,head_"
           "changed\n";
  for (size_t i = 0; i < cases.size(); i++) {
    const auto c = cases[i];
    const auto r = results[i];
    ostringstream str;
    str << c.draw << "," << int(c.floor) << "," << c.twist << ","
        << int(c.drive) << "," << c.recess;
    table << setprecision(9) << str.str() << "," << r.firstBody << "," << r.head
          << "," << r.speed << "," << r.horizontal << "," << r.force << ","
          << r.clearance << "," << r.omega << "," << r.maxAngle << "," << r.ext
          << "," << r.firstLimit << "," << r.activation << "," << r.peak << ","
          << r.time << "," << r.pre << "," << r.post << "," << r.jointPeak
          << "," << r.opposedMs << "\n";
    if (c.recess) {
      const auto flat = results[i - 1];
      check(abs(r.firstBody - flat.firstBody) < 1e-8 && r.head < 0 &&
                r.force == 0,
            "pair");
      if (flat.head < 0)
        check(abs(flat.peak - r.peak) < 1e-9 && flat.clearance >= 0,
              "no contact");
    }
    if (c.draw % 8 == 0 && c.floor == Surface::Wood) {
      for (int test = 0; test < 4; test++) {
        auto changed = simulate(base.get(), c, test == 1 ? wide : p, g,
                                test == 0 ? .00001 : .00002,
                                test == 2   ? .75
                                : test == 3 ? 1.25
                                            : 1);
        tests << str.str() << "," << test << "," << r.peak << ","
              << changed.peak << "," << r.head << "," << changed.head << "\n";
      }
    }
  }
}
