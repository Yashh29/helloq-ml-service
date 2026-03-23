from db import users_collection
from producer import trigger_match_generation
from app import get_matches, handle_swipe
import time

# =========================================================
# 🟢 GET MULTIPLE USERS
# =========================================================

users = list(users_collection.aggregate([{"$sample": {"size": 15}}]))
user_ids = [str(u["_id"]) for u in users]

print("\n👥 Sequential User Simulation Started\n")

# =========================================================
# 🔄 PROCESS EACH USER ONE BY ONE
# =========================================================

for index, user_id in enumerate(user_ids):

    print("\n===================================")
    print(f"👤 USER {index+1}: {user_id}")
    print("===================================\n")

    # -----------------------------------------------------
    # 🟢 STEP 1 — USER REGISTERS
    # -----------------------------------------------------
    print("📌 User registers → trigger matching")

    trigger_match_generation(user_id)

    print("⏳ Waiting for worker...")
    time.sleep(2)

    # -----------------------------------------------------
    # 🟢 STEP 2 — USER OPENS APP
    # -----------------------------------------------------
    print("\n📱 User opens app → fetch matches")

    matches = get_matches(user_id)
    print("Top Matches:", matches[:5])

    # -----------------------------------------------------
    # 🟢 STEP 3 — USER SWIPES (PASS)
    # -----------------------------------------------------
    print("\n❌ User swipes left")

    remove_user = matches[0]
    handle_swipe(user_id, remove_user, "pass")

    time.sleep(2)

    updated_matches = get_matches(user_id)
    print("Updated Matches:", updated_matches[:5])

    # -----------------------------------------------------
    # 🟢 STEP 4 — USER SWIPES (LIKE)
    # -----------------------------------------------------
    print("\n❤️ User swipes right")

    like_user = updated_matches[0]
    handle_swipe(user_id, like_user, "like")

    # -----------------------------------------------------
    # 🟢 STEP 5 — USER UPDATES PROFILE
    # -----------------------------------------------------
    print("\n🔄 User updates profile → recompute")

    trigger_match_generation(user_id)

    print("⏳ Waiting for recompute...")
    time.sleep(2)

    final_matches = get_matches(user_id)
    print("Final Matches:", final_matches[:5])

    print("\n✅ User flow completed\n")

# =========================================================
# 🟢 DONE
# =========================================================

print("\n🎉 SEQUENTIAL TEST COMPLETED")