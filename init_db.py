"""
MongoDB Initialization Script for Merged ERP System
Loads vendor and sample data into MongoDB
"""

import json
import os
import glob
from pymongo import MongoClient
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# MongoDB connection string from environment
MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017')
DATABASE_NAME = os.getenv('DATABASE_NAME', 'nandu_aqua_erp')

def connect_to_mongodb():
    """Create MongoDB connection"""
    try:
        client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
        # Verify the connection
        client.admin.command('ping')
        print("✓ Connected to MongoDB successfully")
        return client
    except Exception as e:
        print(f"✗ Error connecting to MongoDB: {e}")
        print(f"\nMake sure MongoDB is running at {MONGODB_URI}")
        return None

def load_vendors_from_json(db):
    """Load vendor data from JSON files into MongoDB"""
    db_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'db')
    vendors_collection = db['vendors']
    
    # Clear existing vendors
    vendors_collection.delete_many({})
    
    json_files = glob.glob(os.path.join(db_folder, '*.json'))
    
    if not json_files:
        print("✗ No JSON files found in db folder")
        return 0
    
    loaded_count = 0
    for file_path in json_files:
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
                vendor_master = data.get('vendor_master', {})
                
                # Add metadata
                vendor_data = {
                    **data,
                    'created_at': datetime.now(),
                    'updated_at': datetime.now(),
                    'source_file': os.path.basename(file_path)
                }
                
                # Insert into MongoDB
                result = vendors_collection.insert_one(vendor_data)
                print(f"✓ Loaded {vendor_master.get('vendor_name')} (Code: {vendor_master.get('vendor_code')})")
                loaded_count += 1
        except Exception as e:
            print(f"✗ Error loading {file_path}: {e}")
    
    return loaded_count

def create_indexes(db):
    """Create indexes for better query performance"""
    vendors_collection = db['vendors']
    pos_collection = db['purchase_orders']
    deliveries_collection = db['delivery_documents']
    invoices_collection = db['invoices']
    approvals_collection = db['approvals']
    
    try:
        # Create indexes on vendors collection
        vendors_collection.create_index('vendor_master.vendor_code', unique=True)
        vendors_collection.create_index('vendor_master.vendor_name')
        
        # Create indexes on purchase orders collection
        pos_collection.create_index('po_number', unique=True)
        pos_collection.create_index('vendor_code')
        pos_collection.create_index('created_at')
        
        # Create indexes on delivery documents collection
        deliveries_collection.create_index('delivery_number', unique=True)
        deliveries_collection.create_index('so_number')
        deliveries_collection.create_index('created_at')
        
        # Create indexes on invoices collection
        invoices_collection.create_index('invoice_number', unique=True)
        invoices_collection.create_index('delivery_number')
        invoices_collection.create_index('created_at')
        
        # Create indexes on approvals collection
        approvals_collection.create_index('po_id')
        approvals_collection.create_index('created_at')
        
        print("✓ Database indexes created successfully")
        return True
    except Exception as e:
        print(f"✗ Error creating indexes: {e}")
        return False

def init_counters(db):
    """Initialize counter collections for sequential numbering"""
    counters_collection = db['counters']
    
    try:
        # Initialize PO counter
        counters_collection.update_one(
            {'_id': 'po_number'},
            {'$setOnInsert': {'seq': 0}},
            upsert=True
        )
        
        # Initialize Delivery counter
        counters_collection.update_one(
            {'_id': 'delivery_number'},
            {'$setOnInsert': {'seq': 0}},
            upsert=True
        )
        
        # Initialize Invoice counter
        counters_collection.update_one(
            {'_id': 'invoice_number'},
            {'$setOnInsert': {'seq': 0}},
            upsert=True
        )
        
        print("✓ Counter collections initialized")
        return True
    except Exception as e:
        print(f"✗ Error initializing counters: {e}")
        return False

def main():
    """Main initialization function"""
    print("\n" + "="*60)
    print("MongoDB Database Initialization for Merged ERP System")
    print("="*60 + "\n")
    
    # Connect to MongoDB
    client = connect_to_mongodb()
    if not client:
        print("\nFailed to connect to MongoDB. Exiting.")
        return False
    
    try:
        db = client[DATABASE_NAME]
        
        # Initialize counters
        init_counters(db)
        
        # Load vendor data
        print("\nLoading vendor data from JSON files...")
        loaded = load_vendors_from_json(db)
        print(f"✓ Loaded {loaded} vendor records")
        
        # Create indexes
        print("\nCreating database indexes...")
        create_indexes(db)
        
        print("\n" + "="*60)
        print("✓ Database initialization completed successfully!")
        print("="*60 + "\n")
        
        return True
    except Exception as e:
        print(f"\n✗ Error during initialization: {e}")
        return False
    finally:
        client.close()

if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
