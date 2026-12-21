# Rink Safety | Engineering handoff

## Decision and scope

The model supports selecting tests for a rear fall. No model here establishes a safe helmet, a concussion probability or a certification for roller skating. A 5% relative error on a lab peak and a 5% probability of injury are distinct quantities. The former is a target, and the latter remains unidentified.

Start with the [results site](index.html) in the Pages build. In the repository use the cervical directory. The current numerical entry points are rotation.cpp, records.cpp, angular-check.cpp and rotation-report.cpp. Read ESTIMATOR.md for the normal law, Comparison.md for empirical descent tests and MODEL.md plus BASE.md for the body, tissue observer and contact definitions.

## What changed

The earlier 910 entries map to 292 unique combinations of mass, effective normal stiffness and clearance. The paired study uses each combination once per condition. It includes four matched release and anatomy draws (0, 3, 6, 9), with and without twisting, each with fixed and sliding contact. That is 4,672 primary integrations. Another 48 runs halve the timestep for the three rear ram profiles. Each of the 943 records also has two independently integrated fixed-interface runs on draw 1, one straight and one twisting. Repeated inputs necessarily tie. The extra 33 records also have the full 16-case matrix each. Total new integrations are 7,134. These are numerical cases, not independent people or laboratory replicates.

The primary population is a 225 lb body with a late neck response and no arm arrest. Its torso can contact the floor before the skull. In the 2,336 primary pairs the body landed first in both conditions. The isolated 1.7272 m drop at 5.82 m/s is a different, uninterrupted stress test without torso or neck forces. No angular result is inferred from the isolated vertical speed alone.

## Rotational equations

Let r be the support point relative to skull center of mass, n the upward normal, N the nonnegative normal load, V the center velocity and ω angular velocity. Resolve the tangential contact velocity

    u = (I − nnᵀ)(V + ω × r),   s = ‖u‖.

The fixed interface uses the earlier regularized Coulomb relation. For nonzero s the vector force and moment are

    f(µ,v) = µ v / sqrt(v² + 0.03²)
    T = −N f(µ_outer,s−w) u/s
    τ = r × (N n + T)

Here w is internal slip speed in m/s. At s = 0 tangential load is zero. The force is applied at the contact point with mj_applyFT. MuJoCo resolves angular momentum, the neck, body inertia and simultaneous contacts. Do not add τ a second time. The two moment magnitudes in the CSV are separate maxima and cannot be summed to obtain peak net torque.

In the sliding scenario use cumulative path length L and assume 12 mm available stroke D. Until exhausted, choose w between zero and s by 28 bisections to equate f(µ_inner,w) and f(µ_outer,s−w). Set µ_inner = 0.08 + 0.72 max(0,1−(D−L)/0.002). Cap w by remaining travel divided by step duration. Then advance L by w times step duration. After exhaustion w is zero and the stop carries the residual force. Outer friction varies with the anatomy draw. The work column integrates the nonnegative loss −T·u in joules. All quantities use SI internally.

