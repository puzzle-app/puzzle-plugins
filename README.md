# Puzzle plugins for Claude Code

Two optional Claude Code plugins for [Puzzle](https://puzzleapp.io). They are installed through the [puzzle-skills](https://github.com/puzzle-app/puzzle-skills) marketplace, which lists them, so the install commands name `puzzle-skills`:

```bash
claude plugin marketplace add puzzle-app/puzzle-skills
```

```bash
claude plugin install puzzle@puzzle-skills --scope user
```

```bash
claude plugin install puzzle-runs@puzzle-skills --scope user
```

| Plugin | What it gives |
|---|---|
| [puzzle](puzzle/README.md) | The Puzzle MCP connector plus the sixteen skills, in one install. |
| [puzzle-runs](puzzle-runs/README.md) | Run logging: every session starts with the instruction to record mapped work as runs, and you are reminded once to close a run you left open. |

Both install the `puzzle-skills` plugin as a dependency. New to Puzzle with an agent? Start at [get-started.md](https://github.com/puzzle-app/puzzle-skills/blob/main/get-started.md).

## Why these live here

The sixteen skills live in `puzzle-app/puzzle-skills`, which holds only skills so it can be listed in the Claude plugin directory. These two plugins carry a connector file and a hook script, so they have their own repository.

## For maintainers

`scripts/package.sh` zips each skill in the puzzle-skills repo into `dist/<name>.skill` for a release. It reads the skills repo from `PUZZLE_SKILLS_DIR`, or `~/puzzle-skills`.

MIT licensed.
