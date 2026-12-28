# Rink Safety

Rink Safety studies backward falls and rear head impacts on hardwood. The native models simulate body, neck, and head motion. The static site explains the impact sequence, compares modeled head loads for 943 helmet and headgear records, and publishes the validation results and assumptions. Start with [README.md](README.md) and the [project handoff](handoff.md).

## Repository map

| Path | Purpose |
| --- | --- |
| `cervical/` | Current articulated MuJoCo model, helmet contact and sliding studies, inventory, simulation outputs, and validation |
| `human/` | Earlier articulated human model and reference reports |
| `atlas/site.html`, `atlas/site.css`, `atlas/site.js`, `atlas/simulation.js` | Landing page template, styles, result views, and interactive schematics |
| `site/build.cpp` | C++ builder that assembles the static site from templates and checked-in results |
| `atlas/index.html`, `atlas/published.json`, `site/reports/` | Historical atlas and research snapshots |
| `.github/workflows/pages.yml` | Site build on pull requests to `main` and GitHub Pages deployment from `main` |

## Build and verify

From the repository root, run `make site` with GNU Make and a C++20 compiler. Open `_site/index.html`. The build uses checked-in results and requires no MuJoCo installation. Set `SITE_DIR` to override the output directory. Edit source files and rebuild. Keep `_site/` and `.build/` out of commits. Preserve offline operation and the existing report and download links.

For site changes, run the desktop and mobile smoke tests with Node.js, Playwright, and Chromium.

```sh
CHROME=/path/to/chromium node atlas/site-test.cjs
```

The test defaults to the generated local file. If the browser blocks file URLs, serve `_site/` over HTTP and set `SITE_URL` to the landing page. The suite covers scenario switching, playback, comparison, filtering, validation, and CSV export.

For numerical changes, follow the [cervical setup](cervical/README.md) and [engineering handoff](cervical/HANDOFF.md). The current reproduction uses Linux x86-64, C++20, GCC with OpenMP, GNU Make, and MuJoCo 4.2.0. Set `MUJOCO` to the installation root. Use a separate worktree for solver runs because the targets overwrite checked-in tables. Run `make -C cervical rotation-pass` with the existing normal contact fits. If normal contact or its inputs change, run `make -C cervical inventory-pass` first. Rebuild the site and check the output against the regression checks in [handoff.md](handoff.md).

## Data and code conventions

- Keep native numerical work in C++. Document equations, units, parameter sources, and checks alongside changes. The frontend uses plain HTML, CSS, and JavaScript. Keep scenario selection synchronized between the simulator and helmet results.
- Join inventory records to their summaries by `key`. Several named records can share a mechanical profile. Match fixed and sliding runs by profile, anatomy draw, twist, and timestep. Use 20 µs runs for primary comparisons and 10 µs runs for refinement checks.
- Label the straight and twisting results as individual draw-1 hardwood runs. Label the sliding comparison as medians from eight matched falls per profile and the 12 mm interface as hypothetical. Keep the isolated head drop separate from the coupled body model. Its published comparison reports linear peaks only.
- Distinguish direct rear linear fits, transferred estimates, and hypothetical adult-load cases. Exclude the hypothetical cases from adult equipment rankings and relative comparisons. Preserve the uncovered-rear case as the explicitly modeled reference for straight and twisting comparisons.
- Keep the public atlas and earlier reports as historical snapshots. See the [atlas data notes](atlas/README.md) for their provenance.

## Research claims

The model estimates head loading under specified conditions. The schematics illustrate contact order and force directions independently of the solver's trajectories and time scale. Report linear acceleration, angular acceleration, and angular speed separately, with units and the scenario. Treat parameter ranges as variation across the selected inputs.

The model failed to reproduce helmet ordering on held-out oblique impacts, and the historical clinical rankings were withdrawn. The ±5% engineering target measures error against a laboratory peak. Avoid using it as an injury probability or using modeled peaks to declare a safe helmet, safe impact threshold, or certification. Describe a safety envelope in terms of the conditions and head responses that would need independent validation. See the [estimator audit](cervical/ESTIMATOR.md) and [descent validation](cervical/Comparison.md).
