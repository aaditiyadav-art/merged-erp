"""
Invoice Repository for MongoDB storage
Handles CRUD operations for invoices
"""

from pymongo import MongoClient
from bson.objectid import ObjectId
from datetime import datetime
import os
import certifi
from backend.models.invoice import Invoice


class MongoInvoiceRepository:
    """Invoice repository using MongoDB"""
    
    def __init__(self):
        """Initialize MongoDB connection"""
        mongodb_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017')
        database_name = os.getenv('DATABASE_NAME', 'nandu_aqua_erp')
        
        try:
            self.client = MongoClient(
                mongodb_uri,
                serverSelectionTimeoutMS=5000,
                tlsCAFile=certifi.where(),
                tls=True,
                tlsAllowInvalidCertificates=True
            )
            self.client.admin.command('ping')
            self.db = self.client[database_name]
            self.collection = self.db['invoices']
        except Exception as e:
            print(f"MongoDB connection warning: {e}")
            self.db = None
            self.collection = None
    
    def _generate_invoice_number(self):
        """Generate unique invoice number"""
        try:
            if self.db is None:
                return f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            counters = self.db['counters']
            result = counters.find_one_and_update(
                {'_id': 'invoice_number'},
                {'$inc': {'seq': 1}},
                upsert=True,
                return_document=True
            )
            seq = result.get('seq', 1)
            return f"INV-NA-{datetime.now().strftime('%Y%m')}-{seq:05d}"
        except Exception as e:
            print(f"Error generating invoice number: {e}")
            return f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    def create(self, invoice_data):
        """Create new invoice"""
        try:
            if self.collection is None:
                raise Exception("Database connection not available")
            
            invoice_data['invoice_number'] = self._generate_invoice_number()
            invoice_data['created_at'] = datetime.now()
            invoice_data['updated_at'] = datetime.now()
            
            result = self.collection.insert_one(invoice_data)
            invoice_data['_id'] = str(result.inserted_id)
            
            return invoice_data, []
        except Exception as e:
            return None, [str(e)]
    
    def find_by_number(self, invoice_number):
        """Find invoice by invoice number"""
        try:
            if self.collection is None:
                return None
            
            invoice = self.collection.find_one({'invoice_number': invoice_number})
            if invoice:
                invoice['_id'] = str(invoice['_id'])
            return invoice
        except Exception as e:
            print(f"Error finding invoice: {e}")
            return None
    
    def find_all(self):
        """Find all invoices"""
        try:
            if self.collection is None:
                return []
            
            invoices = []
            for invoice in self.collection.find().sort('created_at', -1):
                invoice['_id'] = str(invoice['_id'])
                invoices.append(invoice)
            return invoices
        except Exception as e:
            print(f"Error finding invoices: {e}")
            return []
    
    def find_by_delivery(self, delivery_number):
        """Find invoices by delivery number"""
        try:
            if self.collection is None:
                return []
            
            invoices = []
            for invoice in self.collection.find({'delivery_number': delivery_number}):
                invoice['_id'] = str(invoice['_id'])
                invoices.append(invoice)
            return invoices
        except Exception as e:
            print(f"Error finding invoices by delivery: {e}")
            return []
    
    def update(self, invoice_number, update_data):
        """Update invoice"""
        try:
            if self.collection is None:
                return None
            
            update_data['updated_at'] = datetime.now()
            result = self.collection.find_one_and_update(
                {'invoice_number': invoice_number},
                {'$set': update_data},
                return_document=True
            )
            
            if result:
                result['_id'] = str(result['_id'])
            return result
        except Exception as e:
            print(f"Error updating invoice: {e}")
            return None
    
    def update_status(self, invoice_number, status):
        """Update invoice status"""
        return self.update(invoice_number, {'status': status})
    
    def delete(self, invoice_number):
        """Delete invoice"""
        try:
            if self.collection is None:
                return False
            
            result = self.collection.delete_one({'invoice_number': invoice_number})
            return result.deleted_count > 0
        except Exception as e:
            print(f"Error deleting invoice: {e}")
            return False
