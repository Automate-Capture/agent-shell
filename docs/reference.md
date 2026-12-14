# API reference

All names are importable from `collab`. This is the full public surface of the three modules.

## `SessionManager` (`collab/session_manager.py`)

| Method | What it does |
|---|---|
| `SessionManager(session_name, persist_dir)` | Opens or creates the session folder. |
| `record_event(event_type, agent_id, payload)` | Appends an event. Types: `agent_registered`, `command_executed`, `file_edited`, `directory_changed`, `approval_queued`, `approval_decided`, `approval_executed`, `conflict_detected`, `task_created`, `task_status_changed`. An unknown type raises `EventReplayError`. |
| `record_file_edit(file_path, agent_id, old_content, new_content)` | Records a `file_edited` event with hashes and line range. |
| `set_cwd(agent_id, new_cwd)` / `get_cwd(agent_id=None)` | Record and read an agent's working directory (default `"/"`). |
| `get_session_state()` | The replayed `SessionState`. |
| `list_agents()`, `get_recent_commands(limit=10)` | Views of that state. |
| `persist_snapshot()`, `replay_from_snapshot(snapshot_timestamp)` | Write a gzip snapshot; rebuild state from the snapshot at or before a time plus later events. |

## `CapabilityRegistry` (`collab/capability_registry.py`)

`register_agent(agent_id, name, capabilities)`, `find_agents_for_task(task_description) -> list[(agent_id, score)]`, `deregister_agent(agent_id)`, `get_agent_capabilities(agent_id)` (raises `KeyError` if unknown), `get_all_agents()`. The `name` argument is accepted but not stored.

## Types (`collab/types.py`)

Frozen dataclasses for the ten events, `TypedDict`s for the state (`SessionState`, `AgentInfo`, `ApprovalRequest`, `TaskStatus`, `CommandRecord`, `ConflictInfo`), and the exception classes (`CollabError`, `SnapshotCorruptedError`, `EventReplayError`, and others).


## Tests

`tests/` holds pytest tests for the session manager, registry, types and their integration. Run `pytest` after `pip install -e ".[dev]"`.
