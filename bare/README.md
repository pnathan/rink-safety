# Unhelmeted mechanical reference

Linux with g++, Python 3.12, NumPy 2.3.5, SciPy 1.17.0. From this directory run

    OPENBLAS_NUM_THREADS=1 python run.py >log.txt
    python build.py

All deterministic inputs and checks are in run.py and head.cpp. No downloads needed after dependencies. Run in a clean directory. Pages rebuilds the report from frozen results. See Bare-head.html for data provenance and limitations.

runs.csv case 0 drop, 1 pivot. Floor 0 stiff, 1 resilient. Law zero-based row in check.csv, draw zero-based Sobol index. Last two fields flag torso support by force peak and relative-angle maximum in last ms. sensitivity.csv is paired to draw 1 per law and case, changing one factor. free removes the neck, smooth removes floor friction, noBodySupport removes subsequent torso-floor contact. Trace filenames encode case then floor for law 4 draw 0, decimated to 10 kHz. Dissipation excludes torso contact. Forces are N, speeds m/s, angular acceleration rad/s². Body axes at contact run along body toward crown, lateral, posterior. The brain response is a one-way linear approximation with zero initial relative motion. Raw outputs beyond material failure are hypothetical demands only.
