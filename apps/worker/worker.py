from __future__ import annotations

import os

from redis import Redis
from rq import Queue


def get_queue() -> Queue:
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    conn = Redis.from_url(redis_url)
    return Queue("default", connection=conn)


def enqueue_test_job() -> str:
    queue = get_queue()
    job = queue.enqueue(lambda: "worker-ok")
    return job.id


if __name__ == "__main__":
    print("Worker helper module ready.")
