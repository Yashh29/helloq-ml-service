from db import users_collection
from training_data import generate_training_data
import joblib
from sklearn.linear_model import LogisticRegression



# FEATURE FUNCTION (same as app.py)


def compute_features(u1, u2):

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

    intention_score = 1 if set(u1.get("intentions", [])) & set(u2.get("intentions", [])) else 0

    age_score = max(0, 1 - abs(u1["age"] - u2["age"]) / 10)

    activity_score = 1 if u2.get("isOnline", False) else 0.5

    return [
        interest_score,
        quiz_match,
        lifestyle_score,
        age_score,
        intention_score,
        activity_score
    ]



# BUILD DATASET FROM REAL SWIPES


users = list(users_collection.find({}))
user_map = {str(u["_id"]): u for u in users}

training_data = generate_training_data()

X = []
y = []

for row in training_data:

    u1 = user_map.get(row["user"])
    u2 = user_map.get(row["target"])

    if not u1 or not u2:
        continue

    features = compute_features(u1, u2)

    X.append(features)
    y.append(row["label"])

print("Training samples:", len(X))


# =========================================================
# TRAIN MODEL
# =========================================================

model = LogisticRegression(max_iter=200)
model.fit(X, y)

joblib.dump(model, "model.pkl")

print(" Model trained using REAL user behavior")