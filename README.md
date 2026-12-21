# Puzzle plugins for Claude Code

The optional extras for [Puzzle](https://puzzleapp.io) in Claude Code that cannot live in the main repo. The main install, the sixteen skills plus the Puzzle connector, is [puzzle-skills](https://github.com/puzzle-app/puzzle-skills). Start there.

| Plugin | What it gives |
|---|---|
| [puzzle-runs](puzzle-runs/README.md) | Run logging: every session starts with the instruction to record mapped work as runs, and you are reminded once to close a run you left open. |

It is installed through the puzzle-skills marketplace, which lists it, so the commands name `puzzle-skills`:

```bash
claude plugin marketplace add puzzle-app/puzzle-skills
```

```bash
claude plugin install puzzle-runs@puzzle-skills --scope user
```

It brings the `puzzle-skills` plugin with it if you don't have it yet. New to Puzzle with an agent? Start at [get-started.md](https://github.com/puzzle-app/puzzle-skills/blob/main/get-started.md).

## Why this is a separate repository

`puzzle-skills` holds only skills, a connector file and manifests, so it can be listed in the Claude plugin directory. `puzzle-runs` carries a hook script, which the directory does not accept, so it lives here.

## For maintainers

`scripts/package.sh` zips each skill in the puzzle-skills repo into `dist/<name>.skill` for a release. It reads the skills repo from `PUZZLE_SKILLS_DIR`, or `~/puzzle-skills`.

MIT licensed.
