# One unbroken fall • engineering sensitivity study, edition 3

Open Single-impact.html offline. Its default is the higher-speed pivot on stiff hardwood with delayed torso contact. The first chart is simulated. Only the table at the very top and the explicitly attributed reference data are laboratory observations. This is a comparative study of mechanisms. It cannot authorize skating, certify a helmet, estimate the probability of concussion or establish an adequate safety factor for an individual.

## Rebuild

Linux, g++, Python 3.10+, NumPy and SciPy. Use a fresh directory or rename runs/ before changing inputs. one.py skips existing records. The optional test needs Playwright and a local Chromium executable.

    python -m pip install numpy scipy
    OPENBLAS_NUM_THREADS=1 python one.py
    OPENBLAS_NUM_THREADS=1 python diagnostics.py > checks.txt
    python report.py
    CHROME=/path/to/chromium python testui.py

Use one.py as the entry point. rink.py is a compatibility wrapper with older study utilities. Do not use the old standalone study to reproduce these results. Soft.cpp (lowercase filename) is a diagnostic copy of mechanics.cpp with both high-compression stiffnesses divided by five. Executables are compiled locally.

## Result map

catalog.py lists profiles, measurements and URLs. Records 00–10 are Folksam 2025 cycle tests, 11–24 Folksam 2019 ski tests, 25–27 a snow oblique study, 28–30 speed skating, 31–35 ice hockey, 36–43 other shells, 44–48 gas concepts and a historical device, 49–52 snow/bike crossover models, 53–55 single-use foam concepts and 56–59 the Imperial College comparison. 36 have numerical laboratory anchors, including 44. The other 24 share architecture assumptions, not independent measurements. Rankings and star values never set physical parameters. The snow and hockey profiles alone do not imply suitability for roller skating.

scenarios.csv includes the 720 sets of summary statistics. In runs/NN.npz, results has shape (12,256,11). For case index k, use 6 × approach + 3 × floor + body. Approach 0 = free drop and 1 = pivot. Floor 0 = stiff, 1 = resilient. Body 0 = unsupported, 1 = detached, 2 = delayed. Head velocity is fixed at contact even for extended cushions, to avoid confounding geometric reach with energy absorption. Compare cases 2 and 8 for the default conditions. The 256 draws are paired across boundary choices. Repetition of parameter sets from resampling is expected.

The 11 result channels are peak filtered resultant specific acceleration in g, peak absolute pitch acceleration in rad/s², peak pitch speed in rad/s, effective liner compression fraction, comfort pad fraction, maximum gas compression fraction, maximum absolute pitch angle in degrees, raw peak normal deck load in kN, cumulative time over 100 N in ms, end-of-record load flag, and time to peak linear acceleration in ms. For a stand-alone gas proxy the effective liner represents the bag. Reject runs if a fraction in channels 3–5 (zero indexed) reaches 1.0. See the excluded count before interpreting any interval. The hardening thresholds in the explorer are numerical assumptions. The JSON deep flag tracks 80% foam strain or 90% gas compression. The displayed severe flag and CSV use the actual 84% foam or 90% gas stop. Hybrids report gas stops separately. Endstop.csv (lowercase) deliberately retains all runs including out-of-domain results for a paired sensitivity diagnostic only.

inputs and fields contain parameters before the boundary overrides. Pass the desired profile and draw to diagnostics.recover(case,profile,draw), then call one.calc(p,'trace.csv') to save a time series. The deck coefficients are varied around each mode. Model parameters are SI unless otherwise indicated. The diagnostic at half step is a spot check, not an accuracy guarantee. Treat extreme raw force spikes and results beyond 30 degrees with particular caution.

## Gas and material assumptions

The gas proxy uses projected area A times (1−exp(−x/0.18H)), H being modeled cushion depth. Integrating this area over stroke x gives the displaced volume. Absolute pressure scales as (V0/V)^1.32. Reaction equals gauge pressure times projected area, with phenomenological unloading loss and a steep extra force above 90% depth. The hybrid puts this element between a shell and a deck mode, while a stand-alone gas proxy replaces the foam with a cushion. These are simplified assumptions, not a thermofluid or deployment model. In particular, no vents, rupture, chamber pinching, gas transfer dynamics, nylon rib flexion or deployment timing are resolved.

For the studied Ventete aH-1 R, 465 g, 1.5 L and 32 psi come from Tan et al. They are experimental inputs, not inflation instructions. Effective depth 24–60 mm and projected area 60–230 cm² are assumptions. A single connected volume replaces the 11 chambers. Consult the exact device manual rather than using any simulation parameter. For the historical Hövding 3 analogue we use Folksam’s 0.56 bar and 40 g pre-inflated result. For the 120 mm research case we use the pressure envelope in Kurt et al. The hybrid is an original hypothetical system inspired by a POC/Autoliv concept. It is not a model of their proprietary prototype. No pairing of independently purchased devices is proposed. Full and reduced cushions share shell assumptions. Reduced depth is 40% and gauge pressure 50% of the full case. A missed deployment retains a passive shell only in the hybrid. No triggering probability or collar-only failure outcome is modeled.

Solid profiles share a hysteretic foam law with a variable contact area. For ice hockey we raise recovery and vary stress and thickness to represent resilient materials. This does not identify the individual foams. Full-face shell mass distribution is especially uncertain. The extra-thickness foam studies are theoretical. Increased radius and mass change moment arms. No explicit brain or neck injury prediction, strap failure or shell rotation off the occiput is included.

## Evidence and calibration

Use the original source links in catalog.py and the HTML. All Folksam readings are transcribed chart values. Their text gives 1.5 m and 4.7 m/s, while the 2025 cycle chart also labels 4.5 m/s. Because a 1.5 m free fall implies 5.42 m/s, we include these alternatives rather than resolving the inconsistency by fiat. We fit one effective flat response, averaging the two cycle sites. No direct information about occipital liner depth follows. For the three snow rear helmets we use approximate figure readings from https://pmc.ncbi.nlm.nih.gov/articles/PMC8510952/ . A study author co-invented WaveCel. For speed skating, https://www.mdpi.com/2673-7078/4/3/34 used a 19.82 kg ram, not a stationary floor. We use its low speed and hold back the higher speed.

For the four matched rear helmets the published means are from Appendix 2 nYR, https://doi.org/10.1038/s41598-025-10615-9 . The supplementary PDF is linked in the HTML. Use the numerical appendix instead of the inconsistent prose percentages. The study used a free headform at 45°. We approximate its 4.27 kg and pitch inertia 0.024367 kg m². The solver is planar and filtered differently. Observed three-axis peaks do not equal pitch. We fit linear and angular acceleration jointly with assumed discrepancy widths of 10 g and 1,600 rad/s². Rotational speed was held out and often substantially overpredicted. This is a serious model limitation. The widths represent modeling choices, not experimental SD. Full weights, ranges and seeds are specified in one.py.

The most informative next test would use matched new specimens at the two normal speeds on a representative rink panel, central and offset rear, recording head and neck motion, floor deflection, relative rotation, crush and pressure. Test instrumented surrogates only. Compare the actual helmet size, exact revision, fit and certifications. Never use these outputs to decide it is safe to sustain another impact.
