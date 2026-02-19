import os
from pymongo import MongoClient
from backend.repositories.base import PurchaseOrderRepository
from backend.models.purchase_order import PurchaseOrder
from dotenv import load_dotenv
import certifi

load_dotenv()

class MongoPurchaseOrderRepository(PurchaseOrderRepository):
    def __init__(self):
        self.mongo_uri = os.getenv("MONGODB_URI")
        self.db_name = os.getenv("DATABASE_NAME")
        self.client = None
        self.col = None
        self._connect_attempted = False

    def _ensure_connection(self):
        """Lazy connect to MongoDB on first use"""
        if self.col is not None:
            return  # Already connected
        
        if self._connect_attempted:
            raise RuntimeError("MongoDB connection previously failed. Check .env and network.")
        
        self._connect_attempted = True
        
        try:
            print("Connecting to MongoDB with URI:", self.mongo_uri)

            self.client = MongoClient(
                self.mongo_uri,
                tls=True,
                tlsCAFile=certifi.where(),
                serverSelectionTimeoutMS=5000
            )

            # Test connection
            self.client.admin.command("ping")
            print("✅ MongoDB connected successfully!")

            self.col = self.client[self.db_name]["purchase_orders"]
        except Exception as e:
            print("⚠️  MongoDB connection failed:", str(e))
            print("⚠️  Falling back to in-memory storage for this session.")
            raise

    def create(self, po):
        self._ensure_connection()
        self.col.insert_one(po.__dict__)
        return po

    def get_by_id(self, po_id):
        self._ensure_connection()
        doc = self.col.find_one({"po_id": po_id})
        if doc:
            doc.pop("_id", None)  # Remove MongoDB's _id field
            return PurchaseOrder.from_dict(doc)
        return None

    def get_by_po_number(self, po_number):
        self._ensure_connection()
        doc = self.col.find_one({"po_number": po_number})
        if doc:
            doc.pop("_id", None)
            return PurchaseOrder.from_dict(doc)
        return None

    def get_all(self):
        self._ensure_connection()
        docs = list(self.col.find())
        result = []
        for doc in docs:
            try:
                doc.pop("_id", None)
                result.append(PurchaseOrder.from_dict(doc))
            except ValueError:
                # Skip incomplete or malformed documents from legacy data
                continue
        return result

    def get_by_vendor_id(self, vendor_id):
        self._ensure_connection()
        docs = list(self.col.find({"vendor_id": vendor_id}))
        result = []
        for doc in docs:
            try:
                doc.pop("_id", None)
                result.append(PurchaseOrder.from_dict(doc))
            except ValueError:
                # Skip incomplete or malformed documents from legacy data
                continue
        return result

    def update(self, po_id, po_data):
        self._ensure_connection()
        # Fetch the PO first
        doc = self.col.find_one({"po_id": po_id})
        if not doc:
            raise ValueError(f"PO with ID {po_id} not found")
        
        # Update only the provided fields
        self.col.update_one({"po_id": po_id}, {"$set": po_data})
        
        # Fetch and return updated document
        updated_doc = self.col.find_one({"po_id": po_id})
        updated_doc.pop("_id", None)
        return PurchaseOrder.from_dict(updated_doc)

    def delete(self, po_id):
        self._ensure_connection()
        self.col.delete_one({"po_id": po_id})
