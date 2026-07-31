# CI Baseline and Strict Mode

## Baseline mode (current)

`.github/workflows/vi-pipeline.yml` runs without a model or API key. It:

1. compiles `tools/vi_pipeline`;
2. runs the complete `unittest` suite;
3. runs repository audit with `--no-progress-update` and writes its report only to the runner temporary directory.

Baseline mode does **not** fail merely because historical scenes are `NEEDS_QA` or `NEEDS_FIX`. It fails when pipeline code, tests, fixture expectations, or the audit command itself fails.

## Moving to strict mode

Switch only after the historical baseline is reviewed and an explicit accepted threshold is recorded. Add a separate policy step that reads the audit JSON and fails on one or more agreed conditions, for example:

- new malformed or duplicate-key JSON;
- a regression from `NEEDS_QA` to `NEEDS_FIX`;
- a changed `ja.json` without corresponding review;
- any newly introduced exact key/order or token mismatch;
- committed temporary/backup output.

Do not make strict mode pass by disabling validators, ignoring old scenes globally, or rewriting translations in CI. Pin the baseline report/commit and compare deltas so existing debt remains visible while new regressions fail.
