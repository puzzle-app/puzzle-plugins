# puzzle-runs

Opt-in run logging for Puzzle in Claude Code.

The `log-runs` skill teaches an agent how to record its work on a mapped process as runs. A skill only loads when the agent thinks to reach for it. This plugin removes that step: with it on, every session starts with the instruction to log, and the agent is reminded once if it is about to finish with a run still open, or after doing work it never logged.

## What it does

| When | What happens |
|---|---|
| A session starts (or resumes, clears or compacts) | The agent is told to load `puzzle-skills:log-runs` before doing work the workspace maps, log one event per meaningful action, give each event its outcome and end every run with `final: true`, or set it Waiting when a person must act first. |
| The agent calls `log_run_event` | The plugin notes which runs are open and which were closed. It reads the call the agent already made. It sends nothing. |
| The agent writes something | After `Write`, `Edit`, `MultiEdit`, `NotebookEdit` or an MCP tool that changes something (its name starts with a verb such as `create`, `update`, `delete`, `send` or `publish`), the plugin notes that the session did work. Reads, searches and the Claude app's own session tools do not count. |
| The agent is about to finish with a run open | If a run it opened has no final event and is not Waiting, the agent gets one reminder naming the run. It closes the run, or says in one line why it stays open, and then finishes. It is never reminded twice about the same run. |
| The agent is about to finish with work it never logged | If the session did work and never called `log_run_event`, the agent gets one reminder to do one of three things: log the work on its step; say in one line starting `No Puzzle step matches:` what the work was, which flags a gap in the map; or say in one line starting `Not process work:` that it was a question, a read, a plan, a relay or a file no process covers. It is shown once per session. |

When both reminders apply, they come as one message. Neither fires while the agent is already answering a reminder (`stop_hook_active`).

By default it is a reminder, not a gate. The agent can always finish. A project can turn on `enforce` (below) to hold the agent on unlogged work instead.

## Install

You need a Puzzle connection in Claude Code, on a workspace that has Runs. If you have neither yet, this plugin brings `puzzle-skills`, which includes the Puzzle connector; sign in through `/mcp`.

```bash
claude plugin marketplace add puzzle-app/puzzle-skills
```

```bash
claude plugin install puzzle-runs@puzzle-skills --scope user
```

This also installs `puzzle-skills`, which holds the `log-runs` skill. Start a new session for it to take effect.

To turn it on for one project only, use `--scope project` from that project's folder.

## How the agent finds the step

Two ways, and both work together.

**It matches the work itself.** With no setup, the agent reads the map each time and logs on the step that matches what it did. If no step matches, it does the work, logs nothing, and tells you the map has a gap.

**You pin a section.** When a project's work always belongs to one process, add `.claude/puzzle-runs.json` to the project. The agent then goes straight to that section's steps.

```json
{
  "workspace": "Acme",
  "section": "Renewals",
  "section_id": 1234,
  "ref_type": "deal",
  "tool": "HubSpot",
  "agent_person_id": 812,
  "notes": "One run per deal. Skip deals under review."
}
```

Every field is optional.

| Field | Meaning |
|---|---|
| `workspace` | The workspace this project logs to. If the agent is connected to a different one, it tells you and does not log to the wrong map. |
| `section`, `section_id` | The process the work belongs to, by name, id or both. |
| `ref_type`, `tool` | The first two parts of the reference key, `type:tool:id`, so every run in the project is keyed the same way. |
| `agent_person_id` | The agent's own card on the People canvas, so the canvas shows who did the work. |
| `notes` | One line of anything else the agent should know about logging here. |
| `enabled` | Set to `false` to switch the plugin off for this project. |
| `enforce` | Set to `true` to hold the agent on unlogged work. Off by default. With it on, every time the agent stops after work it never logged, it is asked again, until it logs a run or answers with a `No Puzzle step matches:` or `Not process work:` line. It is still asked at most once per stop, and the open-run reminder still comes only once. |

The file holds settings only. Never put a token or a webhook URL in it.

## What it does not do

- It does not log anything itself. The agent makes every `log_run_event` call, through your Puzzle connection, following `log-runs`.
- It does not approve work. Events record what happened.
- It does not send data anywhere. The only thing it stores is a small file on your machine listing the runs the current session has open and the names of the tools it wrote with, removed after 14 days.
- It does not block the agent from finishing, unless the project sets `enforce`.

## Requirements

- Claude Code with plugin dependencies.
- `python3` on the path (macOS and most Linux systems have it). Without it the hooks do nothing and the session carries on.
- Runs on the workspace. Without it the agent says so once and carries on with the work.

## Tests

```bash
python3 -m unittest discover -s puzzle-runs/tests -v
```

## Turn it off

```bash
claude plugin uninstall puzzle-runs@puzzle-skills
```
