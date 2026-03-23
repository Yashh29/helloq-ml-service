from db import users_collection
from app import handle_user_request
import time

def run_scheduler():

    while True:
        print("🔄 Running background refresh...")

        users = users_collection.find({}, {"_id": 1})

        for u in users:
            handle_user_request(str(u["_id"]))

        print("✅ Refresh complete. Sleeping...")

        # run every 6 hours
        time.sleep(6 * 60 * 60)


if __name__ == "__main__":
    run_scheduler()