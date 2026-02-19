class POHistoryService:
    """PO History & Tracking Service"""
    
    def __init__(self, po_history_repository, po_repository, vendor_repository):
        self.history_repo = po_history_repository
        self.po_repo = po_repository
        self.vendor_repo = vendor_repository

    def get_po_timeline(self, po_id):
        """Get complete timeline for a PO"""
        po = self.po_repo.get_by_id(po_id)
        if not po:
            raise ValueError(f"PO with ID '{po_id}' not found")
        
        events = self.history_repo.get_by_po_id(po_id)
        
        # Enrich events with PO and vendor info
        enriched_events = []
        for event in events:
            event_dict = event.to_dict()
            event_dict["po_number"] = po.po_number
            enriched_events.append(event_dict)
        
        return enriched_events

    def get_timeline_by_vendor(self, vendor_id):
        """Get timeline of all POs for a vendor"""
        vendor = self.vendor_repo.get_by_id(vendor_id)
        if not vendor:
            raise ValueError(f"Vendor with ID '{vendor_id}' not found")
        
        pos = self.po_repo.get_by_vendor_id(vendor_id)
        all_events = []
        
        for po in pos:
            events = self.history_repo.get_by_po_id(po.po_id)
            for event in events:
                event_dict = event.to_dict()
                event_dict["po_number"] = po.po_number
                event_dict["vendor_name"] = vendor.vendor_name
                all_events.append(event_dict)
        
        # Sort by timestamp
        all_events.sort(key=lambda e: e["created_at"], reverse=True)
        return all_events

    def get_timeline_by_date_range(self, start_date, end_date, vendor_id=None):
        """Get timeline filtered by date range, optionally by vendor"""
        events = self.history_repo.get_by_date_range(start_date, end_date)
        
        enriched_events = []
        for event in events:
            # Filter by vendor if specified
            if vendor_id:
                po = self.po_repo.get_by_id(event.po_id)
                if po.vendor_id != vendor_id:
                    continue
            
            po = self.po_repo.get_by_id(event.po_id)
            vendor = self.vendor_repo.get_by_id(po.vendor_id)
            
            event_dict = event.to_dict()
            event_dict["po_number"] = po.po_number
            event_dict["vendor_name"] = vendor.vendor_name
            enriched_events.append(event_dict)
        
        enriched_events.sort(key=lambda e: e["created_at"], reverse=True)
        return enriched_events

    def record_vendor_acknowledgement(self, po_id):
        """Record vendor acknowledgement of PO"""
        po = self.po_repo.get_by_id(po_id)
        if not po:
            raise ValueError(f"PO with ID '{po_id}' not found")
        
        from backend.models.po_history import POHistoryEvent
        from datetime import datetime
        
        event = POHistoryEvent(
            po_id=po_id,
            event_type="ACKNOWLEDGED",
            description="Vendor acknowledged receipt of PO"
        )
        return self.history_repo.create(event)

    def record_shipment(self, po_id, tracking_number=None, expected_delivery=None):
        """Record shipment information"""
        po = self.po_repo.get_by_id(po_id)
        if not po:
            raise ValueError(f"PO with ID '{po_id}' not found")
        
        from backend.models.po_history import POHistoryEvent
        
        metadata = {}
        if tracking_number:
            metadata["tracking_number"] = tracking_number
        if expected_delivery:
            metadata["expected_delivery"] = expected_delivery
        
        event = POHistoryEvent(
            po_id=po_id,
            event_type="SHIPPED",
            description=f"Goods shipped. Tracking: {tracking_number}",
            metadata=metadata
        )
        return self.history_repo.create(event)

    def record_invoice(self, po_id, invoice_number=None, amount=None):
        """Record invoice received"""
        po = self.po_repo.get_by_id(po_id)
        if not po:
            raise ValueError(f"PO with ID '{po_id}' not found")
        
        from backend.models.po_history import POHistoryEvent
        
        metadata = {}
        if invoice_number:
            metadata["invoice_number"] = invoice_number
        if amount:
            metadata["amount"] = amount
        
        event = POHistoryEvent(
            po_id=po_id,
            event_type="INVOICE_RECEIVED",
            description=f"Invoice received: {invoice_number}",
            metadata=metadata
        )
        return self.history_repo.create(event)

    def record_po_completion(self, po_id):
        """Record PO as completed"""
        po = self.po_repo.get_by_id(po_id)
        if not po:
            raise ValueError(f"PO with ID '{po_id}' not found")
        
        from backend.models.po_history import POHistoryEvent
        
        event = POHistoryEvent(
            po_id=po_id,
            event_type="COMPLETED",
            description="PO completed"
        )
        return self.history_repo.create(event)
