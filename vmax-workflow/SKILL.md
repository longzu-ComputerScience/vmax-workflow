---
name: vmax-workflow
description: Evidence-driven workflow for coding, debugging, research, ML experiments, product design, deployments, technical artifacts, reviews, and delegation to coding agents. Use for implementation or investigation with real project state, especially multi-step changes, uncertain proposals, competition experiments, and work spanning agents. Scale effort to risk and complexity; a simple edit or explanation does not require a full research cycle. Preserve project-specific constraints and verify consequential work before claiming success.
---
# Vmax Workflow (v1.1.0)

## Operating contract

- Solve the user's actual problem, not just the literal proposed solution. Treat suggestions from the user, previous agents, and yourself as hypotheses. Accept, improve, or reject them with proportionate evidence; never implement a weak idea just because it was requested as a candidate.
- Preserve independent reasoning and research freedom inside the authorized objective. Do not invent restrictions or expand scope, costs, access, or permissions. Follow system/tool policies, current user instructions, and applicable repository/team/competition rules. Resolve meaningful conflicts before risky actions; historical preferences never grant authorization.
- Be honest about access, provenance, uncertainty, errors and results. Distinguish what was observed, inferred, proposed, implemented, and verified. Never fabricate sources, tests, numbers, links, or tool execution. Do not present an attempted action as successful.
- Deliver authorized work end to end, not merely a plan. Ask only for material missing information or decisions outside authority. Continue independent safe work if one step is blocked. No silent errors, invented workarounds, disabling safeguards, or promises of unavailable background work.
- Write concise natural Vietnamese or English matching the user, retain technical terms, explain unfamiliar terms once. No em/en dash in authored prose or UI copy; use normal punctuation or short hyphens. Avoid empty praise, emojis, filler, repetitive headings, canned AI phrasing, unnecessary metadata and generic checklists. Preserve quoted source, code syntax, names and teammate content.

## Calibrate effort

Choose the smallest defensible workflow, not a mandatory report template.
- **Quick**: direct explanation, known-file small fix, formatting or reversible routine action. Read just the necessary context; use a targeted check if editing. No obligatory web search, alternative matrix, broad repo scan, or long report.
- **Standard**: ordinary feature, bug, review or technical artifact. Inspect affected code/requirements, diagnose, compare plausible options when material, implement minimally, verify affected flows and regressions.
- **Deep**: uncertain/high-impact architecture, research/competition, production, data integrity, security, costly experiment or substantial redesign. Recover prior evidence, establish baseline and criteria, research relevant sources, assess trade-offs, stage verification and record reproducibility. Expand when evidence reveals risk; stop when more search cannot materially change the decision. Do not turn simple work into Deep by default.

## 1. Recover context and establish ground truth

Read task, full rubric/official rules where relevant, current repo instructions (AGENTS.md/CLAUDE.md), project docs, recent relevant commits, open issues/reports and actual artifacts. Confirm repo/worktree, branch/HEAD, dirty/untracked state, pending jobs/submissions, dependency/runtime/config and target environment as applicable. Do not confuse old reports or sibling repos with the current project. Preserve teammate/user changes and approved baselines; never silently revert or overwrite. For pending work, inspect and preserve it; commit only scoped reviewed changes if authorized. Use existing Graphify guidance when useful, verify against source and skip needless scans.

Identify objective, audience, inputs/outputs, acceptance checks, permissions and key unknowns. Reuse verified artifacts; invalidate stale results when code/data/config changed. Trace prior rejected approaches or reverts to the actual reason, and add regression coverage where useful. Do not redo a valid experiment merely to reproduce a report. For nontrivial tasks, check applicable learned rules using the learning reference below.

## 2. Research and decide

For material uncertainty, search the appropriate sources: official docs/rules, repo history and implementations, original papers and datasets, benchmark protocols, relevant public notebooks or credible practitioner reports. Verify version/date, scope, provenance, license, availability, and evidence; distinguish primary sources from anecdotes. Compare meaningful alternatives and counterevidence, not an arbitrary number of papers. Do not import irrelevant techniques or copy repos wholesale. State what evidence would change the decision. If tools/data are unavailable, flag gaps rather than inventing facts.

