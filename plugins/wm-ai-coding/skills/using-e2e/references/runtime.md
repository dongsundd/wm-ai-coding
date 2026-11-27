# WM runtime protocol v2

WM is a local development controller. It does not authenticate reviewers, run the model loop, sandbox subprocesses, enforce every write path or create tamper-proof attestations. Host permissions remain authoritative.

## Start, migration and recovery

All CLI output is JSON. In Codex, the bundled hook uses host-provided `PLUGIN_ROOT` to run `python -m wm_ai_coding` from the plugin's `scripts` directory. It returns `WM absolute launcher` with `python`, `workdir`, `repo`, and `argv_prefix`; run that argv with `workdir` as the tool working directory. For example, append `brief` or `init --no-gitignore` to `argv_prefix`. Never depend on `wm` being on PATH or ask the model to derive the installation directory. `init --no-gitignore` initializes state without modifying Git policy. `init` without that switch additionally maintains managed ignore rules and may remove active process artifacts from the Git index, only within repository authorization. Archived tasks, reports and portable evidence are retained.

The `wm` command spelling in workflow examples below denotes `argv_prefix`, not a separate executable to locate.

When hook context is missing, run the explicitly bundled `../../scripts/wm.py` resolved from using-e2e/SKILL.md with `--repo <project> bootstrap`. This stdlib startup path works without loading workflow dependencies. It checks Python, PyYAML and bundled assets, returns precise missing checks and supplies the same absolute launcher when ready. It neither initializes the project nor installs anything; hook activation remains unverified.

If the runtime is unavailable, `bootstrap --record-degraded --reason <cause> --authorization <existing-user-reference> --scope <repo-relative-paths>` records an explicitly unverified baseline under `.wm/degraded/`. Use it before authorized scoped mutations. It does not change `.wm/state.json`, create acceptance or authorize deployment. `bootstrap --reconcile-degraded <record>` works without the controller and reports changes within the captured scope. Once available, `recovery --change <matching-change> --degraded-record <record>` adds the same reconciliation to the normal recovery packet without advancing a stage. Reconcile planning and run real current checks; neither command retroactively creates receipts.

Use `reconcile`, `select <change>`, `status --json`, `brief --change <name>`, `recovery --change <name>` and `doctor`. Brief is bounded to 2KB and lists other open changes so the controller can check whether the selected change matches the request. This is a scope hint, not authorization to change selection automatically. Doctor is read-only; missing assets are never generated as a repair. `validate`, `verify-archive`, `doctor`, `batch`, and `eval` return nonzero for an invalid result.

`workflow.yaml` plus `skills/registry.yaml` determine the protocol checksum. `migrate` keeps archived history, invalidates active old task receipts/handoffs and returns implementation-stage work to task baselining. Planning authorization must still match its current fingerprint. No upgrade invents consent or restores missing files.

## Planning and tasks

`wm condition frontend_surface_changed true|false --change <name>` records applicability. True requires a non-empty Frontend design section. Structural analysis is mandatory before tasks (record exact CodeGraph condition and fallback when unavailable). `approve design --reference <existing-authorization>` records an operator/host assertion bound to proposal, delta specs, design and frontend condition. `baseline tasks` binds task definitions to those inputs.

Each task has a unique `### Task N: outcome` heading, the six checkbox fields Requirement/Outcome/Files/Interfaces/Acceptance/Verification, optional `- Depends on: task-N`, and one or more `- Check: <check-id>` lines. Interfaces states Consumes/Produces, including none where applicable. Dependencies cannot be missing, cyclic or completed out of order. Each Check must resolve to an executable check with matching `task`.

Checkboxes are normalized out of the definition hash. Completing a task requires a current successful run from the same root handoff, then a completed handoff and `advance`. A saved receipt records its completion snapshot. Later source edits do not erase that historical fact; final integration is separately reverified against current full source. Changes to planning/task definitions invalidate those receipts.

## Handoffs

```
wm handoff --change <name> --scope src tests sdd/changes/<name>
wm handoff --change <name> --skill python-development --parent <id> --scope src
wm finish-handoff <id> --change <name> --result completed --output <existing-files>
wm advance --change <name>
```

The registry distinguishes stage, support, profile and operation roles. Support/profile calls require a running parent and cannot expand its scope. Completion returns to the parent. Only the controller advances; a stale stage/task handoff cannot advance the next task. Packets contain task/workspace/trace identities and a before-file inventory. Completed returns compare actual changed/deleted/created files with scope, including process documents; `.wm` and standard generated/cache directories are excluded. This is a guardrail, not a filesystem security boundary.

Failed/blocked/scope_changed returns require a reason and block the change. Resume after resolving the cause. A running legacy packet lacking inventory must be settled as failed and retried. Archive settles its handoff itself because paths move.

