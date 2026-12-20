# Rink safety

Research into rear helmet impacts on hardwood. The reference cases are an unarrested 68-inch vertical drop and a rotating fall with delayed torso contact.

**The historical clinical rankings are withdrawn.** The baseline mechanics failed to predict helmet ordering on held-out oblique impacts. Do not use the archived football risk scores to choose equipment or infer an individual probability of concussion. No 5% safety claim has been established.

See [research notes](START.md) for model assumptions and [the audit](rank/audit-readme.txt) for the independent check.

## Restore all inputs and outputs

Run `python restore.py` with Python 3.12. This joins the 18 binary parts, verifies both archive hashes and the 862-file manifest, then unpacks the full baseline in restored/ and the audit in restored/validation/. The ZIP parts must stay in filename order. Raw draws, offline HTML, source snapshots and reports are in the archive. Source files and input catalogs are also tracked here for review.

Run `cd restored && bash rebuild.sh` for the legacy screen or `cd restored/validation && python audit.py` from the checkout for the validation audit. Install requirements.txt first. Use the extracted baseline for historical reproduction. New research is maintained separately from the frozen archive.

See [current validation results](research/README.md) for liner classification and withheld rear-speed tests.

## Current report

[Rear impact atlas and GitHub Pages instructions](atlas/README.md) · [NSW withheld angular results](atlas/holdout.csv) · [New input catalog](atlas/catalog.json)

The historical rankings remain withdrawn. The skate subset did worse than a leave-one-out median baseline. Do not infer a 5% injury threshold from the charts.
