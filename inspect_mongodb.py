#!/usr/bin/env python3
"""Debug script to inspect MongoDB documents"""

import sys
sys.path.insert(0, '.')

from pymongo import MongoClient
from dotenv import load_dotenv
import certifi
import os
import json
from datetime import datetime

load_dotenv()

mongo_uri = os.getenv("MONGODB_URI")
db_name = os.getenv("DATABASE_NAME")

print(f"Connecting to MongoDB...")
print(f"URI: {mongo_uri}")

client = MongoClient(
    mongo_uri,
    tls=True,
    tlsCAFile=certifi.where(),
    serverSelectionTimeoutMS=5000
)

# Test connection
client.admin.command("ping")
print("✅ MongoDB connected!")

db = client[db_name]
col = db["purchase_orders"]

# Get all documents
print(f"\nRetrieving all POs from '{db_name}.purchase_orders'...")
docs = list(col.find())
print(f"Found {len(docs)} documents\n")

for i, doc in enumerate(docs):
    print(f"Document {i + 1}:")
    for key, value in doc.items():
        if key == "_id":
            print(f"  {key}: {value}")
        elif isinstance(value, datetime):
            print(f"  {key}: {value} (datetime)")
        else:
            print(f"  {key}: {value} ({type(value).__name__})")
    print()
