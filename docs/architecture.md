# Architecture

The library has three modules in the `collab/` package.

| Module | Contents |
|---|---|
| `collab/types.py` | Frozen dataclasses for the ten events, `TypedDict`s for the state (`SessionState`, `AgentInfo`, `ApprovalRequest`, `TaskStatus`, `CommandRecord`, `ConflictInfo`) and the exception classes. |
| `collab/session_manager.py` | `SessionManager`: appends events to a log, replays them into a state, writes snapshots. |
| `collab/capability_registry.py` | `CapabilityRegistry`: stores each agent's capability strings and scores agents against a task description. |

```mermaid
graph TD
    SM[SessionManager] --> T[types.py]
    CR[CapabilityRegistry]
    SM --> L[(events.log)]
    SM --> S[(snapshots/*.gz)]
```

`SessionManager` and `CapabilityRegistry` do not call each other.

## How it works

- **One folder per session.** `SessionManager(session_name, persist_dir)` creates `persist_dir/session_name/events.log` (one JSON object per line) and a `snapshots/` folder.
- **State is a replay.** `get_session_state()` starts from the newest snapshot if there is one, otherwise from an empty state, and applies each later event in order. The result is a `SessionState` dict with `agents`, `current_working_dirs`, `tasks`, `recent_commands` (the last 100), `pending_approvals`, `active_conflicts`, `event_count` and two timestamps.
- **Snapshots are manual.** `persist_snapshot()` writes the current state as a gzip file. A constant `SNAPSHOT_INTERVAL = 100` exists in the class but nothing uses it.
- **File edits** are recorded with `record_file_edit(file_path, agent_id, old_content, new_content)`: SHA-256 hashes of both versions and the range of lines that differ. A `conflict_detected` event can be recorded and shows up in `active_conflicts`, but no code in this repository finds conflicts.
- **Task matching.** `find_agents_for_task(description)` splits the description into words and scores each agent: 1.0 for an exact match with a capability, lower for partial matches (0.5 when one word contains the other, as with `debug` and `debugging`), averaged over the words, so extra words dilute the score. Agents with score zero are left out.

## Not in this repository

Earlier versions of this page described a `ConflictResolver`, a `TerminalCoordinator`, copy-on-write terminal buffers, Operational Transforms and vector clocks. None of these exist in the code. They were part of the original plan and are listed as future work only.
