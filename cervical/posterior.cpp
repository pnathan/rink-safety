#include "impact.hpp"
int main() {
  ofstream bench("ram.csv"), drop("unbroken.csv"), table("coupled.csv");
  bench << "helmet,sd_shift,stiffness,low_g,high_g,high_sd,pred_high_g,error_"
           "pct,halfstep_g\n";
  drop << "helmet,sd_shift,head_kg,speed,g,closure_mm\n";
  table << "helmet,draw,twist,stand_mm,dt_us,body_s,head_s,down_m_s,load_N,g,"
           "alpha_rad_s2,closure_mm,overrun\n";
  vector<Case> cases;
  for (auto b : helmets) {
    for (int shift : {-1, 0, 1}) {
      double k = fitLow(b, b.low + shift * b.lowSD);
      double high = pulse(6.2, 4.45 + b.mass, k, true).g;
      double refined = pulse(6.2, 4.45 + b.mass, k, true, .5e-6).g;
      check(abs(high - refined) < .1, "ram time step");
      bench << b.name << ',' << shift << ',' << k << ','
            << pulse(3.8, 4.45 + b.mass, k, true).g << ',' << b.high << ','
            << b.highSD << ',' << high << ',' << 100 * (high / b.high - 1)
            << ',' << refined << '\n';
      for (double mass : {3.8, 4.45, 5.0}) {
        double speed = sqrt(2 * 9.80665 * 1.7272);
        auto p = pulse(speed, mass + b.mass, k, false);
        drop << b.name << ',' << shift << ',' << mass << ',' << speed << ','
             << p.g << ',' << 1000 * p.depth << '\n';
      }
    }
    for (int i = 0; i < 24; i++)
      for (bool twist : {false, true})
        for (double gap : {.02, .03})
          cases.push_back({i,
                           Surface::Wood,
                           twist,
                           Control::Reflex,
                           false,
                           {b.mass, gap, fitLow(b, b.low)}});
  }
  auto base = makeModel(false);
  double G = calibrate();
  vector<string> rows(cases.size());
#pragma omp parallel for schedule(dynamic)
  for (size_t i = 0; i < cases.size(); i++) {
    auto c = cases[i];
    ostringstream row;
    for (int us : {20, 10}) {
      if (us == 10 && c.draw >= 4)
        continue;
      auto r = simulate(base.get(), c, {24, 6, 8}, G, us * 1e-6);
      row << helmets[i / 96].name << ',' << c.draw << ',' << c.twist << ','
          << 1000 * c.helmet.standOff << ',' << us << ',' << r.firstBody << ','
          << r.head << ',' << r.speed << ',' << r.force << ',' << r.specificG
          << ',' << r.alpha << ',' << 1000 * r.closure << ','
          << (r.closure >= c.helmet.standOff) << '\n';
    }
    rows[i] = row.str();
  }
  for (auto &row : rows)
    table << row;
}
