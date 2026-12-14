"""
Session log for several AI agents sharing a terminal.

SessionManager records session events (agent registered, approval queued or decided,
command executed, file edited, directory changed, task events) in an append-only log and
rebuilds the session state by replaying it. CapabilityRegistry scores agents against a
task description by keyword. Neither class runs commands or opens a terminal.
"""

__version__ = "0.1.0"
__author__ = "Collaborative Terminal Team"

from .types import (
    # Events
    Event,
    ApprovalQueuedEvent,
    ApprovalDecidedEvent,
    ApprovalExecutedEvent,
    CommandExecutedEvent,
    FileEditedEvent,
    DirectoryChangedEvent,
    ConflictDetectedEvent,
    AgentRegisteredEvent,
    TaskCreatedEvent,
    TaskStatusChangedEvent,
    # TypedDicts
    SessionState,
    AgentInfo,
    ApprovalRequest,
    TaskStatus,
    CommandRecord,
    ConflictInfo,
    CommandResult,
    SnapshotMetadata,
    DirectoryConflictWarning,
    CommandSequenceWarning,
    # Exceptions
    CollabError,
    InvalidSessionStateError,
    InvalidTaskStateError,
    ApprovalNotFoundError,
    ConflictResolutionRequiredError,
    CollabTimeoutError,
    SnapshotCorruptedError,
    EventReplayError,
)
from .session_manager import SessionManager
from .capability_registry import CapabilityRegistry

__all__ = [
    # Events
    "Event",
    "ApprovalQueuedEvent",
    "ApprovalDecidedEvent",
    "ApprovalExecutedEvent",
    "CommandExecutedEvent",
    "FileEditedEvent",
    "DirectoryChangedEvent",
    "ConflictDetectedEvent",
    "AgentRegisteredEvent",
    "TaskCreatedEvent",
    "TaskStatusChangedEvent",
    # TypedDicts
    "SessionState",
    "AgentInfo",
    "ApprovalRequest",
    "TaskStatus",
    "CommandRecord",
    "ConflictInfo",
    "CommandResult",
    "SnapshotMetadata",
    "DirectoryConflictWarning",
    "CommandSequenceWarning",
    # Exceptions
    "CollabError",
    "InvalidSessionStateError",
    "InvalidTaskStateError",
    "ApprovalNotFoundError",
    "ConflictResolutionRequiredError",
    "CollabTimeoutError",
    "SnapshotCorruptedError",
    "EventReplayError",
    # Classes
    "SessionManager",
    "CapabilityRegistry",
]
