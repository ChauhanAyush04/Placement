from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb+srv://ayushchauhanuk_db_user:gJnGdTzACrIK3lGk@cluster0.g082zqr.mongodb.net/?appName=Cluster0")
DB_NAME = os.getenv("DB_NAME", "placement_db")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "companies")

client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

db = client[DB_NAME]
companies = db[COLLECTION_NAME]
