# Skills

Shared agent skills for Codex, Cursor, and Claude Code.

Authoring rules live in [AGENTS.md](AGENTS.md).

## Available skills

- [audit-agents-compatibility](skills/audit-agents-compatibility/SKILL.md) - Audits skill format, installation, and execution across agents. Use it to check a skill or a repository before you share it.
- [unknown-unknowns](skills/unknown-unknowns/SKILL.md) - This skill opens a live mind map on the first turn and explores the topic in short turns to show unknown unknowns. Use it to find blind spots, to learn a new field, or to see the full topic before you go deep. Ask what you are missing, then reply "go on", "deeper", or "net".

## Layout

- `skills/<skill-name>/SKILL.md` - one skill per directory.
- `evals/<skill-name>.md` - optional eval notes for that skill.
- `skills/unknown-unknowns/` - explores a topic in short turns, with a live mind map, to surface blind spots. Copied from [overment/skills](https://github.com/overment/skills) (`main`, MIT). Frontmatter keeps `license: MIT` and `metadata.author: overment`. The MIT notice is [skills/unknown-unknowns/LICENSE](skills/unknown-unknowns/LICENSE). Geist fonts under `assets/fonts/` are OFL-1.1. See [assets/fonts/OFL.txt](skills/unknown-unknowns/assets/fonts/OFL.txt). Eval notes are in [evals/unknown-unknowns.md](evals/unknown-unknowns.md).

## Install

From the repository, with Bash:

```bash
./install.sh --dry-run          # show the plan
./install.sh                    # link into Codex and Cursor (the default)
./install.sh --target all       # same as the default
./install.sh --target codex     # Codex only: ~/.agents/skills/
./install.sh --target cursor    # Cursor only: ~/.cursor/skills/
./install.sh --help
```

The installer finds every `SKILL.md` under `skills/` and links that skill's directory into the selected skill folders, using the directory name. Skill directory names must be unique. It checks the full plan before it creates any link. Existing correct links are kept. Any other existing path, including a broken link, stops the run and nothing is overwritten.

Keep this checkout in place so the links keep working. After `git pull`, updates to linked skills are already available. Run the installer again to add links for new skills, then open a fresh session. Run it on each machine where you use the skills.

## Uninstall

```bash
./uninstall.sh --dry-run
./uninstall.sh
./uninstall.sh --target codex
./uninstall.sh --target cursor
./uninstall.sh --help
```

`--target` accepts `codex`, `cursor`, or `all` (the default), same as the installer. Uninstall removes symlinks that point at skills in this checkout. It leaves skill files, regular files, directories, and links to other checkouts alone. Run it from this checkout before moving or deleting the checkout.

## Validate

```bash
./scripts/validate.sh
```

That is the validation entry point. It checks skill frontmatter and layout, syntax-checks the install scripts, and smoke-tests install and uninstall against a temporary home directory.
