# Xiaotai workflow retrospective (2026-11-13)

## Observed execution

The HarmonyOS replacement was built, tested and installed on a connected phone. The latest device-card change removed the menu and detail/confirmation pages, retained sensor history, and added direct switch commands for configured lights, air conditioners, fresh-air units and media devices. Fifteen model tests and the signed HAP build passed. Installation, launch and a screenshot confirmed the device page layout. No physical switch command was sent, so device execution remains unverified.

## Process breaks

1. The optional `wm` console script was absent from PATH. The agent treated this as a blocked controller even though the installed plugin includes `scripts/wm.py`; invoking that source entrypoint works against the repository.
2. `brief` showed only the selected `harmony-cloud-account` change at `clarify`. A separate `harmony-native-app` change existed at `verify`. The selected change did not describe the later device-card work. A cached selection is insufficient evidence of task scope.
3. Later app work was recorded in implementation and deployment notes but was not reflected in a current OpenSpec task/verification set. Unit and build results were real, yet they did not constitute a completed WM change. The runtime correctly reports the native-app change's missing verification gate.
4. The phone check established visual and launch behavior. It did not establish cloud command acceptance or physical action. Delivery notes must keep these claims separate.

## Recovery path for future changes

Start with `wm brief`, using `python <plugin-root>/scripts/wm.py` if needed. Inspect all open changes and select or initialize the one matching the request. Reconcile proposal, design, task and check scope before implementation. During verification, run declared checks and record their run IDs. Keep observed API behavior, APK evidence, build/deploy commands and untested device effects in a project runbook linked from `verification.md`. Archive only after current verification and specification sync pass. Rebuild and reload the plugin after source changes; a source checkout does not update an already cached installation.
