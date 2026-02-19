from datetime import datetime
from uuid import uuid4


class PurchaseOrder:
    """Purchase Order Model"""
    
    def __init__(
        self,
        po_number,
        vendor_id,
        total_amount,
        description=None,
        po_id=None,
        created_at=None,
        approval_status="CREATED",
        submitted_at=None,
        submitted_via=None
    ):
        self.po_id = po_id or str(uuid4())
        self.po_number = po_number
        self.vendor_id = vendor_id
        self.total_amount = total_amount
        self.description = description
        self.created_at = created_at or datetime.now()
        self.approval_status = approval_status  # CREATED, UNDER_APPROVAL, APPROVED, REJECTED
        self.submitted_at = submitted_at
        self.submitted_via = submitted_via  # Email, Electronic, None

    def to_dict(self):
        return {
            "po_id": self.po_id,
            "po_number": self.po_number,
            "vendor_id": self.vendor_id,
            "total_amount": self.total_amount,
            "description": self.description,
            "created_at": self.created_at,
            "approval_status": self.approval_status,
            "submitted_at": self.submitted_at,
            "submitted_via": self.submitted_via
        }

    @staticmethod
    def from_dict(data):
        # Create a copy to avoid modifying the original
        data_copy = data.copy()
        
        # Remove MongoDB's _id field if present
        data_copy.pop("_id", None)
        
        # Handle backward compatibility: rename po_date to created_at if needed
        if "po_date" in data_copy and "created_at" not in data_copy:
            data_copy["created_at"] = data_copy.pop("po_date")
        
        # Ensure required fields are present, skip incomplete documents
        if "po_number" not in data_copy or "vendor_id" not in data_copy or "total_amount" not in data_copy:
            raise ValueError("Incomplete PO document: missing required fields (po_number, vendor_id, total_amount)")
        
        # Filter to only include fields that the constructor accepts
        allowed_params = {
            'po_number', 'vendor_id', 'total_amount', 'description',
            'po_id', 'created_at', 'approval_status', 'submitted_at', 'submitted_via'
        }
        filtered_data = {k: v for k, v in data_copy.items() if k in allowed_params}
        
        return PurchaseOrder(**filtered_data)
