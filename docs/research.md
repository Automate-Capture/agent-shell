# Research background

## Problem

When several AI agents work in one terminal, nobody can say afterwards what happened or in what order. The usual answer is event sourcing: never edit the state, only append events, and compute the state by replaying them. AgentShell applies that idea to a shared session: agents register, commands are queued for approval, a person decides, commands finish, files are edited and working directories change, each as an event.

## What is implemented

An append-only log with replay, manual snapshots, and keyword scoring of agents against a task. See [Architecture](architecture.md).

## What is not implemented

The project started from a plan to let several agents type into one pseudo-terminal, using copy-on-write terminal buffers and Operational Transforms ordered by vector clocks. None of that is in the repository, and nothing here was measured against it. The repository records no benchmark results, and no test starts threads or processes; the 135 pytest test functions exercise the event log, the replay, the snapshots, the types and the capability registry.

## Paper

[`paper/AgentShell-Young2026.pdf`](https://github.com/Automate-Capture/agent-shell/blob/master/paper/AgentShell-Young2026.pdf) describes the original plan. It carries a correction note after the abstract. A different repository, [agent-shell-coordination](https://github.com/Automate-Capture/agent-shell-coordination), has a paper with the same title and file name.
