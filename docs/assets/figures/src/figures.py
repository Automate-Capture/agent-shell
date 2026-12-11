"""Figures for the README. Run: python3 figures.py (writes into the parent folder)."""

from pathlib import Path

from figkit import Fig

OUT = Path(__file__).resolve().parent.parent


def events() -> Fig:
    f = Fig(
        820, 372,
        "SessionManager appends four events to events.log: an agent registers, asks to run "
        "pytest, a human approves, and the command finishes. get_session_state replays them "
        "into one SessionState that shows the agent, the approved request and the command "
        "with its exit code. A snapshot can replace the oldest part of the replay, and a new "
        "SessionManager on the same folder rebuilds the same state.",
    )
    f.group(24, 20, 250, 250, "events.log, in order")
    rows = [
        ("agent_registered", "coder joins"),
        ("approval_queued", "coder asks: pytest -x"),
        ("approval_decided", "a person approves"),
        ("command_executed", "exit code 0"),
    ]
    for i, (t, s) in enumerate(rows):
        f.box(40, 50 + i * 52, 218, 46, t, s, mono=True, id=f"e{i}")
    f.box(330, 100, 190, 64, "SessionManager", "get_session_state() replays", kind="accent", id="mid")
    f.group(576, 20, 220, 250, "SessionState")
    st = ["agents: coder", "approval a1: approved", "last command: pytest -x", "its exit code: 0", "event_count: 4"]
    for i, ln in enumerate(st):
        f.text(592, 70 + i * 30, ln, "ref")
    f.box(330, 190, 190, 64, "snapshot (optional)", "gzip file; replay only newer events", kind="ghost", id="snap")
    f.link("snap", "mid", a_side="t", b_side="b")
    f.arrow((274, 132), (330, 132), _ends=("mid",))
    f.arrow((520, 132), (576, 132), _ends=("mid",))
    f.text(24, 304, "The log is the record. State is whatever replaying it gives.", "say")
    f.text(24, 324, "A new SessionManager on the same folder rebuilds the same state from events.log.", "note")
    f.text(24, 344, "Nothing here runs a command: the caller records what happened.", "note")
    return f


if __name__ == "__main__":
    for name, fn in [("events", events)]:
        print(fn().save(OUT / name))
