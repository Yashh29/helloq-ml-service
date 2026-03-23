from redis_db import r
from app import handle_user_request
import time

def worker():

    print(" Worker started... Waiting for jobs...")

    while True:

        job = r.brpop("match_queue", timeout=5)

        if job:
            user_id = job[1].decode()

            print(f"⚡ Processing user: {user_id}")

            try:
                handle_user_request(user_id)
                print(" Matches generated")

            except Exception as e:
                print(" Error:", e)

        else:
            print(" No jobs... waiting...")

        time.sleep(1)


if __name__ == "__main__":
    worker()