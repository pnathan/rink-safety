#pragma once
#include "fall.hpp"
// Report only mechanically observable head speeds for severe runs.
// Retain the extrapolated strain outputs in the audit table for falsification.
double percentile(vector<double> x, double p) {
  check(!x.empty(), "empty sample");
  sort(x.begin(), x.end());
  double index = p * (x.size() - 1);
  auto i = size_t(index);
  return lerp(x[i], x[min(i + 1, x.size() - 1)], index - i);
}
void report(const vector<Case> &cases, const vector<Result> &results,
            Passive passive, double modulus) {
  ofstream page("Human.html");
  check(bool(page), "cannot write report");
  page << fixed << setprecision(2);
  page
      << R"HTML(<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Head-clear falls | Model audit</title>
<style>body{max-width:960px;margin:32px auto;padding:0 4%;background:#f5f4ee;color:#142f3b;font:17px/1.55 system-ui}h1,h2{font:2rem Georgia}h1{font-size:clamp(2.3rem,6vw,4rem);margin:15px 0}p{max-width:78ch}section{background:#fff0df;border-left:5px solid #b45021;padding:18px}article{background:white;padding:14px;border-top:3px solid #147e74;margin:16px 0}div{overflow:auto}table{border-collapse:collapse;background:white;width:100%;font:15px/1.5 system-ui;font-variant-numeric:tabular-nums;text-align:right}td,th{padding:10px;border-bottom:1px solid #dae3de;white-space:nowrap}th{background:#163842;color:white}td:first-child,th:first-child{position:sticky;left:0;background:#dbeee9;color:#163842;text-align:left}a{color:#00655f}small{display:block;color:#4b5f67}summary{cursor:pointer;font-weight:bold}details{margin:20px 0}footer{margin:30px 0}</style>
<b>RINK SAFETY / HUMAN MECHANICS</b><h1>Can the body load the brain without a head strike?</h1>
<section><b>Yes, indirect loading occurs. This model cannot establish concussion.</b> All simulated body-only tissue peaks exceed the range in the mild MRI experiment. Many runs also reach the neck joint's soft limits. Their calculated strains are outside the model's tested range.</section>
<p>225 lb · 68 in · no helmet or arm catch · 24 paired parameter sets · 1,152 runs. The model varies head mass, inertia, neck leverage, shoulder geometry, brain size, strength, timing, friction and initial motion. Each case continues for 350 ms after first non-skate body contact.</p>
<h2>Two ways to test whiplash alone</h2>
<p><b>Flat floor.</b> Head contact is allowed. Count a head-clear event only if the head remains above the floor for the entire run. These cases answer whether the simulated body sometimes prevents a head strike.</p>
<p><b>Virtual recess.</b> Remove support beneath the head only. The torso stops while the head recoils freely. Every run has zero direct head force. The head may extend below floor height. This isolates indirect loading in an artificial geometry.</p>
)HTML";
  int avoided = 0, limits = 0, recessLimits = 0, beyond = 0, after = 0;
  for (size_t i = 0; i < cases.size(); ++i) {
    auto r = results[i];
    if (cases[i].recess) {
      recessLimits += r.firstLimit >= 0;
      beyond += r.peak > .053;
      after += r.time > r.firstBody;
    } else if (r.head < 0) {
      avoided++;
      limits += r.firstLimit >= 0;
    }
  }
  page << "<article><b>" << avoided
       << " / 576</b> ordinary trials cleared the floor. Of those, " << limits
       << " reached a neck limit. In the recess experiment, " << after
       << " / 576 reached peak modeled deformation after body contact, "
       << recessLimits << " reached a neck limit and " << beyond
       << " exceeded the upper MRI reference of 0.053. This reference is a "
          "data boundary, never an injury cutoff.</article>";
  page << "<h2>Head motion with and without floor contact</h2><p>Each row has "
          "24 matched pairs. The speed column includes only ordinary head "
          "strikes. Angular speed is the maximum over the entire recessed "
          "fall. Brackets show the 5th and 95th scenario percentiles. Counts "
          "are design outcomes, not population frequencies.</p>";
  array<string, 3> names = {"Rigid concrete", "Hardwood", "Two-inch mat"};
  array<string, 4> drives = {"Late", "Moderate", "Stronger", "Prepared"};
  for (int s : {1, 0, 2}) {
    page << "<details " << (s == 1 ? "open" : "") << "><summary>" << names[s]
         << "</summary><div><table><tr><th>Drive / turn<th>Clear on "
            "flat<th>Down m/s<th>Recess ω rad/s<th>Recess limit<th>Recess "
            "depth mm";
    for (int drive = 0; drive < 4; drive++)
      for (bool twist : {false, true}) {
        vector<double> speeds, omega, depth;
        int count = 0;
        for (size_t i = 0; i < cases.size(); i++) {
          auto c = cases[i];
          auto r = results[i];
          if (c.twist != twist || int(c.drive) != drive || int(c.floor) != s)
            continue;
          if (c.recess) {
            omega.push_back(r.omega);
            depth.push_back(1000 * max(0., -r.clearance));
            count += r.firstLimit >= 0;
          } else if (r.head >= 0)
            speeds.push_back(r.speed);
        }
        page << "<tr><td>" << drives[drive]
             << (twist ? " · twist" : " · straight") << "<td>"
             << 24 - speeds.size() << "/24<td>";
        if (!speeds.empty())
          page << percentile(speeds, .5);
        else
          page << "—";
        page << "<td>" << percentile(omega, .5) << "<small>["
             << percentile(omega, .05) << "–" << percentile(omega, .95)
             << "]</small><td>" << count << "/24<td>" << percentile(depth, .5);
      }
    page << "</table></div></details>";
  }
  page
      << R"HTML(<p>Late drive waits for a body impact. The other profiles start earlier and increase neck, trunk, hip and knee effort together. No profile represents an identified person or a recommended maneuver. Neck limits are numerical constraints, not injury thresholds.</p>
<h2>What survived the research checks?</h2>
<article><b>Neck response · failed late-time check</b>
<p>Three female volunteers experienced a rear sled perturbation without a head restraint. We reconstructed the upper trunk input approximately from the published figure. Fitting the earlier relative extension angles selected )HTML"
      << passive.stiffness << " N·m/rad and " << passive.damping
      << " N·m·s/rad. At 300 ms the model predicted "
      << -sled(passive.stiffness, passive.damping, .15)[2].relative
      << R"HTML(° extension versus roughly 50–60° in the plotted data. It recovers too quickly. The fitted stiffness is at the lower search bound.</p></article>
