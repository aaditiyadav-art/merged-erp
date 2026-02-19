import os
import traceback
from dotenv import load_dotenv
import certifi
from pymongo import MongoClient

load_dotenv()
uri = os.getenv("MONGODB_URI")

print("Running insecure connect (tlsAllowInvalidCertificates=True)")
try:
    client = MongoClient(uri, tls=True, tlsAllowInvalidCertificates=True, serverSelectionTimeoutMS=5000)
    client.admin.command("ping")
    print("Connected with invalid certs allowed")
except Exception:
    traceback.print_exc()
