<style>
body{max-width:55rem;font:17px/1.6 system-ui;color:#193242;background:#fbfcfa;margin:auto;padding:4vw}h1,h2{line-height:1.2;letter-spacing:-.03em}h2{margin-top:2em;border-top:2px solid #14867b;padding-top:.6em}a,strong{color:#006a63}table{font-size:94%;font-variant-numeric:tabular-nums;display:block;overflow:auto}td,th{padding:.45rem .65rem;border-bottom:1px solid #ccd9d9}summary{cursor:pointer;font-weight:bold}pre{overflow:auto}
</style>

**Limited evidence for short-term descent. No validated probability of concussion.** Even the best short forecast here concerns displacement. It cannot establish the forces or head rotation at a hardwood strike.

[Source, inputs and individual runs](https://github.com/pnathan/rink-safety/tree/main/cervical) · [Neck equations](Cervical-model.html) · [Earlier calibration](Cervical.html)

## How far does the head travel?

I reconstructed 12 backward falls from [Shishov et al., PLOS ONE, S3](https://doi.org/10.1371/journal.pone.0258923.s003). The [experiment](https://doi.org/10.1371/journal.pone.0258923) used a 30 cm mat and helmets. The full study included just three adults. Repeated falls share subjects. Trials 1–6 used platform perturbations and 7–12 were self-initiated.

The forecast starts when the shoulder has descended 25 cm. It then runs without further marker input. The table gives mean Euclidean error in head displacement, with equal weight per trial. Lower is better.

| Horizon | Articulated | Constant velocity | Gravity only |
|---|---:|---:|---:|
| 50 ms | 1.03 cm | 1.51 cm | 0.90 cm |
| 100 ms | 1.87 cm | 4.94 cm | 2.28 cm |
| 150 ms | 3.34 cm | 10.69 cm | 4.42 cm |

At 150 ms, the largest miss was 8.29 cm. The model improves on gravity at 100 and 150 ms on average. Gravity is competitive over 50 ms. This is an exploratory comparison. I examined shorter forecasts before choosing the initialization. The 150 ms check extends the horizon on the same trials. There is no independent participant holdout.

<details>
<summary>Inspect every 150 ms forecast</summary>

| Trial | Observed drop | Predicted drop | 2D error | Gravity error |
|---|---:|---:|---:|---:|
| 1 | 50.0 cm | 46.3 cm | 5.5 cm | 6.4 cm |
| 2 | 47.9 cm | 50.4 cm | 2.5 cm | 2.9 cm |
| 3 | 44.6 cm | 43.8 cm | 5.0 cm | 6.9 cm |
| 4 | 35.4 cm | 37.6 cm | 8.3 cm | 9.1 cm |
| 5 | 42.3 cm | 46.2 cm | 5.1 cm | 3.1 cm |
| 6 | 43.7 cm | 43.1 cm | 1.0 cm | 5.4 cm |
| 7 | 31.8 cm | 32.6 cm | 1.8 cm | 4.3 cm |
| 8 | 32.8 cm | 32.8 cm | 1.1 cm | 3.7 cm |
| 9 | 32.4 cm | 29.0 cm | 3.6 cm | 3.5 cm |
| 10 | 48.8 cm | 49.7 cm | 2.9 cm | 2.5 cm |
| 11 | 47.8 cm | 49.6 cm | 1.9 cm | 2.3 cm |
| 12 | 43.3 cm | 44.5 cm | 1.3 cm | 2.8 cm |

</details>

### What the neck contributes

A separate replay supplies the measured shoulder trajectory and torso direction throughout. It asks how well the neck predicts the helmet marker during the first 60 cm of shoulder descent. This is easier than an autonomous fall forecast. The first six trials selected the lowest flexor drive in the grid (zero), a warning about identifiability. Results below use the six self-initiated trials.

| Model | Mean trajectory RMSE | Peak downward speed MAE | Peak backward speed MAE |
|---|---:|---:|---:|
| Segmented | 7.03 cm | 0.063 m/s | 0.371 m/s |
| Rigid | 7.70 cm | 0.054 m/s | 0.329 m/s |
| Segmented, drive 0.445 | 8.26 cm | 0.055 m/s | 0.355 m/s |

The rigid baseline beats the fitted neck on both speed errors. Trials 10 and 11 exceed 12 cm RMS error each. Halving the integration step changes mean trajectory error by under 0.01 mm. Marker geometry, unknown muscle control and posture remain material. No skull rotation or brain strain was measured here.

## What survives a faster helmet test?

[The independent short-track study](https://doi.org/10.3390/biomechanics4030034) used a pneumatic ram against a Hybrid III head and neck. I fitted one effective compression coefficient per helmet to the posterior 3.8 m/s mean and predicted the 6.2 m/s mean. The higher speed was already known from earlier work and was excluded from the coefficient fit. Reported spreads are experimental SD.

| Helmet | 3.8 m/s | 6.2 m/s measured | Predicted | Error |
|---|---:|---:|---:|---:|
| Skate-Tec 010 | 85.69 g | 147.54 ± 6.17 g | 154.19 g | +4.5% |
| Bont short track | 90.15 g | 170.40 ± 3.71 g | 162.22 g | −4.8% |
| Louis Garneau Vitesse MIPS | 105.52 g | 170.50 ± 14.49 g | 189.88 g | +11.4% |

All three central predictions miss the measured mean by more than one reported SD. At 6.2 m/s the posterior angular speeds were 43.75, 43.59 and 37.70 rad/s respectively. Skate-Tec had the lowest angular acceleration (6,225 rad/s²) and Vitesse the highest (10,860 rad/s²). The linear fit cannot reproduce slip-layer mechanics or establish a clinical ordering.

## Two different fall questions

**Uninterrupted drop.** The isolated head travels 1.7272 m vertically and reaches 5.82 m/s. This stress test has rigid support and no neck, torso, skating speed or twist. The central head mass is 4.45 kg. Brackets span nine combinations of head mass and low-speed fit. A free head cannot represent a 225 lb person transmitting momentum through the neck.

**Articulated fall.** The 225 lb body falls backward onto the compliant hardwood model with late reflexes and no arm arrest. All 288 primary cases hit with the body before the helmet. Each product has 24 anatomy and release draws, straight and twisting motion, and 20 or 30 mm assumed added clearance. The columns give medians and empirical 5th–95th percentile bounds (nearest ranks 5 and 92). They are scenario spreads. They omit uncertainty in model form.

| Helmet | Free drop, g | Hardwood, g | Hardwood angular acceleration, krad/s² |
|---|---:|---:|---:|
| Skate-Tec 010 | 164 [153–178] | 112 [89–130] | 7.46 [5.47–10.16] |
| Bont | 172 [162–186] | 117 [93–136] | 7.70 [5.66–10.61] |
| Vitesse MIPS | 202 [188–219] | 131 [105–153] | 8.25 [6.06–11.77] |

The force law assumes the same friction treatment for all three. Angular outputs are particularly speculative. None exhausted the entire assumed clearance, which may overstate available crush. Across 48 paired refinements the largest linear peak change was 0.24% or less. These are unfiltered contact peaks. The helmet fits share an unmeasured contribution from the impact apparatus. Direct transference to a floor is uncertain.

**Decision boundary.** Skate-Tec 010 merits a physical rear-drop comparison with Bont and Vitesse. This research neither establishes suitability for roller skating nor demonstrates a risk below 5%. The missing test is a rear impact at realistic angles on an instrumented rink assembly with simultaneous head and T1 kinematics, measured helmet compression and a separate validation set. A clinical outcome model would still require injury data.

## Reproduction and equations

Use the existing C++20 build with MuJoCo 4.2.0 in the cervical directory. The capture target downloads the pinned 600 Hz spreadsheet and checks its SHA-256. Keep the workbook for offline runs. The comparison target regenerates the numerical tables. This page is a frozen summary.

    export MUJOCO=/opt/mujoco
    make capture
    make comparison

**Marker processing.** Use sagittal bilateral means and fall initiation indexed from frame one. Lower-body markers use one side if the other is absent. The forecast fits each position on the last 61 samples with basis 1, k, k²−310 for k from −30 to 30. Evaluate position and derivative at 30, multiplying derivative by 600. For each inferior-to-superior vector (x,z), pitch is atan2(x,z) and rate is (zẋ−xż)/(x²+z²). Difference adjacent tilts for hip and knee angles. Align pelvis to trunk, split head–shoulder relative tilt equally over eight joints, start feet flat and lift the lowest wheel to the plane. Marker lengths differ from the fixed skeleton. Match displacement from the starting head point. The initial velocity correction adds measured minus modeled head velocity to root translation. It can change foot slip.

**forecast.csv** has modes 0–3. Even modes have passive legs, odd modes apply 116.25 N m trunk flexion, −116.25 N m at each hip and 73.5 N m at each knee. Modes 0–1 match pelvis velocity and 2–3 match head velocity. The main table uses 3. The forecast uses draw zero, mat body contacts, no head contact force, no moving platform after initialization, no helmet mass and no active neck moment. Integrate at 6 kHz. Its scope ends during descent. The contact simulations use a different late-response strategy and start from standing.

**accuracy.csv** modes 0 through 6 are fitted drive, rigid comparison, zero drive, double numerical frequency, narrower smoothing, wider smoothing and moderate drive. Errors in speed are predicted minus observed. **trajectory.csv** contains predicted and observed marker coordinates. Centered triangular weights (n+1−|k|)/(n+1)² for |k|≤n use n=30, with 20 and 40 as alternatives. Compute peak velocities over 40 ms centered differences. This replay is offline. With shoulder S, trunk rotation R relative to initiation, initial shoulder-to-marker vector u and model resting head vector r, prescribe neck base S+R(u−r). Subtract its centered second difference from gravity. Apply measured trunk angle at the lowest hinge. The rigid comparator is S+Ru. Both share marker initialization. Integrate 16 steps per frame. Fit mean planar position RMSE over drives 0 to 1 in steps of 0.05. Use the existing 24, 6, 8 neck parameters without the post-impact boost during descent.

**ram.csv and unbroken.csv** use closure d and incoming speed v. For positive closure set F = K d^1.5 max(0, 1+1.2 ḋ/v). Ram closure acceleration is −F(1/19.82 + 1/m), where m includes head and helmet. For the drop use 9.80665−F/m. Begin at zero closure and speed v. Use semi-implicit Euler at 1 µs until separation. Solve K by 48 bisections for each low-speed mean and ±1 SD. Drop head masses are 3.8, 4.45 and 5 kg. K absorbs shell, liner, padding and rig response. It is not a measured material modulus.

**coupled.csv** replaces the bare contact coefficient with the fitted K, shifts the ellipsoid support down by clearance h and adds helmet inertia 2mₕ(0.1+h/2)²/3 about each principal axis. The original compliant floor and full articulated equations remain active. Closure is relative to the moving deck. The rate denominator is the first normal closing speed with a 0.75 m/s floor. Peak resultant specific acceleration and angular acceleration are sampled at the skull COM during loaded contact. The 10 µs rows repeat the first four draws per product and geometry. See [full cervical specification](Cervical-model.html) and [underlying fall mechanics](Model.html).
