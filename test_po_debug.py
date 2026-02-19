#!/usr/bin/env python3
"""Debug script to test PO creation and retrieval"""

import sys
sys.path.insert(0, '.')

from backend.repositories.vendor_repository import InMemoryVendorRepository
from backend.repositories.mongo_purchase_order_repository import MongoPurchaseOrderRepository
from backend.repositories.approval_repository import InMemoryApprovalRepository
from backend.repositories.po_history_repository import InMemoryPOHistoryRepository
from backend.services.vendor_service import VendorService
from backend.services.purchase_order_service import PurchaseOrderService

# Initialize repositories
vendor_repo = InMemoryVendorRepository()
po_repo = MongoPurchaseOrderRepository()
approval_repo = InMemoryApprovalRepository()
history_repo = InMemoryPOHistoryRepository()

# Initialize services
vendor_service = VendorService(vendor_repo)
po_service = PurchaseOrderService(po_repo, vendor_repo, approval_repo, history_repo)

# Create a test vendor
print("Creating test vendor...")
vendor_data = {
    "vendor_name": "Test Vendor",
    "contact_person": "Test Person",
    "email": "test@vendor.com",
    "phone": "+91-1234567890",
    "address": "Test Address",
    "purchasing_group": "Test Group",
    "delivery_terms": "FOB",
    "communication_method": "Email",
    "status": "Active"
}
vendor = vendor_service.create_vendor(vendor_data)
print(f"✅ Vendor created: {vendor.vendor_id}")

# Create a test PO
print("\nCreating test PO...")
po_data = {
    "po_number": "TEST-PO-001",
    "vendor_id": vendor.vendor_id,
    "total_amount": 50000,
    "description": "Test Purchase Order"
}
try:
    po = po_service.create_po(po_data)
    print(f"✅ PO created: {po.po_id} - {po.po_number}")
except Exception as e:
    print(f"❌ Error creating PO: {e}")
    import traceback
    traceback.print_exc()

# Retrieve all POs
print("\nRetrieving all POs...")
try:
    pos = po_service.list_pos()
    print(f"✅ Found {len(pos)} POs")
    for po in pos:
        print(f"  - {po.po_number}: {po.approval_status}")
except Exception as e:
    print(f"❌ Error retrieving POs: {e}")
    import traceback
    traceback.print_exc()
