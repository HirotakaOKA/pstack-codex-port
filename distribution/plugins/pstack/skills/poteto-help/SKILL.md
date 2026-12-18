---
name: poteto-help
description: "Guides users through pstack setup, $pstack:poteto-mode, and picking the skill, playbook, or principle for a task. Type $pstack:poteto-help with a question."
---

# Poteto help

Answer the user's question before suggesting setup. Start with the requested outcome and choose the smallest matching workflow. If troubleshooting, check the client, selected plugin source and the last actual step. Never start an example task, save settings or install anything just because someone asks for help.

## Get set up

Select **pstack** from **pstack-local** in the Codex plugin directory after registering the local marketplace. In CLI use `/skills` or `$` to choose the entry at this package's path. The expected qualified form is `$pstack:poteto-mode`. In other hosts use the available picker and verify the selected source. Do not guess between similarly named skills. The 59 explicit entries can be absent from automatic suggestions. The optional `$pstack:setup-pstack` can be suggested for model preferences but never saves silently. See [Codex usage](../../usage.md).

## Start a task with `$pstack:poteto-mode`

Give a goal, what to preserve and a check. Name the endpoint, such as plan only or diagnosis only. Ask explicitly to continue across turns. Say “exit poteto-mode” to stop. Reattach after a context change if needed. On “new task”, select a fresh playbook. No host mode, persistence or service is switched on by this request.

## Pick a skill

The default answer is `$pstack:poteto-mode`, which runs most of the others when its steps need them. Name a skill directly when the user wants more or less of something than the playbook gives. Read the skill before you recommend it, and give one example prompt.

| The user wants to | Skill |
|---|---|
| Do any non-trivial task with rigor | [`$pstack:poteto-mode`](../poteto-mode/SKILL.md) |
| Check that the agent understood their goal and the problem before it starts | [`$pstack:in-your-own-words`](../in-your-own-words/SKILL.md) |
| Get a prompt rewritten deeper, not bigger, before sending it: what a top professional would add, their raw material and methods, and an outside check. It returns the prompt and doesn't do the task | [`$pstack:sharpen`](../sharpen/SKILL.md) |
| Learn the expert words for what they're building, including words borrowed from neighboring fields, with every cited source checked, and get their description rewritten with them | [`$pstack:reframe`](../reframe/SKILL.md) |
| Know how code works now, or where new code should live | [`$pstack:how`](../how/SKILL.md) |
| Know why code is shaped this way, or where a number came from | [`$pstack:why`](../why/SKILL.md) |
| Understand a change or subsystem, explained plainly | [`$pstack:teach`](../teach/SKILL.md) |
| Catch up on their own recent work on a topic | [`$pstack:recall`](../recall/SKILL.md) |
| Catch up on what changed in this chat since their last message, in plain words and small visuals, with every item waiting on them listed and decidable from the reply alone | [`$pstack:ketchup`](../ketchup/SKILL.md) |
| Catch up like `$pstack:ketchup`, in a short subtitled video of slides, with the waiting calls as text under it | [`$pstack:ketchup-video`](../ketchup-video/SKILL.md) |
| Know what a small diff could break outside itself | [`$pstack:blast-radius`](../blast-radius/SKILL.md) |
| Settle types and module shape before code that crosses a function boundary | [`$pstack:architect`](../architect/SKILL.md) |
| Get several attempts at one brief, merged into the best one | [`$pstack:arena`](../arena/SKILL.md) |
| Run parallel checks over slices, or race workers, in scoped Codex workspaces | [`$pstack:swarm`](../swarm/SKILL.md) |
| Have different models review a diff and try to break it | [`$pstack:interrogate`](../interrogate/SKILL.md) |
| Fix a bug test-first when a cheap local test exists | [`$pstack:tdd`](../tdd/SKILL.md) |
| Apply TypeScript rules to `.ts` or `.tsx` work | [`$pstack:typescript-best-practices`](../typescript-best-practices/SKILL.md) |
| Strip comments before review, using a reviewer that didn't write them | [`$pstack:no-comments`](../no-comments/SKILL.md) |
| Clean AI tells out of prose | [`$pstack:unslop`](../unslop/SKILL.md) |
| Write docs, an RFC, a README, a PR description, or a commit message to a standard | [`$pstack:technical-writing`](../technical-writing/SKILL.md) |
| Hear the last reply again in plain words | [`$pstack:bro`](../bro/SKILL.md) |
| Give agents a scripted way to drive the app and prove behavior | [`$pstack:create-verification-skill`](../create-verification-skill/SKILL.md) |
| Bring a verification skill and its feature map back in line with the app | [`$pstack:maintain-verification-skill`](../maintain-verification-skill/SKILL.md) |
| Formally verify a race, invariant, or other property that tests rarely reach | [`$pstack:create-formal-verification-skill`](../create-formal-verification-skill/SKILL.md) |
| Bring a formal verification back in line after the code it covers changed, and learn whether a failure is drift or a bug | [`$pstack:maintain-formal-verification-skill`](../maintain-formal-verification-skill/SKILL.md) |
| Show a TLA+ model or a Lean 4 proof as Mermaid charts, with the shortest path to each rule break or unproven gap | [`$pstack:statechart`](../statechart/SKILL.md) |
| Vet a performance number before reporting or acting on it | [`$pstack:benchmark-checklist`](../benchmark-checklist/SKILL.md) |
| Run a large or cross-cutting change, or one to review after stepping away | [`$pstack:figure-it-out`](../figure-it-out/SKILL.md) |
| Keep a decision log during a run, and review it afterward | [`$pstack:show-me-your-work`](../show-me-your-work/SKILL.md) |
| Pick a model for each role and a reasoning budget | [`$pstack:setup-pstack`](../setup-pstack/SKILL.md) |
| Turn their own working habits into a personal mode skill | [`$pstack:automate-me`](../automate-me/SKILL.md) |
| Turn what a finished task taught into skill edits | [`$pstack:reflect`](../reflect/SKILL.md) |
| Stop agents from repeating the same mistakes in this repo | [`$pstack:correct`](../correct/SKILL.md) |
| Audit agent-facing prose, replace enforceable rules with code and checks, and prune the rest by blinded ablation | [`$pstack:no-prose`](../no-prose/SKILL.md) |
| Prepare a button UI for an authorized Grok Bot webhook | [`$pstack:make-bot-ui`](../make-bot-ui/SKILL.md) |
| Find their way around pstack | `$pstack:poteto-help` |

