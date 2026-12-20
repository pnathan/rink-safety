# Rear impact research snapshot | 20 December 2026

Open rank/Helmet-screen.html offline. Read the warnings before interpreting scores. The default view ranks 241 entries by the higher stiff-floor mean across two falls. These include overlapping names, proxies and experimental variants. They are not 241 distinct products. The NSW Adult field is copied as published, including some names containing Junior. Check fit and labels separately.

## Reproduce

Extract into a new folder. Use Linux, Python 3.12.16 and g++ 14.2.0 for closest agreement. Install requirements.txt in a virtual environment. No network calls are required for simulation. From the archive root run

    sha256sum -c SHA256SUMS
    bash rebuild.sh
    bash rebuild.sh --full

The first calculation rebuilds the ranking from saved raw runs. The second runs the physical simulations from the calibration inputs in a new temporary directory printed by the script. It can take many minutes. Copy the new output tree to permanent storage before clearing temp. Compiler and math-library differences can affect last digits and discrete sample selection. To rerun older editions separately see each README. Optional HTML logic check uses node test.js in rank/. No compiled libraries included.

## Inputs and lineage

* Root README and scripts cover the original generic study. cached/ is the NSW source-page snapshot. pages/ was identical and omitted. tests.pdf and ratings.pdf are the scoring and test references. nsw/catalog.json holds all 168 measured records, with links, year, category, mass, shell, technology flags and component scores. nsw/ contains the earlier solver and reports. Child records have no adult fall estimates.
* onehit/catalog.py supplies 60 named or conceptual builds with test values, mass where known, source URLs and notes. onehit/README.md documents test vector units. one.py stores the parameter distributions, seeds and fit rules. Its runs/ includes fields, inputs and raw results. The newer rank/adult.py applies the NSW fit to the later shell, neck and torso model with 192 draws per adult entry. The four scenarios in rank/adults are drop stiff, drop resilient, pivot stiff, pivot resilient. Inputs include floor multipliers fm, st, da, co for mass, stiffness, damping and contact.
* cross/lab.json contains all 27 Folksam builds. rank/score.py pools both possible lab speeds for cycling, equal prior per speed before likelihood weighting. See cross/template for links and methods. bauer/report.py and rank/score.py contain five hockey variant targets. The ranking uses 22 mm rear thickness and the loose transfer. Its physics inputs originate from onehit index 32. Use of a label does not imply product CAD.
* rank/motor.py and score.py cover four TRL helmets from Appendix F of the UK report linked in each row. Fit both rear peaks with assumed Gaussian widths 15 and 25 g. No independent holdout. The first motor attempt (initial.npz) used the old 16% moving liner mass and 4 microseconds per step. This gave a median 426 g at 6 m/s. Final variant uses 40 g moving liner mass, 2 microseconds per step and 23–55 mm effective liner. The change was informed by the tests. It is not a measurement. To recreate the rejected attempt use cross/mechanics.cpp and remove dt=2e-6 from motor.py in a separate copy. The other motor assumptions remain unchanged.
* rank/extend.py runs gas cases for 80 ms. stress.py tests changes to index 45. Its array has 256 draws, five drop cases then five pivot cases in table order, and columns for football score percent, peak g, peak pitch acceleration, gas compression fraction, first 20 ms score and pad compression. The comparison assumes full inflation at first contact and no collapse beyond the numerical stop. Neither deployment nor neck injury is predicted. The 70 mm variant retains the same projected area and volume fraction parameter.
* rank/score.py computes the reported mean after applying the sigmoid individually to paired peaks. It does not evaluate the sigmoid at the medians. The fitted populations, time windows, evidence and assumptions vary by group. Scores are heuristic engineering screens. No data support a validated person-specific probability here.
* rank/screen.csv contains the four cases for every entry. rank/results.json is the interactive report input. Source links and numerical transcriptions are preserved. The archive does not contain every external paper, unpublished dimensions, manufacturer material curves, original test waveforms or private injury data. It reproduces the model we used, not a full experimental replication.
