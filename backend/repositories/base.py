from abc import ABC, abstractmethod


class VendorRepository(ABC):
    """Abstract Vendor Repository Interface"""
    
    @abstractmethod
    def create(self, vendor):
        """Create a new vendor"""
        pass

    @abstractmethod
    def get_by_id(self, vendor_id):
        """Get vendor by ID"""
        pass

    @abstractmethod
    def get_by_name(self, vendor_name):
        """Get vendor by name"""
        pass

    @abstractmethod
    def get_all(self):
        """Get all vendors"""
        pass

    @abstractmethod
    def update(self, vendor_id, vendor_data):
        """Update vendor"""
        pass

    @abstractmethod
    def delete(self, vendor_id):
        """Delete vendor"""
        pass


class PurchaseOrderRepository(ABC):
    """Abstract Purchase Order Repository Interface"""
    
    @abstractmethod
    def create(self, po):
        """Create a new PO"""
        pass

    @abstractmethod
    def get_by_id(self, po_id):
        """Get PO by ID"""
        pass

    @abstractmethod
    def get_by_po_number(self, po_number):
        """Get PO by PO number"""
        pass

    @abstractmethod
    def get_all(self):
        """Get all POs"""
        pass

    @abstractmethod
    def get_by_vendor_id(self, vendor_id):
        """Get POs by vendor ID"""
        pass

    @abstractmethod
    def update(self, po_id, po_data):
        """Update PO"""
        pass

    @abstractmethod
    def delete(self, po_id):
        """Delete PO"""
        pass


class ApprovalRepository(ABC):
    """Abstract Approval Repository Interface"""
    
    @abstractmethod
    def create(self, approval_record):
        """Create approval record"""
        pass

    @abstractmethod
    def get_by_id(self, record_id):
        """Get approval record by ID"""
        pass

    @abstractmethod
    def get_by_po_id(self, po_id):
        """Get all approval records for a PO"""
        pass

    @abstractmethod
    def update(self, record_id, data):
        """Update approval record"""
        pass

    @abstractmethod
    def get_pending_approvals(self):
        """Get all pending approvals"""
        pass


class POHistoryRepository(ABC):
    """Abstract PO History Repository Interface"""
    
    @abstractmethod
    def create(self, event):
        """Create history event"""
        pass

    @abstractmethod
    def get_by_po_id(self, po_id):
        """Get all events for a PO"""
        pass

    @abstractmethod
    def get_all(self):
        """Get all events"""
        pass

    @abstractmethod
    def get_by_date_range(self, start_date, end_date):
        """Get events by date range"""
        pass
