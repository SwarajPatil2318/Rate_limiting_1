from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from collections import deque

from functions import (
    sliding_window,
    leaky_bucket,
    token_bucket
)

router = APIRouter()
queue = deque()

class QueueItem(BaseModel):
    value: str


@router.get("/")
def root():
    return {"message": "Queue with Rate Limiting"}


@router.post("/queue/fixed")
def queue_fixed(item: QueueItem):
    queue.append(item.value)
    return {
        "message": "Added via Fixed Window (SlowAPI)",
        "queue": list(queue)
    }


@router.post("/queue/sliding")
def queue_sliding(item: QueueItem, request: Request):
    ip = request.client.host

    if not sliding_window(ip):
        raise HTTPException(
            status_code=429,
            detail="Sliding window rate limit exceeded"
        )

    queue.append(item.value)
    return {
        "message": "Added via Sliding Window",
        "queue": list(queue)
    }


@router.post("/queue/leaky")
def queue_leaky(item: QueueItem, request: Request):
    ip = request.client.host

    if not leaky_bucket(ip):
        raise HTTPException(
            status_code=429,
            detail="Leaky bucket rate limit exceeded"
        )

    queue.append(item.value)
    return {
        "message": "Added via Leaky Bucket",
        "queue": list(queue)
    }


@router.post("/queue/token")
def queue_token(item: QueueItem, request: Request):
    ip = request.client.host

    if not token_bucket(ip):
        raise HTTPException(
            status_code=429,
            detail="Token bucket rate limit exceeded"
        )

    queue.append(item.value)
    return {
        "message": "Added via Token Bucket",
        "queue": list(queue)
    }


@router.delete("/queue")
def queue_out():
    if not queue:
        raise HTTPException(
            status_code=400,
            detail="Queue is empty"
        )

    removed = queue.popleft()
    return {
        "message": "Item removed",
        "removed": removed,
        "queue": list(queue)
    }
