from db import users_collection
from app import compute_score

data = []

users = list(users_collection.find().limit(500))

for user in users:

    user_id = str(user["_id"])

    # simulate interactions
    for candidate in users:

        if user["_id"] == candidate["_id"]:
            continue

        score = compute_score(user, candidate)

        # SIMULATED LABEL (later real data)
        label = 1 if score > 0.6 else 0

        data.append({
            "user": user_id,
            "candidate": str(candidate["_id"]),
            "score": score,
            "label": label
        })

print("Training data size:", len(data))