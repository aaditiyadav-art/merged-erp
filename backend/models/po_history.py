from datetime import datetime
from uuid import uuid4


class POHistoryEvent:
    """Purchase Order History Event"""
    
    EVENT_TYPES = [
        "CREATED",
        "UNDER_APPROVAL",
        "APPROVED",
        "REJECTED",
        "SUBMITTED",
        "ACKNOWLEDGED",
        "SHIPPED",
        "INVOICE_RECEIVED",
        "COMPLETED",
        "MODIFIED"
    ]
    
    def __init__(
        self,
        po_id,
        event_type,
        description=None,
        metadata=None,
        event_id=None,
        created_at=None
    ):
        self.event_id = event_id or str(uuid4())
        self.po_id = po_id
        self.event_type = event_type
        self.description = description
        self.metadata = metadata or {}  # Additional context
        self.created_at = created_at or datetime.now()

    def to_dict(self):
        return {
            "event_id": self.event_id,
            "po_id": self.po_id,
            "event_type": self.event_type,
            "description": self.description,
            "metadata": self.metadata,
            "created_at": self.created_at
        }

    @staticmethod
    def from_dict(data):
        return POHistoryEvent(**data)