change-initialization, change-management and code-commit are registered operations at legal stages; they cannot bypass gates, create task receipts, replace a primary-stage return or synthesize approval. change-archive includes batch mode: controller iteration over separately verified changes, each with its own scoped handoff.

## Ordered lifecycle support

workflow.yaml declares ordered required_skills. specify requires technical-design then test-design; when frontend_surface_changed is true, frontend-design is inserted between them. verify requires test-execution then code-review. Parent packets expose the required list. These are capabilities within existing states, not new state IDs.

Required supports use the active primary parent ID and cannot use a profile/support parent as a substitute. Starting a later support requires earlier successful current returns. Completing the primary and advancing recheck those records. Repeated or recovered primary handoffs must collect their own evidence; another parent's records do not count.

Technical-design identity covers proposal, delta specs and design excluding the frontend-owned section. Frontend-design identity adds that section to structural design identity. test-design produces test-design.md, which joins the planning fingerprint only when present, preserving old artifact identity for historical changes without that file. Test-design changes invalidate approval. Before baselining new tasks, a workflow requiring test-design must have that artifact; legacy changes missing it must return to specify and reconcile their approval.

test-execution and code-review bind current source, planning, task definitions, verification plan and declared environment. Review also binds review.json. Test execution must have current passing declared checks; review must have a valid current structured report and no blocking findings. Source changes during review require repeating tests and review. Required returns are local process evidence, not authenticated model execution.

Legacy names are accepted by handoff and role lookup through registry aliases and reported as requested_skill beside the canonical skill. research-with-playwright maps to browser-research in planning and test-execution in apply/verify. Aliases do not restore old host slash-command discovery or wrapper paths. After source changes, reinstall/reload the package; existing sessions may still have cached skill catalogs.

## Executed checks and environment

Checks may declare `preflight` as typed conditions: `{"kind":"env","name":"TEST_DATABASE_URL"}`, `{"kind":"file","path":"config/test.json"}`, `{"kind":"executable","name":"cargo"}`, or `{"kind":"tcp","host":"127.0.0.1","port":15432}`. These only inspect state; they do not start services, install packages or run shell commands. TCP checks accept IP literals or localhost and establish reachability, not database identity, credentials or isolation. Mutation tests must independently verify their exact test database. `preflight --project <repo> --plan <change>/verification-plan.json --json` checks all declared conditions before implementation, and `check` repeats them before executing argv. Preflight environment values are hashed in execution identity and never emitted.

For JUnit XML, declare `"test_report":{"format":"junit","path":".wm/reports/tests.xml"}`. The command must regenerate this report on every run. WM snapshots it alongside the logs and reports total, executed, passed, failed, errors and skipped counts. Missing, unchanged, malformed, empty, failing or wholly skipped reports cannot pass on exit zero. Partial skips also fail unless the approved plan explicitly sets `allow_skips:true`; counts remain distinct. `verification-summary` aggregates reported counts and labels checks without reports as having unknown test counts. A framework that labels an early-returning test as passing cannot be distinguished from a real test by parsing XML: use explicit framework skips and meaningful assertions. Counts do not establish scenario coverage. Report snapshots are integrity-checked and travel with archived run evidence.

`verification-plan.json` is a coverage declaration, not another implementation plan:

For a native app frontend, set top-level `"frontend_runtime": "native"` to record that browser acceptance has no target. Web frontend changes still require a current browser-kind check with target and artifacts; omit this field or use `"web"`. Declaring a browser check on a native change still requires its evidence.

```json
{"checks":[{"id":"task-1","task":"task-1","kind":"test","argv":["python","-m","unittest"],"requirements":["auth::R1"],"scenarios":["auth::R1::success"],"environment":["APP_MODE"],"artifacts":["requirements.lock"]}]}
```

Run `wm check <id> --change <name> --timeout 300`. Argv executes with shell=False, bounded timeout, repository cwd, host privileges and file-backed stdout/stderr. Timeout stops the direct process, not all descendants; checks must not leave background workers. No manifest grants authorization by itself.

Runs under `.wm/runs/<id>` record check/task/stage/handoff/workspace/trace identities, inputs/outputs, elapsed time, output sizes and log hashes. Environment identity includes runtime/Python identity, resolved executable bytes, hashes of explicitly declared environment values and declared artifact bytes. It does not capture all external services, symlink targets, installed packages or process environment. Declare relevant lock files/generated outputs and target versions explicitly; never use the fingerprint as a hermetic-build claim.

