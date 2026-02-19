"""
Delivery Repository for MongoDB storage
Handles CRUD operations for delivery documents
"""

from pymongo import MongoClient
from bson.objectid import ObjectId
from datetime import datetime
import os
import certifi
from backend.models.delivery import Delivery


class MongoDeliveryRepository:
    """Delivery repository using MongoDB"""
    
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
            self.collection = self.db['delivery_documents']
        except Exception as e:
            print(f"MongoDB connection warning: {e}")
            self.db = None
            self.collection = None
    
    def _generate_delivery_number(self):
        """Generate unique delivery number"""
        try:
            if self.db is None:
                return f"DN-{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            counters = self.db['counters']
            result = counters.find_one_and_update(
                {'_id': 'delivery_number'},
                {'$inc': {'seq': 1}},
                upsert=True,
                return_document=True
            )
            seq = result.get('seq', 1)
            return f"DN-NA-{datetime.now().strftime('%Y%m')}-{seq:05d}"
        except Exception as e:
            print(f"Error generating delivery number: {e}")
            return f"DN-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    def create(self, delivery_data):
        """Create new delivery document"""
        try:
            if self.collection is None:
                raise Exception("Database connection not available")
            
            delivery_data['delivery_number'] = self._generate_delivery_number()
            delivery_data['created_at'] = datetime.now()
            delivery_data['updated_at'] = datetime.now()
            
            result = self.collection.insert_one(delivery_data)
            delivery_data['_id'] = str(result.inserted_id)
            
            return delivery_data, []
        except Exception as e:
            return None, [str(e)]
    
    def find_by_number(self, delivery_number):
        """Find delivery by delivery number"""
        try:
            if self.collection is None:
                return None
            
            delivery = self.collection.find_one({'delivery_number': delivery_number})
            if delivery:
                delivery['_id'] = str(delivery['_id'])
            return delivery
        except Exception as e:
            print(f"Error finding delivery: {e}")
            return None
    
    def find_all(self):
        """Find all deliveries"""
        try:
            if self.collection is None:
                return []
            
            deliveries = []
            for delivery in self.collection.find().sort('created_at', -1):
                delivery['_id'] = str(delivery['_id'])
                deliveries.append(delivery)
            return deliveries
        except Exception as e:
            print(f"Error finding deliveries: {e}")
            return []
    
    def find_by_so_number(self, so_number):
        """Find deliveries by sales order number"""
        try:
            if self.collection is None:
                return []
            
            deliveries = []
            for delivery in self.collection.find({'so_number': so_number}):
                delivery['_id'] = str(delivery['_id'])
                deliveries.append(delivery)
            return deliveries
        except Exception as e:
            print(f"Error finding deliveries by SO number: {e}")
            return []
    
    def update(self, delivery_number, update_data):
        """Update delivery document"""
        try:
            if self.collection is None:
                return None
            
            update_data['updated_at'] = datetime.now()
            result = self.collection.find_one_and_update(
                {'delivery_number': delivery_number},
                {'$set': update_data},
                return_document=True
            )
            
            if result:
                result['_id'] = str(result['_id'])
            return result
        except Exception as e:
            print(f"Error updating delivery: {e}")
            return None
    
    def update_status(self, delivery_number, status):
        """Update delivery status"""
        return self.update(delivery_number, {'status': status})
    
    def delete(self, delivery_number):
        """Delete delivery document"""
        try:
            if self.collection is None:
                return False
            
            result = self.collection.delete_one({'delivery_number': delivery_number})
            return result.deleted_count > 0
        except Exception as e:
            print(f"Error deleting delivery: {e}")
            return False
