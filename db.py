# db.py
import os
from pymongo import MongoClient, errors

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MASTER_DB_NAME = os.getenv("MASTER_DB_NAME", "wedding_db")
ORG_COLLECTION = os.getenv("ORG_COLLECTION", "organizations")

_client = None


def get_client():
    global _client
    if _client is None:
        _client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
    return _client


def get_master_db():
    client = get_client()
    return client[MASTER_DB_NAME]


def create_org_collection():
    db = get_master_db()
    if ORG_COLLECTION not in db.list_collection_names():
        db.create_collection(ORG_COLLECTION)
    return db[ORG_COLLECTION]


def drop_org_collection():
    db = get_master_db()
    if ORG_COLLECTION in db.list_collection_names():
        db.drop_collection(ORG_COLLECTION)
