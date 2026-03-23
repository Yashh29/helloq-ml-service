from redis import Redis
from rq import Queue

redis_conn = Redis(host='localhost', port=6379)

match_queue = Queue("match_queue", connection=redis_conn)