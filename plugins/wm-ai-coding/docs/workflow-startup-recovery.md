# Startup and evidence recovery (0.9.3)

The Liaojian retrospective exposed three concrete gaps: a missing hook launcher
left no supported bootstrap path, work performed without the controller had no
bounded recovery input, and exit-zero commands did not establish actual test counts.

## Implementation

- `bootstrap` is dispatched before importing workflow dependencies. The source
  wrapper and module/console entry share the same command. Startup is read-only;
  missing PyYAML produces JSON with exit 4 rather than an import traceback.
  Plugin bundles and installed wheels return absolute module launchers from their
  actual locations. This is not proof that the desktop host loaded or trusted hooks.
- Explicit degraded records capture an existing authorization reference, bounded
  scope and file hashes. They never write the lifecycle state, approve design,
  accept tasks or advance a gate. Reconciliation reports current changes within
  that scope and is attached to normal recovery; it does not fabricate historical
  evidence. Hashes detect accidental edits, not malicious host tampering.
- Typed environment conditions are checked before implementation on request and
  before execution automatically. No implicit service startup or package install
  occurs. Environment values are hashed, not printed. TCP establishes reachability
  only; mutation suites still need to check their exact isolated database.
- Optional regenerated JUnit XML distinguishes total, executed, passed, failed,
  errors and skipped. Stale, missing, empty and unsuccessful reports fail even on
  exit zero. Partial skips require a plan allowance; all-skipped reports fail.
  Checks without reports have unknown counts. Framework early returns disguised
  as passing tests remain indistinguishable without meaningful assertions or skips.
- Test report snapshots are checked with logs and exported into portable archives.
  Verification summaries aggregate explicit counts separately from scenario/run-ID
  coverage. Counts are not proof that every claimed requirement was exercised.

## Reproduce

From the plugin source root:

```text
python scripts/wm.py --repo <project> bootstrap
python scripts/wm.py preflight --project <project> --plan sdd/changes/<name>/verification-plan.json --json
python -m unittest discover -s scripts/tests -v
python scripts/wm.py release build
python scripts/wm.py release verify
```

If managed execution is unavailable, run the bundled wrapper with
`bootstrap --record-degraded --reason <cause> --authorization <existing-reference> --scope <paths>`
before scoped changes. Once available, use the returned launcher for
`recovery --change <matching-change> --degraded-record <record-path>` and reconcile
the earliest incomplete gate. Recorded scope is an audit input, not a sandbox.

## Delivery boundary

Source changes preserve pre-existing uncommitted work. Release building seals the
current source; it does not publish a marketplace release, replace an installed
cache, prove live hook activation or migrate other projects' active state. Reload
or reinstall through the host's plugin mechanism before using a new session.

## Verification on 2026-11-24

- Final source: 155 unittest cases passed, zero failures or skips, in 176.896 seconds.
  Command: `python -m unittest discover -s scripts/tests -v`.
  Local captured output: repository `.wm/optimization-0.9.3-tests.log`.
- New coverage includes missing PyYAML startup, read-only launchers, scoped degraded
  baselines, repository-relative reconciliation, preflight process suppression,
  actual/unknown test counts, skipped/empty/stale/inconsistent reports, snapshot
  tampering, verification aggregation and portable archive report integrity.
- Skill Creator `quick_validate.py skills/using-e2e` passed.
- Release build/verify and `git diff --check` passed.
- The 0.9.3 wheel installed into a temporary environment and passed CLI, workflow
  asset, bootstrap and hook protocol checks. This exposed and fixed Windows short
  versus long path normalization and wheel-specific module launcher placement.
- The source bootstrap returned a ready absolute launcher for Liaojian without
  initializing or changing its workflow state. No unrelated project migration,
  source commit, marketplace publication or installed plugin-cache replacement
  was performed. This is command/test evidence, not a retroactive WM gate receipt.
