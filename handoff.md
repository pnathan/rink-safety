# Rink Safety — project handoff

**Start here.** The current model can help choose which helmets and impact conditions to test next. It cannot establish a concussion probability, identify a safe helmet, or demonstrate ±5% total prediction error.

The next engineering question is why the modeled sliding interface reduces peak angular acceleration in many trials while almost never reducing peak angular speed. Reproduce that result before changing the contact law.

## What the current release contains

Baseline commit `a35c5e60`. The [engineering notes](cervical/HANDOFF.md) cover the equations, assumptions and experiments. The [estimator audit](cervical/ESTIMATOR.md) compares contact laws. The [fall validation report](cervical/Comparison.md) describes the 12 motion-capture trials.

- **Articulated fall.** A 225 lb body falls backward onto modeled hardwood without arm arrest. Body contact preceded helmet contact in all 2,336 primary pairs. The torso can alter the head trajectory.
- **Uninterrupted drop.** A separate isolated head falls 1.7272 m and reaches 5.82 m/s. It has no neck or torso coupling. Do not treat this as a whole-body worst-case bound.
- **Coverage.** Every one of the 943 catalog records received independent straight and twisting runs on draw 1. Seven have direct posterior linear fits. Another 903 use transferred estimates. Those 910 records share 292 mechanical profiles. The remaining 33 are hypothetical adult loads, including youth gear, partial coverage and an uncovered rear. Exclude these 33 from adult equipment comparisons.
- **Uncertainty.** The ±5% engineering target measures prediction error against a laboratory peak. The separate clinical goal of less than 5% concussion risk remains unquantified. Scenario ranges describe variation across inputs, not confidence intervals.

## Rebuild from a clean checkout

The site can be assembled from committed results without rerunning the simulation. Use Python 3.12 for the legacy archive and Node 20+ for the current site. From the repository root run

```sh
python restore.py
python atlas/build.py
node --check atlas/site.js
python -m http.server --directory _site 8080
```

Open [the local site](http://localhost:8080/). With Playwright installed, run `CHROME=/path/to/chromium node atlas/site-test.cjs`. The smoke test exercises mobile and desktop layouts, comparison, search, the validation table and the 943-row CSV export.

For numerical work use Linux x86-64, C++20, GCC with OpenMP, GNU Make and MuJoCo 4.2.0. Use a fresh worktree because these commands overwrite generated tables.

```sh
export MUJOCO=/opt/mujoco
make -C cervical rotation-pass
node atlas/site.mjs
git diff --stat
```

This uses the committed normal fits. If changing normal contact or its inputs, first run `make -C cervical inventory-pass`, then rerun the commands above. Keep new numerical code in C++. Document equations, units, parameter sources and tests alongside implementation changes.

## Find a result

| Question | File or join |
|---|---|
| Which source and model? | [Inventory](cervical/inventory.json) joined by `key` to [rotation summary](cervical/rotation-summary.csv) |
| What was simulated individually? | [Record runs](cervical/records.csv), draw 1, straight and twisting |
| How does sliding change a matched fall? | [Fixed](cervical/rotation-fixed.csv) and [sliding](cervical/rotation-slip.csv) joined by profile, draw, twist and timestep. Use 20 µs for primary results and 10 µs for refinement |
| Which checks failed? | [Angular checks](cervical/angular-check.csv) and [linear checks](cervical/bench-audit.csv) |
| Where is the solver? | [Body and contact](cervical/fall.hpp), [neck](cervical/chain.hpp), [interface](cervical/shear.hpp), [study driver](cervical/rotation.cpp) |

## Regression checks and next work

1. Confirm 943 summary rows, 2,414 record runs, and 2,360 rows in each interface file, excluding headers. The 48 refinement comparisons should reproduce maximum changes of about 0.33% in linear acceleration, 1.63% in angular acceleration and 0.12% in angular speed.
2. Reproduce the paired median changes of −2.52% in peak angular acceleration and +2.01% in peak angular speed. Only one pair reduced both. The assumed 12 mm layer is a sensitivity experiment. No commercial slip system was measured by this calculation.
3. Instrument the first contact interval. Save vector angular velocity before contact, signed normal and shear moments, neck moment, angular impulse, travel exhaustion time and rebound. Compare absolute peak speed with change in angular velocity. Check angular momentum balance about the head center of mass in a common inertial frame.
4. Validate against time histories from a rear-impact rig with measured floor compliance, head and T1 kinematics, and shell displacement. Hold out a speed and site. Report per-case error and the fraction within ±5%. Current rear linear checks pass 6/9. Simple angular speed scaling passes 1/3 and angular acceleration scaling passes 0/3. Those angular checks do not validate the new interface.
5. Keep clinical inference separate until an applicable outcome dataset supports it. Do not infer a product ranking from small differences between shared proxies.

## Delivery

The [Pages workflow](.github/workflows/pages.yml) builds the site on matching pushes. Changes confined to the solver or this document do not trigger that workflow. Use a manual run with Publish disabled to verify the build. Publication is a separate manual action. Review public visibility and source redistribution before enabling it.
