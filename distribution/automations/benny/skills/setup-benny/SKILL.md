---
name: setup-benny
description: "Prepare Benny's two-stage triage and reproduction workflow and check the allowed environment before use."
---

# Set up Benny

1. **Choose the pack.** Read [the manual entry](../../FOR_AGENTS.md). Check access to the exact pstack version and required shared principles. Keep this pack out of normal skill discovery. Never change project or user settings as a side effect.
2. **Adapt the configuration.** Start with [the example](../../templates/configuration.example.yaml). Keep a selected, user-owned configuration outside the pack. Do not write until scope and path are approved. No credentials in configuration.
3. **Fill required choices.** Confirm channel, trusted coordinator IDs, repository, default branch, tracker and compensation action, team, labels, attachment retention, time bounds, approved models and control surface. Keep unresolved placeholders blocking. A worker must have zero posting capability.
4. **Check capabilities.** Distinguish reads, thread replies, edits, dedupe, tracker creation and compensation, draft PR and isolation. Do not test on live destinations. Record missing entitlements. A workspace with inherited Slack write access cannot host a worker.
5. **Map routing.** Use [the example](../triage-issue-reports/references/routing.example.md) and current ownership. Default to no pings or guessed teams.
6. **Check control.** Adapt the [feature map](../reproduce-and-fix-issues/references/feature-map.example.md) and [control adapter](../reproduce-and-fix-issues/references/control-adapter.md) to an approved test fixture. No production account or service.
7. **Prepare the two passes.** Review [triage](../../templates/triage-automation-prompt.md) and [reproduction](../../templates/reproduce-automation-prompt.md) separately. A draft, a supported scheduled task and an active event subscription are different. Do not register automations or call provider backends. Use a supplied event and return drafts until a separate environment establishes all required checks.
8. **Test thread safety.** Rehearse a synthetic parent, duplicate event, reply, changed parent, unknown identity, conflicting markers, failed reply after tracker creation, prior fix and timeout. Assert no root post, no duplicate action and no child write. Stop and report gaps before use.
