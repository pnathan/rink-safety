# How well does a slower test predict a faster one?

[Interactive inventory](../_site/Screen.html) · [Paired model results](comparison.csv) · [33 lab pairs](bench-audit.csv) · [Two-speed runs](two-speed.csv) · [Prior study](SCREEN.md)

**Use the plateau model to explore direct rear loading.** Simple speed scaling remains an equally useful check on peak linear acceleration within a fixed apparatus. Neither validates a change of apparatus to a hardwood floor. The experiment cannot resolve concussion risk, material properties, rotational performance or certification.

## Validation

For each test condition, calibrate one coefficient on its slower mean peak and predict the faster peak. Score each pair by 100 times the absolute error divided by the measured faster peak. The comparator multiplies the slower peak by the speed ratio. Values below are median absolute percentage errors.

| Set | Pairs | Previous | Plateau | Scaling |
|---|---:|---:|---:|---:|
| Original rear | 7 | 9.24% | 4.25% | 4.42% |
| Additional rear sizes | 2 | 7.03% | 2.26% | 2.08% |
| All rear | 9 | 9.04% | 2.84% | 2.66% |
| Other flat sites | 18 | 16.77% | 23.80% | 23.65% |
| Other ram sites | 6 | 3.24% | 10.84% | 10.84% |
| All added conditions | 26 | 10.07% | 13.13% | 13.05% |

The original seven observations suggested the change. The two added rear sizes are related Shoei builds from the same report. The 24 other conditions stress site transfer. None are new independent labs. Each row uses the same point and geometry for its low and high speed. No site-to-site fit was made. Rows overlap between summaries. The largest error under the plateau law on a rear test was 13.68% for Bont. These errors do not determine an uncertainty interval for the rink.

Sources are [TRL PPR186, Figures 9.3–9.4](https://www.trl.co.uk/uploads/trl/documents/PPR186.pdf) and [Biomechanics 2024, Tables 1–2](https://doi.org/10.3390/biomechanics4030034). TRL uses flat tests at 6 and 9.5 m/s, E/J/M headform assemblies of 4.1/4.7/5.6 kg plus a common assumed 1.5 kg helmet. The ram uses 3.8 and 6.2 m/s, a 4.45 kg head plus reported helmet weight and a 19.82 kg ram. A one-dimensional law applied to a resultant acceleration is a simplification, especially for oblique impacts. The 33 conditions are repeated measures of a small set of designs.

## Mechanics

Let x be positive closure, v the incoming speed and n the contact exponent. For positive closure use

$$F=Kx^n\max(0,1+1.2\dot{x}/v).$$

Take zero force outside contact. K has units N/m raised in the denominator to power n. A spherical cap of radius R compressed by x has projected area π(2Rx−x²). If a foam crushes at approximately constant stress σ and x is small relative to R, then F is approximately 2πRσx before the rate factor. This motivates n = 1. The original law used n = 1.5. Neither describes irreversible damage, finite liner stroke or densification. K includes apparatus and structural effects. The coefficient 1.2 is inherited. See [the original protocol](SCREEN.md) for the support, contact and mass assumptions.

There is a reason the plateau result almost duplicates speed scaling. For effective mass m, choose closure scale

$$L=(mv^2/K)^{1/(n+1)}.$$

Scaling time by L/v removes speed from the gravity-free relative equation because the damping multiplier depends on velocity divided by incoming speed. Peak force scales with speed to power 2n/(n+1). The exponent is 1 for the plateau and 1.2 for the old law. Gravity introduces a small correction for the flat drops. This argument does not transfer unchanged to the articulated fall.

## What changes for a 225 lb skater?

The revised solver repeated 2,336 paired hardwood cases, keeping body parameters, twist, reflexes, clearance and floor fixed. Body contact came first in every case. The separate uninterrupted stress test drops the isolated head through 1.7272 m onto rigid support. The 903 transferred records retain their earlier isolated medians by construction. The revised articulated median increased for 286 of 292 profiles. Across profiles the median absolute change was 4.02%.

| Model | Plateau hardwood median [range], g | Two-speed hardwood median, g | Plateau isolated, g | Two-speed isolated, g |
|---|---:|---:|---:|---:|
| Skate-Tec 010 | 106 [88–125] | 109 | 147 | 156 |
| Bont | 111 [92–131] | 120 | 154 | 182 |
| Vitesse MIPS | 126 [104–150] | 125 | 181 | 179 |
| Shoei Z-One | 112 [88–132] | 112 | 164 | 164 |
| Arai GP5 RC | 118 [94–140] | 118 | 175 | 175 |
| PHPS | 123 [97–145] | 126 | 182 | 183 |
| TRL membrane | 114 [90–135] | 122 | 168 | 170 |

Ranges are extrema of eight cases with fixed K. The two-speed sensitivity fit solves K at the lower speed by bisection at each trial n, then solves n on [0.45, 2.5] to reproduce the high speed. Both peaks are reproduced within 0.01 g by construction. No unused speed remains to validate this variant. Fitted exponents range from 0.65 to 1.86. This flexibility can absorb measurement and apparatus errors. It even reverses Bont and Vitesse on the isolated drop. Skate-Tec stays lowest for linear peaks within the three speed-skating helmets, but its advantage is smaller than several observed model errors. Rotation and injury risk may order differently.

Bauer RE-AKT 150 VTX, 150 VN and 85 all round to 122 g on modeled hardwood. Their inputs come from earlier approximate multisite transfers. These near ties do not establish equivalent protection. The original RE-AKT 200 shared proxy now gives 137 g. A rear force versus compression trace, simultaneous angular motion and actual clearance would be more informative than additional repeats of those proxies.

## Reproduce

In cervical with MuJoCo 4.2.0, GNU Make, C++20, OpenMP and Node for page assembly, set MUJOCO to the install path. Run make estimator-pass using the existing summary.csv or make inventory-pass for both laws. Raw updated data are in plateau/. Use CHROME=/path/to/chromium node test-screen.cjs with Playwright installed for mobile and desktop UI checks. Numeric columns on the page default to the plateau law. Original and two-speed columns are labeled. Zero check values in the raw table indicate unavailable lab checks. The additional two size measurements are validation rows only. They do not create new product records.
