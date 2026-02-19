from .base import VendorRepository
from backend.models.vendor import Vendor


class InMemoryVendorRepository(VendorRepository):
    """In-Memory Vendor Repository Implementation"""
    
    def __init__(self):
        self._vendors = {}  # vendor_id -> Vendor
        self._name_index = {}  # vendor_name -> vendor_id (for duplicate prevention)

    def create(self, vendor):
        """Create a new vendor"""
        if vendor.vendor_name in self._name_index:
            raise ValueError(f"Vendor with name '{vendor.vendor_name}' already exists")
        
        self._vendors[vendor.vendor_id] = vendor
        self._name_index[vendor.vendor_name] = vendor.vendor_id
        return vendor

    def get_by_id(self, vendor_id):
        """Get vendor by ID"""
        return self._vendors.get(vendor_id)

    def get_by_name(self, vendor_name):
        """Get vendor by name"""
        vendor_id = self._name_index.get(vendor_name)
        if vendor_id:
            return self._vendors.get(vendor_id)
        return None

    def get_all(self):
        """Get all vendors"""
        return list(self._vendors.values())

    def update(self, vendor_id, vendor_data):
        """Update vendor"""
        vendor = self._vendors.get(vendor_id)
        if not vendor:
            raise ValueError(f"Vendor with ID '{vendor_id}' not found")
        
        # Update old name index
        if "vendor_name" in vendor_data and vendor_data["vendor_name"] != vendor.vendor_name:
            del self._name_index[vendor.vendor_name]
            self._name_index[vendor_data["vendor_name"]] = vendor_id
        
        # Update vendor fields
        for key, value in vendor_data.items():
            if hasattr(vendor, key):
                setattr(vendor, key, value)
        
        return vendor

    def delete(self, vendor_id):
        """Delete vendor"""
        vendor = self._vendors.get(vendor_id)
        if not vendor:
            raise ValueError(f"Vendor with ID '{vendor_id}' not found")
        
        del self._name_index[vendor.vendor_name]
        del self._vendors[vendor_id]
        return True
