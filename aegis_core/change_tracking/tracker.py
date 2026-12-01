from datetime import datetime, timedelta
from typing import List, Dict, Any
from dataclasses import dataclass

@dataclass
class ChangeRecord:
    timestamp: datetime
    type: str  # deployment, config_change, db_migration, etc.
    details: Dict[str, Any]  # Specific details about the change
    source: str  # Where the change originated (e.g., CI/CD pipeline, manual)

class ChangeTracker:
    def __init__(self):
        self.changes: List[ChangeRecord] = []

    def record_change(self, change_type: str, details: Dict[str, Any], source: str) -> None:
        """Records a new change event."""
        self.changes.append(ChangeRecord(
            timestamp=datetime.utcnow(),
            type=change_type,
            details=details,
            source=source
        ))

    def get_recent_changes(self, minutes: int) -> List[ChangeRecord]:
        """Returns changes from the last X minutes."""
        threshold = datetime.utcnow() - timedelta(minutes=minutes)
        return [change for change in self.changes if change.timestamp > threshold]
