#pragma once
#include <algorithm>
#include <cmath>

// Two dissipative interfaces in series. The massless intermediate layer
// transmits equal shear at the floor and the skull. Velocities are parallel
// to the instantaneous slip direction. The stroke budget is cumulative.
struct Shear {
  double used = 0, work = 0;
  static double friction(double mu, double speed) {
    return mu * speed / std::sqrt(speed*speed + .0009);
  }
  double solve(double speed, double normal, double outer, double budget,
               double dt) {
    if (normal<=0 || speed==0) return 0;
    double slip=0;
    if (used<budget) {
      // Transfer motion to the outer surface during the final 2 mm.
      // Increasing inner friction avoids an instantaneous hard lock.
      double free = std::min(1., (budget-used)/.002);
      double inner = .08 + (1-free)*.72;
      double lo=0, hi=speed;
      for(int i=0;i<28;i++){
        double mid=.5*(lo+hi);
        if(friction(inner,mid)<friction(outer,speed-mid))lo=mid;
        else hi=mid;
      }
      slip=std::min((budget-used)/dt, .5*(lo+hi));
      used+=slip*dt;
    }
    double force=normal*friction(outer,speed-slip);
    work+=force*speed*dt;
    return force;
  }
};