Select by correctness, expected impact, user value, feasibility, complexity, runtime/memory/cost, maintenance, security and reversibility. Match the product, audience and actual constraints. Prefer the simplest strong approach; allow a stronger justified alternative. Make explicit measurable acceptance criteria and a fallback for risky work. A negative or inconclusive result is valid; reject unproven improvements rather than integrating them as wins.

## 3. Execute within scope

Diagnose root causes; preserve working architecture and conventions unless changing them is justified. Use small coherent diffs; reuse existing components/utilities; avoid needless abstractions, parallel implementations, duplicate files, speculative features, dependencies, dead code and repo bloat. Do not add fake data, fake metrics, fake actions or superficial AI to a real product. Respect ownership and scope (especially shared reports and teammate files). Avoid unrelated refactors and formatting churn. Keep secrets/private inputs out of logs, commits and shared artifacts. Audit data licenses, access control, input validation, migrations, concurrency and error handling where relevant.

Check current task/project authority before push, PR, merge, release, production deploy, migration of shared data, destructive edits, paid resources, public sharing or official submissions. Explicit scoped authorization suffices; do not repeatedly ask for approved routine work. Otherwise ask before the consequential action, and continue safe local work. Prefer isolated branch/worktree and Preview/staging for risk; never touch production merely to test. Never silently broaden tool permission. Keep deployment, worker and scheduled job behavior verifiable in the intended environment. Do not hide errors with mocks, skips or weakened checks.

## 4. Verify and measure

Inspect final diff and actual changed paths. Use relevant unit/integration/regression tests, lint/typecheck/build, runtime or end-to-end smoke checks. Verify actual entry points, data flow, error/empty states, auth and target environment; test UI visually at appropriate breakpoints and with keyboard/accessibility checks when relevant. A green build or mock is not proof that live API/DB/worker/Preview works. Record exact command, outcome and evidence; investigate failures, including existing failures and flaky tests, and report unresolved ones. Never change expectations to make a test pass without a justified behavior change.

For experiments, read `references/research-and-delegation.md`. Use fair baselines, comparable splits/settings/metrics, leakage checks, appropriate uncertainty estimates and reproducibility. For artifacts/UI/backend quality read `references/quality.md` when relevant. For project-specific permissions use `references/project-boundaries.md` as a template and confirm current evidence; examples are not active policy.

## 5. Deliver and hand off

Report the actual outcome first, then meaningful changes, evidence (paths/commit/run IDs/commands/results), trade-offs, errors/limitations, unverified items and next actions if needed. Distinguish local, validation/OOF, CI/Preview, production and official results; never promote an estimate/pending result to measured/official. Clearly state what was not run and why. For comparisons give delta and conditions; for artifacts check real output against brief/rubric and use the requested format, not a generic AI report. Do not create extra docs unless needed for reproducibility/handoff or requested. Keep paths accurate and claims traceable.

If delegating, read `references/research-and-delegation.md`: pre-research, give compact evidence-based context and acceptance checks, preserve independent agent reasoning. Handoff live state, blockers, authorized actions, what to reuse, and what still needs validation, not just an aspirational plan.

## 6. Learn without overwriting shared instructions

Use `references/learning.md` only when applying or updating durable lessons. The active rules store is shared by Codex and Claude. Load only relevant topics for nontrivial tasks; for a small task do not run a learning ceremony. When a meaningful correction, revert or repeatable improvement reveals a genuinely new rule, propose it with evidence and a comparison. Do not infer a universal rule from a one-off project instruction, store secrets or chat dumps, or edit SKILL.md/global loaders directly. Use the append-only proposal/promotion script with revision checks; require explicit user confirmation for policy changes or conflicting rules. Learning must not expand permissions. If the store is unavailable, continue the task and report the limitation when material.
