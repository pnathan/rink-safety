# Rink Explorer • posterior impact study

Open Rink-Explorer.html locally in a modern browser. The file contains the data and works offline. Individual record links go to NSW. The DATA and CODE below describe a sensitivity study, not certified helmet performance or a clinical estimator.

## Rebuild

Linux, Python 3.10+, g++, NumPy and SciPy. Run in an extracted copy. Model builds core.so locally. No downloads are needed once dependencies are installed.

    python -m pip install numpy scipy
    OPENBLAS_NUM_THREADS=1 python model.py
    python build.py
    python verify.py > verification.txt

The solver caches individual records in runs/. Remove or rename that directory before changing code or inputs. Running model.py from a clean copy regenerates all records, plus draws/ for adult skate-category products. No proprietary CAD or identification of private product materials is claimed.

## Files

* catalog.json is the normalized data snapshot. Every record has a source URL. pts indices 0–10 correspond to coverage, retention, low, angular, concentrated load, high, high consistency, low consistency, stability, standard and standard consistency. Maxima are 6,6,12,32,8,12,2,2,6,12,2. A modifier flag is copied from the source. A reported total can differ from the sum. Hovering near a cutoff makes rounding important. Overall points and stars have no role in fitting physical properties.
* results.csv has all adult scenario summaries and child inventory rows. The HTML provides the separate child lab fits. draws/*.npz contains the raw numerical draws for adult skate profiles. Load with numpy.load(path)['cases']. Shape is [8 scenarios, 192 draws, 11 outputs]. Cases 0/1 are the 68-inch free drop, 2/3 add a 2 m/s glide, 4/5 are the rotating fall, and 6/7 disable the neck on the vertical drop. Even indices use stiff support. Odd indices use resilient support. Draws are paired across scenarios within a product. They are not paired specimens across products.
* In order, the 11 output channels are filtered peak specific acceleration in g, peak absolute filtered pitch acceleration in rad/s², peak absolute pitch speed in rad/s, liner compression fraction, pad compression fraction, absolute pitch excursion in degrees, raw peak deck load in kN, raw peak net normal head load in kN, summed time with deck force above 100 N in ms, filtered peak resultant head load in kN and normal impulse in N·s. Raw loads can include local ringing. Use the filtered head load for a comparison with head kinematics. Reject draws with either compression fraction ≥1 or nonfinite values before computing the displayed percentiles. Flagged pitch >30° and liner compression >80% remain visible. Extreme trajectories beyond the model's valid range can bias estimates.
* model.py defines the cases, prior ranges, quasi-random samples and weighting rules. rink.py wraps the numerical kernel and retains the previous study's generic standalone scenarios. Use model.py as the entry point. mechanics.cpp contains the SI equations. fit.py recovers the approximate low-speed neck fit using a pooled sample of three speed-skating helmet models. The fitted neck spring reached the lower bound. The effective neck parameters are poorly identified. bench.csv compares independent 6.2 m/s posterior data against extrapolation from 3.8 m/s, across assumed liner depths. It is not a table of NSW results.
* verification.txt records accuracy checks. A median fitting residual is an in-sample result. The low/high compatibility check uses a different test speed and bounds the unknown kerb contribution to [0,12]. Under equal flat and kerb weighting, a simulated flat score F permits a mixed score in [F/2,F/2+6]. We compare the published score with that interval, allowing 0.051 points for rounding. A conflict can reflect a poor model, site differences, saturation, or nonlinear scoring. Passing is weak evidence only. The high-speed alternative in the HTML reweights an existing ensemble by exp(−distance²/2) where distance is in points outside this interval. It is a sensitivity test, not independent validation.
* test_ui.py is optional. It requires Playwright and a Chromium executable at the configured path.

## Interpretation

No known minimum force reliably separates concussive from nonconcussive impacts. The HTML compares a model percentile interval with reported group means and spreads. These are descriptive references with different statistical meanings, never risk percentiles. A ratio to a mean is not a factor of safety. Do not apply football risk equations directly to rink impacts.

The normal contact model is a serial stack. An effective deck mode loads the outer shell, a growing parabolic contact patch compresses a hysteretic liner, and a nonlinear pad with a stiff end stop loads the head. The neck exerts a normal force at 75 mm offset, with a rotational spring and damper. The remaining body mass receives the opposite axial force. A single head pitch degree of freedom couples to helmet rotation through friction and a travel-limited shear spring. Tangential translation is shared. The rigid tipping phase ends at contact. The rest of the body is free to continue through the mathematical floor. This last assumption can drive nonphysical late motion. Inspect the isolated-head alternative. Neither simulation bounds actual neck coupling. No explicit brain tissue, chin strap failure, head roll, helmet displacement off the rear rim, shell fracture, anatomical articulation or accelerometer validation on a real rink is modeled.

The head starts 1.7272 m of travel above first contact for the drop case. This deliberately severe distance differs from taking a person's standing height and subtracting shell radius. The pivot case uses 1.7272 m as an effective skate-to-head radius, with normalized COM and inertia assumptions described in the HTML. Skates, bend angles and head geometry can change both speed and direction. Neither is an absolute worst case. The driver's body mass does not multiply the head force directly. The code takes a 4.1–5.1 kg head from the 102.06 kg body mass and loads it through the neck.

## Data and references

* Transport for NSW Helmet STAR. Original test and scoring protocol links are in the HTML. The records represent Australian-market variants. Confirm local fit, certification and revision before relying on any product name. A helmet in the NSW skateboard category is not thereby certified to ASTM F1492. The angular proxy uses a one-dimensional approximation to a three-dimensional test.
* https://www.helmetstar.com.au/website-page/testing-explained
* https://www.helmetstar.com.au/website-page/ratings-explained
* https://www.mdpi.com/2673-7078/4/3/34 — short-track posterior impact benchmark.
* https://www.jstage.jst.go.jp/article/indhealth/45/3/45_3_462/_article — dummy backward fall kinematics.
* https://pmc.ncbi.nlm.nih.gov/articles/PMC8452122/ — reconstructed bicycle crashes. We use reported Results values, including 18.5 ± 7.0 rad/s. The discussion also quotes a different spread. Outcomes were not confirmed by medical records.
* https://pubmed.ncbi.nlm.nih.gov/22012081/ — football context only.
* https://pmc.ncbi.nlm.nih.gov/articles/PMC6928098/ and https://pubmed.ncbi.nlm.nih.gov/26902784/ — context for EPS variability and component dimensions.

## Best next test

Obtain exact local revisions of shortlisted helmets. Have a helmet lab test fresh specimens on a representative rink panel at 5.82 and 6.60 m/s with adjustable tangential speed. Record six-axis head motion, deck deflection, impulse, rear fit and liner crush. Test centered and offset impacts over and between supports, with both guided and biofidelic neck setups. Reserve fresh specimens and different floor locations for a blind validation set. Do not stage falls with people.
