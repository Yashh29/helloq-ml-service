from db import users_collection
from redis_db import r
from postgres_db import cursor, conn
from bson import ObjectId

import random
from concurrent.futures import ThreadPoolExecutor
import joblib


# LOAD ML MODEL

model = joblib.load("model.pkl")



# FAST CANDIDATE FETCH


def get_candidates(user):

    query = {
        "age": {
            "$gte": user["preferences"]["ageMin"],
            "$lte": user["preferences"]["ageMax"]
        },
        "identities": {
            "$in": user["preferences"]["showIdentities"]
        }
    }

    return list(users_collection.find(query).limit(800))



# BASE SCORING (FEATURE GENERATION)


def compute_score(u1, u2):

    i1 = set(u1.get("interests", []))
    i2 = set(u2.get("interests", []))
    interest_score = len(i1 & i2) / len(i1 | i2) if (i1 | i2) else 0

    quiz_match = sum(
        1 for q in u1.get("quizAnswers", {})
        if u1["quizAnswers"].get(q) == u2["quizAnswers"].get(q)
    ) / max(len(u1.get("quizAnswers", {})), 1)

    lifestyle_fields = ["drinking", "smoking", "religion", "politics"]
    lifestyle_score = sum(
        1 for f in lifestyle_fields if u1.get(f) == u2.get(f)
    ) / len(lifestyle_fields)

    intention_score: int = 1 if set(u1.get("intentions", [])) & set(u2.get("intentions", [])) else 0

    age_score: int = max(0, 1 - abs(u1["age"] - u2["age"]) / 10)

    activity_score = 1 if u2.get("isOnline", False) else 0.5

    return [
        interest_score,
        quiz_match,
        lifestyle_score,
        age_score,
        intention_score,
        activity_score
    ]



# GENERATE MATCHES 

def generate_matches_for_user(user):

    candidates = get_candidates(user)

    user_passes = set(str(x) for x in user.get("passes", []))
    user_blocks = set(str(x) for x in user.get("blocks", []))

    matches = []

    for u in candidates:

        uid = str(u["_id"])

        # filters
        if u["_id"] == user["_id"]:
            continue

        if uid in user_passes or uid in user_blocks:
            continue

        if not u.get("privacy", {}).get("allowMatching", True):
            continue

        if u.get("privacy", {}).get("profileVisibility") is False:
            continue

        if not u.get("interests") or not u.get("quizAnswers"):
            continue

        # FEATURE VECTOR
        features = compute_score(user, u)

        #  AI MODEL SCORE
        score = model.predict_proba([features])[0][1]

        # slight diversity
        score += random.uniform(0, 0.03)

        matches.append((uid, score))

    matches.sort(key=lambda x: x[1], reverse=True)

    return matches[:50]



# STORE MATCHES


def store_matches(user_id, matches):

    user_id = str(user_id)

    #  POSTGRES
    cursor.execute("DELETE FROM matches WHERE user_id = %s", (user_id,))

    for rank, (match_id, score) in enumerate(matches):
        cursor.execute(
            "INSERT INTO matches (user_id, match_user_id, score, rank) VALUES (%s, %s, %s, %s)",
            (user_id, match_id, float(score), rank)   # ✅ FIX HERE
        )

    conn.commit()

    #  REDIS
    redis_key = f"feed:{user_id}"

    r.delete(redis_key)

    for match_id, _ in matches:
        r.rpush(redis_key, match_id)


#  MAIN ML ENTRY


def handle_user_request(user_id):

    user = users_collection.find_one({"_id": ObjectId(user_id)})

    if not user:
        return []

    matches = generate_matches_for_user(user)

    store_matches(user_id, matches)

    return matches



#  GET MATCHES (FAST API)

def get_matches(user_id):

    redis_key = f"feed:{user_id}"

    matches = r.lrange(redis_key, 0, 20)

    if matches:
        print(" Cache hit → Redis")
        return [m.decode() for m in matches]

    print(" Cache miss → ML generating...")

    new_matches = handle_user_request(user_id)

    return [uid for uid, _ in new_matches[:20]]



#  SWIPE HANDLER


def handle_swipe(user_id, swiped_user_id, action):

    user_id = str(user_id)
    swiped_user_id = str(swiped_user_id)

    if action == "pass":

        #  MongoDB update
        users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$addToSet": {"passes": ObjectId(swiped_user_id)}}
        )

        #  Redis update
        r.lrem(f"feed:{user_id}", 0, swiped_user_id)

        #  NEW → Postgres update
        cursor.execute(
            "DELETE FROM matches WHERE user_id = %s AND match_user_id = %s",
            (user_id, swiped_user_id)
        )
        conn.commit()

        print(" Removed from Redis + Postgres")

    elif action == "like":

        users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$addToSet": {"likes": ObjectId(swiped_user_id)}}
        )

        print(" Like stored")


#PROFILE UPDATE TRIGGER


def on_user_update(user_id):

    print(" User updated → recomputing matches")

    handle_user_request(user_id)



# PARALLEL PROCESSING


def process_multiple_users(user_ids):

    results = {}

    def process(uid):
        results[str(uid)] = handle_user_request(uid)

    with ThreadPoolExecutor(max_workers=5) as executor:
        executor.map(process, user_ids)

    return results


