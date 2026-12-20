# Validation before rink transfer

These are retrospective tests. The papers and high-speed outcomes were already known. No injury probabilities or product recommendations are inferred here. Use the repository root, install requirements and run restore.py once.

    python research/liner.py
    OPENBLAS_NUM_THREADS=1 python research/rear.py

## Does documented slip technology improve predictions?

[2019 cycling tests](https://s7g10.scene7.com/is/content/folksam/S40150_4544pdf) and [2018 equestrian tests](https://s7g10.scene7.com/is/content/folksam/S4977_4168pdf) supply 12 and 15 builds. We withhold the entire B oblique test. The only response used for weighting is straight impact g. The cycling weights mix the two speeds discussed in cross/template. Compare the original 50/50 mixture against restricting precomputed draws to the documented liner category. The program reads the exact field used by rank/run.py to select those trajectories. The columns in liner.csv show the measured response, original median and reweighted 5th, 50th and 95th percentiles. Sport 0 is cycling and 1 is equestrian.

MIPS including Spherical is approximated with the low-friction prior, including Tec Nice and both Back on Track helmets. Other conventional designs use the standard prior. WaveCel, SPIN and ODS remain mixed because they differ mechanically from a sliding sheet. Labels do not supply measured coefficients. Subsetting also reduces the number of draws.

Cycling angular acceleration rank correlation rose from −0.102 to 0.731. Absolute error fell from 3.47 to 2.58 krad/s² but a leave-one-out sport median achieves 1.98. Equestrian error rose from 1.81 to 2.10 against 1.44 for the median. Thus the category is informative in one cohort but insufficient. There is no universal correction factor.

## Can the solver predict a faster rear strike?

[DiGiacomo et al., figures 4–6](https://doi.org/10.1007/s10439-021-02723-0). One author co-invented WaveCel. Measurements are approximate readings of plotted rear bars in g, rad/s² and rad/s. Small differences should not be interpreted. This study tested a 45 degree anvil with a Hybrid III head and neck. The model uses equal incident normal and tangential components and represents the 14.3 kg assembly by assigning the mass remaining after head and helmet to the neck support. This is a simplification of the apparatus.

Smith Maze and Maze MIPS use 25–27 mm overall thickness and 0.75 mm shell. Anon Logan uses 26–28 mm and 0.50 mm shell. The model subtracts shell and comfort pad from the total depth. All three have 80 g/L EPS. No measured constitutive curve is available in this source, so plateau stress remains uncertain. The MIPS travel range is 10–15 mm in the paper. The MIPS run uses that measured range. The Logan retains the generic 8–15 mm prior. The Logan still lacks a distinct deforming cellular layer. See rank/one.py profile and rank/mechanics.cpp.

The code fits only 4.8 m/s peaks with assumed widths 10 g, 1000 rad/s² and 5 rad/s. 6.2 m/s observations are used only for scoring. Both runs must stay below complete pad and liner compression. A constant response per unit incident speed is a simple baseline. The order in transfer.csv is linear acceleration, angular acceleration and angular speed. ESS measures weight concentration.

At 6.2 m/s, Maze angular speed misses by 30%. Maze MIPS linear error is around 16%, too close to the proposed cutoff for a decision from chart readings. The Logan is already poorly fit at low speed. Its high-speed linear and angular acceleration errors are 27% and 32%. No validated rink transfer follows. A next experiment needs independent measurements of the cellular layer force versus displacement under compression and shear, including unloading, and headform motion in all three axes.
