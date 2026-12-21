# Articulated human mechanics

Read [MODEL.md](MODEL.md) for the full formulation. Open Human.html beside Model.html to review the results offline. Both pages are static. No patient-specific predictions or injury classification are supported.

## Build

Use Linux x86-64, a C++20 compiler with OpenMP, GNU Make and the native MuJoCo 4.2.0 distribution. Set MUJOCO to an absolute directory containing include/mujoco/mujoco.h and lib/libmujoco.so.4.2.0 or that same library directly alongside include. No Python interpreter or bindings are used in this study. Run inside this directory.

    make MUJOCO=/opt/mujoco run
    make MUJOCO=/opt/mujoco linear

The first command replaces runs.csv, anatomy.csv, checks.csv, bench.csv and Human.html. Run in a copy to preserve the snapshot. The second checks the earlier version without progressive end-range torque, in a separate working directory. Pandoc is optional for rebuilding the mathematical appendix with make spec. The older atlas packaging remains separate.

## File guide

- main.cpp owns calibration, pairing, verification and CSV output. Threads share a read-only template. Only the serial stage writes output.
- fall.hpp instantiates the body and advances the mechanical state. The fully specified neutral model is in body.xml. neck.hpp contains the response law and sled check. tissue.hpp contains the shell equations and the independent stopping pulses. report.hpp builds the HTML.
- runs.csv uses 0 rigid, 1 hardwood, 2 mat. twist is 0 or 1. drive is 0 through 3 in increasing effort. recess 1 removes skull contact. Times are seconds from release. Missing event times use −1. Speed and horizontal are m/s at first strike and zero placeholders if head_s is negative. Omega is peak rad/s. Angle is maximum absolute pitch in radians and extension is minimum signed pitch. Min height is relative to the nominal undeformed plane. Limit records first crossing of the engine pitch constraint. The formal peak columns are extrapolated mechanical outputs with no clinical interpretation. Pre is through the last tissue sample before direct head contact or the entire trace if no strike. Post starts at body contact.
- bench.csv rows headed neck give relative angles at 200, 250 and 300 ms. MRI and refined give effective shear modulus in Pa, axial and extension peak MPS95. Viscosity rows replace the first field with Pa s. checks.csv pairs reference and perturbed formal peaks and head contact times. Linear-prefixed files refer to the parallel sensitivity model.