This approximates two dissipative interfaces in series with collinear instantaneous slip. It has no independently rotating shell, elastic return, changing liner alignment or directional travel reset. Helmet inertia remains lumped with the skull. The travel budget follows accumulated distance even through reversals. A 12 mm scenario falls within the 10–15 mm example discussed in [DiGiacomo et al.](https://doi.org/10.1007/s10439-021-02723-0). Neither that dimension nor the friction law is known for each product. This cannot measure a MIPS effect. Cervical pitch is segmented. Lateral and axial motion remain simplified.

Peak angular speed is the absolute resultant sampled before each loaded step. Angular acceleration is the resultant from MuJoCo spatial acceleration during loading. Both are unfiltered maxima across loaded intervals. Existing rotation at first contact contributes to angular speed. Neither is a change in angular velocity. The observer in tissue.hpp is outside its calibrated range for severe impacts and is excluded from this decision.

## What to trust

- Across the 2,336 profile pairs, median signed relative changes from allowing travel were −2.52% for peak angular acceleration and +2.01% for peak angular speed. Acceleration fell in 1,378 pairs, speed in four, and both in one. These compare peak values, not changes at a common time. The unusually consistent sign of the speed change merits investigation of initial spin, neck recoil, stroke exhaustion and the contact window. It is not evidence that a marketed technology causes harm.
- Maximum relative changes on halving the step for 48 cases were 0.33% linear acceleration, 1.63% angular acceleration and 0.12% angular speed. Numerical convergence does not bound physical error.
- In nine posterior speed-transfer checks, six linear peaks were within ±5%. The median absolute error was 2.84% but the worst was 13.68%. For the three posterior ram pairs, scaling angular speed and angular acceleration with incident speed passed one and zero respectively. The alternative fixed angular excursion assumption scales acceleration with speed squared and passed one. The observations come from [Tables 1 and 2](https://doi.org/10.3390/biomechanics4030034) and [TRL Figures 9.3 and 9.4](https://www.trl.co.uk/uploads/trl/documents/PPR186.pdf). Additional snow checks use approximate chart readings in research/transfer.csv.
- Angular checks test transfer of low-speed peaks to faster tests. They do not replay the new shear law on an instrumented ram or validate its coefficients. The model has no demonstrated ±5% total error. The earlier short-horizon motion checks used helmet markers and mats, not hard-floor angular traces.
- Sample extrema are sensitivity ranges. The 903 transferred entries include class proxies and earlier model output reused as calibration. Programmatic sorting is not a clinical ranking.

## Additional records

supplement.tsv stores key, group, mass g, assumed clearance mm and stiffness N/m. For 23 NSW youth entries only listed mass was taken from the older catalog. A further youth entry assumes 400 g. Youth scenarios assume 22 mm and 450 kN/m under adult loading. An unidentified team supplier uses 1,300 g, 35 mm and 450 kN/m. The seven soft or partial protective designs assume a generic 250 g, 12 mm, 240 kN/m pad at the contact site. All seven exhaust this nominal thickness. They should not be ranked. For supplemental pads, once closure exceeds thickness the bare-head law acts in parallel on the excess displacement. The fencing mask has no assumed rear protection, so both scenarios reduce to bare contact. These stand-ins imply neither physical fit nor actual material properties. The adult comparison excludes all 33.

## Reproduce and audit

From the repository root, generate the site with the pinned CSVs. The older archive builder uses Python 3.12 for extraction and page assembly. The new solver and numeric summaries are C++20. Node 20+ assembles the current website.

    python restore.py
    python atlas/build.py
    node --check atlas/site.js
    python -m http.server --directory _site 8080

The full compiled site is portable. Extract the entire delivery ZIP before opening index.html. For a UI smoke test install Playwright and set CHROME to the local Chromium executable, then run node atlas/site-test.cjs. The GitHub Pages workflow builds on atlas pushes. Public deployment requires a separate manual dispatch with Publish enabled and Pages configured. Review source redistribution and visibility before publishing.

To rerun the current experiment use Linux x86-64, GNU Make, GCC with OpenMP and MuJoCo 4.2.0. Use a clean working copy since outputs are overwritten.

    cd cervical
    export MUJOCO=/opt/mujoco
    make rotation-pass
    cd ..
    node atlas/site.mjs

The committed plateau/fits.csv and screen.tsv are required. To regenerate normal fits, run make inventory-pass first from cervical. Then regenerate the rotation outputs. The site assembly script checks joins and fixed-interface agreement. For the handoff HTML use pandoc cervical/HANDOFF.md -s --metadata title='Rink Safety' -o cervical/handoff.html. The older archive remains at archive.html in the build.

Join inventory.json to rotation-summary.csv and records.csv by key. In records.csv draw 1 marks the two fresh integrations. Other draws cover the supplemental records only. For standard profiles join rotation-fixed.csv and rotation-slip.csv by profile, draw, twist and dt_us. Use 20 µs for primary rows and 10 µs only for refinement. Profile values of −1 denote supplemental cases. Column names specify units except alpha (rad/s²), omega (rad/s) and g (multiples of standard gravity). Overruns count assumed thickness exceedances across 16 paired cases.

## Recommended next experiment

Instrument an adult headform and T1 on a documented hardwood assembly. Start with Skate-Tec 010, Bont and Vitesse to bridge the posterior ram data. Add an activity-appropriate skate helmet with verified fit as a control. Record synchronized three-axis angular velocity, linear acceleration, contact forces, high-speed shell motion, inner displacement and onset of bottoming. Vary incoming spin and obliquity independently. Use fresh specimens for each destructive test. Record size, mass, conditioning, repeat variation, sensor axes, sample rate and filter conventions. Keep one speed, specimen group and site out of calibration. Check pulse histories, angular impulse and maxima. Report signed biases, absolute errors and coverage within ±5% separately. Do not claim total-error compliance based on median error alone.
