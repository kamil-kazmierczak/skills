---
name: audit-agents-compatibility
description: Audits a skill or a skill repository for compliance with the Agent Skills specification. Checks how agents find, install, and run skills when a user requests a compatibility review.
---

# Audit agent compatibility

Give the user a verdict for each target agent. Keep the source files, installed skills, and remote repository unchanged.

## Select the source

1. Use the revision or local changes that the user requests. For a remote repository, get the default branch and its commit ID from the remote. Compare that ID with the local commit before you inspect files.
2. If the copies differ, use a separate copy of the requested revision. Keep local changes intact. If the remote is unavailable, identify the local revision and state the limit.
3. Read the repository rules and installation guide. List each skill and its entry file. Use the agents that the user names. Otherwise, use the agents that the project claims to support. If the project lists none, check Codex, Cursor, and Claude Code.

## Check the format

Read the current [Agent Skills specification](https://agentskills.io/specification). Record the source for each rule. If a source is unavailable, mark the affected checks as unverified.

- Check the YAML header and the instructions in each `SKILL.md`. Compare the name with the directory name. Check length, case, characters, and hyphen position. Find duplicate names across groups.
- Check that the description states the task and when to use the skill. Check field limits and types, including string keys and values in `metadata`.
- Check relative links, scripts, assets, license notices, and dependencies on other skills. Resolve paths from the skill directory.
- Report agent extensions, project rules, and recommendations separately from specification errors. For example, a project can set a shorter description limit.

## Check each agent

Consult the current official guide for each target. Link the guide in the report. Compare the documented behavior with the installer and the skill instructions.

- **Discovery**. Trace the path from the source directory to the directory that the agent scans. Check user and project scope, nested groups, symbolic links, duplicate entries, and any manual steps.
- **Activation**. Check direct and automatic use. Compare agent settings with project rules. Identify instructions that require a specific tool or another skill. Check for an alternative when that tool or skill is absent.
- **Execution**. List required programs, versions, and permissions. Check for file writes, browser use, network access, local servers, and background processes. Explain how a sandbox or remote session affects the result.

## Verify the claims

Inspect commands before you run them. Use a disposable copy and a temporary home directory. Skip any command that can change user data or external services outside the test. Record the reason.

1. Run the project validator. If available, also run the reference validator from the specification. Record each result separately.
2. Test the project validator with a valid control and one invalid change at a time. Try an uppercase name with a matching directory, then a nested metadata value. A false pass is a defect in the validator. Keep it separate from defects in published skills.
3. If an installer exists, test the dry run, each target, a second install, a path conflict, and removal. Verify link targets and check that unrelated files survive.
4. Run available skill tests in isolation. Compare the commands with the CI workflow and its result for the same commit. Identify any suite that CI omits.
5. Where possible, check discovery and run a harmless example in each target agent. A successful link or script test alone gives no proof of agent execution.

## Report

Start with the verdict, source revision, and number of skills. Give counts for format checks. Use one row per agent.

| Agent | Discovery | Installation | Activation | Execution | Evidence |
| --- | --- | --- | --- | --- | --- |

Use **Passed** or **Failed** for observed results. Use **Documented** for claims from a guide, **Untested** for missing evidence, and **N/A** for checks that do not apply. Explain each gap.

List blockers first, then partial failures and improvements. For each finding, give a file and line or a command result, the user impact, and the smallest correction. Include test totals, skipped checks, and source links. End the audit without applying fixes.
