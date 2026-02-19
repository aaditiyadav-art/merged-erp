"""
Nandu Aqua Mineral Water Bottle Manufacturing System
Clean architecture with repository pattern and in-memory storage
"""
from dotenv import load_dotenv
import os

load_dotenv()

from flask import Flask
from backend.repositories.vendor_repository import InMemoryVendorRepository
from backend.repositories.mongo_purchase_order_repository import MongoPurchaseOrderRepository
from backend.repositories.approval_repository import InMemoryApprovalRepository
from backend.repositories.po_history_repository import InMemoryPOHistoryRepository
from backend.services.vendor_service import VendorService
from backend.services.purchase_order_service import PurchaseOrderService
from backend.services.po_history_service import POHistoryService
from backend.routes.vendor_routes import create_vendor_blueprint
from backend.routes.po_routes import create_po_blueprint
from backend.routes.dashboard_routes import create_dashboard_blueprint


def create_app():
    """Create and configure Flask application"""
    app = Flask(__name__, template_folder="templates")

    # 🔹 Website title change
    app.config["APP_TITLE"] = "Nandu Aqua Mineral Water Bottle Manufacturing System"

    app.secret_key = "dev-secret-key-change-in-production"

    # Initialize repositories (in-memory storage)
    vendor_repo = InMemoryVendorRepository()
    try:
        po_repo = MongoPurchaseOrderRepository()
    except Exception as e:
        print(f"⚠️  MongoDB initialization deferred (will retry on first use): {e}")
        po_repo = MongoPurchaseOrderRepository()  # Still instantiate, but connection is lazy
    
    approval_repo = InMemoryApprovalRepository()
    history_repo = InMemoryPOHistoryRepository()

    # Initialize services
    vendor_service = VendorService(vendor_repo)
    po_service = PurchaseOrderService(po_repo, vendor_repo, approval_repo, history_repo)
    po_history_service = POHistoryService(history_repo, po_repo, vendor_repo)

    # Add sample data
    _seed_sample_data(vendor_service, po_service)

    # Register blueprints
    app.register_blueprint(create_dashboard_blueprint(po_service, vendor_service, po_history_service))
    app.register_blueprint(create_vendor_blueprint(vendor_service))
    app.register_blueprint(create_po_blueprint(po_service, vendor_service, po_history_service))

    return app


def _seed_sample_data(vendor_service, po_service):
    """Seed initial sample data for Nandu Aqua supply chain"""

    # 🔹 Indian supply chain vendors
    sample_vendors = [
        {
            "vendor_name": "Maharashtra PET Resin Supplier",
            "contact_person": "Ravi Patil",
            "email": "ravi.patil@maharashtrapet.com",
            "phone": "+91-22-4000-1234",
            "address": "MIDC Industrial Area, Navi Mumbai, Maharashtra",
            "purchasing_group": "West India – Raw Material Procurement",
            "delivery_terms": "FOB Mumbai",
            "communication_method": "Email",
            "status": "Active"
        },
        {
            "vendor_name": "Bangalore Label Printing Vendor",
            "contact_person": "Anita Rao",
            "email": "anita.rao@blabelprint.com",
            "phone": "+91-80-2555-6789",
            "address": "Peenya Industrial Area, Bangalore, Karnataka",
            "purchasing_group": "South India – Packaging Procurement",
            "delivery_terms": "CIF Bangalore",
            "communication_method": "Electronic",
            "status": "Active"
        },
        {
            "vendor_name": "Chennai Cap Manufacturer",
            "contact_person": "Suresh Kumar",
            "email": "suresh.kumar@chennaicap.com",
            "phone": "+91-44-3000-4567",
            "address": "SIPCOT Industrial Park, Chennai, Tamil Nadu",
            "purchasing_group": "South India – Component Procurement",
            "delivery_terms": "CIF Chennai",
            "communication_method": "Electronic",
            "status": "Active"
        },
        {
            "vendor_name": "Uttar Pradesh Carton Supplier",
            "contact_person": "Pooja Singh",
            "email": "pooja.singh@upcartons.com",
            "phone": "+91-522-2000-7890",
            "address": "Industrial Area, Lucknow, Uttar Pradesh",
            "purchasing_group": "North India – Packaging Procurement",
            "delivery_terms": "DAP Lucknow",
            "communication_method": "Email",
            "status": "Active"
        }
    ]

    vendors = []
    for vendor_data in sample_vendors:
        try:
            vendor = vendor_service.create_vendor(vendor_data)
            vendors.append(vendor)
        except Exception:
            pass

    # 🔹 Sample Purchase Orders for mineral water production
    if len(vendors) >= 4:
        sample_pos = [
            {
                "po_number": "PO-2026-001",
                "vendor_id": vendors[0].vendor_id,
                "total_amount": 120000,
                "description": "PET resin for mineral water bottle manufacturing"
            },
            {
                "po_number": "PO-2026-002",
                "vendor_id": vendors[1].vendor_id,
                "total_amount": 35000,
                "description": "Bottle label printing order"
            },
            {
                "po_number": "PO-2026-003",
                "vendor_id": vendors[2].vendor_id,
                "total_amount": 25000,
                "description": "Plastic bottle caps supply"
            },
            {
                "po_number": "PO-2026-004",
                "vendor_id": vendors[3].vendor_id,
                "total_amount": 40000,
                "description": "Carton boxes for packaging"
            }
        ]

        for po_data in sample_pos:
            try:
                po_service.create_po(po_data)
            except Exception:
                pass

        # 🔹 Auto-approve first two POs for demo
        try:
            all_pos = po_service.list_pos()

            for po in all_pos[:2]:
                approvals = po_service.approval_repo.get_by_po_id(po.po_id)
                for approval in approvals:
                    po_service.approve_po_level(
                        po.po_id,
                        approval.approval_level,
                        "System Admin",
                        "Auto-approved for demo"
                    )
        except Exception:
            pass


# 🔹 Run application
if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, use_reloader=False)
