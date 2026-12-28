# Rink safety

Research into backward falls and rear impacts on hardwood. The site includes the rear impact atlas, the articulated helmet inventory, validation against measured descent, and the mechanics and assumptions behind each study.

**The historical clinical rankings are withdrawn.** The model failed to predict helmet ordering on held-out oblique impacts. Use the reports as mechanical research. They establish neither an individual concussion probability nor a 5% injury threshold.

## Build the site

Run `make site` from the repository root with GNU Make and a C++20 compiler, then open [the research site](_site/index.html). The C++ builder assembles the current 943-record site and the earlier atlas from checked-in results and publishes the linked reports. The landing page links four scrubbable schematics to scenario-specific results. The animations show the contact sequence at an illustrative pace. The values come from the checked-in solver outputs. All pages work offline. Use `SITE_DIR=path` to choose an output directory.

Every push to `main` builds and publishes the site through GitHub Actions. To publish manually, run the workflow on `main` with **publish** enabled.

## Run the models

- [Cervical model and validation](cervical/README.md) covers the native MuJoCo studies.
- [Estimator audit](cervical/ESTIMATOR.md) describes the rear-contact laws, the 33 lab pairs and the two-speed sensitivity.
- [Articulated human reference](human/README.md) covers the earlier native body model.

The atlas and four earlier reports are published as fixed research snapshots. Their previous sources and supporting inputs are recorded in the [pre-cleanup revision](https://github.com/pnathan/rink-safety/tree/547674cb61a79f1947a23babb8305f748485f36f). See the [atlas data notes](atlas/README.md).
