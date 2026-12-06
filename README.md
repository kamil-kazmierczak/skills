# Skills

Shared location for personal Codex skills and upstream imports.

- `skills/<skill-name>/SKILL.md`: personal skills.
- `skills/pocock-skills/<skill-name>/SKILL.md`: imported Matt Pocock skills and their accompanying files. Their directory and skill names start with `pocock-` (for example, `$pocock-grill-with-docs`). Their MIT license is kept in that group.

## Install into Codex

From the repository, with Bash:

```bash
./install.sh --dry-run   # Show what would change
./install.sh            # Create the symlinks
```

The installer finds every `SKILL.md` under `skills/` and links its containing
directory into `~/.agents/skills/` using the directory name. Group folders are
not linked. Skill directory names must be unique, even across groups.
Existing correct links are kept. Other existing entries, including broken
links, are reported without being replaced. The installer does not remove links.

Keep the checkout in place so the links keep working. After `git pull`,
updates to existing linked skills are already available from the checkout.
Run the installer again to add links for new skills, then open a fresh Codex
session to check that it sees them. Run the installer separately on each
machine where you use Codex.

If you previously linked the imports without the `pocock-` prefix, running
`./install.sh` creates the new links without deleting the old ones. Remove old
links only after checking that they point to the former paths in this checkout.

## Uninstall from Codex

```bash
./uninstall.sh --dry-run   # Show which symlinks would be removed
./uninstall.sh            # Remove those symlinks
```

This removes the absolute symlinks created by this checkout's installer,
including stale links to renamed or removed skills. It leaves skill files,
regular files, directories, and links to other checkouts alone. Run it from
this checkout before moving or deleting the checkout.
