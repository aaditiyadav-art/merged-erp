from backend.models.vendor import Vendor


class VendorService:
    """Vendor Service Layer"""
    
    def __init__(self, vendor_repository):
        self.vendor_repo = vendor_repository

    def create_vendor(self, vendor_data):
        """Create a new vendor with duplicate prevention"""
        # Check for duplicate vendor name
        existing = self.vendor_repo.get_by_name(vendor_data.get("vendor_name"))
        if existing:
            raise ValueError(f"Vendor '{vendor_data.get('vendor_name')}' already exists")
        
        vendor = Vendor(**vendor_data)
        return self.vendor_repo.create(vendor)

    def get_vendor(self, vendor_id):
        """Get vendor by ID"""
        vendor = self.vendor_repo.get_by_id(vendor_id)
        if not vendor:
            raise ValueError(f"Vendor with ID '{vendor_id}' not found")
        return vendor

    def list_vendors(self, status_filter=None):
        """List all vendors, optionally filtered by status"""
        vendors = self.vendor_repo.get_all()
        
        if status_filter:
            vendors = [v for v in vendors if v.status == status_filter]
        
        return sorted(vendors, key=lambda v: v.created_at, reverse=True)

    def update_vendor(self, vendor_id, vendor_data):
        """Update vendor"""
        vendor = self.vendor_repo.get_by_id(vendor_id)
        if not vendor:
            raise ValueError(f"Vendor with ID '{vendor_id}' not found")
        
        # Check for duplicate name if name is being changed
        if "vendor_name" in vendor_data and vendor_data["vendor_name"] != vendor.vendor_name:
            existing = self.vendor_repo.get_by_name(vendor_data["vendor_name"])
            if existing:
                raise ValueError(f"Vendor '{vendor_data['vendor_name']}' already exists")
        
        return self.vendor_repo.update(vendor_id, vendor_data)

    def delete_vendor(self, vendor_id):
        """Delete vendor"""
        return self.vendor_repo.delete(vendor_id)

    def get_active_vendors(self):
        """Get all active vendors"""
        return self.list_vendors(status_filter="Active")
