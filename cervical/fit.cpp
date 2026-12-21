#include "sled.hpp"
using namespace cervical;
int main() {
  auto m = makeModel(true);
  vector<Parameters> grid;
  for (int k = 8; k <= 72; k += 4)
    for (double d : {.5, 1., 1.5, 2., 3., 4., 5., 6., 8., 10., 14.})
      for (double boost : {0., 1., 2., 4., 8., 12., 16., 24., 32.})
        grid.push_back({double(k), d, boost});
  vector<double> loss(grid.size());
#pragma omp parallel for schedule(dynamic)
  for (size_t i = 0; i < grid.size(); i++) {
    auto v = replay(m.get(), grid[i], .0002);
    loss[i] = pow(v.at(200).relative + 35, 2) + pow(v.at(250).relative + 50, 2);
  }
  ofstream fit("grid.csv");
  fit << "stiffness,damping,boost,loss\n";
  for (size_t i = 0; i < grid.size(); i++)
    fit << grid[i].stiffness << "," << grid[i].damping << "," << grid[i].boost
        << "," << loss[i] << "\n";
  auto wide = grid[min_element(loss.begin(), loss.end()) - loss.begin()];
  double best = 1e99;
  Parameters b{};
  for (size_t i = 0; i < grid.size(); i++)
    if (grid[i].damping <= 6 && grid[i].boost <= 8 && loss[i] < best) {
      best = loss[i];
      b = grid[i];
    }
  ofstream("parameters.txt")
      << b.stiffness << " " << b.damping << " " << b.boost << "\n"
      << wide.stiffness << " " << wide.damping << " " << wide.boost << "\n";
  cout << b.stiffness << " " << b.damping << " " << b.boost << "\n";
  ofstream f("sled.csv");
  f << "case,ms,relative_deg,absolute_deg,upper_deg,lower_deg,alpha_rad_s2,ax_"
       "m_s2,dx_m,dz_m,max_joint_deg\n";
  for (int mode = 0; mode <= 7; mode++) {
    auto v = replay(m.get(), mode == 5 || mode == 6 ? wide : b,
                    mode == 1 ? .00005 : .0001,
                    mode == 2   ? 8 * pi / 180
                    : mode == 3 ? 16 * pi / 180
                                : 0,
                    mode == 4 || mode == 6 || mode == 7, mode == 7);
    for (auto a : v)
      f << mode << "," << a.ms << "," << a.relative << "," << a.absolute << ","
        << a.upper << "," << a.lower << "," << a.angularAccel << ","
        << a.forwardAccel << "," << a.dx << "," << a.dz << "," << a.maxLocal
        << "\n";
    for (int i : {50, 100, 150, 200, 250, 300})
      cout << v[i].relative << " ";
    cout << v.back().dx << " " << v.back().dz << endl;
  }
}
