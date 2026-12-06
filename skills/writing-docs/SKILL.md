---
name: writing-docs
description: Write, revise, or review software documentation for a specific reader and goal. Use for README files, MkDocs pages, task guides, references, and troubleshooting.
---

# Writing docs

## 1. Scope the page before writing

Read the repository guidance, the target page, nearby docs, and any relevant
navigation or build configuration. Reuse an existing page if it already serves
the same purpose.

State the working brief in one sentence: **This page helps [reader] [do,
find, or understand something] so they can [recognize the outcome or make a
decision].** Infer the reader from the task and existing docs. Ask one focused
question if an unresolved choice about audience, scope, or behavior would
substantially change the result. Otherwise proceed on the best-supported scope.

Choose the primary purpose; adapt to the project's vocabulary and structure:

| Reader needs to | Use | Include |
| --- | --- | --- |
| Learn by doing | Tutorial | A safe starting point, one guided path, a visible result |
| Finish a real task | How-to | Necessary prerequisites, steps, and a way to confirm success |
| Look up a fact | Reference | Verified parameters, defaults, limits, and outcomes that matter |
| Understand why | Explanation | Relevant context, trade-offs, and links to decisions |

Use the table to decide what to leave out, not as a required page template. Link
to a different topic when it answers a distinct need. For troubleshooting, lead
with the recognizable symptom or error, then show how to narrow it down, fix it,
and confirm recovery.

## 2. Establish what is true

Check facts against the source appropriate to the claim: the public API or CLI
contract, supported configuration, tests, or observed behavior in a safe
environment. Check the version that the page documents. Use implementation as
evidence when appropriate; do not make an incidental implementation detail sound
like a guarantee. When sources disagree, report the discrepancy rather than
guessing which behavior to promise.

Do not invent steps, output, defaults, permissions, errors, or supported
versions. Use explicit placeholders for environment-specific values; never
include real credentials or customer data. Label illustrative output when the
values can vary. Do not claim to have run a command or test you did not run.

## 3. Draft, then cut

- Put the answer, outcome, or first action near the top. Use the language and
  terminology of neighboring docs, concrete headings, and direct instructions.
- For a procedure, show the recommended path first. Say where to run a command
  when it matters. Put a warning before a consequential step, and tell the
  reader what success looks like. Add alternate paths or common failures only
  when they change what the reader should do.
- Explain observable behavior and limits. Include an internal detail only if
  this reader needs it to integrate, operate, diagnose, or make a decision.
  Put maintainer-only detail in an appropriate existing page or ADR.
- Delete any sentence whose absence would not change the reader's action,
  understanding, or decision. Remove generic introductions, repeated
  summaries, duplicated facts, and sections added only to fill a template.
  Keep exact commands, labels, units, and warnings that make the page usable.

## 4. Validate and report

For a MkDocs project, read [MkDocs checklist](references/mkdocs.md). Otherwise
use the project's existing validation commands; do not add tools or change
application code just to pass the docs check.

Read the page as the target reader: Can they find it, complete the task or find
the fact, and tell whether it worked? Check affected links and run relevant,
non-destructive examples in a safe environment when feasible. For a review-only
request, report concrete findings without rewriting unless asked. For edits,
report the changed pages, the checks actually run, and anything unverified.
