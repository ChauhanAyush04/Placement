import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME", "placement_db")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "companies")

if not MONGO_URI:
    raise ValueError("MONGO_URI not found in environment variables")
