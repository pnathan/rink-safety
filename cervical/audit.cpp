// Build a human-readable report from the frozen CSV files. Analysis is separate
// from time integration so report edits do not change calibration or sampling.
#include "neck.hpp"
#include <functional>
#include <iomanip>
#include <map>
#include <sstream>
#include <string>
using Row = map<string, double>;
using Data = vector<Row>;
Data load(const string &name, size_t expected) {
  ifstream f(name);
  string line, key;
  getline(f, line);
  istringstream header(line);
  vector<string> keys;
  while (getline(header, key, ','))
    keys.push_back(key);
  Data data;
  while (getline(f, line)) {
    Row r;
    istringstream fields(line);
    for (const auto &label : keys) {
      string field;
      check(bool(getline(fields, field, ',')), "incomplete row");
      double value = stod(field);
      check(isfinite(value), "non-finite output");
      r[label] = value;
    }
    data.push_back(r);
  }
  check(data.size() == expected, "unexpected row count");
  return data;
}
double quantile(vector<double> v, double p = .5) {
  check(v.size() > 0, "empty group");
  sort(v.begin(), v.end());
  double q = (v.size() - 1) * p;
  size_t j = size_t(q);
  return lerp(v[j], v[min(j + 1, v.size() - 1)], q - j);
}
string band(const vector<double> &x) {
  ostringstream s;
  s << fixed << setprecision(2) << quantile(x) << "<small>" << quantile(x, .05)
    << " – " << quantile(x, .95) << "</small>";
  return s.str();
}
// Overlay the two model generations. Mark only the few chart estimates
// actually available. Never invent a continuous volunteer trajectory.
string graph(Data &a, Data &single, bool acceleration) {
  ostringstream s;
  s << "<svg viewBox='0 0 680 242' role='img' aria-label='"
    << (acceleration ? "Head angular acceleration"
                     : "Head extension relative to T1")
    << " over 300 milliseconds'>";
  auto y = [&](double value) {
    return acceleration ? 103 - .41 * value : 35 - 2.8 * value;
  };
  for (int x = 0; x <= 300; x += 50)
    s << "<text text-anchor='middle' x='" << 56 + 2 * x << "' y='222'>" << x
      << "</text>";
  s << "<text x='320' y='240'>Time (ms)</text>";
  for (int j = 0; j < 4; j++) {
    int v = acceleration ? 100 - j * 100 : -20 * j;
    s << "<path stroke='#c7d9d7' d='M52 " << y(v) << "h606'/><text x='4' y='"
      << y(v) + 4 << "'>" << v << "</text>";
  }
  if (!acceleration) {
    s << "<rect x='646' y='" << y(-50)
      << "' width='20' height='28' fill='#ffcf76'/>";
    for (int time : {200, 250})
      s << "<circle cx='" << time * 2 + 56 << "' cy='"
        << y(time == 200 ? -35 : -50) << "' r='5' fill='#9d510b'/>";
  }
  for (int mode : {-1, 0}) {
    s << "<polyline fill='none' stroke-width='2.4' stroke='"
      << (mode < 0 ? "#8563a5" : "#00766e") << "' points='";
    for (auto &r : mode < 0 ? single : a)
      if (mode < 0 || r.at("case") == mode)
        s << 56 + 2 * r.at("ms") << ","
          << y(r.at(acceleration ? "alpha_rad_s2" : "relative_deg")) << " ";
    s << "'/>";
  }
  return s.str() + "</svg>";
}
int main() {
  ofstream old("single.csv");
  old << "ms,relative_deg,alpha_rad_s2,dx_m,dz_m\n";
  auto baseline = sled(8, 1.4, .15, &old);
  old.close();
  check(abs(baseline[2].relative + 28.5192) < .001, "archived fit");
  auto data = load("runs.csv", 1152),
       local = load("unrestricted/runs.csv", 1152),
       trace = load("sled.csv", 2408), single = load("single.csv", 301),
       tests = load("checks.csv", 192);
  ofstream f("Cervical.html");
  ifstream input("intro.html");
  f << input.rdbuf() << fixed << setprecision(2);
  f << "<h3>Head rotation relative to T1 (degrees)</h3>"
    << graph(trace, single, false)
    << "<p>Orange dots are rounded targets read from a chart. The yellow "
       "marker is the approximate 300 ms comparison interval. Negative angles "
       "indicate extension.</p><h3>Head angular acceleration (rad/s²)</h3>"
    << graph(trace, single, true)
    << "<p>The acceleration curves are simulations. The published displacement "
       "plots do not provide matching raw accelerometer histories.</p>";
  f << "<div><table><tr><th>Replay<th>200 ms<th>250 ms<th>300 ms<th>Minimum "
       "α<th>Maximum α<th>Final x / z mm";
  const char *names[] = {
      "One pivot",          "Segmented",           "Half step",
      "8° initial flexion", "16° initial flexion", "Alternate input",
      "Wider fit",          "Wider + alternate",   "Cross-study input"};
  for (int m = -1; m <= 7; m++) {
    auto &t = m < 0 ? single : trace;
    int i = max(0, m) * 301;
    f << "<tr><td>" << names[m + 1];
    for (int j : {200, 250, 300})
      f << "<td>" << -t[i + j].at("relative_deg") << "°";
    double low = 0, high = 0;
    int tl = 0, th = 0;
    for (int j = 0; j <= 300; j++) {
      double alpha = t[i + j].at("alpha_rad_s2");
      if (alpha < low) {
        low = alpha;
        tl = j;
      }
      if (alpha > high) {
        high = alpha;
        th = j;
      }
    }
    f << "<td>" << round(low) << " @ " << tl << "<td>" << round(high) << " @ "
      << th << "<td>" << round(1000 * t[i + 300].at("dx_m")) << " / "
      << round(1000 * t[i + 300].at("dz_m"));
  }
  f << "</table></div><p>Table angles give extension magnitudes. Acceleration "
       "extrema are in rad/s² with timing in ms. Position is relative to the "
       "initial head center in the reconstruction frame. The cross-study row "
       "uses a different base motion and is excluded from the primary "
       "comparison.</p>";
  int clear = 0, clearWood = 0, above = 0, limit = 0, flag = 0, unflag = 0,
      late = 0;
  for (size_t i = 0; i < data.size(); i++) {
    auto &r = data[i];
    for (string k : {"draw", "surface", "drive", "recess", "twist"})
      check(r.at(k) == local[i].at(k), "pairing");
    if (r.at("recess")) {
      check(r.at("force_N") == 0 && r.at("head_s") < 0, "recess integrity");
      above += r.at("formal_peak") > .053;
      limit += r.at("limit_s") >= 0;
      flag += r.at("angle_rad") > pi / 2;
      unflag += local[i].at("angle_rad") > pi / 2;
      late += r.at("peak_s") > r.at("body_s");
    } else if (r.at("head_s") < 0) {
      clear++;
      clearWood += r.at("surface") == 1;
    }
  }
  f << "<h2>What happens in a fall?</h2><p>Of 576 ordinary runs, " << clear
    << " cleared the floor, including " << clearWood
    << " of 192 on hardwood. In the matching 576 virtual recess runs there was "
       "no force on the head from the floor. The modeled strain peak came "
       "after body contact in "
    << late << ". In " << above
    << " it exceeded the highest mild MRI strain used for comparison. That is "
       "a warning about extrapolation, never a concussion threshold.</p>";
  f << "<section>Of 576 recessed falls, " << limit
    << " reached the assumed whole-neck resistance region. With only local "
       "joint resistance, "
    << unflag
    << " passed 90° total bending. Adding whole-neck resistance changed that "
       "count to "
    << flag
    << ". The resistance is an assumption. These results cannot identify "
       "injury severity.</section>";
  cout << clear << " " << clearWood << " " << above << " " << limit << " "
       << flag << " " << unflag << " " << late << endl;
  for (int surface : {1, 0, 2}) {
    f << "<details " << (surface == 1 ? "open" : "") << "><summary>"
      << array<string, 3>{"Concrete", "Hardwood", "Gym mat"}[surface]
      << "</summary><div><table><tr><th>Response<th>Head clear<th>Impact "
         "m/s<th>Recess rad/s<th>Opposing bends ms<th>Resistance";
    for (int drive = 0; drive < 4; drive++)
      for (int twist = 0; twist < 2; twist++) {
        vector<double> speed, rotation, opposed;
        int count = 0;
        for (auto &r : data)
          if (r.at("surface") == surface && r.at("twist") == twist &&
              r.at("drive") == drive) {
            if (r.at("recess")) {
              rotation.push_back(r.at("omega"));
              opposed.push_back(r.at("opposed_ms"));
              count += r.at("limit_s") >= 0;
            } else if (r.at("head_s") >= 0)
              speed.push_back(r.at("speed"));
          }
        f << "<tr><td>"
          << array<string, 4>{"Late", "Moderate", "Stronger", "Prepared"}[drive]
          << (twist ? " · twist" : " · straight") << "<td>" << 24 - speed.size()
          << "/24<td>" << (speed.empty() ? "—" : band(speed)) << "<td>"
          << band(rotation) << "<td>" << band(opposed) << "<td>" << count
          << "/24";
      }
    f << "</table></div></details>";
  }
  vector<double> half, wide;
  for (auto &r : tests) {
    double delta = 100 * abs(r.at("changed") / r.at("base") - 1);
    if (r.at("test") == 0)
      half.push_back(delta);
    if (r.at("test") == 1)
      wide.push_back(delta);
  }
  f << "<p>Paired hardwood checks changed the peak tissue output by a median "
       "absolute "
    << quantile(half) << "% when halving the step and " << quantile(wide)
    << "% with the wider neck fit. These are simulation sensitivities.</p>";
  ifstream end("notes.html");
  f << end.rdbuf();
}
