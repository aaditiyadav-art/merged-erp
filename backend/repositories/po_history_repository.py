from .base import POHistoryRepository
from backend.models.po_history import POHistoryEvent


class InMemoryPOHistoryRepository(POHistoryRepository):
    """In-Memory PO History Repository Implementation"""
    
    def __init__(self):
        self._events = {}  # event_id -> POHistoryEvent
        self._po_index = {}  # po_id -> [event_ids]

    def create(self, event):
        """Create history event"""
        self._events[event.event_id] = event
        
        if event.po_id not in self._po_index:
            self._po_index[event.po_id] = []
        self._po_index[event.po_id].append(event.event_id)
        
        return event

    def get_by_po_id(self, po_id):
        """Get all events for a PO, sorted by creation date"""
        event_ids = self._po_index.get(po_id, [])
        return sorted(
            [self._events[eid] for eid in event_ids],
            key=lambda x: x.created_at
        )

    def get_all(self):
        """Get all events"""
        return list(self._events.values())

    def get_by_date_range(self, start_date, end_date):
        """Get events by date range"""
        return [
            e for e in self._events.values()
            if start_date <= e.created_at <= end_date
        ]
