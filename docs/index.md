# AgentShell

AgentShell is a small Python library that records what several AI agents do in a shared terminal session as an append-only log of events, and rebuilds the session's state (who is registered, which commands await approval, what ran) by replaying that log. The Python package is `collab`.

!!! note "Status"
    An experimental implementation, installed from source. It is a bookkeeping layer: it does not open a terminal, run commands, or decide anything itself. The human approval and conflict "workflows" are event types and state fields, not code that asks a person or detects overlaps. It has 135 pytest test functions and no recorded benchmarks.

    This is not [agent-shell-coordination](https://github.com/Automate-Capture/agent-shell-coordination) (package `mat`), which is aimed at running commands safely across agents. This repository only records and replays session events and matches tasks to agents by keyword.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/events-dark.svg">
  <img src="assets/figures/events-light.svg" alt="SessionManager appends four events to events.log: an agent registers, asks to run pytest, a human approves, and the command finishes. get_session_state replays them into one SessionState that shows the agent, the approved request and the command with its exit code." width="800">
</picture>

## What it does

- **Event log.** `SessionManager` appends ten kinds of event to `events.log`, one JSON object per line, in a folder per session.
- **Replay.** `get_session_state()` applies the events in order (from the newest snapshot, if any) and returns a `SessionState` dictionary. A new process on the same folder gets the same state back.
- **Snapshots.** `persist_snapshot()` writes a gzip snapshot when you call it. Nothing takes snapshots automatically.
- **Task matching.** `CapabilityRegistry` scores which agent suits a task by comparing words in the task description to the agents' capability strings.

## What it does not do

- It does not run or intercept terminal input and output.
- It does not synchronise concurrent edits: there is no Operational Transform, vector clock, copy-on-write buffer or `terminal_coordinator` module in this repository.
- It does not check that a command was approved before it ran, and it does not detect conflicts. A caller records those facts as events.

Start with the [installation](getting-started/installation.md) and [quick start](getting-started/quick-start.md) pages.
