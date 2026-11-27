# WM AI Coding Harness

WM is a development workflow and evidence controller for a host coding agent.
It routes reusable skills through an OpenSpec-style lifecycle, records scoped
handoffs, executes acceptance checks, and preserves portable archive evidence.
The host supplies the model loop, tool permissions, sandbox and agent sessions.

## Install and start

Use Python 3.11 or newer. Codex uses `PLUGIN_ROOT` to run the bundled
`wm_ai_coding` module; the hook supplies absolute Python, module working-directory
and project paths for later commands. For source-checkout development, run
`python -m wm_ai_coding --help` from `scripts/`.
Install the global CodeGraph and Playwright MCP executables separately; run
`python scripts/wm.py preflight --json` to inspect availability. MCP
configuration uses a platform-neutral executable resolver and never installs
dependencies implicitly.

Ask the host to use `using-e2e`. Start a repository with the absolute
launcher returned by the Codex hook and `init --no-gitignore`, then
inspect `status`, `brief` and `doctor`. The plugin does not require an installed
`wm` console command, and the model must not infer the plugin installation path.
If a hook supplied no launcher, resolve `scripts/wm.py` from the known installed
skill/package location and run `python <absolute-path>/scripts/wm.py --repo <project> bootstrap`.
This read-only path works even without PyYAML and reports missing prerequisites
instead of a dependency traceback. A ready launcher does not prove live hook activation.
Compare the selected change with the other open changes reported by `brief` before
continuing a task, and select the change that actually covers the request.
Only opt into managed Git-index maintenance when repository policy permits it.
Read [the runtime protocol](skills/using-e2e/references/runtime.md) for the full
planning, task, review, specification-sync and archive contracts.

`scripts/wm.py` is the shared source entrypoint for workflow, hook, MCP,
dependency and release commands. Runtime modules live under
`scripts/wm_ai_coding/{commands,lifecycle,evidence,integrations,infrastructure}`.
Development tests live under `scripts/tests/{unit,integration,acceptance,support}`;
shared paths and fixtures belong to `support`, and tests are excluded from wheels.
Each tool command owns its arguments, process input/output and exit codes;
`commands/registry.py` registers the real argument definitions and handlers for
both help and execution. Integration services accept explicit values and return
data or results, without CLI entrypoints or process stream handling.
Workflow commands take `--repo` before the subcommand; tool arguments follow
their command, for example `wm preflight --project <repo> --json`.
`wm --repo <repo> hook <host> <event>` uses the explicit repository; without
`--repo`, hook context is discovered from the payload's `cwd`.

Version 0.9.2 organizes [24 skills by development activity](skills/README.md):
requirements research and analysis, specification, technical/frontend/test design,
planning, implementation, tests, review, local commits, specification sync and archive.
The seven runtime states remain stable. Required design and verification supports
have ordered, current handoff evidence. Old WM handoff names normalize through
registry aliases; host skill discovery and filesystem paths use the new names.
Run `wm migrate` after upgrading and rebaseline active tasks; historical archives
are not rewritten. Test design is required before implementation.

Version 0.9.3 adds startup recovery, explicitly unverified degraded-work records,
typed environment preconditions, and opt-in JUnit evidence counts. If managed
execution is unavailable, record authorized scope and baseline with
`bootstrap --record-degraded --reason <cause> --authorization <existing-reference> --scope <paths>`
before local changes. Reconcile with `recovery --change <matching-change> --degraded-record <path>`
after restoring the runtime. This does not advance stages or manufacture receipts.

Declare check `preflight` conditions for environment variables, local files,
executables and TCP endpoints. Inspect them with
`preflight --project <repo> --plan <change>/verification-plan.json --json`; they
are repeated before each check, without installing anything or exposing environment values.
Database reachability does not establish test isolation; mutation tests must check
the exact target separately.

Checks can declare `test_report: {"format":"junit","path":".wm/reports/tests.xml"}`.
Exit zero alone cannot pass a missing, stale, empty or failed report. Skipped cases
remain separate from executed cases and require an explicit allowance. Verification
summaries include report counts and identify checks with unknown test counts.
Reports are copied with portable evidence. See the runtime protocol for limits
and the [workflow recovery notes](docs/workflow-startup-recovery.md) for verified behavior.

## Releases and hosts

`python scripts/wm.py release build` generates version-aligned portable and
Codex manifests and seals bundle content. Rebuild after any package change.
`python scripts/wm.py release verify --mcp` checks the bundle and locally initializes
both MCP servers without running browser actions.

Codex uses an explicit hook file; there is deliberately no shared default
`hooks/hooks.json`. Reload or reinstall the new release to replace old cached code. Review/trust hooks in the host before relying on them. The DSH
normalized hook bridge is available to an integrating host plugin; this package
does not automatically install a Cordis plugin. Hook/schema tests do not establish
live host event activation. No marketplace publication is performed by the build.

## Verification and limits

Run `python -m unittest discover -s scripts/tests -v` from this directory and `wm eval` for
named deterministic protocol cases. These checks do not measure model routing
accuracy, token cost or independent-review quality. Review mode explicitly records
self or host-asserted independent review.

Task receipts preserve completion-time evidence; final verification checks current
integrated source. Archive manifests and bundled logs remain usable without local
`.wm` state. `wm verify-archive <directory>` checks integrity without claiming
authenticated attestation. Missing historical artifacts are reported, not recreated.
Before delivery, link reusable findings from `verification.md` to a project README,
runbook or knowledge document. Record observed behavior, commands, evidence and
untested external effects so a later contributor can resume without repeating analysis.

Batch checks use disjoint host-prepared workspaces. They do not launch coding
agents, merge worktrees or replace final acceptance in the integration checkout.
Process timeouts stop the direct subprocess; do not leave background descendants.
