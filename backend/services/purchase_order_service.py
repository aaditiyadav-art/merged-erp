from backend.models.purchase_order import PurchaseOrder
from datetime import datetime


class PurchaseOrderService:
    """Purchase Order Service Layer"""
    
    def __init__(
        self,
        po_repository,
        vendor_repository,
        approval_repository,
        po_history_repository
    ):
        self.po_repo = po_repository
        self.vendor_repo = vendor_repository
        self.approval_repo = approval_repository
        self.history_repo = po_history_repository

    def create_po(self, po_data):
        """Create a new PO and trigger approval workflow"""
        # Validate vendor exists
        vendor = self.vendor_repo.get_by_id(po_data.get("vendor_id"))
        if not vendor:
            raise ValueError(f"Vendor with ID '{po_data.get('vendor_id')}' not found")
        
        # Generate PO number if not provided
        if "po_number" not in po_data or not po_data["po_number"]:
            po_data["po_number"] = self._generate_po_number()
        
        # Check for duplicate PO number
        existing = self.po_repo.get_by_po_number(po_data["po_number"])
        if existing:
            raise ValueError(f"PO number '{po_data['po_number']}' already exists")
        
        # Create PO with CREATED status
        po_data["approval_status"] = "CREATED"
        po = PurchaseOrder(**po_data)
        created_po = self.po_repo.create(po)
        
        # Record creation event
        from backend.models.po_history import POHistoryEvent
        event = POHistoryEvent(
            po_id=created_po.po_id,
            event_type="CREATED",
            description=f"Purchase Order created. Amount: {created_po.total_amount}"
        )
        self.history_repo.create(event)
        
        # Trigger approval workflow
        self._trigger_approval_workflow(created_po)
        
        return created_po

    def get_po(self, po_id):
        """Get PO by ID"""
        po = self.po_repo.get_by_id(po_id)
        if not po:
            raise ValueError(f"PO with ID '{po_id}' not found")
        return po

    def get_po_by_number(self, po_number):
        """Get PO by PO number"""
        po = self.po_repo.get_by_po_number(po_number)
        if not po:
            raise ValueError(f"PO with number '{po_number}' not found")
        return po

    def list_pos(self, vendor_id=None, status_filter=None):
        """List all POs, optionally filtered"""
        if vendor_id:
            pos = self.po_repo.get_by_vendor_id(vendor_id)
        else:
            pos = self.po_repo.get_all()
        
        if status_filter:
            pos = [p for p in pos if p.approval_status == status_filter]
        
        return sorted(pos, key=lambda p: p.created_at, reverse=True)

    def submit_po(self, po_id):
        """Submit an approved PO to vendor"""
        po = self.po_repo.get_by_id(po_id)
        if not po:
            raise ValueError(f"PO with ID '{po_id}' not found")
        
        # Business rule: Only approved POs can be submitted
        if po.approval_status != "APPROVED":
            raise ValueError(
                f"Cannot submit PO. Current status: {po.approval_status}. "
                f"Only APPROVED POs can be submitted."
            )
        
        # Get vendor
        vendor = self.vendor_repo.get_by_id(po.vendor_id)
        if not vendor:
            raise ValueError(f"Vendor with ID '{po.vendor_id}' not found")
        
        # Update submission info
        po_data = {
            "submitted_at": datetime.now(),
            "submitted_via": vendor.communication_method
        }
        po = self.po_repo.update(po_id, po_data)
        
        # Simulate sending to vendor
        self._send_to_vendor(po, vendor)
        
        # Record submission event
        from backend.models.po_history import POHistoryEvent
        event = POHistoryEvent(
            po_id=po_id,
            event_type="SUBMITTED",
            description=f"PO submitted to vendor via {vendor.communication_method}",
            metadata={
                "vendor_name": vendor.vendor_name,
                "communication_method": vendor.communication_method
            }
        )
        self.history_repo.create(event)
        
        return po

    def _trigger_approval_workflow(self, po):
        """Automatically trigger approval workflow based on amount"""
        from backend.models.approval import ApprovalRecord
        
        po_id = po.po_id
        total_amount = po.total_amount
        
        # Determine number of approval levels
        if total_amount < 100000:
            # Single-level approval
            approval_levels = 1
        else:
            # Multi-level approval (2-3 levels based on amount)
            if total_amount < 500000:
                approval_levels = 2
            else:
                approval_levels = 3
        
        # Create approval records for each level
        for level in range(1, approval_levels + 1):
            approval = ApprovalRecord(
                po_id=po_id,
                approval_level=level,
                status="PENDING"
            )
            self.approval_repo.create(approval)
        
        # Update PO status to UNDER_APPROVAL
        self.po_repo.update(po_id, {"approval_status": "UNDER_APPROVAL"})
        
        # Record event
        from backend.models.po_history import POHistoryEvent
        event = POHistoryEvent(
            po_id=po_id,
            event_type="UNDER_APPROVAL",
            description=f"PO submitted for approval ({approval_levels} level(s))",
            metadata={"approval_levels": approval_levels}
        )
        self.history_repo.create(event)

    def approve_po_level(self, po_id, approval_level, approver_name=None, comments=None):
        """Approve a specific PO approval level"""
        po = self.po_repo.get_by_id(po_id)
        if not po:
            raise ValueError(f"PO with ID '{po_id}' not found")
        
        # Get approval records for this PO
        approvals = self.approval_repo.get_by_po_id(po_id)
        
        # Find the approval record for this level
        approval = next(
            (a for a in approvals if a.approval_level == approval_level),
            None
        )
        
        if not approval:
            raise ValueError(f"No approval record found for level {approval_level}")
        
        if approval.status != "PENDING":
            raise ValueError(
                f"Approval level {approval_level} is already {approval.status}"
            )
        
        # Approve this level
        self.approval_repo.update(
            approval.record_id,
            {
                "status": "APPROVED",
                "approver_name": approver_name,
                "comments": comments,
                "approved_at": datetime.now()
            }
        )
        
        # Check if all levels are approved
        updated_approvals = self.approval_repo.get_by_po_id(po_id)
        all_approved = all(a.status == "APPROVED" for a in updated_approvals)
        
        if all_approved:
            # Update PO status to APPROVED
            self.po_repo.update(po_id, {"approval_status": "APPROVED"})
            
            from backend.models.po_history import POHistoryEvent
            event = POHistoryEvent(
                po_id=po_id,
                event_type="APPROVED",
                description="All approval levels completed. PO is now approved."
            )
            self.history_repo.create(event)
        
        # Record approval event
        from backend.models.po_history import POHistoryEvent
        event = POHistoryEvent(
            po_id=po_id,
            event_type="APPROVED" if all_approved else "UNDER_APPROVAL",
            description=f"Approval level {approval_level} approved by {approver_name}",
            metadata={
                "approval_level": approval_level,
                "approver": approver_name,
                "all_approved": all_approved
            }
        )
        self.history_repo.create(event)
        
        return po

    def reject_po_level(self, po_id, approval_level, approver_name=None, comments=None):
        """Reject a specific PO approval level"""
        po = self.po_repo.get_by_id(po_id)
        if not po:
            raise ValueError(f"PO with ID '{po_id}' not found")
        
        approvals = self.approval_repo.get_by_po_id(po_id)
        approval = next(
            (a for a in approvals if a.approval_level == approval_level),
            None
        )
        
        if not approval:
            raise ValueError(f"No approval record found for level {approval_level}")
        
        # Reject this level
        self.approval_repo.update(
            approval.record_id,
            {
                "status": "REJECTED",
                "approver_name": approver_name,
                "comments": comments,
                "approved_at": datetime.now()
            }
        )
        
        # Update PO status to REJECTED
        self.po_repo.update(po_id, {"approval_status": "REJECTED"})
        
        # Record rejection event
        from backend.models.po_history import POHistoryEvent
        event = POHistoryEvent(
            po_id=po_id,
            event_type="REJECTED",
            description=f"PO rejected at level {approval_level} by {approver_name}",
            metadata={
                "approval_level": approval_level,
                "approver": approver_name,
                "comments": comments
            }
        )
        self.history_repo.create(event)
        
        return po

    def _send_to_vendor(self, po, vendor):
        """Simulate sending PO to vendor"""
        if vendor.communication_method == "Email":
            # Simulate email sending
            print(f"[EMAIL LOG] Sending PO {po.po_number} to {vendor.email}")
        elif vendor.communication_method == "Electronic":
            # Simulate electronic submission
            print(f"[EDI LOG] Submitting PO {po.po_number} to vendor EDI system")

    def generate_po_pdf(self, po_id):
        """Placeholder for PDF generation (to be implemented later)"""
        po = self.po_repo.get_by_id(po_id)
        if not po:
            raise ValueError(f"PO with ID '{po_id}' not found")
        
        # TODO: Implement PDF generation
        return f"PDF placeholder for PO {po.po_number}"

    def _generate_po_number(self):
        """Generate unique PO number"""
        import time
        timestamp = int(time.time() * 1000) % 1000000
        return f"PO-{timestamp:06d}"
