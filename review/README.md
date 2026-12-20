# Rear impact audit

Run in a fresh checkout on Linux, Python 3.12 with g++. Restore the immutable archives once. Keep generated and refitted directories separate from the archive. Start in a clean checkout when changing the solver because the replay and NSW refit cache completed ensembles.

    python restore.py
    python -m pip install -r restored/requirements.txt
    export OPENBLAS_NUM_THREADS=1
    python review/replay.py
    python review/report.py
    python review/refit.py
    python review/compare.py
    for test in neck tests slip; do python review/$test.py > review/$test.txt; done
    python atlas/build.py

For the report alone run python review/build.py using the committed tables. Optional browser check requires Playwright and CHROME set to an executable. Publication stays manual.

audit.csv identifies records by id and physical input ensembles by key. 0–3 indicate drop stiff, drop resilient, pivot stiff, pivot resilient. ESS measures weight concentration only. earlyLarge_pct measures turns above 30 degrees by 20 ms. boundary_pct flags peak lag in the last millisecond. deltaG compares the corrected median to the archived rounded value. Generated pressure_scale_kPa is only a dimensional check and should not be treated as ICP. refit.csv changes only the NSW aliasing defect and compares against ordinary percentile medians. No new lag trajectories are claimed for that sensitivity analysis.

The atlas uses corrected marginal peak quantiles, preserving the frozen calibration for consistency with the warning rates and cross-checks. Historical score outputs are superseded. No per-impact probability is supported.

tests.txt uses every eighth archived draw, stiff drop and pivot, excluding invalid extended baseline runs. neck.txt uses every fourth draw at stiff pivot with common validity. slip.txt uses every second draw at stiff pivot comparing generic friction, travel and tether stiffness (0.115, 11.5 mm, 6 kN/m) against (0.32, 4 mm, 24.5 kN/m). Columns give ratios for peak g, pitch acceleration, lag, then fractions below unity in that order. The velocity residual integrates decimated unfiltered head specific acceleration plus gravity and compares with simulated velocity change. It tests sampling consistency only. The oscillator does not feed back into head motion. See template.html for bibliography, assumptions and limitations.