<article><b>Volunteer falls · incomplete agreement</b>
<p>Measured hard and soft mat impacts averaged 3.23 and 1.73 m/s downward and 2.74 and 1.50 m/s horizontally. The simulated straight moderate and stronger profiles gave )HTML";
  for (int k : {1, 2}) {
    double v = 0, u = 0;
    int n = 0;
    for (size_t i = 0; i < cases.size(); i++) {
      auto c = cases[i];
      auto r = results[i];
      if (c.floor == Surface::Mat && !c.twist && !c.recess &&
          int(c.drive) == k && r.head >= 0) {
        v += r.speed;
        u += r.horizontal;
        n++;
      }
    }
    check(n > 0, "empty impact group");
    page << (k == 2 ? " and " : "") << v / n << " downward, " << u / n
         << " horizontal (n=" << n << ")";
  }
  page
      << R"HTML( in m/s. Horizontal motion is substantially underestimated. The postures and mat differ. The published activation levels informed the drive settings.</p></article>
<article><b>Brain tissue · narrow low-load agreement</b><p>A sphere of 24 viscoelastic shells propagates rotational shear. We fit a single effective modulus of )HTML"
      << modulus
      << R"HTML( Pa to the midpoint of the axial rotation MRI range. A separate mild extension pulse yielded )HTML"
      << setprecision(4) << pulse(1.75, 282.8, modulus)
      << R"HTML( for the 95th percentile of maximum principal strain, within the observed 0.019–0.029 range. Halving the time step and doubling shell count yielded )HTML"
      << pulse<48>(1.75, 282.8, modulus, .0001)
      << R"HTML(. This only checks the magnitude under a reconstructed mild pulse. The sphere lacks anatomy, fiber structure, pressure and skull failure. It does not resolve local nerve injury.</p></article>
<h2>Decision for concussion prevention</h2><p>These results support measuring shoulder contact, head rotation and rebound in addition to direct impact. They cannot determine whether a particular fall caused concussion, whether twisting helps, or whether any helmet meets a 5% target. The next missing measurement is synchronized upper-trunk and head motion in a verified head-clear fall.</p>
<footer><a href="Model.html">Equations and sources</a> · <a href="https://github.com/pnathan/rink-safety/tree/main/human">Source and audit files</a> · <a href="https://www.mdpi.com/2076-3417/15/12/6519">Sled</a> · <a href="https://pubmed.ncbi.nlm.nih.gov/28843128/">Falls</a> · <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC8049176/">MRI</a> · <a href="https://www.cdc.gov/traumatic-brain-injury/about/index.html">CDC</a></footer></html>)HTML";
}
