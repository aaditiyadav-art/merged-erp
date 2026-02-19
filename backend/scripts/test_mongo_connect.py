import os
import traceback
from dotenv import load_dotenv
import certifi
from pymongo import MongoClient


def main():
    load_dotenv()
    uri = os.getenv("MONGODB_URI")
    db_name = os.getenv("DATABASE_NAME")

    print("MONGODB_URI (masked):", None if not uri else uri[:40] + "...")
    print("DATABASE_NAME:", db_name)

    try:
        client = MongoClient(uri, tls=True, tlsCAFile=certifi.where(), serverSelectionTimeoutMS=5000)
        print("Attempting ping...")
        client.admin.command("ping")
        print("Connected: ping OK")
    except Exception as e:
        print("Connection failed; printing traceback and exception type/value:\n")
        traceback.print_exc()
        print(type(e), e)


if __name__ == "__main__":
    main()
