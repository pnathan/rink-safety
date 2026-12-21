Current results are in [ESTIMATOR.md](ESTIMATOR.md). This page documents the earlier contact law.

# Rear fall inventory audit

[Interactive page](Screen.html) · [Input catalog](inventory.json) · [Summary](summary.csv) · [All coupled runs](screen-runs.csv) · [Underlying equations](MODEL.md) · [Validation](Comparison.md)

Download the HTML and open locally. Data are embedded. The Pages build links it from the main atlas. No dates, names or health information about an individual are needed for this comparison.

## Result

The simulations support prioritizing laboratory measurements. They cannot establish a safe helmet, a concussion threshold or an individual risk. Short-term displacement forecasts on mats leave substantial uncertainty in skull angular acceleration and head contact on hardwood.

Of 337 primary entries and 606 additional Virginia Tech records, 910 had usable simulation inputs. These include repeated models, prototypes and concepts. We excluded 31 primary entries and two VT references carried as inventory only. The 604 eligible VT rows reuse group estimates based on the earlier batch mapping. A VT rating is never converted into a stiffness or probability.

All 2,336 articulated falls had body contact first. A separate 5.82 m/s isolated drop tests uninterrupted descent from 1.7272 m. It cannot bound a rotating whole-body impact. None of the modeled closures exceeded nominal stand-off. Actual available liner travel can be much smaller.

Across the 25 skate and scooter records all eight-case min–max intervals have a common intersection from approximately 110 to 137 g. Overlap alone does not establish equal performance. These records lack direct posterior normal calibration. Treat small differences as unresolved. In particular, the Bauer RE-AKT 200 and CCM FL500 are identical inputs in the primary cohort. The RE-AKT 150 variants, 85 and 65 rely on earlier approximate multisite fits. There is no direct rink evidence in those values.

## What the faster tests tell us

The contact law was calibrated only at the lower speed. Outcomes at higher speed were already known, making this a retrospective check. The comparator is the low-speed mean multiplied by the speed ratio. Absolute percentage errors follow.

| Test | Measured g | Model g | Contact law error | Speed scaling error |
|---|---:|---:|---:|---:|
| Bont | 170.40 | 162.22 | 4.8% | 13.7% |
| Skate-Tec 010 | 147.54 | 154.19 | 4.5% | 5.2% |
| Vitesse MIPS | 170.50 | 189.88 | 11.4% | 1.0% |
| Shoei Z-One | 263 | 287.30 | 9.2% | 0.1% |
| Arai GP5 RC | 281 | 306.39 | 9.0% | 0.3% |
| PHPS | 279 | 318.54 | 14.2% | 4.4% |
| TRL membrane prototype | 244 | 294.24 | 20.6% | 10.3% |

Median absolute error is 9.24% versus 4.42%. The comparison mixes two apparatuses and shares a common protocol within each group. It cannot supply a clinical error bar. The contact law overpredicts all four fast flat tests. Do not extrapolate that model to establish motor helmet superiority. The simple baseline does not model body motion or rotation.

Sources include [short-track posterior impacts, Tables 1–2](https://doi.org/10.3390/biomechanics4030034) and [historical TRL linear rear flat impacts](https://sharp.dft.gov.uk/wp-content/themes/sharp2017/pdfs/Motorcyclists-Hemets-and-Visors-Test-Methods-and-New-Technologies-Final-Report.pdf). Source links per row are in inventory.json. A source may document a catalog listing or a different laboratory protocol. See the earlier atlas for details.

## Numerical specification

The seven fitted rows use [impact.hpp](impact.hpp) and [screen.cpp](screen.cpp). Let x denote closure, v the initial closing speed, and K the effective contact coefficient in N/m^1.5. For x positive, force is K x^1.5 max(0,1+1.2 dx/dt / v). Otherwise force is zero. Use semi-implicit Euler with a 1 µs step. The isolated mass m includes the helmet. Ram acceleration of closure is −F(1/m + 1/19.82), with 4.45 kg head and 3.8 and 6.2 m/s inputs. For a drop use 9.80665−F/m. The four flat cases assume a 4.7 kg headform and 1.5 kg helmet at 6 and 9.5 m/s following the archive. Reported stress-test drops use a common 4.45 kg head. Separate fits at mean ±1 reported SD are shown for the ram group. Equal low and high values for flat tests indicate unavailable spread.

For the other 903 rows, use bisection to match the earlier stiff-floor vertical median at 5.82 m/s in the isolated model. The brackets reproduce the archive's lower and upper scenarios. This intentionally collapses geometry, earlier neck coupling, liner, filtering and floor assumptions to one effective response. Matching the earlier output is circular as validation. It may double-count neck and floor contributions once coupled. The earlier cohorts use different assumptions. A generic force law is especially weak for air cushions and shell or slip technologies. No pressure evolution, deployment reliability, relative MIPS motion or product-specific rotational calibration is simulated here.

The full articulated solver uses the central K, helmet mass and assumed stand-off. See [inventory.mjs](inventory.mjs) for mass precedence and thickness defaults. Listed weights may include accessories. Assumed depths are proxies for radial clearance. The same three ram helmets previously used 20 and 30 mm across 24 draws. Here all three use 25 mm and four draws for consistent screening. Use the earlier comparison for their wider sensitivity study.

Each unique triple is solved once for draws 0, 3, 6 and 9 from anatomy.csv, both straight and twisting. The 225 lb articulated body uses the late reflex profile without arm arrest, the nominal wood mode and the primary (24,6,8) neck parameters. The head follows its ellipsoid support shifted down by the added clearance. See [fall.hpp](fall.hpp) and [Comparison.md](Comparison.md). Each column summarizes its own loaded-contact peak. Min–max intervals cover only these eight runs at central K. They omit model-form uncertainty, unknown fit and the spread in K. They are not confidence intervals. The angular peak is particularly sensitive to the assumed interface. No injury classifier is run.

## Reproduction

Use C++20 with OpenMP, GNU Make, MuJoCo 4.2.0 and Node for page assembly. From this directory with the committed tables run

    export MUJOCO=/opt/mujoco
    make inventory-pass

To rebuild only the presentation from frozen results run node render.mjs. For browser tests install Playwright and use CHROME=/path/to/chromium node test-screen.cjs. To re-extract the two frozen input files from an existing atlas build run node inventory.mjs first. The extraction consumes the legacy atlas payload and atlas/new.json. The archive itself has separate historical dependencies. Numerical work in this pass is native C++.

screen.tsv columns in order are key, fit code, grams, assumed millimeters, and three earlier drop g estimates. Codes 1–3 are ram, 4–7 are flat and 0 denotes transfer. Match inventory.json to fits.csv and summary.csv by key. Join screen-runs.csv by profile. Profiles are zero-based and may be shared. The fit check columns are zero placeholders for transferred entries. Excluded records have no numerical row.
