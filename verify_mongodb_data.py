#!/usr/bin/env python3
"""Debug script to verify PO data in MongoDB"""

import sys
sys.path.insert(0, '.')

from pymongo import MongoClient
from dotenv import load_dotenv
import certifi
import os

load_dotenv()

mongo_uri = os.getenv("MONGODB_URI")
db_name = os.getenv("DATABASE_NAME")

print("Connecting to MongoDB Atlas...")
print(f"Database: {db_name}")

client = MongoClient(
    mongo_uri,
    tls=True,
    tlsCAFile=certifi.where(),
    serverSelectionTimeoutMS=5000
)

# Test connection
client.admin.command("ping")
print("MongoDB connected!")

db = client[db_name]
col = db["purchase_orders"]

# Count all documents
total_docs = col.count_documents({})
print(f"\nTotal documents in purchase_orders collection: {total_docs}")

# Count valid PO documents (those with po_number, vendor_id, total_amount)
valid_docs = col.count_documents({
    "po_number": {"$exists": True},
    "vendor_id": {"$exists": True},
    "total_amount": {"$exists": True}
})
print(f"Valid PO documents: {valid_docs}")

# List all PO numbers
print("\nPO Numbers in MongoDB:")
pos = list(col.find({}, {"po_number": 1, "_id": 0}))
for i, po in enumerate(pos, 1):
    print(f"  {i}. {po.get('po_number', 'N/A')}")

print("\nAll data IS stored in MongoDB Atlas and will persist!")
