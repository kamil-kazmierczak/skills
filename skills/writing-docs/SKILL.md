---
name: writing-docs
description: Software documentation. Write new pages, revise existing pages, or review documentation for a specific reader and goal.
---

# Writing docs

## 1. Scope the page

Choose the mode from the request. Write or revise the page when asked for changes. For review, leave the page intact and apply the same criteria to identify findings.

Read the repository guidance, target and neighboring docs, and relevant navigation or build configuration. If the project builds its docs with MkDocs, read the [MkDocs checklist](references/mkdocs.md) now for page placement, navigation, and validation.

Identify the reader, their goal, and the observable result or decision the page should enable. Ask a focused question if an unresolved choice would materially change the work. Reuse an existing page that serves the same goal.

Choose the primary purpose using the project's vocabulary and structure:

| Reader needs to | Purpose | Include |
| --- | --- | --- |
| Learn by doing | Tutorial | A safe starting point, one guided path, a visible result |
| Finish a task | How-to | Prerequisites, steps, and a way to confirm success |
| Look up a fact | Reference | Verified parameters, defaults, limits, and outcomes |
| Understand why | Explanation | Relevant context, trade-offs, and links to decisions |
| Resolve a symptom | Troubleshooting | Recognizable symptoms, diagnosis, fixes, and a recovery check |

Before drafting, settle on the target page, its purpose, and a one-sentence working brief.

## 2. Verify claims

Match evidence to each claim for the documented version. Use the public API or CLI contract for guarantees, supported configuration for defaults and limits, and tests or safe observations for behavior. Use implementation details to corroborate behavior and reserve guarantees for the public contract. Report discrepancies between sources.

Account for every material claim and example in scope, including steps, output, defaults, requirements, and errors. Confirm each against evidence or remove it if dispensable. Report material gaps in the PR summary or handoff. If a missing fact is essential to safe use, ask before presenting the procedure as ready. In review, record issues in the findings instead of editing the page.

## 3. Apply the editorial criteria

- Put the answer, outcome, or first action near the top. Use the project's terms.
- For procedures, give the recommended path first, specify where to run commands when it matters, put warnings before consequential steps, and show how to recognize success. Include alternate paths and failures that change the reader's next action.
- Include internal details only when they affect integration, operation, diagnosis, or a decision. Link to existing maintainer documentation for deeper rationale.
- Use placeholders for environment-specific values and sensitive data. Label illustrative output when values vary.
- Keep material that changes the reader's action, understanding, or decision. Link to separate topics that serve a distinct purpose.

Before moving on, apply every applicable criterion to each section in scope. In review, record the location and reader impact of each issue.

## 4. Validate and report

Check that the intended reader can find the page, use it for its primary purpose, and recognize the outcome. Check affected links, use the project's existing validation commands, and exercise safe examples against the documented version when feasible. Report checks that require production access, credentials, or destructive actions as unverified.

For writing or revision, report the changed pages. For review, report findings with locations and reader impact. Finish by accounting for applicable checks as passed, failed, or unverified.
