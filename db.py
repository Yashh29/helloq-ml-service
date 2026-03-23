from pymongo import MongoClient

MONGO_URI = "ENTER YOUR MONGO URI HERE"

client = MongoClient(MONGO_URI)

db = client["helloq-db"]
users_collection = db["users"]