# Puzzle plugin (retired)

Since puzzle-skills v1.14.2 the [puzzle-skills](https://github.com/puzzle-app/puzzle-skills) plugin includes the Puzzle MCP connector, so one install gives the connection and the sixteen skills:

```bash
claude plugin marketplace add puzzle-app/puzzle-skills
```

```bash
claude plugin install puzzle-skills@puzzle-skills --scope user
```

This plugin stays listed so earlier installs keep working. It carries no connector of its own any more and only installs `puzzle-skills` as a dependency. If you have it installed, you can remove it:

```bash
claude plugin uninstall puzzle@puzzle-skills
```
