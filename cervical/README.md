[Current rotational mechanics and handoff](HANDOFF.md) · Run make rotation-pass for the 943-record study.

# Segmented cervical model

Read [MODEL.md](MODEL.md) alongside the [baseline equations](../human/MODEL.md). Run `make site` from the repository root for the interlinked reports.

## Native reproduction

Linux x86-64, C++20, GCC with OpenMP, GNU Make and MuJoCo 4.2.0. Give an absolute path to the directory containing include/mujoco and either lib/libmujoco.so.4.2.0 or libmujoco.so.4.2.0. Use a fresh copy because output tables are overwritten. No interpreter is required for simulation or analysis.

    export MUJOCO=/opt/mujoco
    make
    export OMP_NUM_THREADS=5
    ./fit
    ./main
    make sensitivity
    ./audit

The sensitivity command rebuilds the local-only results under unrestricted. The frozen comparison is already included. For the HTML report alone use make audit and ./audit. To render MODEL.md separately run make spec with Pandoc installed.

## Reading the files

- grid.csv is the expanded grid including the primary subset. parameters.txt contains the two selected triples in primary then wide order. single.csv is the one-pivot comparison.
- sled.csv modes 0–7 are primary, half step, 8° and 16° flexion, alternate forcing, wider fit, wider fit with alternate forcing, and cross-study input. Every trace is sampled at 1 ms. Negative relative pitch means extension. For initial flexion, upper/lower channels retain the starting offset while relative and absolute angle report changes.
- runs.csv follows the [baseline equations](../human/MODEL.md). Surface 0/1/2 means rigid, hardwood, mat. Drive 0/1/2/3 means late, moderate, stronger, prepared. Negative event times mean absent. Speed and horizontal are m/s at contact, zero placeholders without contact. local_rad is the greatest absolute pitch deviation at any hinge. opposed_ms and limit_s use the definitions in MODEL.md. formal_peak is extrapolated, not a clinical strain estimate. anatomy.csv records inputs for the shared draws.
- checks.csv test 0 halves integration steps, 1 changes to the wide fit, 2 and 3 shift the fitted shear modulus to 75% and 125%. The baseline and changed columns give peak modeled tissue outputs. unrestricted/ repeats these diagnostics without the new whole-neck end resistance.

A simulation exceeding its calibration range remains an extrapolation regardless of numerical convergence. Reporting a percentage of cases does not give a participant's probability of injury.
See [Comparison.md](Comparison.md) for the 600 Hz marker study and three coupled helmet tests. Run make capture then make comparison.

See [SCREEN.md](SCREEN.md) for the full inventory pass. Run make inventory-pass with the pinned input tables.

[Updated estimator audit](ESTIMATOR.md) covers both contact laws and the two-speed sensitivity study.
