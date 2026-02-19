"""
Delivery Document Model for ERP System
Handles delivery/shipment information
"""

from datetime import datetime


class Delivery:
    """Delivery Document Model"""
    
    def __init__(self, data=None):
        if data is None:
            data = {}
        
        self.so_number = data.get('so_number')
        self.delivery_number = data.get('delivery_number')
        self.customer_code = data.get('customer_code')
        self.customer_name = data.get('customer_name')
        
        # Addresses
        self.delivery_address = data.get('delivery_address', {})
        self.billing_address = data.get('billing_address', {})
        
        # Contact information
        self.contact_person = data.get('contact_person')
        self.contact_phone = data.get('contact_phone')
        
        # Shipping details
        self.shipping_point = data.get('shipping_point')
        self.planned_delivery_date = data.get('planned_delivery_date')
        self.actual_delivery_date = data.get('actual_delivery_date')
        
        # Carrier information
        self.carrier = data.get('carrier')
        self.vehicle_number = data.get('vehicle_number')
        self.driver_name = data.get('driver_name')
        self.driver_phone = data.get('driver_phone')
        
        # Line items
        self.line_items = data.get('line_items', [])
        
        # Totals
        self.total_quantity = data.get('total_quantity', 0)
        self.total_weight = data.get('total_weight', 0)
        self.total_packages = data.get('total_packages', 0)
        
        # Additional info
        self.remarks = data.get('remarks', '')
        self.status = data.get('status', 'pending')
        
        # Metadata
        self.created_at = data.get('created_at', datetime.now())
        self.updated_at = data.get('updated_at', datetime.now())
        self.created_by = data.get('created_by', 'system')
    
    def to_dict(self):
        """Convert model to dictionary for MongoDB storage"""
        return {
            'so_number': self.so_number,
            'delivery_number': self.delivery_number,
            'customer_code': self.customer_code,
            'customer_name': self.customer_name,
            'delivery_address': self.delivery_address,
            'billing_address': self.billing_address,
            'contact_person': self.contact_person,
            'contact_phone': self.contact_phone,
            'shipping_point': self.shipping_point,
            'planned_delivery_date': self.planned_delivery_date,
            'actual_delivery_date': self.actual_delivery_date,
            'carrier': self.carrier,
            'vehicle_number': self.vehicle_number,
            'driver_name': self.driver_name,
            'driver_phone': self.driver_phone,
            'line_items': self.line_items,
            'total_quantity': self.total_quantity,
            'total_weight': self.total_weight,
            'total_packages': self.total_packages,
            'remarks': self.remarks,
            'status': self.status,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'created_by': self.created_by
        }
    
    @staticmethod
    def from_dict(data):
        """Create model instance from dictionary"""
        return Delivery(data)
    
    def is_valid(self):
        """Validate delivery data"""
        errors = []
        
        if not self.so_number:
            errors.append("Sales Order number is required")
        if not self.customer_code:
            errors.append("Customer code is required")
        if not self.customer_name:
            errors.append("Customer name is required")
        if not self.line_items:
            errors.append("At least one line item is required")
        
        return errors