Source hashing includes untracked files but omits `.git`, `.wm`, `sdd`, CodeGraph/browser metadata, worktrees and standard dependency/build/cache folders. It conservatively rehashes current bytes, not just mtimes. Final checks must all pass, be the latest attempts and match current plan/source/environment with intact logs. A source-mutating check is not current acceptance.

## Structured verification and review

Write a review input JSON with `reviewer`, `mode` (self or independent), and findings containing severity (blocking/warning/info), message and resolved boolean. `wm review --file <input> --change <name>` binds the asserted review to planning and source. Independent means host-asserted identity, not authenticated independence. Unresolved blocking findings or stale review fail verification.

For frontend acceptance declare a browser check with `kind: browser`, exact `target`, scenario coverage and non-empty `artifacts`; run it and pass its run IDs as `browser_runs` in the review input. Artifacts must exist and are fingerprinted. CLI-only changes record browser acceptance as not applicable rather than fabricating browser runs.

After checks and review, `wm verification-summary --change <name>` writes `verification.json` only if evidence is valid. Every requirement/scenario maps to corresponding latest run IDs. `verification.md` explains semantic review, residual risks and Ready for archive; prose alone is insufficient.

Preserve reusable project findings outside transient runtime state before delivery. Add them to an existing project README/runbook or a concise project knowledge document and link it from `verification.md`. Separate observed API/device behavior from inference, record exact source paths or run IDs, note build/deploy commands and environment, and state which physical effects or external services were not verified. This does not create another workflow gate or excuse missing checks.

## Specification sync and archive

Entering close captures the durable spec preimage. `wm sync --change <name>` applies explicit ADDED/MODIFIED/REMOVED/RENAMED requirement-block transforms, preserving unaffected content; missing/conflicting targets fail. RENAMED uses consecutive `- FROM: ` and `- TO: ` backtick requirement headings. `baseline specs` independently compares the entire expected tree, not just names. Interrupted sync accepts only old-or-expected per-file values; unrelated drift blocks. Explicit approved REMOVED deltas can retire a last capability.

`wm archive` validates all gates, exports final and task-acceptance runs/logs plus receipts, writes archive-manifest.json, persists move intent and renames to `sdd/changes/archive/YYYY-MM-DD-name`. Retry interrupted moves. Identity covers JSON, Markdown, logs and attachments. Manifest hashes detect changes; they are not authenticated attestations.

`wm verify-archive <directory>` works without `.wm` state. Status and recovery report lifecycle separately from current integrity. Missing/changed/unknown assets never return delivered. Archived is not proof of integration or deployment. Old missing history remains an explicit finding until trustworthy assets are restored externally.

After a validated archive intent moves the directory, recovery compares the complete destination tree with the pinned source_digest, including the manifest and exported evidence. It does not rerun live checks through old change-local artifact paths. Missing or changed destination content still fails. The resulting claim concerns the accepted snapshot; later source/runtime changes require their own verification rather than changing historical evidence.

## Host adapters, batching and diagnostics

Plugin hooks are generated for Codex; trust and event support are host concerns. DSH uses the exported normalized bridge contract and requires host-side event integration. `wm hook <host> <event>` accepts JSON on stdin. PreToolUse checks explicit write/patch targets, denies direct runtime-state edits, and permits only literal controller invocations or exact declared shell checks; complex shell operations require host review. Already-running shell input, specialized/hosted tools, background processes and external writes may bypass hooks. Stop permits pause; explicit completion claims require valid closure.

`wm batch --file <jobs.json> --max-parallel 2` executes checks in distinct existing workspaces supplied by the host. Jobs have task/workspace/check; the controller resolves argv from that task's declared check and verifies readiness against the task graph. The low-level runner also rejects unresolved dependencies. Duplicate/nested workspaces are rejected; source mutation fails results. No agents are launched and no code is merged. Batch results never advance tasks: integrate serially and run final checks in the target workspace.

`wm eval` reports named deterministic protocol cases, not live model routing accuracy. Run the unittest suites for broader regressions. State revisions and handoff/run trace IDs correlate local events; token/cost and complete model/tool traces remain host-owned. A durable event outbox makes a committed state successful even if event append fails; `flush_events` replays pending entries idempotently.

Build releases with `python scripts/wm.py release build` and verify with `python scripts/wm.py release verify --mcp`; manifests share version 0.9.3 and a content manifest. Run the suite with `python -m unittest discover -s scripts/tests -v` from the plugin directory. Install the optional CLI with `pip install ./scripts`; wheels contain runtime modules plus workflow and registry data, excluding tests. Rebuild after source changes. Reinstall/reload the released plugin to replace stale caches; source edits never silently rewrite installed plugins. Python >=3.11 and PyYAML are required for the managed runtime; bootstrap diagnosis remains usable without PyYAML. Cross-platform launcher resolves platform executable names without implicit installs.
