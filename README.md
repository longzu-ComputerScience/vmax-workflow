# Vu Workflow

A reusable, evidence-driven workflow for AI coding agents. It helps agents investigate, research, implement and verify work without turning every task into a lengthy research exercise.

Designed for Codex and Claude Code; the skill bundle can also be imported into eligible ChatGPT workspaces. Originally built for my own engineering and applied AI research workflows, with public examples generalized for reuse.

## What it does

| Mode | Use it for | Workflow |
| --- | --- | --- |
| Quick | Small edits, direct explanations | Targeted context and checks |
| Standard | Features, bugs, reviews | Inspect, diagnose, implement, verify |
| Deep | Research, architecture, ML experiments, risky changes | Prior evidence, baselines, trade-offs, staged verification and reproducibility |

The skill challenges unverified proposals, keeps research relevant, avoids unnecessary repository changes, distinguishes local results from official results, and requires evidence before declaring success. It preserves project-specific rules and scoped authority rather than replacing them.

## Install once for Codex and Claude Code

Requirements: Git, Python 3.10 or newer, and the coding agent(s) you already use. No extra Python packages or agent CLI installation is required. Review the skill and installer before running it.

```sh
git clone https://github.com/longzu-ComputerScience/vu-workflow.git
cd vu-workflow
python vu-workflow/scripts/install.py
```

Use `python3` instead of `python` if that is your Python command.

The installer creates one canonical skill at `~/.agents/skills/vu-workflow`, adds a Claude Code directory junction (Windows) or symbolic link (macOS/Linux) at `~/.claude/skills/vu-workflow` (or the configured Claude home), and appends a marked bootstrap block to Codex's global `AGENTS.md` and Claude Code's global `CLAUDE.md`. Existing instructions are retained and backed up under `~/.vu-agent-workflow/install-backups/`. A conflicting existing installation is rejected rather than overwritten. Custom home/configuration paths and permission restrictions may need manual setup.

To install only the skill manually, copy the entire inner `vu-workflow/` directory into the appropriate user-level skills directory: `~/.agents/skills/` for Codex or `~/.claude/skills/` for Claude Code. For two agents sharing one machine, prefer the installer so there is only one canonical copy. For project-only use, use the corresponding project-local skills directory and keep project constraints in repository instructions.

## Use it

Start a fresh agent session after installing. Ask for work normally; applicable skills can be discovered automatically. To invoke explicitly:

- Codex: `$vu-workflow` followed by your task.
- Claude Code: `/vu-workflow` followed by your task.

Examples:

```text
Fix the checkout bug without changing unrelated behavior. Verify the actual flow.
```

```text
Investigate whether an alternative classifier can improve validation performance.
Compare against the current baseline, then implement only a justified improvement.
```

Initial verification prompt: "Identify vu-workflow and its global instructions. Explain how you would apply it to a simple task versus a complex task. Do not modify anything."

## ChatGPT

Build a ZIP containing only the tracked skill bundle from this repository:

```sh
git archive --format=zip --output=skill.zip HEAD vu-workflow
```

In an eligible ChatGPT workspace, open Plugins > Skills > Add > Upload from your computer and select `skill.zip`. Review the content and any scan results. ChatGPT skill availability depends on workspace settings. The cloud copy is independent of the local Codex/Claude installation; local learned rules do not automatically sync to ChatGPT.

## Controlled learning

The optional learning script uses only Python's standard library. Both local agents share a per-user store at `~/.vu-agent-workflow`. An agent can propose a generalizable lesson with evidence, compare it against existing rules, and promote it only under the documented confirmation protocol. Separate proposals, append-only events, a writer lock and revision checks help prevent concurrent overwrites.

From the clone (or use the installed script path):

```sh
python vu-workflow/scripts/learn.py list
python vu-workflow/scripts/learn.py pending
python vu-workflow/scripts/learn.py list --topic verification
```

See [the learning protocol](vu-workflow/references/learning.md) for proposal fields, promotion and revocation. Learned rules are local; do not commit personal history, raw chats, secrets or project-specific permissions. The store is a cooperative protocol, not a security boundary or an automatic test of semantic correctness. Agents must independently review evidence and conflicts.

## Layout and tests

- [SKILL.md](vu-workflow/SKILL.md): entrypoint and operating rules.
- [references/](vu-workflow/references): research, quality, project boundaries and learning.
- [scripts/](vu-workflow/scripts): installer, learning store and tests.
- [agents/openai.yaml](vu-workflow/agents/openai.yaml): agent UI metadata.

Run the isolated learning tests:

```sh
python -B -m unittest discover -s vu-workflow/scripts -p test_learn.py -v
```

The tests exercise concurrent proposals, writer exclusion, stale revisions, duplicates, confirmation, scope and audit history using temporary stores. They do not establish that any model always follows instructions or that the skill improves every task.

## Updating and removing

Pull changes in the cloned repository only after reviewing the diff. The installed copy is separate from the clone. The installer deliberately refuses to replace an existing different skill; reconcile it with your local rules and create a versioned backup before replacing the canonical directory. Do not overwrite shared lessons or edit both copies.

For removal, close agent sessions, remove only the marked `vu-workflow` bootstrap block from both global instructions, remove the Claude directory link itself (not its target), and remove the canonical skill if no longer needed. Keep the learning store and backups unless you explicitly want to discard them. Never recursively delete through a directory link.

## Documentation

- [Codex skill locations](https://developers.openai.com/codex/skills/)
- [Codex global instructions](https://developers.openai.com/codex/guides/agents-md/)
- [Claude Code skills](https://code.claude.com/docs/en/skills)
- [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)

This is a public repository, not an assertion of a specific open-source license. No additional license has been selected.
