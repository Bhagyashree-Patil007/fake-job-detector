# utils/database.py
# This file handles saving and reading from MongoDB

from pymongo import MongoClient
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()  # Load .env file

def get_database():
    """Connect to MongoDB and return database"""
    client = MongoClient(os.getenv("MONGO_URI"))
    return client["fakejobs"]


def save_result(result):
    """Save analysis result to MongoDB"""
    db = get_database()
    collection = db["analyzed_jobs"]
    
    # Add timestamp
    result["analyzed_at"] = datetime.now()
    
    # Insert into database
    collection.insert_one(result)
    print("✅ Result saved to MongoDB")


def get_recent_jobs(limit=10):
    """Get recent job analyses from MongoDB"""
    db = get_database()
    collection = db["analyzed_jobs"]
    
    # Get latest results, newest first
    results = list(
        collection.find(
            {},
            {"_id": 0}  # Don't return MongoDB _id field
        ).sort("analyzed_at", -1).limit(limit)
    )
    
    return results


def get_stats():
    """Get statistics for dashboard"""
    db = get_database()
    collection = db["analyzed_jobs"]
    
    total = collection.count_documents({})
    fake = collection.count_documents({"verdict": "LIKELY FAKE"})
    suspicious = collection.count_documents({"verdict": "SUSPICIOUS"})
    real = collection.count_documents({"verdict": "LIKELY REAL"})
    
    return {
        "total": total,
        "fake": fake,
        "suspicious": suspicious,
        "real": real
    }