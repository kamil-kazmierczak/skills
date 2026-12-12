# AGENTS.md

This repository holds agent skills for Codex, Cursor, and Claude Code.

## Layout

- `skills/<skill-name>/SKILL.md` is the skill entry file. `<skill-name>` is the directory name.
- `skills/<skill-name>/references/` holds optional notes that the skill links to.
- `skills/<skill-name>/scripts/` holds optional helpers that the skill runs.
- `skills/<skill-name>/assets/` holds optional static files.
- `skills/<skill-name>/agents/openai.yaml` is optional Codex metadata. Include this file when the skill sets `disable-model-invocation: true`.
- `evals/<skill-name>.md` holds optional eval notes for that skill.

Do not put `README.md` or `CHANGELOG.md` in a skill folder. Describe the repository in the root `README.md`.

## Authoring

- Put one skill in each directory. The frontmatter `name` must match the directory name. Each skill name must be unique.
- Write `description` in the third person. Use at most 250 characters. Do not use XML tags or HTML tags.
- Write each skill so that it runs in Codex, Cursor, and Claude Code. Do not tie the instructions to one tool.
- Do not include a personal path, a hostname, or a secret.
- Set `disable-model-invocation: true` on a skill that has side effects. Include `agents/openai.yaml` with `allow_implicit_invocation: false`.
- Do not use a semicolon in repository documentation or in an authored skill. Do not use an em dash in those texts. Use a hyphen instead of an em dash. Use a new sentence instead of a semicolon.
- Write each authored skill in **ASD-STE100** English (Simplified Technical English). Use short sentences in the active voice. Use words that have one clear meaning.
- Keep `AGENTS.md` general. Do not write a specific skill name or a specific skill path in repository rules. Do not write a one-off task exception in repository rules.

## Validation

```bash
./scripts/validate.sh
```

That command validates every skill. It checks the syntax of `install.sh` and `uninstall.sh`. It smoke-tests install and uninstall for Codex (`~/.agents/skills/`) and for Cursor (`~/.cursor/skills/`).

## Before committing

- The frontmatter `name` matches the skill directory and is unique.
- `description` has at most 250 characters. It uses the third person. It has no XML or HTML tags.
- Each relative link in `SKILL.md` and in `references/*.md` points to a file that exists.
- The skill folder has no `README.md` and no `CHANGELOG.md`.
- The skills list in the root `README.md` includes every skill. Update that list when you add or remove a skill. Link each `SKILL.md`. Keep each entry to at most three sentences.
- Repository documentation and authored skills do not use a semicolon or an em dash. Authored skills use ASD-STE100 English.
- `AGENTS.md` stays general. It does not name a skill directory, a skill path, or a one-off exception.
- A skill with side effects sets `disable-model-invocation: true` and `allow_implicit_invocation: false`.
- `./scripts/validate.sh` exits 0.
