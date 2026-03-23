from redis_db import r

def trigger_match_generation(user_id):

    print(" Sending job to queue:", user_id)

    r.lpush("match_queue", user_id)