If a skill directory next to this one is missing from the table, read its frontmatter and route by its description. The `principle-*` directories are covered under principles below.

Close calls:

- `$pstack:how` explains what the code does. `$pstack:why` explains the reasons. `$pstack:teach` runs one or both and explains the result plainly.
- `$pstack:arena` gives every worker the same brief and merges the best parts. `$pstack:swarm` splits work into slices or a race and returns one report.
- `$pstack:interrogate` reviews the diff. `$pstack:blast-radius` looks for breakage outside the diff and proves the one fact that makes the change safe.
- `$pstack:recall` rebuilds context across recent chats. `$pstack:ketchup` covers only this chat since the user's last message. Resuming one specific chat or branch is the Session pickup playbook.
- `$pstack:figure-it-out` designs one rigorous run. The Autonomous run playbook drives one task to a finish condition.
- `$pstack:correct` starts from recurring agent mistakes and encodes fixes. `$pstack:no-prose` audits existing docs, rules, and skills top-down and deletes prose that fails blinded ablation.


## Playbooks and principles

Consult [the 22 playbooks](../poteto-mode/routes.md) and the Principles index in [poteto-mode](../poteto-mode/SKILL.md). Read applicable leaves in full. A workflow can refer to another leaf explicitly without changing automatic selection. For multi-phase planning ask poteto-mode for a plan only. For examples use [recipes](references/recipes.md) and [prompting](references/prompting.md).

## When a run drifts

Identify the first missing check. For absent workers inspect permissions, capacity and exact paths. For a stalled run restate the measurable predicate and budget, inspect the evidence, then resume only after checking outstanding effects. Distinguish serial work from independent review. A missing external control or model means the corresponding result is unverified.

## Make pstack your own

Offer **automate-me** for personal conventions or **reflect** for concrete edits from this conversation. Preserve installation and authorship. Keep personal information local. Answer in the user's language with an example they can paste, then stop.
