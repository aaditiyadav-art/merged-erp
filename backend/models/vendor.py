from datetime import datetime
from uuid import uuid4


class Vendor:
    """Vendor Master Data Model"""
    
    def __init__(
        self,
        vendor_name,
        contact_person=None,
        email=None,
        phone=None,
        address=None,
        purchasing_group=None,
        delivery_terms=None,
        communication_method="Email",
        status="Active",
        vendor_id=None,
        created_at=None
    ):
        self.vendor_id = vendor_id or str(uuid4())
        self.vendor_name = vendor_name
        self.contact_person = contact_person
        self.email = email
        self.phone = phone
        self.address = address
        self.purchasing_group = purchasing_group
        self.delivery_terms = delivery_terms
        self.communication_method = communication_method  # "Email" or "Electronic"
        self.status = status  # "Active" or "Inactive"
        self.created_at = created_at or datetime.now()

    def to_dict(self):
        return {
            "vendor_id": self.vendor_id,
            "vendor_name": self.vendor_name,
            "contact_person": self.contact_person,
            "email": self.email,
            "phone": self.phone,
            "address": self.address,
            "purchasing_group": self.purchasing_group,
            "delivery_terms": self.delivery_terms,
            "communication_method": self.communication_method,
            "status": self.status,
            "created_at": self.created_at
        }

    @staticmethod
    def from_dict(data):
        return Vendor(**data)
