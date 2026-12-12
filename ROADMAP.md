# OPEN Roadmap

This page shows OPEN's priorities across the whole project, in rough order. It has no dates because OPEN is in early development and the work depends on volunteers. Detailed plans live in each repository as they are published.

## Built so far

No OPEN rating is live. Any rating you see in the tools below is a demonstration rating.

- Reference engine: [version 1.0.0](https://pypi.org/project/openpickleball-engine/) is published
- Results API for approved platforms, clubs, and tournaments to submit matches
- Ratings API for approved apps to read demonstration ratings and rating history
- Organizer tools to run events, upload results, and settle disputes
- [Web app](https://app.openpb.org), in testing, with player profiles, rankings, match history, and data export
- [Privacy Policy](https://openpb.org/privacy/) and [Terms of Service](https://openpb.org/terms/)

## Now

- Publish the first version of the [rating spec](https://github.com/openpickleball/rating-spec)
- Test the engine on real match results in shadow mode, so that no one relies on its ratings yet

## Required before ratings go live

These need to be finished before anyone relies on an OPEN rating:

- Seat the governing board and hand over control of the project ([governance](https://github.com/openpickleball/.github/blob/main/GOVERNANCE.md#current-status-founding-phase))
- Publish validation results: predictive accuracy, calibration, stability, and breakdowns by player group. An [initial evaluation](https://github.com/openpickleball/evaluation) is published, but none of its results are confirmatory
- Publish a data policy covering consent, export, deletion, and de-identification, before any dataset with player data is released
- Define the conformance requirements for showing an OPEN rating, and a policy for using the OPEN name

## Next

- Stats in the partner API, so any app can show OPEN ratings, history, and stats for free
- Organizer tools to confirm starting ratings and review flagged matches

## Later

- Android and iOS apps
- Club pages, and a clear explanation of how each rating was calculated

## Not planned

The [mission charter](https://github.com/openpickleball/.github/blob/main/CHARTER.md) rules out subscriptions, paid tiers, advertisements, and premium features.

## Suggest a change

To question a priority or propose a new one, [open an issue](https://github.com/openpickleball/.github/issues/new). Before proposing a feature, ask whether it makes the standard more accurate, more trusted, or easier to adopt.
