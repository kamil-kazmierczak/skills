# AGENTS.md

This repository holds agent skills for Codex, Cursor, and Claude Code.

## Layout

- `skills/<skill-name>/SKILL.md` is the skill entrypoint. `<skill-name>` is the directory name.
- `skills/<skill-name>/references/` holds optional notes the skill links to.
- `skills/<skill-name>/scripts/` holds optional helpers the skill runs.
- `skills/<skill-name>/assets/` holds optional static files.
- `skills/<skill-name>/agents/openai.yaml` is optional Codex metadata. It is required when the skill sets `disable-model-invocation: true`.
- `evals/<skill-name>.md` holds optional eval notes for that skill.

Do not put `README.md` or `CHANGELOG.md` inside a skill folder. Describe the repository in the root `README.md`.

## Authoring

- One skill per directory. Frontmatter `name` matches the directory name, and every skill name is unique.
- `description` is at most 250 characters, third person, and contains no XML or HTML tags.
- Write each skill so it runs in Codex, Cursor, and Claude Code. Keep the instructions portable.
- Do not include personal paths, hostnames, or secrets.
- A skill with side effects sets `disable-model-invocation: true` and ships `agents/openai.yaml` with `allow_implicit_invocation: false`.
- Do not use semicolons (`;`) or em dashes (`—`) in repository documentation or authored skills. Use a hyphen (`-`) instead of an em dash, and split sentences instead of using a semicolon.
- Write authored skills in English following **ASD-STE100** (Simplified Technical English: short, clear, active-voice sentences with unambiguous words).
- Leave an upstream skill copy unchanged. Do not edit `skills/unknown-unknowns/` to apply these writing rules.

## Validation

```bash
./scripts/validate.sh
```

That command validates every skill, syntax-checks `install.sh` and `uninstall.sh`, and smoke-tests install and uninstall for Codex (`~/.agents/skills/`) and Cursor (`~/.cursor/skills/`).

## Before committing

- `name` matches the skill directory and is unique.
- `description` is at most 250 characters, third person, and has no XML or HTML tags.
- Relative links in `SKILL.md` and `references/*.md` point at files that exist.
- The skill folder has no `README.md` or `CHANGELOG.md`.
- The available-skills list in the root `README.md` includes every skill. Update it when you add or remove a skill, link each `SKILL.md`, and keep each entry to at most three sentences.
- Repository documentation and authored skills do not use a semicolon or an em dash. Authored skills use ASD-STE100 English. An upstream skill copy stays unchanged.
- Side-effect skills set `disable-model-invocation: true` and `allow_implicit_invocation: false`.
- `./scripts/validate.sh` exits 0.
