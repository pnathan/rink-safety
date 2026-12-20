# Rear impact atlas

Run from the checkout root. Restore once into an empty destination with Python 3.12. The static build is standard library only.

    python restore.py
    python atlas/build.py
    python -m http.server --directory _site 8080

The only Pages payload is _site/index.html. It works offline. Historical clinical scores never enter the generated page. Per-model sources, negative checks and model assumptions are intentionally visible. The repository can remain private. Check Pages eligibility and public visibility before publishing.

## Deployment

Use Settings → Pages → GitHub Actions as source. The Rink research pages workflow builds on relevant pushes. Use Actions → Rink research pages → Run workflow on main with Publish enabled to deploy. An unchecked run only builds the artifact. The workflow does not upload the entire repository or historical reports. The HTML includes measurement summaries and derived simulations. Review sharing permissions before releasing them.

## Reproduce physics and diagnostics

Use Linux, g++ and the pinned requirements in the repository root. From a clean checkout after restoration, run

    python -m pip install -r requirements.txt
    export OPENBLAS_NUM_THREADS=1
    python atlas/sim.py --step
    python atlas/sim.py
    python atlas/check.py
    python atlas/build.py

Optional browser test requires Playwright plus Chromium. Set CHROME to its executable or install the Playwright-managed binary. Run python atlas/browser_test.py. The browser test exercises filtering, pinning, switching conditions, CSV downloads, all 49 inventory groups and the validation chart at two viewport widths.

The archive freezes older results. See START.md and the original module documentation for regeneration. These calculations are not a continuous leaderboard. Different evidence types and versions have different assumptions. Repeated architectures and close variants inflate entry counts.

## Cohort extension

catalog.json holds names, source links, listed masses in grams (0 means unavailable), material notes and evidence. A listed weight may include a cage, accessories or another size. STAR scores are retained only for context. The activity crosswalk is based on the CPSC guide linked from the page. Product selection is a purposive sample of tested or recognizable designs. It is not based on audited sales. Youth-only and non-shell headgear are excluded from the adult model. There is no claim of an exhaustive world inventory.

sim.py uses deterministic Sobol draws. Each of 36 combinations of family, listed mass, slip assumption and SHARP test requirement is solved once per version. The 65 modeled new entries reuse those results, including indistinguishable polo helmets. Each combination has 256 draws per fall and floor. Source-specific details that cannot be converted to material parameters remain descriptive. No class range is a measured specification. Drop and pivot arrays alternate stiff then resilient. Each case contains quantile triples for peak g, pitch acceleration in rad/s², angular speed in rad/s and deck load in kN, then percentages excluded, near the numerical stop, over 30 degrees and under load at 40 ms.

step.json preserves the discontinuous allocation in rank/mechanics.cpp. For new.json the in-memory build caps the moving backing mass at 40 g or 16% of total mass, whichever is lower. This fixes a step discontinuity but the cap is uncalibrated. The code explicitly asserts that the source substitution matches. Neither change applies to the frozen archive. Every SHARP check stores valid count, count within the assumed green interval and the median valid g. We interpret rear image alt code 5 as the highest band. No conversion to a point acceleration or injury risk. All 16 reported codes are identical at each speed, so they cannot validate ordering. The 8.5 m/s disagreement is a reason to withhold ranking.

## Angular validation

check.py uses angularBefore from nsw/model.py, before weighting with angular points. Its earlier implementation is a simplified moving-plate surrogate, not a faithful three-axis reproduction of both NSW sites. NSW standard points influence the selected liner, so only the angular response is withheld. The angular score is bounded at 32, producing ties. The full-face median is constant and no rank correlation can be computed. Confidence limits are percentile bootstraps over records with 3000 resamples, seed 709. Related builds may not be independent. The baseline for each row is the median of the other measured scores in the displayed cohort. Validation does not carry over to a different solver or endpoint automatically.

The archived historical screen used a mixture of assumptions. Do not use its percentages as clinical estimates. Mechanical measurements, simulation results and certification for a particular activity are separate questions.
