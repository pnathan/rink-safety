# Bare articulated fall

From repository root use Linux x86-64, g++, Python 3.12. The ZIP includes the required bare/check.csv. To reproduce the experiment

    python -m pip install mujoco==4.2.0 numpy==2.3.5 scipy==1.17.0
    export OPENBLAS_NUM_THREADS=1
    python fall/study.py
    python fall/variants.py
    python fall/build.py

Run serially. The final step alone needs only standard Python and frozen CSVs. Optional analyze.py needs pandas. The C++ loop uses the installed MuJoCo headers, library and object addresses. Kinematics in SI, x forward, y lateral, z up. The C++ contact law acts on the integrated head and feeds back into the body. Calibration law index comes from the 9 fitted lines of bare/check.csv.

The ankle-to-hip span is .845 m. Head center is .657 m above the hip when vertical. Vertical crown is 1.727 m above the floor. The horizontal skating speed is not independently varied. The loss of balance starts with backward lean .16–.34 rad and rate .45–1.6 rad/s, with ankle counter-rotation. Gravity, low friction contacts, passive springs and damping drive the motion. Passive spine flexion, side and twist stiffnesses are 175, 140 and 60 N m/rad. Neck stiffness vector in pitch, roll, yaw is [32,26,18] times .65–1.35. Internal torque ramps over 80 ms starting at 80–220 ms and remains on. Twist 24–45 N m, added flexion 9–18 N m. The two arms are lumped with the trunk. Anthropometry, torque, damping, posture and skates are engineering assumptions without individual measurements.

Sobol seed 2026, 64 matched points. Column draw regenerates the inputs via model.U. Surface 0/1/2 means concrete, stiff wood, 50.8 mm foam. Twist 0,1,-1 denotes straight, positive or mirrored torque. Active is additional neck flexion. Head normal force uses the compressed ellipsoid contact law with reference speed set at first touch (minimum .75 m/s), friction .1–.5. Body and floor contacts use MuJoCo constraints with nominal response times 6, 8, 21 ms. Floor node under head alone uses rigid, 8 kg hard surface, or .08 kg nonlinear foam, respectively. The contact law remains a single point approximation. Head offset along its superior axis ranges ±12 mm.

Lead columns are ms before first head contact, negative means later, blank means absent. Leg excludes skate. down_ms, horizontal_ms are m/s. torso_deg is the relative twist at head impact. force_kN is peak normal force. g and alpha are filtered resultant peaks. dw10 and omega in rad/s. Lag and axis components in degrees. lag_pre stops 1 ms before contact and peak_lag_ms is relative to first head contact. neck_max_deg is maximum absolute pitch. Full history from release includes 100 ms after first strike. Sampling 200 µs then 20 µs below 180 mm clearance, resampled at 50 µs. Central velocity differences, second-order zero-phase Butterworth at 1650 Hz translation and 300 Hz rotation, zero-order-hold oscillators. History files are cropped 200 µs samples of draw zero for hardwood, indexed by twist and active.

checks.csv covers 96 half-step, 192 body contact softness and 8 mirrored runs. variants.csv uses 16 paired draws for each surface, passive neck. Variant 1 adds 85 kN/m translational springs with 750 Ns/m damping and ±25 mm soft limits. Variants 2 and 3 change shoulder radius from 97 mm to 77 and 117 mm. These are structure checks, not measured uncertainty distributions. See Fall.html for evidence links.
