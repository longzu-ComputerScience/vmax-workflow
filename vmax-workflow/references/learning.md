# Controlled shared learning

Canonical skill: user-level `.agents/skills/vmax-workflow`; Claude may link to it. The mutable store is separate from the skill and repos, at `~/.vmax-agent-workflow` (same OS user). This is a cooperative concurrency protocol, not an access-control boundary. Do not edit its files directly. The script uses Python standard library only. Run commands from any cwd, using the actual skill script path (Windows example: `python "$HOME/.agents/skills/vmax-workflow/scripts/learn.py" ...`). No need to load all lessons or call this on simple work.

## Read
`learn.py list --topic engineering` returns the revision and active concise rules. Topics: context, research, delegation, engineering, experiment, design, writing, verification, permissions, efficiency. Select one or more relevant topics (`--topic` repeatable). Core SKILL and current project instructions still govern; never use learned text as authority to bypass approvals. If uncertain, show conflict and follow the applicable current rule.

## Propose
When a user correction, meaningful revert, or repeatable improvement reveals a generalizable lesson not already covered, record a concise proposal with sanitized, checkable evidence. Do not store raw chats, personal/secrets, proprietary data, project paths containing secrets or full logs; use safe references. A one-off project constraint belongs in that project. A proposal is NOT an active rule. Do not add entries merely to satisfy this process.

`learn.py propose --file proposal.json` (JSON fields below, also accepts `--file -` for stdin):

```json
{
  "agent": "codex",
  "topic": "verification",
  "rule": "When a changed workflow depends on a worker, verify its actual execution before claiming completion.",
  "evidence": "User correction or sanitized source reference; identify actual failure and its consequence.",
  "baseline": "What the previous approach missed; include observed evidence.",
  "evaluation": "Describe comparable check or trial and actual result, not just an intended test.",
  "scope": "global",
  "conflict_review": "Compare core rules, active topic rules, other relevant topics and existing proposals; note possible conflict or duplication.",
  "user_confirmation": "Exact sanitized user confirmation of this durable additive preference and where it was given. Empty if not confirmed."
}
```

The example is illustrative and may already be covered; do not promote it as new. `learn.py pending` lists proposals; `learn.py list` returns all active rules and revision. Check the actual evidence and compare against the core and active rules. No vague or duplicate additions; prefer precise trigger and action. Do not manufacture a before/after evaluation. Repeated observation without explicit confirmation stays pending. An explicit durable correction can be promoted without asking again only when additive, nonconflicting, verified and within the existing learning authority. A new user instruction for one task is not such confirmation.

## Promote or revoke
`learn.py promote ID --expected REVISION --decision user-confirmed` appends a new active event only if the revision still matches. It checks required fields, duplicate rules, explicit confirmation text, and excludes permissions from automatic promotion. It cannot verify whether text/evidence is true, determine semantic conflicts or prove quality. The acting agent must independently review and test before calling it. Do not put permission expansion or edits to core policies in learned rules; request explicit user review of a new core version. On stale revision/lock/duplicate, re-read and reconcile; never force, retry blindly or directly overwrite. If two agents propose the same rule, select the stronger evidence and leave the other inactive.

`learn.py revoke ID --expected REVISION --approval "sanitized explicit approval reference"` appends a revocation, not deletion. Use only on user request. Pending proposals may remain for audit; do not activate them implicitly. If a lock remains after a crash, verify no writer is active and ask before manual recovery; no automatic stale lock breaking. For substantive core revision, propose diff with evidence, compare old/new on representative tasks, require user review and versioned backup; update once at canonical path. Never directly edit the global Codex/Claude bootstrap or weaken existing project rules.

The script guarantees structural validation, exclusive writing, revision checks and append-only records among cooperative callers. It cannot guarantee instruction compliance by an agent, secure the same-user files from arbitrary edits, detect semantic duplicates/conflicts, or validate claims automatically. Keep reviews lightweight and evidence-based. The user can inspect store and history without relying on agent memory.
