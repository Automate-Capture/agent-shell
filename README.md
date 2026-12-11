# AgentShell (session log)

AgentShell is a small Python library that records what several AI agents do in a shared terminal session as an append-only log of events, and rebuilds the session's state (who is registered, which commands await approval, what ran) by replaying that log.

> **Status:** an experimental implementation from the Research Radar pipeline, installed from source. It is a bookkeeping layer: it does not open a terminal, run commands, or decide anything itself, and the human approval and conflict "workflows" are event types and state fields, not code that asks a person or detects overlaps. It has pytest tests (135 test functions) and no recorded benchmarks. Published code alone does not establish independent reproduction or production readiness.
>
> **Not the same as [agent-shell-coordination](https://github.com/Automate-Capture/agent-shell-coordination).** That repository (package `mat`) is aimed at running commands safely across agents, with file locks and command analysis. This one (package `collab`) only records and replays session events and matches tasks to agents by keyword.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Docs](https://img.shields.io/badge/docs-mkdocs-informational.svg)](https://automate-capture.github.io/agent-shell/)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/figures/events-dark.svg">
    <img src="docs/assets/figures/events-light.svg" alt="SessionManager appends four events to events.log: an agent registers, asks to run pytest, a human approves, and the command finishes. get_session_state replays them into one SessionState that shows the agent, the approved request and the command with its exit code. A snapshot can replace the oldest part of the replay, and a new SessionManager on the same folder rebuilds the same state." width="800">
  </picture>
</p>

When several agents work in one terminal, nobody can say afterwards what happened or in what order. *Event sourcing* is the usual answer: never edit the state, only append events, and compute the state by replaying them. `SessionManager` does that for ten kinds of event (an agent registers, a command is queued for approval, a person decides, a command finishes, a file is edited, a working directory changes, and so on). Because the log is a plain file, a new process on the same folder gets the same state back, which is how it recovers from a crash. A second class, `CapabilityRegistry`, scores which agent suits a task by comparing words in the task to the agents' capability strings.

## Install

```bash
git clone https://github.com/Automate-Capture/agent-shell.git
cd agent-shell
pip install -e ".[dev]"
```

Python 3.10 or later, no dependencies. The repository is `agent-shell`; the Python package is **`collab`**.

## Try it

```python
import tempfile
import time

from collab import CapabilityRegistry, SessionManager

with tempfile.TemporaryDirectory() as tmp:
    session = SessionManager(session_name="demo", persist_dir=tmp)

    session.record_event("agent_registered", "coder", {
        "agent_id": "coder", "capabilities": ["python", "debugging"],
        "metadata": {}, "timestamp": time.time(),
    })
    session.record_event("approval_queued", "coder", {
        "approval_id": "a1", "agent_id": "coder", "command": "pytest -x",
        "working_dir": "/", "timestamp": time.time(),
    })
    print(session.get_session_state()["pending_approvals"]["a1"]["status"])    # pending

    session.record_event("approval_decided", "human", {
        "approval_id": "a1", "status": "approved", "decided_at": time.time(),
        "edited_command": None, "decision_note": None,
    })
    session.record_event("command_executed", "coder", {
        "approval_id": "a1", "agent_id": "coder", "command": "pytest -x",
        "exit_code": 0, "output": "", "working_dir": "/", "timestamp": time.time(),
        "duration_ms": 1200,
    })

    # A new manager on the same folder rebuilds the state by replaying events.log.
    reloaded = SessionManager(session_name="demo", persist_dir=tmp)
    state = reloaded.get_session_state()
    print(state["pending_approvals"]["a1"]["status"])                          # approved
    print(state["recent_commands"][0]["command"], state["event_count"])       # pytest -x 4

registry = CapabilityRegistry()
registry.register_agent("coder", name="Coder Agent", capabilities=["python", "debugging"])
registry.register_agent("tester", name="Test Agent", capabilities=["python_testing", "qa"])
print(registry.find_agents_for_task("debug Python tests"))
```

Printed when run once against this repository:

```
pending
approved
pytest -x 4
[('coder', 0.5), ('tester', 0.11428571428571428)]
```

Events are recorded with `record_event(event_type, agent_id, payload)`. The payload keys for each event type are the `Payload` classes in `collab/types.py`. Nothing checks that a command was really approved before it ran: the caller records both facts.

## How it works

- **One folder per session.** `SessionManager(session_name, persist_dir)` creates `persist_dir/session_name/events.log` (one JSON object per line) and a `snapshots/` folder.
- **State is a replay.** `get_session_state()` starts from the newest snapshot if there is one, otherwise from an empty state, and applies each later event in order. The result is a `SessionState` dict with `agents`, `current_working_dirs`, `tasks`, `recent_commands` (the last 100), `pending_approvals`, `active_conflicts`, `event_count` and two timestamps.
- **Snapshots are manual.** `persist_snapshot()` writes the current state as a gzip file. A constant `SNAPSHOT_INTERVAL = 100` exists in the class but nothing uses it, so snapshots are only taken when you call it.
- **File edits** are recorded with `record_file_edit(file_path, agent_id, old_content, new_content)`: SHA-256 hashes of both versions and the range of lines that differ. A `conflict_detected` event can be recorded and shows up in `active_conflicts`, but no code in this repository finds the conflicts.
- **Task matching.** `CapabilityRegistry.find_agents_for_task(description)` splits the description into words and scores each agent: 1.0 for an exact match with a capability, lower for partial matches (for example 0.5 when one word contains the other, as with `debug` and `debugging`), averaged over the words, so extra words dilute the score. Agents with score zero are left out. It is separate from `SessionManager`: registering an agent in one does not register it in the other.

## Reference

### `SessionManager` (`collab/session_manager.py`)

| Method | What it does |
|---|---|
| `SessionManager(session_name, persist_dir)` | Opens or creates the session folder. |
| `record_event(event_type, agent_id, payload)` | Appends an event. Types: `agent_registered`, `command_executed`, `file_edited`, `directory_changed`, `approval_queued`, `approval_decided`, `approval_executed`, `conflict_detected`, `task_created`, `task_status_changed`. An unknown type raises `EventReplayError`. |
| `record_file_edit(file_path, agent_id, old_content, new_content)` | Records a `file_edited` event with hashes and line range. |
| `set_cwd(agent_id, new_cwd)` / `get_cwd(agent_id=None)` | Record and read an agent's working directory (default `"/"`). |
| `get_session_state()` | The replayed `SessionState`. |
| `list_agents()`, `get_recent_commands(limit=10)` | Views of that state. |
| `persist_snapshot()`, `replay_from_snapshot(snapshot_timestamp)` | Write a gzip snapshot; rebuild state from the snapshot at or before a time plus later events. |

### `CapabilityRegistry` (`collab/capability_registry.py`)

`register_agent(agent_id, name, capabilities)`, `find_agents_for_task(task_description) -> list[(agent_id, score)]`, `deregister_agent(agent_id)`, `get_agent_capabilities(agent_id)` (raises `KeyError` if unknown), `get_all_agents()`. The `name` argument is accepted but not stored.

### Types (`collab/types.py`)

Frozen dataclasses for the ten events, `TypedDict`s for the state (`SessionState`, `AgentInfo`, `ApprovalRequest`, `TaskStatus`, `CommandRecord`, `ConflictInfo`), and the exception classes (`CollabError`, `SnapshotCorruptedError`, `EventReplayError`, and others).

### Tests

`tests/` holds pytest tests for the session manager, registry, types and their integration (`pip install -e ".[dev]"`, then `pytest`).

## Paper

The repository includes a short paper by the project author, [`paper/AgentShell-Young2026.pdf`](paper/AgentShell-Young2026.pdf) (source `paper/main.tex`, titled "Turn your terminal into a collaborative workspace for AI agents"). It is the project's own write-up, not an earlier published method, and the repository records no benchmark results. [agent-shell-coordination](https://github.com/Automate-Capture/agent-shell-coordination) carries a paper with the same title. The [documentation site](https://automate-capture.github.io/agent-shell/) covers the same code.

## Contributing and licence

See [CONTRIBUTING.md](CONTRIBUTING.md). MIT licence: [LICENSE](LICENSE).
