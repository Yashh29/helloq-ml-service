from db import users_collection
from bson import ObjectId

def generate_training_data():

    users = list(users_collection.find({}))

    data = []

    for user in users:

        user_id = str(user["_id"])

        #  LIKES → label = 1
        for liked in user.get("likes", []):
            data.append({
                "user": user_id,
                "target": str(liked),
                "label": 1
            })

        #  PASSES → label = 0
        for passed in user.get("passes", []):
            data.append({
                "user": user_id,
                "target": str(passed),
                "label": 0
            })

    print("Training samples:", len(data))
    return data