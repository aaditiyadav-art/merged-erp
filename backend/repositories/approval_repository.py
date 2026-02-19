from .base import ApprovalRepository
from backend.models.approval import ApprovalRecord


class InMemoryApprovalRepository(ApprovalRepository):
    """In-Memory Approval Repository Implementation"""
    
    def __init__(self):
        self._approvals = {}  # record_id -> ApprovalRecord
        self._po_index = {}  # po_id -> [record_ids]

    def create(self, approval_record):
        """Create approval record"""
        self._approvals[approval_record.record_id] = approval_record
        
        if approval_record.po_id not in self._po_index:
            self._po_index[approval_record.po_id] = []
        self._po_index[approval_record.po_id].append(approval_record.record_id)
        
        return approval_record

    def get_by_id(self, record_id):
        """Get approval record by ID"""
        return self._approvals.get(record_id)

    def get_by_po_id(self, po_id):
        """Get all approval records for a PO"""
        record_ids = self._po_index.get(po_id, [])
        return sorted(
            [self._approvals[rid] for rid in record_ids],
            key=lambda x: x.approval_level
        )

    def update(self, record_id, data):
        """Update approval record"""
        record = self._approvals.get(record_id)
        if not record:
            raise ValueError(f"Approval record with ID '{record_id}' not found")
        
        for key, value in data.items():
            if hasattr(record, key):
                setattr(record, key, value)
        
        return record

    def get_pending_approvals(self):
        """Get all pending approvals"""
        return [a for a in self._approvals.values() if a.status == "PENDING"]
