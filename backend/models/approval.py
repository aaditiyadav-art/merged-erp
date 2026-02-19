from datetime import datetime
from uuid import uuid4


class ApprovalRecord:
    """Approval Workflow Record"""
    
    def __init__(
        self,
        po_id,
        approval_level,
        status="PENDING",  # PENDING, APPROVED, REJECTED
        approver_name=None,
        approved_at=None,
        comments=None,
        record_id=None,
        created_at=None
    ):
        self.record_id = record_id or str(uuid4())
        self.po_id = po_id
        self.approval_level = approval_level  # 1, 2, 3, etc.
        self.status = status
        self.approver_name = approver_name
        self.approved_at = approved_at
        self.comments = comments
        self.created_at = created_at or datetime.now()

    def to_dict(self):
        return {
            "record_id": self.record_id,
            "po_id": self.po_id,
            "approval_level": self.approval_level,
            "status": self.status,
            "approver_name": self.approver_name,
            "approved_at": self.approved_at,
            "comments": self.comments,
            "created_at": self.created_at
        }

    @staticmethod
    def from_dict(data):
        return ApprovalRecord(**data)
