# Matched rear contact study
Use the same Linux, g++, Python, NumPy and SciPy environment as bare. From the repository root run

    export OPENBLAS_NUM_THREADS=1
    python surfaces/run.py >surfaces/log.txt
    python surfaces/stress.py >surfaces/stress.txt
    python surfaces/split.py
    python surfaces/build.py

Run sequentially. The generator applies checked source replacements to bare/head.cpp and shares the calibration and metrics prefix of bare/run.py. Do not edit generated contact.cpp. To build the report only, use the final command. Surfaces.html contains interpretation and references.

hard.csv and foam.csv partition results by surface (0 rigid, 1 hardwood, 2 thick mat, 3 thin mat). Modes in run.py are zero indexed. Law indexes check.csv and draw indexes U. Axis components use filtered head angular acceleration in rad/s². lag_at_end flags the last millisecond. stress.csv gives paired ratios against the respective baseline for modes 2,5,6 and every eighth draw. The first draw of each law, surface and mode has a step check. The inherited partial dissipation channel excludes mat dissipation and is unused.
