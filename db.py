from pymongo import MongoClient

MONGO_URI = "mongodb+srv://smitpatel1305:Smit2004@cluster0.udla4ro.mongodb.net/"

client = MongoClient(MONGO_URI)

db = client["helloq-db"]
users_collection = db["users"]