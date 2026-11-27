---
name: using-e2e
description: Coordinate software development from requirements through design, planning,
  implementation, verification and archive. Select the legal stage before invoking
  another WM skill.
---

# Using E2E

This is the only WM development controller. The host owns the model loop, permissions and sandbox; WM owns process contracts and evidence. Preserve existing user authorization.

Prefer the hook's `WM absolute launcher`: run its `argv_prefix` plus the subcommand, with `workdir` as the tool working directory. If the hook supplied no launcher, resolve the bundled `../../scripts/wm.py` relative to this SKILL.md and run `python <that-absolute-path> --repo <project> bootstrap`. This explicit read-only bootstrap also works without PyYAML. Never guess a cache version or depend on a bare `wm` being on PATH. When ready, use the returned absolute launcher; readiness does not establish live hook activation.

Read `brief` and [workflow](references/workflow.md), then the relevant sections of [runtime](references/runtime.md). If the runtime remains unavailable, disclose the cause. Existing user authorization may support scoped local work recorded with `bootstrap --record-degraded --reason ... --authorization <existing-reference> --scope ...` before mutation. This records the initial file hashes and grants no additional permission; it cannot approve design, advance a gate, accept tasks or support a formal completion claim. If recording is also unavailable, continue authorized inspection/planning and report that limit. Use `recovery --degraded-record <record>` after restoring the runtime to reconcile from the earliest incomplete gate; never manufacture earlier evidence.

Use `status` or `recovery --change <name>` for details; initialize with `init --no-gitignore` only when needed. Migrate changed workflow/registry checksums before resuming. Never recreate missing historical evidence.

## Stage routing

| State | Primary skill | Required support in order | Exit evidence |
|---|---|---|---|
| clarify | requirements-analysis | none; requirements-research and browser-research when facts are missing | Goals, boundaries, constraints and unresolved questions |
| specify | requirements-specification | technical-design, conditional frontend-design, test-design | Proposal, delta specs, complete design, test design and existing approval |
| tasks | development-planning | none | Sole tasks.md, runnable Check definitions and task baseline |
| apply | feature-development | TDD and applicable profiles; test-execution as needed | Each independent task's current acceptance and receipt |
| verify | change-verification | test-execution, code-review | Current checks, review, requirement/scenario run-ID coverage and verification.json |
| close | specification-sync | none | Validated specification transform and synchronized snapshot |
| archive | change-archive | none | Portable archive evidence and integrity manifest |

Keep these seven stable state IDs. Skills are capabilities, not extra workflow states. Research is conditional; tests and implementation iterate. Git commits can occur during development and are not an archive prerequisite.

## Execute a handoff

1. Compare the user's requested outcome with the active and other open changes shown by `brief`; select the matching change explicitly or initialize a new one. Do not treat the currently selected change as proof that its scope covers the request. Select the earliest incomplete legal stage. Announce the change, stage and task. Keep process artifacts under `sdd/`; tasks.md is the only implementation plan.
2. Create the primary `wm handoff --scope <repo-relative-paths>` before work. It records scope and does not invoke a model.
3. Invoke a support/profile with `handoff --skill <name> --parent <running-primary-id> --scope <subset>`. Required supports return in order to that same parent. Run conditional frontend-design after technical-design and before test-design. Only frontend-design writes `## Frontend design`.
4. Finish supports with their actual artifact paths, then finish the primary and call advance. The runtime rejects missing, reversed, stale or unrelated-parent required evidence. Scope or input changes require reconciliation and repeated affected work.
5. During apply, execute one ready independently acceptable task. Use TDD for behavior changes, reproduced root-cause debugging and applicable technology profiles. Before implementation, run `preflight --project <repo> --plan <change>/verification-plan.json --json` for declared environment prerequisites; `check` repeats these before starting the process. Every task declares Check IDs; run `wm check`, mark only accepted work, finish-handoff and advance. Continue ready tasks under existing authorization.

CodeGraph structural evidence or its exact unavailable/stale condition plus targeted fallback belongs in design. Record frontend applicability explicitly; confirm design only after technical, frontend and test design are complete. Do not infer consent from files.

`change-initialization` scaffolds an assigned change; `change-management` updates planning and returns to the earliest invalid gate. `git-worktree-management` supplies optional workspace isolation. `code-commit` handles separately authorized local commits; never infer authorization to push, merge or publish.

## Verification and delivery

Run fresh focused and relevant broad tests, static/build checks, applicable browser evidence and coverage. Required test-execution owns actual runs; code-review records findings with honest self/independent mode; change-verification reconciles all evidence. Resolve blockers before closure. Use `wm review` and `verification-summary`. For supported structured test reports, declare `test_report` in the check; the summary distinguishes executed, failed and skipped cases. Without a report, counts are unknown: never infer test counts from exit zero or treat a conditional early return as exercised acceptance.

Sync against the captured durable preimage, validate and baseline it, then archive. Batch archive iterates an explicit list serially with each change's own gates and handoff. Archived, integrity-valid and delivered are distinct claims.

Before delivery, update or create a discoverable project document for reusable findings from the work: observed external behavior and evidence, implementation decisions, build/deploy commands, unverified physical or service effects, and the next safe verification step. Link it from `verification.md` and keep transient tokens or personal data out. Use an existing README/runbook when suitable; this is project knowledge, not a second task plan or a substitute for executable checks. If a deployment or hardware interaction is deferred, record that boundary explicitly rather than claiming end-to-end verification.

Use doctor, eval and verify-archive for diagnostics. Host-specific hooks require trust and supported events; they are not full write isolation. Parallel batch checks require distinct host-prepared workspaces, serial integration and final revalidation. Do not start independent reviewers unless requested or otherwise authorized.

Legacy invocation names normalize through registry aliases. They do not create duplicate discoverable skill directories. Reinstall or reload rebuilt packages to update installed caches; source edits alone do not do so.
