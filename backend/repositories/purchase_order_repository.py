from .base import PurchaseOrderRepository
from backend.models.purchase_order import PurchaseOrder


class InMemoryPurchaseOrderRepository(PurchaseOrderRepository):
    """In-Memory Purchase Order Repository Implementation"""
    
    def __init__(self):
        self._pos = {}  # po_id -> PurchaseOrder
        self._po_number_index = {}  # po_number -> po_id
        self._vendor_index = {}  # vendor_id -> [po_ids]

    def create(self, po):
        """Create a new PO"""
        if po.po_number in self._po_number_index:
            raise ValueError(f"PO with number '{po.po_number}' already exists")
        
        self._pos[po.po_id] = po
        self._po_number_index[po.po_number] = po.po_id
        
        if po.vendor_id not in self._vendor_index:
            self._vendor_index[po.vendor_id] = []
        self._vendor_index[po.vendor_id].append(po.po_id)
        
        return po

    def get_by_id(self, po_id):
        """Get PO by ID"""
        return self._pos.get(po_id)

    def get_by_po_number(self, po_number):
        """Get PO by PO number"""
        po_id = self._po_number_index.get(po_number)
        if po_id:
            return self._pos.get(po_id)
        return None

    def get_all(self):
        """Get all POs"""
        return list(self._pos.values())

    def get_by_vendor_id(self, vendor_id):
        """Get POs by vendor ID"""
        po_ids = self._vendor_index.get(vendor_id, [])
        return [self._pos[po_id] for po_id in po_ids]

    def update(self, po_id, po_data):
        """Update PO"""
        po = self._pos.get(po_id)
        if not po:
            raise ValueError(f"PO with ID '{po_id}' not found")
        
        # Update PO fields
        for key, value in po_data.items():
            if hasattr(po, key):
                setattr(po, key, value)
        
        return po

    def delete(self, po_id):
        """Delete PO"""
        po = self._pos.get(po_id)
        if not po:
            raise ValueError(f"PO with ID '{po_id}' not found")
        
        del self._po_number_index[po.po_number]
        
        # Remove from vendor index
        if po.vendor_id in self._vendor_index:
            self._vendor_index[po.vendor_id].remove(po_id)
        
        del self._pos[po_id]
        return True
