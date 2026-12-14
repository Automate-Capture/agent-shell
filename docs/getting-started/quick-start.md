# Quick start

This example records four events for one agent, then opens a second `SessionManager` on the same folder to show that the state is rebuilt from `events.log`.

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

`CapabilityRegistry` and `SessionManager` are separate: registering an agent in one does not register it in the other.
